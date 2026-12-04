"""
extension_a_full_int8.py
Lab 1 — Extension A: full integer quantization (weights AND activations INT8).

Calibrates with a representative dataset (200 training images), saves
model_int8.tflite, then compares it with the dynamic-range model.tflite on
  * file size,
  * mean single-image latency (100 timed runs after a warm-up),
  * top-1 accuracy over the first 1,000 test images (as the brief asks).

Fix vs the brief's snippet: it loads 'mnist_model' but Step 1 saves
'mnist_model.keras', so the .keras path is used here.
"""
import json
import os
import time

import numpy as np
import tensorflow as tf

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

model = tf.keras.models.load_model('mnist_model.keras')
(x_train, _), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
x_train = x_train.reshape(-1, 28, 28, 1).astype('float32') / 255.0
x_test = x_test.reshape(-1, 28, 28, 1).astype('float32') / 255.0


def representative_dataset():
    for img in x_train[:200]:
        yield [img[np.newaxis]]


converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
converter.representative_dataset = representative_dataset
converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type = tf.uint8
converter.inference_output_type = tf.uint8
tflite_int8 = converter.convert()
with open('model_int8.tflite', 'wb') as f:
    f.write(tflite_int8)
print('INT8 model size:', len(tflite_int8) // 1024, 'KB')


class Runner:
    """Wraps an interpreter; quantizes input / dequantizes output when the model is integer-only."""

    def __init__(self, path):
        self.it = Interpreter(model_path=path)
        self.it.allocate_tensors()
        self.inp = self.it.get_input_details()[0]
        self.out = self.it.get_output_details()[0]

    def _prep(self, x):
        if self.inp['dtype'] == np.float32:
            return x.astype(np.float32)
        scale, zero = self.inp['quantization']
        return np.clip(np.round(x / scale + zero), 0, 255).astype(self.inp['dtype'])

    def predict(self, x):
        self.it.set_tensor(self.inp['index'], self._prep(x))
        self.it.invoke()
        y = self.it.get_tensor(self.out['index'])
        if self.out['dtype'] != np.float32:
            scale, zero = self.out['quantization']
            y = (y.astype(np.float32) - zero) * scale
        return y

    def latency_ms(self, x, n=100):
        xq = self._prep(x)
        self.it.set_tensor(self.inp['index'], xq); self.it.invoke()   # warm-up
        t = []
        for _ in range(n):
            t0 = time.perf_counter()
            self.it.set_tensor(self.inp['index'], xq)
            self.it.invoke()
            t.append((time.perf_counter() - t0) * 1000)
        return float(np.mean(t))


N_EVAL = 1000
rows = {}
for name, path in [('Dynamic-range (model.tflite)', 'model.tflite'),
                   ('Full INT8 (model_int8.tflite)', 'model_int8.tflite')]:
    r = Runner(path)
    preds = [int(np.argmax(r.predict(x_test[i:i + 1]))) for i in range(N_EVAL)]
    rows[name] = {
        'size_kb': os.path.getsize(path) / 1024,
        'latency_ms': r.latency_ms(x_test[:1]),
        'accuracy': float(np.mean(np.array(preds) == y_test[:N_EVAL])),
        'input_dtype': str(np.dtype(r.inp['dtype'])),
    }

print('\n' + '=' * 78)
print(f'  {"MODEL":<32}{"SIZE KB":>10}{"LATENCY ms":>12}{"ACC (1k)":>10}{"INPUT":>10}')
print('=' * 78)
for name, m in rows.items():
    print(f'  {name:<32}{m["size_kb"]:>10.1f}{m["latency_ms"]:>12.4f}'
          f'{m["accuracy"]*100:>9.2f}%{m["input_dtype"]:>10}')
print('=' * 78)
a, b = rows.values()
print(f'  Accuracy change (INT8 - dynamic): {(b["accuracy"]-a["accuracy"])*100:+.2f} pp')

os.makedirs('results', exist_ok=True)
with open('results/extension_a.json', 'w') as f:
    json.dump(rows, f, indent=2)
