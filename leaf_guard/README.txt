PlantCare AI leaf checker for the Vercel edition

A photo reaches this check before disease inference. Rejections return HTTP 422 and
appear in the Rejected uploads section of history. Invalid pictures and service errors
do not count as rejections. The server uses the bundled gzip-compressed ONNX file.
The photos are processed in memory by the server. See the main README for storage options.

The image check uses a local quantized CLIP model to compare a central image crop with leaf
and non-leaf descriptions. It can make mistakes, especially on ambiguous or wide images.
Thresholds in __init__.py are heuristics, not probabilities. Use a separate labeled validation
set to tune them for your camera and crops. The earlier disease accuracy does not measure this check.

Model source: https://huggingface.co/Xenova/clip-vit-base-patch32
File: onnx/vision_model_quantized.onnx. Based on openai/clip-vit-base-patch32 (MIT).
The server runs the checker without a separate inference API.
The included prompts.npy was computed once using the same repository's tokenizer.json and
onnx/text_model_quantized.onnx. For developers, build_prompts.py can regenerate the vectors
using those two files in one directory, tokenizers 0.21.4 and onnxruntime. Pass the directory
as the script argument. Regeneration is unnecessary for normal use.
