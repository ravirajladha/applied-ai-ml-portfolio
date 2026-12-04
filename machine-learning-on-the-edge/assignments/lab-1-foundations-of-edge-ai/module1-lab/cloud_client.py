"""
cloud_client.py
Lab 1 — Step 4b: Benchmarks the cloud REST API from the client side.
Measures total round-trip time including serialisation and network.

This plays the camera that sends every image to the cloud. The timer covers
everything the device has to wait for: turning the pixels into JSON text,
sending the HTTP request, the server's work, and reading the reply.

My changes (marked [added]/[changed]):
  * the URL can be overridden with CLOUD_URL,
  * the brief's bare `except:` would also swallow Ctrl+C, so I catch only
    network errors (requests.exceptions.RequestException),
  * results/cloud.json with all round-trip and server timings.
"""
import json
import os
import sys
import time

import numpy as np
import requests

BASE = os.environ.get('CLOUD_URL', 'http://localhost:8000')  # [changed]
URL = f'{BASE}/infer'
N = 100

x = np.load('test_sample.npy') if os.path.exists('test_sample.npy') \
    else np.random.rand(1, 28, 28, 1).astype(np.float32)
# This is what leaves the device in the cloud scenario: the RAW pixels.
# 784 floats are 3,136 bytes in binary, but as JSON text each float is written
# out in decimal (e.g. 0.3294117748737335), so the payload is almost 2x bigger.
payload = {'data': x.flatten().tolist()}
payload_bytes = len(json.dumps(payload).encode('utf-8'))
print(f'Payload size   : {payload_bytes:,} bytes  ({payload_bytes/1024:.1f} KB)')

# Check server
try:
    requests.get(f'{BASE}/', timeout=5)
    print('Server reachable ✔')
except requests.exceptions.RequestException as e:      # [changed]
    print(f'ERROR: start cloud_server.py first  ({type(e).__name__})')
    sys.exit(1)

# Warm-up
requests.post(URL, json=payload, timeout=10)

# Benchmark
rtt_times, server_times = [], []
for _ in range(N):
    t0 = time.perf_counter()
    res = requests.post(URL, json=payload, timeout=10)
    rtt_times.append((time.perf_counter() - t0) * 1000)
    server_times.append(res.json()['server_latency_ms'])

rtt, srv = np.array(rtt_times), np.array(server_times)
# RTT - server compute = everything that is NOT inference:
# JSON encode/decode, HTTP, TCP over loopback, FastAPI/pydantic validation.
net = rtt - srv
r = res.json()

print('\n' + '=' * 50)
print('  CLOUD INFERENCE RESULTS')
print('=' * 50)
print(f'  Prediction       : {r["prediction"]}')
print(f'  Server mean ms   : {srv.mean():.3f}')
print(f'  Server p95 ms    : {np.percentile(srv, 95):.3f}')
print(f'  RTT mean ms      : {rtt.mean():.3f}')
print(f'  RTT p95 ms       : {np.percentile(rtt, 95):.3f}')
print(f'  Net overhead ms  : {net.mean():.3f}  (serialise+transfer)')
print(f'  Payload size     : {payload_bytes:,} bytes')
print(f'  At 30 FPS needs  : {payload_bytes*30/1024:.0f} KB/s')
print('=' * 50)
print('  RECORD THESE VALUES IN YOUR RESULTS TABLE')

os.makedirs('results', exist_ok=True)                              # [added]
with open('results/cloud.json', 'w') as f:
    json.dump({'prediction': r['prediction'], 'payload_bytes': payload_bytes,
               'rtt_ms': rtt.tolist(), 'server_ms': srv.tolist()}, f)
