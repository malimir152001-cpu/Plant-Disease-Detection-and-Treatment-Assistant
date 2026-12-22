from pathlib import Path
import sys
import json
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

POSITIVE = [
    "a close-up photograph of a single plant leaf",
    "a photo of a healthy green leaf with visible veins",
    "a close-up photo of a diseased plant leaf with brown spots",
    "a photo of a damaged yellow or brown leaf with a leaf disease",
    "a single leaf on a plain background in the PlantVillage dataset",
    "a close-up photo of a crop leaf showing symptoms of blight",
    "a close-up photo of the surface of a leaf with its veins",
    "a close-up of a plant's leaves in a garden",
    "a photo of a long narrow corn leaf with rust spots",
]
NEGATIVE = [
    "a photo of fruit or vegetables",
    "a close-up photo of a fruit hanging from a tree with leaves",
    "a photo of a piece of fruit, such as an apple, orange or banana",
    "a photo of a tomato, potato, pepper, berries or grapes",
    "a close-up photo of a diseased or rotten fruit with dark spots",
    "a photo of a plate of food or a meal",
    "a photo of a building, a house or architecture",
    "a street view with buildings, roads and cars",
    "a landscape photo of trees, fields or a garden",
    "a photo of a whole tree, a potted plant, or a forest",
    "a close-up photo of a flower or a blossom",
    "a photo of a person or face",
    "a photo of an animal, bird or insect",
    "a photo of an indoor room or furniture",
    "a photo of an everyday object, phone, toy or tool",
    "a screenshot, logo, illustration, drawing or printed document",
    "a drawing or logo of a leaf",
    "a blank, blurry or noisy image",
]

if __name__ == "__main__":
    root = Path(sys.argv[1])
    tok = Tokenizer.from_file(str(root / 'tokenizer.json'))
    model = ort.InferenceSession(str(root / 'text_model_quantized.onnx'), providers=['CPUExecutionProvider'])
    vectors = []
    for prompt in POSITIVE + NEGATIVE:
        ids = np.array([tok.encode(prompt).ids], dtype=np.int64)
        vec = model.run(None, {"input_ids": ids})[0][0]
        vectors.append(vec / np.linalg.norm(vec))
    np.save(Path(__file__).with_name("prompts.npy"), np.stack(vectors))
