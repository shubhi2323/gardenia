import React, { useState } from "react";
import api from "../api.js";

export default function Upload() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  const onPick = (e) => {
    const f = e.target.files?.[0];
    setFile(f);
    if (f) setPreview(URL.createObjectURL(f));
  };

  const onUpload = async () => {
    if (!file) return;
    setBusy(true);
    setResult(null);
    const form = new FormData();
    form.append("file", file);
    try {
      const { data } = await api.post("/api/upload", form, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setResult(data);
    } catch (e) {
      alert("Upload failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="text-lg font-semibold">Scan Plant / Leaf</div>
      <label className="block">
        <input type="file" accept="image/*" onChange={onPick} className="hidden" />
        <div className="p-4 rounded-2xl border-2 border-dashed text-center cursor-pointer bg-white">
          {preview ? (
            <img src={preview} className="w-full rounded-lg" />
          ) : (
            <div>Tap to choose a photo</div>
          )}
        </div>
      </label>

      <button onClick={onUpload} disabled={!file || busy}
        className={`w-full py-2 rounded-xl ${busy ? "bg-gray-300" : "bg-emerald-500 text-white"}`}>
        {busy ? "Analyzing..." : "Analyze Photo"}
      </button>

      {result && (
        <div className="space-y-3">
          <div className="p-3 border rounded-xl bg-white">
            <div className="text-xs text-gray-500 mb-1">Classification </div>
            <ul className="text-sm">
              {result.predictions.map((p, i) => (
                <li key={i}>• {p.name} — {(p.confidence*100).toFixed(1)}%</li>
              ))}
            </ul>
            
          </div>

          <div className="p-3 border rounded-xl bg-white">
            <div className="text-xs text-gray-500 mb-1">Health estimate (OpenCV)</div>
            <div className="font-medium">{result.disease_estimate.status}</div>
            <div className="text-xs text-gray-600 mt-1">
              Confidence: {(result.disease_estimate.confidence*100).toFixed(0)}% •
              Green {Math.round(result.disease_estimate.ratios.green*100)}% •
              Yellow {Math.round(result.disease_estimate.ratios.yellow*100)}% •
              Brown {Math.round(result.disease_estimate.ratios.brown*100)}%
            </div>
            <div className="text-xs mt-1 text-emerald-700">{result.disease_estimate.tip}</div>
          </div>

          <div className="text-[11px] text-gray-500">
           
          </div>
        </div>
      )}
    </div>
  );
}
