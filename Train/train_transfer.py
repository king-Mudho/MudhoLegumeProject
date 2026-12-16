"""Train the Legume Doctor classifier with transfer learning.

Reproducible replacement for the Colab notebook. It fine-tunes an ImageNet
backbone (EfficientNetB0 by default) on the *beans* dataset and exports a model
that keeps the serving contract used by ``Backend/management/ml.py``:

    input  : float32 (N, 500, 500, 3), RGB, pixel values in [0, 1]
    output : softmax over ["angular_leaf_spot", "bean_rust", "healthy"]

Resizing to the backbone resolution and ImageNet normalisation happen *inside*
the model, so the backend needs no code change to switch models.

Data: the Hugging Face copy of the dataset (the original TFDS download URL now
returns 403). Download the three parquet files from
https://huggingface.co/datasets/AI-Lab-Makerere/beans/tree/main/data
into one folder and pass it as --data-dir.

The test split is touched exactly once, after model selection on validation.

Usage:
    python train_transfer.py --data-dir ./beans --out ./artifacts
"""

from __future__ import annotations

import argparse
import io
import json
import os
import random
import time
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import numpy as np  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
import tensorflow as tf  # noqa: E402
from PIL import Image  # noqa: E402

LABELS = ["angular_leaf_spot", "bean_rust", "healthy"]
SERVING_SIZE = 500
BACKBONES = {
    # name: (constructor, input resolution). Both expect raw 0-255 pixels.
    "efficientnetb0": (tf.keras.applications.EfficientNetB0, 224),
    "mobilenetv3large": (tf.keras.applications.MobileNetV3Large, 224),
}


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)


def load_split(data_dir: Path, split: str) -> tuple[np.ndarray, np.ndarray]:
    """Decode a parquet split to uint8 (N, 500, 500, 3) using the same PIL
    bilinear resize as the backend."""
    table = pq.read_table(data_dir / f"{split}-00000-of-00001.parquet").to_pydict()
    images = np.stack([
        np.asarray(
            Image.open(io.BytesIO(item["bytes"])).convert("RGB")
            .resize((SERVING_SIZE, SERVING_SIZE), Image.Resampling.BILINEAR),
            dtype=np.uint8,
        )
        for item in table["image"]
    ])
    return images, np.asarray(table["labels"], dtype=np.int32)


def make_dataset(x, y, batch_size, training, augment=None):
    ds = tf.data.Dataset.from_tensor_slices((x, y))
    if training:
        ds = ds.shuffle(len(x), reshuffle_each_iteration=True)
    ds = ds.batch(batch_size)
    ds = ds.map(lambda a, b: (tf.cast(a, tf.float32) / 255.0, b), num_parallel_calls=tf.data.AUTOTUNE)
    if augment is not None:
        ds = ds.map(lambda a, b: (augment(a, training=True), b), num_parallel_calls=tf.data.AUTOTUNE)
    return ds.prefetch(tf.data.AUTOTUNE)


def build_augmentation() -> tf.keras.Sequential:
    # Field photos vary in orientation, framing and lighting.
    return tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal_and_vertical"),
        tf.keras.layers.RandomRotation(0.2, fill_mode="reflect"),
        tf.keras.layers.RandomZoom((-0.25, 0.1), fill_mode="reflect"),
        tf.keras.layers.RandomTranslation(0.1, 0.1, fill_mode="reflect"),
        tf.keras.layers.RandomBrightness(0.2, value_range=(0.0, 1.0)),
        tf.keras.layers.RandomContrast(0.25),
    ], name="augment")


def build_model(backbone_name: str, dropout: float, antialias: bool) -> tuple[tf.keras.Model, tf.keras.Model]:
    constructor, size = BACKBONES[backbone_name]
    base = constructor(include_top=False, weights="imagenet", input_shape=(size, size, 3), pooling="avg")
    base.trainable = False

    inputs = tf.keras.Input((SERVING_SIZE, SERVING_SIZE, 3), name="image_0_1")
    x = tf.keras.layers.Resizing(size, size, interpolation="bilinear", antialias=antialias)(inputs)
    x = tf.keras.layers.Rescaling(255.0)(x)  # backbones normalise 0-255 internally
    x = base(x, training=False)  # keep BatchNorm in inference mode while fine-tuning
    x = tf.keras.layers.Dropout(dropout)(x)
    outputs = tf.keras.layers.Dense(len(LABELS), activation="softmax", name="probs")(x)
    return tf.keras.Model(inputs, outputs, name=f"legume_{backbone_name}"), base


def compile_model(model, lr):
    model.compile(
        optimizer=tf.keras.optimizers.Adam(lr),
        loss=tf.keras.losses.SparseCategoricalCrossentropy(),
        metrics=["accuracy"],
    )


