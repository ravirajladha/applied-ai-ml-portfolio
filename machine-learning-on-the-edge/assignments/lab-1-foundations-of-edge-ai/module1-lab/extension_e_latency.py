"""
extension_e_latency.py
Lab 1 — Extension E (my own): how far can I cut the latency?

Task 1 showed the cloud round trip is ~98 % overhead and ~2 % inference. Here
I remove that overhead one step at a time and measure each step, so I can see
which change buys how much. Every step classifies the SAME test image and must
return the same prediction (checked). Each step adds ONE change to the one
before it:

  Cloud path (server on localhost, started by this script, one at a time):
    C0  brief setup        cloud_server.py, plain asyncio + h11 HTTP parser,
                           requests.post() per call (new TCP connection each time),
                           JSON list of 784 floats
    C1  + keep-alive       reuse one HTTP connection (requests.Session)
    C2  + fast HTTP stack  same server under uvloop + httptools
    C3  + async endpoint   cloud_server_fast.py: async def + orjson (no thread hop)
    C4  + binary float32   send the 784 floats as raw bytes (3,136 B), not JSON text
    C5  + uint8 pixels     send the original 0..255 pixels (784 B); server does /255
  Edge path (in-process, no network):
    E0  dynamic-range INT8 weights   model.tflite        (Task 1)
    E1  full INT8                    model_int8.tflite   (Extension A)

Writes results/extension_e.json and results/extension_e.png.
"""
import json
import os
import socket
import subprocess
import sys
import time

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import requests

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

N, WARMUP = 300, 30
HERE = os.path.dirname(os.path.abspath(__file__))
x = np.load('test_sample.npy')                          # float32, (1, 28, 28, 1)
x_u8 = np.round(x * 255).astype(np.uint8)               # the original MNIST pixels
assert np.array_equal(x_u8.astype(np.float32) / 255.0, x), 'uint8 round trip must be exact'

