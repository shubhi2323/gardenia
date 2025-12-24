"""
Fake training script for Gardenia (demo).
- If data is not present under ../../data/train and ../../data/val, it will still save a randomly-initialized head.
- Produces 'plant_head.h5' and 'label_map.txt' in this folder.
"""
import os, pathlib
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input
from tensorflow.keras import layers, models

BASE = pathlib.Path(__file__).resolve().parent
DATA_DIR = BASE.parent.parent / "data"
TRAIN_DIR = DATA_DIR / "train"
VAL_DIR = DATA_DIR / "val"
OUT_WEIGHTS = BASE / "plant_head.h5"
LABELS_TXT = BASE / "label_map.txt"

IMG_SIZE = (224, 224)
BATCH = 8

def get_ds(path):
    if not path.exists() or not any(path.iterdir()):
        return None
    return tf.keras.preprocessing.image_dataset_from_directory(
        path, image_size=IMG_SIZE, batch_size=BATCH
    ).map(lambda x,y: (tf.keras.applications.mobilenet_v2.preprocess_input(tf.cast(x, tf.float32)), y))

def main():
    base = MobileNetV2(weights="imagenet", include_top=False, input_shape=(224,224,3))
    base.trainable = False
    inputs = tf.keras.Input(shape=(224,224,3))
    x = base(inputs, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    outputs = layers.Dense(5, activation="softmax")(x)  # pretend 5 classes
    model = models.Model(inputs, outputs)
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["acc"])

    train_ds = get_ds(TRAIN_DIR)
    val_ds = get_ds(VAL_DIR)

    if train_ds and val_ds:
        model.fit(train_ds, validation_data=val_ds, epochs=1)
        labels = [f"class_{i}" for i in range(5)]
    else:
        # No data: just save weights with random head
        labels = ["Rose", "Aloe", "Pothos", "Monstera", "Tomato"]

    model.save_weights(OUT_WEIGHTS)
    with open(LABELS_TXT, "w") as f:
        f.write("\n".join(labels))
    print(f"Saved head to {OUT_WEIGHTS} with labels {labels}")

if __name__ == "__main__":
    main()
