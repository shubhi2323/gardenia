
import os
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

import numpy as np
import cv2
import json
import torch
from torchvision import transforms
from transformers import MobileNetV2ForImageClassification

# -------------------------------------------------------
# Paths & App Setup
# -------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "gardenia.db"
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__, static_folder=str(STATIC_DIR))
CORS(app)

# -------------------------------------------------------
# Database Helpers (Plants CRUD)
# -------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()

    # Create plants table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS plants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            species TEXT,
            water_interval_days INTEGER DEFAULT 3,
            sunlight TEXT,
            fertilizer TEXT,
            last_watered TEXT,
            image_url TEXT,
            notes TEXT
        )
    """)

    # Seed demo plants if empty
    cur.execute("SELECT COUNT(*) AS c FROM plants")
    if cur.fetchone()["c"] == 0:
        seed = [
            ("Monstera Mimi", "Monstera deliciosa", 5, "Bright indirect light",
             "Balanced fertilizer monthly", datetime.now().date().isoformat(), "", "Loves humidity"),
            ("Aloe Sunny", "Aloe vera", 10, "Full sun", "Quarterly fertilizer",
             datetime.now().date().isoformat(), "", "Let soil dry fully"),
            ("Pothos Piku", "Epipremnum aureum", 4, "Low to bright",
             "Bi-monthly fertilizer", datetime.now().date().isoformat(), "", "Very forgiving"),
        ]
        cur.executemany("""
            INSERT INTO plants
            (name, species, water_interval_days, sunlight, fertilizer, last_watered, image_url, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, seed)

    conn.commit()
    conn.close()

# -------------------------------------------------------
# Classical Image Processing + Leaf Health Analysis
# -------------------------------------------------------
def analyze_leaf_health(bgr_img: np.ndarray):
    """
    Hybrid classical image processing pipeline:
    - Gaussian blur (noise removal)
    - HSV color segmentation (green/yellow/brown)
    - Morphology (opening/closing)
    - Contour-based disease severity detection
    - Histogram mean & variance (texture)
    - Canny edges (irregularity)
    """

    img = bgr_img.copy()
    h, w = img.shape[:2]
    total = max(1, float(h * w))

    # --- Preprocessing ---
    blur = cv2.GaussianBlur(img, (7, 7), 0)
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)

    # --- Color Masks ---
    green_mask = cv2.inRange(hsv, (35, 40, 40), (85, 255, 255))
    yellow_mask = cv2.inRange(hsv, (18, 30, 40), (40, 255, 255))

    brown1 = cv2.inRange(hsv, (0, 30, 10), (20, 200, 120))
    brown2 = cv2.inRange(hsv, (10, 30, 10), (30, 200, 120))
    brown_mask = cv2.bitwise_or(brown1, brown2)

    # Morphology cleanup
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    green_mask = cv2.morphologyEx(green_mask, cv2.MORPH_CLOSE, kernel)
    yellow_mask = cv2.morphologyEx(yellow_mask, cv2.MORPH_OPEN, kernel)
    brown_mask = cv2.morphologyEx(brown_mask, cv2.MORPH_OPEN, kernel)

    # Ratios
    green_ratio = float(cv2.countNonZero(green_mask)) / total
    yellow_ratio = float(cv2.countNonZero(yellow_mask)) / total
    brown_ratio = float(cv2.countNonZero(brown_mask)) / total

    # --- Contours -> disease spots ---
    contours, _ = cv2.findContours(brown_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    spot_areas = [cv2.contourArea(c) for c in contours if cv2.contourArea(c) > 50]
    severity = sum(spot_areas) / total if spot_areas else 0

    # --- Histogram Analysis (Texture) ---
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
    hist_norm = hist / hist.sum()
    hist_mean = float(np.sum(hist_norm * np.arange(256)))
    hist_variance = float(np.sum(hist_norm * (np.arange(256) - hist_mean) ** 2))

    # --- Edge detection ---
    edges = cv2.Canny(gray, 80, 150)
    edge_ratio = float(np.count_nonzero(edges)) / total

    # --- Final Health Classification ---
    if severity > 0.02 or brown_ratio > 0.03:
        status = "Likely diseased (spots / fungal / pest damage)"
        confidence = round(min(0.99, 0.6 + severity * 5 + brown_ratio * 2), 3)
        tip = "Remove damaged leaves; improve airflow; avoid overhead watering."
    elif yellow_ratio > 0.12:
        status = "Possible nutrient deficiency (chlorosis)"
        confidence = round(0.55 + yellow_ratio * 1.5, 3)
        tip = "Check watering and consider balanced fertilizer."
    else:
        status = "Looks healthy"
        confidence = round(0.7 + green_ratio * 0.2, 3)
        tip = "Maintain current care and monitor regularly."

    return {
        "status": status,
        "confidence": confidence,
        "ratios": {
            "green": round(green_ratio, 3),
            "yellow": round(yellow_ratio, 3),
            "brown": round(brown_ratio, 3),
            "severity": round(severity, 4)
        },
        "histogram": {
            "mean_intensity": round(hist_mean, 3),
            "variance": round(hist_variance, 3)
        },
        "edges": {
            "edge_ratio": round(edge_ratio, 4)
        },
        "tip": tip
    }

# -------------------------------------------------------
# Load HuggingFace Model
# -------------------------------------------------------
print("Loading Plant Model...")

hf_model = MobileNetV2ForImageClassification.from_pretrained(BASE_DIR)
hf_model.eval()

# Preprocessing for model (matches config.json)
pv_transform = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.5, 0.5, 0.5],
                         [0.5, 0.5, 0.5])
])

