import os
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader

# ----------------------------------------------
# DATASET PATHS (Matches your structure)
# ----------------------------------------------
BASE_DATASET = "dataset"
TRAIN_DIR = os.path.join(BASE_DATASET, "train")
VAL_DIR   = os.path.join(BASE_DATASET, "val")

# ----------------------------------------------
# CHECK FOLDERS EXIST
# ----------------------------------------------
for folder in [TRAIN_DIR, VAL_DIR]:
    if not os.path.exists(folder):
        raise FileNotFoundError(f"Folder not found: {folder}")

print("[INFO] Dataset folders exist. Place images like this:")
print(" - dataset/train/healthy/")
print(" - dataset/train/diseased/")
print(" - dataset/val/healthy/")
print(" - dataset/val/diseased/")

# ----------------------------------------------
# TRANSFORMS
# ----------------------------------------------
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

# ----------------------------------------------
# LOAD DATA
# ----------------------------------------------
print("[INFO] Loading dataset...")

train_data = datasets.ImageFolder(TRAIN_DIR, transform=transform)
val_data   = datasets.ImageFolder(VAL_DIR, transform=transform)

train_loader = DataLoader(train_data, batch_size=8, shuffle=True)
val_loader   = DataLoader(val_data, batch_size=8, shuffle=False)

print(f"[INFO] Classes found: {train_data.classes}")

# ----------------------------------------------
# MODEL
# ----------------------------------------------
print("[INFO] Loading MobileNetV2...")

model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
model.classifier[1] = nn.Linear(model.last_channel, len(train_data.classes))  # adapt to 2 classes

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device)

# ----------------------------------------------
# LOSS AND OPTIMIZER
# ----------------------------------------------
learning_rate = 0.0001
print(f"[INFO] Using Learning Rate: {learning_rate}")

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=learning_rate)

# ----------------------------------------------
# TRAINING LOOP (1 EPOCH FOR DEMO)
# ----------------------------------------------
print("[INFO] Starting Training...")

for epoch in range(1):
    model.train()
    running_loss = 0

    for images, labels in train_loader:
        images, labels = images.to(device), labels.to(device)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        running_loss += loss.item()

    print(f"Epoch {epoch+1} Loss: {running_loss/len(train_loader):.4f}")

# ----------------------------------------------
# VALIDATION ACCURACY
# ----------------------------------------------
print("[INFO] Calculating Accuracy...")

model.eval()
correct = 0
total = 0

with torch.no_grad():
    for images, labels in val_loader:
        images, labels = images.to(device), labels.to(device)
        outputs = model(images)
        _, predicted = torch.max(outputs, 1)
        correct += (predicted == labels).sum().item()
        total += labels.size(0)

accuracy = (correct / total) * 100 if total > 0 else 0
print(f"Validation Accuracy: {accuracy:.2f}%")

# ----------------------------------------------
# SAVE MODEL
# ----------------------------------------------
torch.save(model.state_dict(), "mobilenetv2_custom.pth")
print("[INFO] Model Saved as mobilenetv2_custom.pth")
