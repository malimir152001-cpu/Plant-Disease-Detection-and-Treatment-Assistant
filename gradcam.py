from base64 import b64encode
from io import BytesIO
import numpy as np
from PIL import Image
from predict import network, LABELS


def inline(photo, fmt="PNG"):
    buf = BytesIO()
    photo.save(buf, format=fmt)
    return (
        "data:image/"
        + fmt.lower()
        + ";base64,"
        + b64encode(buf.getvalue()).decode("ascii")
    )


def class_map(features, hidden, index):
    _, h = network()
    # Derivative of the selected logit through Dense, ReLU, BN and global averaging.
    d_hidden = h["V"][:, index] * (hidden > 0)
    weights = (h["W"] @ d_hidden) * h["scale"] / (features.shape[0] * features.shape[1])
    cam = np.maximum(np.sum(features * weights, axis=-1), 0)
    return cam / cam.max() if cam.max() > 0 else cam


def generate_gradcam(photo, p, features, hidden):
    index = int(p.argmax())
    cam = class_map(features, hidden, index)
    original = photo.resize((224, 224))
    small = Image.fromarray(np.uint8(cam * 255)).resize(
        (224, 224), Image.Resampling.BILINEAR
    )
    colored = Image.fromarray(network()[1]["jet"][np.asarray(small)])
    positive = bool(cam.max() > 0)
    overlay = Image.blend(original, colored, alpha=0.40) if positive else original
    return dict(
        class_name=LABELS[index],
        class_index=index,
        confidence=round(float(p[index]) * 100, 2),
        original_url=inline(original),
        heatmap_url=inline(colored),
        overlay_url=inline(overlay),
        feature_map_shape=[1, *features.shape],
        has_positive_activation=positive,
    )