JSON_BODY = json.dumps({'data': x.flatten().tolist()}).encode()
F32_BODY = x.astype(np.float32).tobytes()
U8_BODY = x_u8.tobytes()


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def start(module, loop, http):
    """Start `uvicorn module:app` with the given event loop / HTTP parser; wait until it answers."""
    port = free_port()
    cmd = [sys.executable, '-m', 'uvicorn', f'{module}:app', '--port', str(port),
           '--loop', loop, '--http', http, '--log-level', 'warning', '--no-access-log']
    env = {**os.environ, 'TF_CPP_MIN_LOG_LEVEL': '2', 'PYTHONWARNINGS': 'ignore'}
    p = subprocess.Popen(cmd, cwd=HERE, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{port}'
    for _ in range(120):
        try:
            requests.get(base + '/', timeout=0.5)
            return p, base
        except requests.exceptions.RequestException:
            time.sleep(0.25)
    p.kill()
    raise RuntimeError(f'{module} did not start')


def stop(p):
    p.terminate()
    p.wait(timeout=10)


def bench(call):
    """Warm up, then time N calls. `call()` must return the prediction."""
    for _ in range(WARMUP):
        call()
    t, preds = [], set()
    for _ in range(N):
        t0 = time.perf_counter()
        preds.add(call())
        t.append((time.perf_counter() - t0) * 1000)
    t = np.array(t)
    return {'mean': float(t.mean()), 'median': float(np.median(t)), 'p95': float(np.percentile(t, 95)),
            'predictions': sorted(preds), 'times_ms': t.tolist()}


steps = []


def record(key, label, change, nbytes, res):
    res.update(key=key, label=label, change=change, bytes_sent=nbytes)
    steps.append(res)
    print(f'  {key}  {label:<28} mean {res["mean"]:7.3f} ms   p95 {res["p95"]:7.3f} ms   '
          f'{nbytes:>6,} B   pred {res["predictions"]}')


json_hdr = {'Content-Type': 'application/json'}
print(f'Each step: {WARMUP} warm-up calls, then {N} timed calls on the same test image\n')

# ── C0 / C1: the brief's server on the default asyncio + h11 stack ───────────
p, base = start('cloud_server', 'asyncio', 'h11')
record('C0', 'Brief setup', 'new TCP connection per call, JSON floats', len(JSON_BODY),
       bench(lambda: requests.post(base + '/infer', data=JSON_BODY, headers=json_hdr, timeout=10).json()['prediction']))
s = requests.Session()
record('C1', '+ keep-alive connection', 'reuse one connection (requests.Session)', len(JSON_BODY),
       bench(lambda: s.post(base + '/infer', data=JSON_BODY, headers=json_hdr, timeout=10).json()['prediction']))
s.close(); stop(p)

# ── C2: same server, faster event loop + HTTP parser ─────────────────────────
p, base = start('cloud_server', 'uvloop', 'httptools')
s = requests.Session()
record('C2', '+ uvloop + httptools', 'faster event loop and HTTP parser', len(JSON_BODY),
       bench(lambda: s.post(base + '/infer', data=JSON_BODY, headers=json_hdr, timeout=10).json()['prediction']))
s.close(); stop(p)

# ── C3-C5: the tuned server ──────────────────────────────────────────────────
p, base = start('cloud_server_fast', 'uvloop', 'httptools')
s = requests.Session()
record('C3', '+ async endpoint, orjson', 'no thread-pool hop, faster JSON', len(JSON_BODY),
       bench(lambda: s.post(base + '/infer', data=JSON_BODY, headers=json_hdr, timeout=10).json()['prediction']))
raw_f32 = {'Content-Type': 'application/octet-stream', 'X-Dtype': 'float32'}
record('C4', '+ binary float32 body', 'raw bytes instead of JSON text', len(F32_BODY),
       bench(lambda: s.post(base + '/infer_raw', data=F32_BODY, headers=raw_f32, timeout=10).json()['prediction']))
raw_u8 = {'Content-Type': 'application/octet-stream', 'X-Dtype': 'uint8'}
record('C5', '+ uint8 pixels', 'send original 0..255 pixels', len(U8_BODY),
       bench(lambda: s.post(base + '/infer_raw', data=U8_BODY, headers=raw_u8, timeout=10).json()['prediction']))
s.close(); stop(p)


# ── E0 / E1: edge ─────────────────────────────────────────────────────────────
# Timed exactly like local_inference.py (set_tensor + invoke only; the result is
# read after the loop). A µs-scale call needs a longer warm-up and more samples
# than an HTTP call, otherwise CPU frequency ramp-up and cache misses dominate.
def edge_bench(path, threads=None, n=2000, warmup=200):
    it = Interpreter(model_path=path, num_threads=threads) if threads else Interpreter(model_path=path)
    it.allocate_tensors()
    i, o = it.get_input_details()[0], it.get_output_details()[0]
    if i['dtype'] == np.float32:
        xi = x
    else:                                   # full-INT8 model: quantize the input once
        scale, zero = i['quantization']
        xi = np.clip(np.round(x / scale + zero), 0, 255).astype(i['dtype'])
    for _ in range(warmup):
        it.set_tensor(i['index'], xi); it.invoke()
    t = []
    for _ in range(n):
        t0 = time.perf_counter()
        it.set_tensor(i['index'], xi)
        it.invoke()
        t.append((time.perf_counter() - t0) * 1000)
    t = np.array(t)
    return {'mean': float(t.mean()), 'median': float(np.median(t)), 'p95': float(np.percentile(t, 95)),
            'predictions': [int(np.argmax(it.get_tensor(o['index'])))], 'times_ms': t[:N].tolist()}


record('E0', 'Edge: dynamic-range INT8', 'Task 1 model, in-process', 0, edge_bench('model.tflite', 1))
if os.path.exists('model_int8.tflite'):
    record('E1', 'Edge: full INT8', 'Extension A model, in-process', 0, edge_bench('model_int8.tflite', 1))

# Thread count: for a model this small, more threads should NOT help — the cost of
# waking up and synchronising worker threads is larger than the work itself.
thread_sweep = []
print('\n  Edge latency vs interpreter threads (mean / p95 ms):')
for path in [p for p in ('model.tflite', 'model_int8.tflite') if os.path.exists(p)]:
    for th in (1, 2, 4):
        r = edge_bench(path, th)
        thread_sweep.append({'model': path, 'threads': th, 'mean': r['mean'], 'p95': r['p95']})
        print(f'    {path:<20} threads={th}   {r["mean"]:.4f} / {r["p95"]:.4f}')

# ── Summary ──────────────────────────────────────────────────────────────────
by = {s['key']: s for s in steps}
c0, c5, e0 = by['C0'], by['C5'], by['E0']
best_edge = by.get('E1', e0)
all_preds = {p for s in steps for p in s['predictions']}
print('\n' + '=' * 72)
print(f'  Cloud RTT  : {c0["mean"]:.3f} ms -> {c5["mean"]:.3f} ms  ({c0["mean"]/c5["mean"]:.1f}x lower, '
      f'p95 {c0["p95"]:.3f} -> {c5["p95"]:.3f} ms)')
print(f'  Bytes/call : {c0["bytes_sent"]:,} -> {c5["bytes_sent"]:,}  ({c0["bytes_sent"]/c5["bytes_sent"]:.1f}x less)')
print(f'  Edge       : {e0["mean"]:.4f} ms -> {best_edge["mean"]:.4f} ms  ({e0["mean"]/best_edge["mean"]:.1f}x lower)')
print(f'  Optimised cloud vs optimised edge: edge still {c5["mean"]/best_edge["mean"]:.0f}x faster')
print(f'  Same prediction in every step: {all_preds == {7}}  {sorted(all_preds)}')
print('=' * 72)

os.makedirs('results', exist_ok=True)
with open('results/extension_e.json', 'w') as f:
    json.dump({'n': N, 'warmup': WARMUP, 'steps': steps, 'edge_threads': thread_sweep}, f)

# ── Chart: one bar per step, cloud steps orange -> aqua, edge blue ───────────
CLOUD, FAST, EDGE = '#f47230', '#00b894', '#257de0'
fig, ax = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={'width_ratios': [1.6, 1]})
labels = [f'{s["key"]}  {s["label"]}' for s in steps][::-1]
means = [s['mean'] for s in steps][::-1]
p95s = [s['p95'] for s in steps][::-1]
cols = [EDGE if s['key'].startswith('E') else (FAST if s['key'] == 'C5' else CLOUD) for s in steps][::-1]
y = np.arange(len(steps))
ax[0].barh(y, means, color=cols, height=0.62, edgecolor='white', linewidth=2)
ax[0].scatter(p95s, y, marker='|', s=260, color='#333333', zorder=3, label='p95')
for yi, m, q in zip(y, means, p95s):   # value label just right of the bar end OR the p95 tick, whichever is further
    ax[0].text(max(m, q) * 1.12, yi, f'{m:.3f} ms' if m >= 0.1 else f'{m*1000:.0f} µs',
               va='center', fontsize=9)
