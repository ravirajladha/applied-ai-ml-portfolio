"""
extension_c_fp32_vs_int8.py
Lab 1 — Extension C: FP32 vs INT8 on the full 10,000-image MNIST test set.

Models compared (all built from mnist_model.keras):
  1. FP32 baseline        — TFLite, no optimisation        (model_fp32.tflite, Step 2)
  2. INT8 dynamic-range   — Optimize.DEFAULT               (model.tflite, Step 2)
  3. INT8 full-integer    — + representative dataset       (model_int8.tflite, Extension A, if present)

Records top-1 accuracy, mean latency and file size for each, and saves a
3-panel bar chart to results/extension_c.png.
"""
import json
import os
import time

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

(_, _), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
x_test = x_test.reshape(-1, 28, 28, 1).astype('float32') / 255.0

if not os.path.exists('model_fp32.tflite'):
    m = tf.keras.models.load_model('mnist_model.keras')
    open('model_fp32.tflite', 'wb').write(tf.lite.TFLiteConverter.from_keras_model(m).convert())

models = [('FP32', 'model_fp32.tflite'), ('INT8 dynamic', 'model.tflite')]
if os.path.exists('model_int8.tflite'):
    models.append(('INT8 full', 'model_int8.tflite'))


def evaluate(path):
    it = Interpreter(model_path=path)
    it.allocate_tensors()
    inp, out = it.get_input_details()[0], it.get_output_details()[0]
    integer_in = inp['dtype'] != np.float32
    s_in, z_in = inp['quantization']

    def prep(x):
        return np.clip(np.round(x / s_in + z_in), 0, 255).astype(inp['dtype']) if integer_in else x

    correct, times = 0, []
    for i in range(len(x_test)):
        xi = prep(x_test[i:i + 1])
        t0 = time.perf_counter()
        it.set_tensor(inp['index'], xi)
        it.invoke()
        times.append((time.perf_counter() - t0) * 1000)
        correct += int(np.argmax(it.get_tensor(out['index'])) == y_test[i])
    return {'accuracy': correct / len(x_test),
            'latency_ms': float(np.mean(times[10:])),      # skip first calls (warm-up)
            'size_kb': os.path.getsize(path) / 1024}


rows = {name: evaluate(path) for name, path in models}

print('\n' + '=' * 60)
print(f'  {"MODEL":<16}{"TOP-1 ACC":>12}{"LATENCY ms":>14}{"SIZE KB":>12}')
print('=' * 60)
for name, r in rows.items():
    print(f'  {name:<16}{r["accuracy"]*100:>11.2f}%{r["latency_ms"]:>14.4f}{r["size_kb"]:>12.1f}')
print('=' * 60)
base = rows['FP32']['accuracy']
for name, r in rows.items():
    if name != 'FP32':
        print(f'  {name}: accuracy {(r["accuracy"]-base)*100:+.2f} pp vs FP32, '
              f'{rows["FP32"]["size_kb"]/r["size_kb"]:.1f}x smaller')

# ── Bar chart: the three metrics side by side ─────────────
names = list(rows)
# same colours as the rest of my report: FP32 baseline = orange, Task 1 model = blue, optimised = aqua
colors = ['#f47230', '#257de0', '#00b894'][:len(names)]
fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
for ax, key, title, fmt in [
        (axes[0], 'accuracy', 'Top-1 accuracy (10k test images, %)', '{:.2f}'),
        (axes[1], 'latency_ms', 'Mean latency per image (ms)', '{:.4f}'),
        (axes[2], 'size_kb', 'Model file size (KB)', '{:.1f}')]:
    vals = [rows[n][key] * (100 if key == 'accuracy' else 1) for n in names]
    bars = ax.bar(names, vals, color=colors)
    ax.set_title(title, fontsize=10)
    ax.bar_label(bars, labels=[fmt.format(v) for v in vals], fontsize=9)
    ax.spines[['top', 'right']].set_visible(False)
    if key == 'accuracy':
        ax.set_ylim(min(vals) - 1, 100)
fig.suptitle('Extension C — FP32 vs INT8 TFLite models', fontsize=12)
fig.tight_layout()
os.makedirs('results', exist_ok=True)
fig.savefig('results/extension_c.png', dpi=150)
print('  Chart saved to results/extension_c.png')

with open('results/extension_c.json', 'w') as f:
    json.dump(rows, f, indent=2)
