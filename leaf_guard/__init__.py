import gzip
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
MESSAGE = "Only leaf images can be checked."
MIN_SCORE = 0.25
MIN_MARGIN = 0.005
POSITIVE_COUNT = 9


@lru_cache(maxsize=1)
def load_guard():
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    with gzip.open(HERE / "vision_model_quantized.onnx.gz", "rb") as f:
        model = ort.InferenceSession(
            f.read(), options, providers=["CPUExecutionProvider"]
        )
    prompts = np.load(HERE / "prompts.npy", allow_pickle=False)
    if prompts.shape != (27, 512) or not np.isfinite(prompts).all():
        raise RuntimeError("Invalid leaf-check prompt data")
    return model, prompts


def is_leaf(photo):
    model, prompts = load_guard()
    rgb = ImageOps.fit(photo, (224, 224), method=Image.Resampling.BICUBIC)
    pixels = np.asarray(rgb, dtype=np.float32) / 255.0
    if np.max(np.std(pixels, axis=(0, 1))) < 0.025:
        return False
    pixels = (pixels - [0.48145466, 0.4578275, 0.40821073]) / [
        0.26862954,
        0.26130258,
        0.27577711,
    ]
    batch = np.ascontiguousarray(pixels.transpose(2, 0, 1)[None], dtype=np.float32)
    vector = model.run(["image_embeds"], {"pixel_values": batch})[0][0]
    length = np.linalg.norm(vector)
    if not np.isfinite(length) or length == 0:
        raise RuntimeError("Invalid leaf-check embedding")
    scores = prompts @ (vector / length)
    leaf = scores[:POSITIVE_COUNT].max()
    other = scores[POSITIVE_COUNT:].max()
    return bool(leaf >= MIN_SCORE and leaf - other >= MIN_MARGIN)
