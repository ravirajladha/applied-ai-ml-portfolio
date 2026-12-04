"""
extension_b_concurrent.py
Lab 1 — Extension B: 4 cameras hitting one cloud endpoint at the same time.

Uses asyncio + httpx. Compares
  * baseline:   1 camera, requests sent one after another,
  * concurrent: 4 cameras, each sending ROUNDS requests, all in flight together,
on per-request latency, total throughput and failed requests.
The cloud server must be running.

Run it against both server modes to see the thread-safety finding:
    INFER_LOCK=0 python cloud_server.py  ->  python extension_b_concurrent.py --tag nolock
    python cloud_server.py               ->  python extension_b_concurrent.py --tag lock

Why the numbers move: /infer is a plain `def`, so FastAPI runs it in a thread
pool, but every call shares ONE TFLite interpreter (and the Python GIL). Without
a lock the threads corrupt each other's interpreter state (HTTP 500); with a
lock they queue behind each other. Either way a single shared endpoint does not
scale with the number of cameras — that is the cloud scalability limit.
"""
import argparse
import asyncio
import json
import os
import time

import httpx
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('--cameras', type=int, default=4)
ap.add_argument('--rounds', type=int, default=50, help='requests per camera')
ap.add_argument('--tag', default='lock')
a = ap.parse_args()

BASE = os.environ.get('CLOUD_URL', 'http://localhost:8000')
URL = f'{BASE}/infer'

x = np.load('test_sample.npy')
payload = {'data': x.flatten().tolist()}


async def camera(client, n):
    lat, errors = [], []
    for _ in range(n):
        t0 = time.perf_counter()
        r = await client.post(URL, json=payload)
        ms = (time.perf_counter() - t0) * 1000
        if r.status_code == 200:
            lat.append(ms)
        else:
            errors.append(r.json().get('detail', '')[:90].replace('\n', ' '))
    return lat, errors


async def run(cameras, rounds):
    limits = httpx.Limits(max_connections=cameras)
    async with httpx.AsyncClient(timeout=10, limits=limits) as client:
        await client.post(URL, json=payload)                   # warm-up
        t0 = time.perf_counter()
        per_cam = await asyncio.gather(*[camera(client, rounds) for _ in range(cameras)])
        wall = time.perf_counter() - t0
    lat = np.array([v for l, _ in per_cam for v in l])
    errors = [e for _, es in per_cam for e in es]
    total = cameras * rounds
    return {'cameras': cameras, 'requests': total, 'ok': int(lat.size),
            'failed': len(errors), 'error_example': errors[0] if errors else None,
            'wall_s': wall,
            'mean_ms': float(lat.mean()) if lat.size else None,
            'median_ms': float(np.median(lat)) if lat.size else None,
            'p95_ms': float(np.percentile(lat, 95)) if lat.size else None,
            'throughput_ok_rps': lat.size / wall, 'latencies_ms': lat.tolist()}


base = asyncio.run(run(1, a.cameras * a.rounds))     # same total number of requests
conc = asyncio.run(run(a.cameras, a.rounds))

print(f'\n  Server mode: {a.tag}')
print('=' * 82)
print(f'  {"SCENARIO":<22}{"OK/TOTAL":>11}{"MEAN ms":>10}{"MEDIAN":>9}{"p95 ms":>9}{"OK REQ/S":>11}')
print('=' * 82)
for label, m in [('1 camera (baseline)', base), (f'{a.cameras} cameras concurrent', conc)]:
    f = lambda v: f'{v:.2f}' if v is not None else '-'
    print(f'  {label:<22}{m["ok"]:>5}/{m["requests"]:<5}{f(m["mean_ms"]):>10}'
          f'{f(m["median_ms"]):>9}{f(m["p95_ms"]):>9}{m["throughput_ok_rps"]:>11.0f}')
print('=' * 82)
if conc['failed']:
    print(f'  {conc["failed"]} concurrent requests FAILED ({conc["failed"]/conc["requests"]:.0%}), '
          f'e.g. HTTP 500: "{conc["error_example"]}..."')
if conc['mean_ms'] and base['mean_ms']:
    print(f'  Per-request latency x{conc["mean_ms"]/base["mean_ms"]:.2f}, '
          f'good-answer throughput x{conc["throughput_ok_rps"]/base["throughput_ok_rps"]:.2f} '
          f'with {a.cameras} cameras')

os.makedirs('results', exist_ok=True)
with open(f'results/extension_b_{a.tag}.json', 'w') as f:
    json.dump({'baseline': base, 'concurrent': conc}, f)
