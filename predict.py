import json
from pathlib import Path
from functools import lru_cache
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "model"
LABELS = json.loads((MODEL / "class_names.json").read_text())
METRICS = json.loads((MODEL / "metrics.json").read_text())


def model_files_present():
    return all(
        p.is_file()
        for p in [
            MODEL / "mobilenet.onnx",
            MODEL / "head.npz",
            ROOT / "leaf_guard/vision_model_quantized.onnx.gz",
            ROOT / "leaf_guard/prompts.npy",
        ]
    )


@lru_cache(maxsize=1)
def network():
    import onnxruntime as ort

    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    model = ort.InferenceSession(
        str(MODEL / "mobilenet.onnx"), opts, providers=["CPUExecutionProvider"]
    )
    with np.load(MODEL / "head.npz", allow_pickle=False) as z:
        head = dict(z)
    return model, head


def forward(photo):
    model, h = network()
    x = np.asarray(photo.resize((224, 224), Image.Resampling.BILINEAR), np.float32)
    x = x * np.float32(1 / 127.5) - np.float32(1)
    tensor = np.ascontiguousarray(x.transpose(2, 0, 1)[None])
    f = model.run(None, {model.get_inputs()[0].name: tensor})[0][0].transpose(1, 2, 0)
    pooled = f.mean((0, 1))
    norm = (pooled - h["mean"]) * h["scale"] + h["offset"]
    hidden = np.maximum(norm @ h["W"] + h["b"], 0)
    logits = hidden @ h["V"] + h["c"]
    exp = np.exp(logits - logits.max())
    probabilities = exp / exp.sum()
    if probabilities.shape != (len(LABELS),) or not np.isfinite(probabilities).all():
        raise ValueError("Invalid model outputs")
    return probabilities, f, hidden


def describe(p):
    order = np.argsort(-p, kind="stable")[:3]
    top = [
        {"class_name": LABELS[i], "confidence": round(float(p[i]) * 100, 2)}
        for i in order
    ]
    label = top[0]["class_name"]
    plant, disease = label.split("___", 1)
    return dict(
        class_name=label,
        plant_name=plant.replace("_", " ").strip(),
        disease_name=disease.replace("_", " ").strip(),
        confidence=top[0]["confidence"],
        is_healthy=disease.lower() == "healthy",
        top_predictions=top,
    )