# Labels
with open(BASE_DIR / "labels.json", "r") as f:
    ID2LABEL = {int(k): v for k, v in json.load(f).items()}

print("Model Loaded ✓")

# -------------------------------------------------------
# ROUTES
# -------------------------------------------------------

@app.route("/api/health")
def api_health():
    return jsonify({"status": "ok"})

# Serve uploaded images
@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    return send_from_directory(UPLOAD_DIR, filename)

# ---------------- PLANTS CRUD -------------------
@app.route("/api/plants", methods=["GET", "POST"])
def plants():
    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        data = request.get_json(force=True)
        fields = ("name", "species", "water_interval_days",
                  "sunlight", "fertilizer", "last_watered",
                  "image_url", "notes")
        vals = [data.get(k) for k in fields]
        cur.execute(f"INSERT INTO plants ({','.join(fields)}) VALUES (?,?,?,?,?,?,?,?)", vals)
        conn.commit()
        new_id = cur.lastrowid
        row = cur.execute("SELECT * FROM plants WHERE id=?", (new_id,)).fetchone()
        conn.close()
        return jsonify(dict(row)), 201

    rows = cur.execute("SELECT * FROM plants ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/plants/<int:pid>", methods=["GET", "PUT", "DELETE"])
def plant_detail(pid):
    conn = get_db()
    cur = conn.cursor()

    if request.method == "GET":
        row = cur.execute("SELECT * FROM plants WHERE id=?", (pid,)).fetchone()
        conn.close()
        if not row:
            return jsonify({"error": "not_found"}), 404
        return jsonify(dict(row))

    if request.method == "PUT":
        data = request.get_json(force=True)
        cols = [f"{k}=?" for k in data]
        vals = list(data.values()) + [pid]
        cur.execute(f"UPDATE plants SET {','.join(cols)} WHERE id=?", vals)
        conn.commit()
        row = cur.execute("SELECT * FROM plants WHERE id=?", (pid,)).fetchone()
        conn.close()
        return jsonify(dict(row))

    cur.execute("DELETE FROM plants WHERE id=?", (pid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

# ---------------- IMAGE UPLOAD -------------------
@app.route("/api/upload", methods=["POST"])
def upload_predict():
    if "file" not in request.files:
        return jsonify({"error": "file_missing"}), 400

    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "empty_filename"}), 400

    ext = os.path.splitext(f.filename)[1].lower() or ".jpg"
    uid = f"{uuid.uuid4().hex}{ext}"
    save_path = UPLOAD_DIR / uid
    f.save(save_path)

    bgr = cv2.imdecode(np.fromfile(str(save_path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if bgr is None:
        return jsonify({"error": "invalid_image"}), 400

    # 1) Classical CV Leaf Health
    health = analyze_leaf_health(bgr)

    # 2) Deep Learning Classification
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    img_tensor = pv_transform(rgb).unsqueeze(0)

    with torch.no_grad():
        out = hf_model(img_tensor)
        probs = torch.softmax(out.logits, dim=1)[0]

    top3 = torch.topk(probs, 3)
    predictions = [
        {
            "label_index": int(idx),
            "name": ID2LABEL[int(idx)],
            "confidence": float(conf)
        }
        for idx, conf in zip(top3.indices.tolist(), top3.values.tolist())
    ]

    return jsonify({
        "file": f"/uploads/{uid}",
        "predictions": predictions,
        "disease_estimate": health,
        "notes": "PyTorch + MobileNetV2 (PlantVillage)"
    })

@app.route("/")
def index():
    return "<h2>🌱 Gardenia API Running</h2>"

# -------------------------------------------------------
# Main
# -------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
