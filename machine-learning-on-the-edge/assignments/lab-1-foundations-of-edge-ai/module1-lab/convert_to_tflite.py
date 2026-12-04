"""
convert_to_tflite.py
Lab 1 — Step 2: Convert trained model to TFLite with quantization.

Why convert at all: the .keras model needs the full TensorFlow library
(hundreds of MB) and keeps every weight as a 32-bit float. An edge device
wants a small file and a small runtime. TFLiteConverter produces a single
FlatBuffer (.tflite) that the tiny TFLite interpreter can memory-map directly.

What I added (marked [added]):
  * I also save an un-optimised FP32 .tflite. Comparing FP32-tflite with
    INT8-tflite shows what QUANTIZATION alone saves; comparing .keras with
    .tflite (the brief's number) mixes in other things (see the note below).
  * the sizes go to results/convert.json for the notebook and report.
"""
import json
import os

import tensorflow as tf

# Load the saved Keras model
model = tf.keras.models.load_model('mnist_model.keras')
print('Loaded model from  mnist_model.keras')

# Create converter
converter = tf.lite.TFLiteConverter.from_keras_model(model)

# Enable dynamic-range quantization:
#   - Weights: FP32 → INT8  (~4× size reduction) — stored as 8-bit integers plus
#     a scale factor per tensor, converted back on the fly at run time
#   - Activations: remain FP32 (no representative dataset needed)
converter.optimizations = [tf.lite.Optimize.DEFAULT]

# Run conversion (graph is traced, operators fused, constants folded, weights quantized)
tflite_model = converter.convert()

# Save the FlatBuffer
with open('model.tflite', 'wb') as f:
    f.write(tflite_model)

# [added] FP32 TFLite (no optimisation) — only used as a reference point
fp32_model = tf.lite.TFLiteConverter.from_keras_model(model).convert()
with open('model_fp32.tflite', 'wb') as f:
    f.write(fp32_model)

# Report compression
# Note: the brief calls this "SavedModel size". With Keras 3 the model is saved
# as one .keras file that holds the weights AND the Adam optimizer state (two
# extra moment values per weight) AND the config. TFLite drops everything that
# is not needed for inference, so .keras / .tflite is larger than the 4× that
# quantization alone gives.
sm_size = os.path.getsize('mnist_model.keras') / 1024
tfl_size = os.path.getsize('model.tflite') / 1024
fp32_size = os.path.getsize('model_fp32.tflite') / 1024
print('\n✔ Conversion complete!')
print(f'   SavedModel size  : {sm_size:,.1f} KB   (mnist_model.keras)')
print(f'   TFLite size      : {tfl_size:,.1f} KB   (dynamic-range INT8 weights)')
print(f'   Compression      : {sm_size/tfl_size:.1f}×')
print(f'   [added] FP32 TFLite size : {fp32_size:,.1f} KB  -> quantization alone: {fp32_size/tfl_size:.1f}×')

os.makedirs('results', exist_ok=True)
with open('results/convert.json', 'w') as f:
    json.dump({
        'keras_kb': sm_size,
        'tflite_int8_kb': tfl_size,
        'tflite_fp32_kb': fp32_size,
        'compression_keras_over_tflite': sm_size / tfl_size,
        'compression_fp32_over_int8': fp32_size / tfl_size,
    }, f, indent=2)
