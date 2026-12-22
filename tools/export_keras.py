from pathlib import Path
import numpy as np
import onnx
from onnx import helper as h, numpy_helper as nh, TensorProto as tp
import tensorflow as tf
from matplotlib import colormaps
import sys

root = Path(__file__).resolve().parents[1] / "model"
model = tf.keras.models.load_model(sys.argv[1], compile=False, safe_mode=True)
backbone = model.get_layer("mobilenetv2_1.00_224")
assert model.layers[2].name == "rescaling" and len(model.layers) == 9
nodes = []
init = []


def const(name, x):
    init.append(nh.from_array(np.array(x), name))
    return name


def add(op, inputs, name, **kwargs):
    nodes.append(h.make_node(op, inputs, [name], name=name, **kwargs))


zero = const("zero", np.float32(0))
six = const("six", np.float32(6))
inp = backbone.layers[0].name
for l in backbone.layers[1:]:
    n = l.name
    ins = [v._keras_history.operation.name for v in tf.nest.flatten(l.input)]
    t = l.__class__.__name__
    w = l.get_weights()
    if t in ("Conv2D", "DepthwiseConv2D"):
        assert len(w) == 1 and l.activation.__name__ == "linear"
        d = t == "DepthwiseConv2D"
        kernel = w[0].transpose(2, 3, 0, 1) if d else w[0].transpose(3, 2, 0, 1)
        add(
            "Conv",
            ins + [const(n + "_weight", kernel)],
            n,
            strides=list(l.strides),
            group=kernel.shape[0] if d else 1,
            auto_pad="SAME_UPPER" if l.padding == "same" else "VALID",
        )
    elif t == "BatchNormalization":
        add(
            "BatchNormalization",
            ins + [const(n + "_" + str(i), a) for i, a in enumerate(w)],
            n,
            epsilon=l.epsilon,
        )
    elif t == "ZeroPadding2D":
        (t1, b), (a, r) = l.padding
        add(
            "Pad",
            ins
            + [const(n + "_pads", np.array([0, 0, t1, a, 0, 0, b, r], dtype="int64"))],
            n,
        )
    elif t == "ReLU":
        assert l.max_value == 6
        add("Clip", ins + [zero, six], n)
    elif t == "Add":
        add("Add", ins, n)
    else:
        raise ValueError(t)
g = h.make_graph(
    nodes,
    "PlantCare MobileNetV2",
    [h.make_tensor_value_info(inp, tp.FLOAT, [1, 3, 224, 224])],
    [h.make_tensor_value_info(n, tp.FLOAT, [1, 1280, 7, 7])],
    init,
)
out = h.make_model(g, opset_imports=[h.make_opsetid("", 17)], ir_version=9)
onnx.checker.check_model(out)
onnx.save(out, root / "mobilenet.onnx")
bn, hidden, drop, last = model.layers[-4:]
assert hidden.activation.__name__ == "relu" and last.activation.__name__ == "softmax"
gamma, beta, mean, var = bn.get_weights()
W, bias = hidden.get_weights()
V, bc = last.get_weights()
np.savez(
    root / "head.npz",
    scale=gamma / np.sqrt(var + np.float32(bn.epsilon)),
    offset=beta,
    mean=mean,
    W=W,
    b=bias,
    V=V,
    c=bc,
    jet=np.uint8(colormaps["jet"](np.arange(256))[:, :3] * 255),
)
print("Export completed:", root)