ax[0].set_yticks(y, labels, fontsize=9)
ax[0].set_xscale('log'); ax[0].set_xlim(min(means) * 0.5, max(p95s) * 4)
ax[0].set_xlabel('ms per inference (log scale)')
ax[0].set_title('Mean latency per optimisation step (tick = p95)', fontsize=11)
ax[0].legend(frameon=False, loc='lower right')
ax[0].spines[['top', 'right']].set_visible(False)
cl = [s for s in steps if s['key'].startswith('C')]
b2 = ax[1].bar([s['key'] for s in cl], [s['bytes_sent'] for s in cl],
               color=[FAST if s['key'] == 'C5' else CLOUD for s in cl], edgecolor='white', linewidth=2)
ax[1].bar_label(b2, labels=[f'{s["bytes_sent"]:,}' for s in cl], padding=3, fontsize=9)
ax[1].set_title('Bytes sent per inference (edge sends 0)', fontsize=11)
ax[1].set_ylabel('bytes'); ax[1].set_ylim(0, max(s['bytes_sent'] for s in cl) * 1.18)
ax[1].spines[['top', 'right']].set_visible(False)
fig.suptitle('Extension E — cutting latency step by step (same model, same answer)', fontsize=12)
fig.tight_layout()
fig.savefig('results/extension_e.png', dpi=150)
print('  Chart saved to results/extension_e.png')