def evaluate(model, x, y, batch_size=32) -> dict:
    probs = model.predict(make_dataset(x, y, batch_size, training=False), verbose=0)
    pred = probs.argmax(1)
    conf = probs.max(1)
    cm = np.zeros((3, 3), dtype=int)
    for t, p in zip(y, pred, strict=True):
        cm[t, p] += 1
    result = {
        "n": int(len(y)),
        "accuracy": round(float((pred == y).mean()), 4),
        "recall": {LABELS[i]: round(float(cm[i, i] / cm[i].sum()), 4) for i in range(3)},
        "precision": {
            LABELS[i]: round(float(cm[i, i] / max(cm[:, i].sum(), 1)), 4) for i in range(3)
        },
        "confusion_rows_true_cols_pred": cm.tolist(),
        "mean_confidence": round(float(conf.mean()), 4),
    }
    for th in (0.6, 0.8):
        mask = conf >= th
        result[f"conf_ge_{th}"] = {
            "coverage": round(float(mask.mean()), 4),
            "accuracy": round(float((pred[mask] == y[mask]).mean()) if mask.any() else 0.0, 4),
        }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("artifacts"))
    parser.add_argument("--backbone", choices=sorted(BACKBONES), default="efficientnetb0")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--head-epochs", type=int, default=10)
    parser.add_argument("--finetune-epochs", type=int, default=15)
    parser.add_argument("--unfreeze-fraction", type=float, default=0.3,
                        help="share of backbone layers (from the top) trained in phase 2")
    parser.add_argument("--dropout", type=float, default=0.3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--no-antialias", dest="antialias", action="store_false",
                        help="plain bilinear resize inside the model; needed for a TFLite (on-device) export")
    parser.add_argument("--version", default=None, help="model version tag, e.g. effb0-v2")
    args = parser.parse_args()

    set_seed(args.seed)
    args.out.mkdir(parents=True, exist_ok=True)
    version = args.version or f"{args.backbone}-{time.strftime('%Y%m%d')}"
    started = time.time()

    print("Loading data ...", flush=True)
    x_train, y_train = load_split(args.data_dir, "train")
    x_val, y_val = load_split(args.data_dir, "validation")
    print(f"train={len(y_train)} validation={len(y_val)}", flush=True)

    augment = build_augmentation()
    train_ds = make_dataset(x_train, y_train, args.batch_size, training=True, augment=augment)
    val_ds = make_dataset(x_val, y_val, args.batch_size, training=False)

    model, base = build_model(args.backbone, args.dropout, args.antialias)
    best_path = args.out / "best.keras"
    callbacks = lambda patience, best=None: [  # noqa: E731
        tf.keras.callbacks.ModelCheckpoint(
            best_path, monitor="val_loss", save_best_only=True, initial_value_threshold=best
        ),
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=patience, restore_best_weights=True),
        tf.keras.callbacks.CSVLogger(args.out / "history.csv", append=True),
    ]

    print("Phase 1: training classifier head (backbone frozen)", flush=True)
    compile_model(model, 1e-3)
    head = model.fit(train_ds, validation_data=val_ds, epochs=args.head_epochs, callbacks=callbacks(4), verbose=2)
    best_head_loss = float(min(head.history["val_loss"]))

    print("Phase 2: fine-tuning top of backbone", flush=True)
    base.trainable = True
    cutoff = int(len(base.layers) * (1 - args.unfreeze_fraction))
    for i, layer in enumerate(base.layers):
        # BatchNorm stays frozen: small dataset, standard practice for fine-tuning.
        layer.trainable = i >= cutoff and not isinstance(layer, tf.keras.layers.BatchNormalization)
    compile_model(model, 1e-4)
    model.fit(train_ds, validation_data=val_ds, epochs=args.finetune_epochs,
              callbacks=callbacks(5, best_head_loss), verbose=2)

    # Reload without the optimizer: smaller file, inference only.
    model = tf.keras.models.load_model(best_path, compile=False)
    val_metrics = evaluate(model, x_val, y_val)
    print("Validation:", json.dumps(val_metrics), flush=True)

    # Touch the test split only once, after all selection decisions.
    x_test, y_test = load_split(args.data_dir, "test")
    test_metrics = evaluate(model, x_test, y_test)
    print("Test:", json.dumps(test_metrics), flush=True)

    model_path = args.out / f"legume_{version}.keras"
    model.save(model_path)
    try:
        converter = tf.lite.TFLiteConverter.from_keras_model(model)
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        converter.target_spec.supported_types = [tf.float16]
        (args.out / f"legume_{version}.tflite").write_bytes(converter.convert())
    except Exception as exc:  # antialiased resize has no TFLite kernel
        print(f"TFLite export skipped ({type(exc).__name__}); retrain with --no-antialias for on-device use.")

    card = {
        "version": version,
        "backbone": args.backbone,
        "labels": LABELS,
        "input": "float32 (N,500,500,3) RGB in [0,1]",
        "dataset": "AI-Lab-Makerere/beans (Hugging Face)",
        "hyperparameters": {k: str(v) for k, v in vars(args).items()},
        "tensorflow": tf.__version__,
        "train_seconds": round(time.time() - started),
        "validation": val_metrics,
        "test": test_metrics,
    }
    (args.out / f"legume_{version}.json").write_text(json.dumps(card, indent=2))
    print(f"Saved {model_path} ({model_path.stat().st_size / 1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
