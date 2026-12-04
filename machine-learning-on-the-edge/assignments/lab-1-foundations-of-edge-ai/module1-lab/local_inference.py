"""
local_inference.py
Lab 1 — Step 3: Edge inference benchmark using TFLite.

My laptop CPU plays the role of the edge device here. Everything happens in
this one process: no network, no serialisation, the image never leaves the
"device". That is exactly what an embedded camera with the model on board does.

What I added (marked [added]): results/edge.json with all 100 timings, so the
notebook can draw the latency distribution, not just the mean.
"""
import json
import os
import time

import numpy as np

# On a real device only the small `tflite_runtime` package is installed (a few
# MB instead of full TensorFlow). On my laptop I fall back to the copy of the
# same interpreter that ships inside TensorFlow — the behaviour is identical.
try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

# ── 1. Load model ──────────────────────────────────────────
interpreter = Interpreter(model_path='model.tflite')
# allocate_tensors() reserves ALL memory the model needs once, up front.
# After this no memory is allocated during inference — important on devices
# with a few hundred KB of RAM, and one reason the latency is so stable.
interpreter.allocate_tensors()
inp = interpreter.get_input_details()[0]
out = interpreter.get_output_details()[0]
print(f'Input shape  : {inp["shape"]}')
print(f'Output shape : {out["shape"]}')

# ── 2. Load test sample ────────────────────────────────────
x = np.load('test_sample.npy') if os.path.exists('test_sample.npy') \
    else np.random.rand(1, 28, 28, 1).astype(np.float32)

# ── 3. Warm-up (JIT compilation, not measured) ─────────────
# The first call is slower (caches are cold, the XNNPACK delegate prepares its
# kernels), so I run it once outside the timed loop.
interpreter.set_tensor(inp['index'], x)
interpreter.invoke()

# ── 4. Benchmark: 100 inferences ───────────────────────────
# I time copy-input + invoke for each call. perf_counter() is the highest
# resolution clock Python offers (sub-microsecond), needed at these speeds.
N = 100
times = []
for _ in range(N):
    t0 = time.perf_counter()
    interpreter.set_tensor(inp['index'], x)
    interpreter.invoke()
    times.append((time.perf_counter() - t0) * 1000)

times = np.array(times)
pred = int(np.argmax(interpreter.get_tensor(out['index'])))
conf = float(np.max(interpreter.get_tensor(out['index'])))

# ── 5. Report ──────────────────────────────────────────────
# Mean = typical cost; median = robust to outliers; p95 = the latency 95 % of
# calls stay under — the number a real-time SLA is written against.
print('\n' + '=' * 50)
print('  EDGE INFERENCE RESULTS')
print('=' * 50)
print(f'  Predicted class  : {pred}')
print(f'  Confidence       : {conf:.4f}')
print(f'  Mean latency     : {times.mean():.3f} ms')
print(f'  Median latency   : {np.median(times):.3f} ms')
print(f'  p95 latency      : {np.percentile(times, 95):.3f} ms')
print(f'  Max latency      : {times.max():.3f} ms')
print(f'  Throughput       : {1000/times.mean():.0f} inferences/sec')
print('=' * 50)
print('  RECORD THESE VALUES IN YOUR RESULTS TABLE')

os.makedirs('results', exist_ok=True)                              # [added]
with open('results/edge.json', 'w') as f:
    json.dump({'prediction': pred, 'confidence': conf,
               'times_ms': times.tolist()}, f)
