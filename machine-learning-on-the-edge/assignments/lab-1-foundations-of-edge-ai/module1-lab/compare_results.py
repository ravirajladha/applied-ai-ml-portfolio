"""
compare_results.py
Lab 1 — Step 5: Side-by-side edge vs cloud comparison.
The cloud server must be running (python cloud_server.py).

Runs both benchmarks back to back, in one process, on the same image, so the
two numbers are measured under the same conditions (same CPU load, same
moment). That makes this the fairest single comparison in the lab, and it is
the table I use in my report.

What I added (marked [added]): the server's own compute time per call, and
results/compare.json with every number in the table (used by the notebook
charts and the report).
"""
import json
import os
import time

import numpy as np
import requests

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

x = np.load('test_sample.npy') if os.path.exists('test_sample.npy') \
    else np.random.rand(1, 28, 28, 1).astype(np.float32)
N = 100

# ── Edge benchmark ─────────────────────────────────────────
interp = Interpreter('model.tflite')
interp.allocate_tensors()
inp, out = interp.get_input_details()[0], interp.get_output_details()[0]
interp.set_tensor(inp['index'], x); interp.invoke()  # warm-up
edge_t = []
for _ in range(N):
    t0 = time.perf_counter(); interp.set_tensor(inp['index'], x)
    interp.invoke(); edge_t.append((time.perf_counter() - t0) * 1000)
e_pred = int(np.argmax(interp.get_tensor(out['index'])))

# ── Cloud benchmark ─────────────────────────────────────────
URL = os.environ.get('CLOUD_URL', 'http://localhost:8000') + '/infer'
payload = {'data': x.flatten().tolist()}
payload_bytes = len(json.dumps(payload).encode())
requests.post(URL, json=payload, timeout=10)  # warm-up
cloud_t, server_t = [], []
for _ in range(N):
    t0 = time.perf_counter()
    res = requests.post(URL, json=payload, timeout=10)
    cloud_t.append((time.perf_counter() - t0) * 1000)
    server_t.append(res.json()['server_latency_ms'])   # [added]
c_pred = res.json()['prediction']

e, c = np.array(edge_t), np.array(cloud_t)
print('\n' + '=' * 65)
print(f'  {"METRIC":<28} {"EDGE":>16} {"CLOUD RTT":>16}')
print('=' * 65)
print(f'  {"Mean latency (ms)":<28} {e.mean():>16.3f} {c.mean():>16.3f}')
print(f'  {"Median (ms)":<28} {np.median(e):>16.3f} {np.median(c):>16.3f}')
print(f'  {"p95 latency (ms)":<28} {np.percentile(e,95):>16.3f} {np.percentile(c,95):>16.3f}')
print(f'  {"Throughput (inf/s)":<28} {1000/e.mean():>16.0f} {1000/c.mean():>16.0f}')
print(f'  {"Data sent per call":<28} {"0 bytes":>16} {payload_bytes:>13,} B')
print(f'  {"Network required":<28} {"No":>16} {"Yes":>16}')
print(f'  {"Prediction":<28} {e_pred:>16} {c_pred:>16}')
print('=' * 65)
print(f'\n  Edge speedup             : {c.mean()/e.mean():.1f}x faster than cloud RTT')
print(f'  Bandwidth per inference  : {payload_bytes:,} bytes  ({payload_bytes/1024:.1f} KB)')
print(f'  At 30 FPS bandwidth need : {payload_bytes*30/1024:.0f} KB/s  ({payload_bytes*30/1024/1024:.2f} MB/s)')
print('=' * 65)

# [added] everything above, machine-readable
s = np.array(server_t)
os.makedirs('results', exist_ok=True)
with open('results/compare.json', 'w') as f:
    json.dump({
        'n': N,
        'edge': {'mean': e.mean(), 'median': float(np.median(e)),
                 'p95': float(np.percentile(e, 95)), 'max': e.max(),
                 'throughput': 1000 / e.mean(), 'prediction': e_pred,
                 'times_ms': e.tolist()},
        'cloud': {'mean': c.mean(), 'median': float(np.median(c)),
                  'p95': float(np.percentile(c, 95)), 'max': c.max(),
                  'throughput': 1000 / c.mean(), 'prediction': c_pred,
                  'server_mean': s.mean(), 'server_p95': float(np.percentile(s, 95)),
                  'times_ms': c.tolist(), 'server_ms': s.tolist()},
        'payload_bytes': payload_bytes,
        'speedup': c.mean() / e.mean(),
        'edge_advantage_ms': c.mean() - e.mean(),
        'bw_30fps_kbps': payload_bytes * 30 / 1024,
    }, f, indent=2, default=float)
