"""
End-to-end tests: the REAL scripts, run as separate processes, in a fresh
empty folder, in the brief's order, against a REAL uvicorn server — exactly
what a student (or grader) does in two terminals, but checked automatically.

    Build -> Convert -> Edge -> Server up -> Cloud client -> Compare
          -> concurrency on the real server -> fast server (Extension E)
          -> server DOWN -> cloud client fails, edge works, fallback answers
          -> Extensions A, C, D, E

Run from module1-lab/:   python -m pytest -q tests/test_e2e.py      (~3 min)
"""
import asyncio
import contextlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time

import httpx
import numpy as np
import pytest
import requests

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {**os.environ, 'TF_CPP_MIN_LOG_LEVEL': '2', 'PYTHONWARNINGS': 'ignore', 'PYTHONIOENCODING': 'utf-8'}


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


@pytest.fixture(scope='module')
def lab(tmp_path_factory):
    """A fresh, empty workspace with only the lab's .py files in it."""
    d = tmp_path_factory.mktemp('module1-lab')
    for f in os.listdir(LAB):
        if f.endswith('.py'):
            shutil.copy(os.path.join(LAB, f), d)
    return d


def run(lab, *args, env=None, ok=True, timeout=600):
    p = subprocess.run([sys.executable, *args], cwd=lab, env={**ENV, **(env or {})},
                       capture_output=True, text=True, timeout=timeout)
    if ok:
        assert p.returncode == 0, f'{args} failed:\n{p.stdout[-2000:]}\n{p.stderr[-2000:]}'
    return p


def number(text, label):
    m = re.search(re.escape(label) + r'\s*:\s*([-\d.,]+)', text)
    assert m, f'{label!r} not found in output'
    return float(m.group(1).replace(',', ''))


@contextlib.contextmanager
def server(lab, script='cloud_server.py', lock=True):
    """Start the brief's server (`python cloud_server.py`) on a free port, like 'terminal 1'."""
    port = free_port()
    p = subprocess.Popen([sys.executable, script], cwd=lab,
                         env={**ENV, 'PORT': str(port), 'INFER_LOCK': '1' if lock else '0'},
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{port}'
    try:
        for _ in range(120):
            try:
                requests.get(base + '/', timeout=0.5)
                break
            except requests.exceptions.RequestException:
                assert p.poll() is None, 'server process died during start-up'
                time.sleep(0.25)
        else:
            pytest.fail('server did not start')
        yield base
    finally:
        p.terminate()
        p.wait(timeout=10)


# ── Stage 1-3: build, convert, edge ───────────────────────────────────────────
def test_01_build_model(lab):
    out = run(lab, 'build_model.py').stdout
    assert 'Total params: 50,618' in out
    assert number(out, 'Test accuracy') > 0.97
    assert (lab / 'mnist_model.keras').exists() and (lab / 'test_sample.npy').exists()
    assert json.load(open(lab / 'results/build.json'))['test_sample_label'] == 7


def test_02_convert(lab):
    out = run(lab, 'convert_to_tflite.py').stdout
    keras_kb = number(out, 'SavedModel size')
    tfl_kb = number(out, 'TFLite size')
    assert tfl_kb < 70 and keras_kb / tfl_kb > 8          # brief: "typically 4-15x smaller"
    c = json.load(open(lab / 'results/convert.json'))
    assert 3.0 < c['compression_fp32_over_int8'] < 4.5    # FP32 -> INT8 weights ~ 4x


def test_03_edge_inference(lab):
    out = run(lab, 'local_inference.py').stdout
    assert number(out, 'Predicted class') == 7
    assert number(out, 'Confidence') > 0.9
    assert number(out, 'Mean latency') < 1.0              # well under a millisecond on a laptop


# ── Stage 4-5 with the server up ─────────────────────────────────────────────
def test_04_cloud_client_and_compare(lab):
    with server(lab) as base:
        out = run(lab, 'cloud_client.py', env={'CLOUD_URL': base}).stdout
        assert 'Server reachable' in out
        assert number(out, 'Prediction') == 7
        assert number(out, 'Payload size') == 5687
        assert number(out, 'RTT mean ms') > number(out, 'Server mean ms')   # RTT includes the network

        out = run(lab, 'compare_results.py', env={'CLOUD_URL': base}).stdout
        r = json.load(open(lab / 'results/compare.json'))
        assert r['edge']['prediction'] == r['cloud']['prediction'] == 7
        assert r['speedup'] > 5                                  # edge clearly faster
        assert 'Edge speedup' in out


def test_05_real_server_survives_concurrency(lab):
    """4 cameras x 50 requests at once against the real (locked) server: no HTTP 500."""
    with server(lab) as base:
        async def go():
            async with httpx.AsyncClient(timeout=10) as c:
                x = np.load(lab / 'test_sample.npy').flatten().tolist()
                rs = await asyncio.gather(*[c.post(base + '/infer', json={'data': x}) for _ in range(200)])
            return [r.status_code for r in rs], {r.json()['prediction'] for r in rs if r.status_code == 200}
        codes, preds = asyncio.run(go())
        assert codes.count(200) == 200 and preds == {7}


def test_06_extension_b_reports_failures_without_lock(lab):
    """The brief's original server (no lock) — Extension B must run to the end and log the result."""
    with server(lab, lock=False) as base:
        run(lab, 'extension_b_concurrent.py', '--tag', 'nolock', env={'CLOUD_URL': base})
    d = json.load(open(lab / 'results/extension_b_nolock.json'))
    assert d['baseline']['failed'] == 0                     # sequential requests never fail
    assert d['concurrent']['ok'] + d['concurrent']['failed'] == 200


def test_07_fast_server_gives_identical_answers(lab):
    """Extension E's tuned server: every input format returns the same prediction AND confidence."""
    port = free_port()
    p = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'cloud_server_fast:app', '--port', str(port),
                          '--loop', 'uvloop', '--http', 'httptools', '--log-level', 'warning'],
                         cwd=lab, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{port}'
    try:
        for _ in range(120):
            with contextlib.suppress(requests.exceptions.RequestException):
                requests.get(base + '/', timeout=0.5); break
            time.sleep(0.25)
        x = np.load(lab / 'test_sample.npy')
        a = requests.post(base + '/infer', json={'data': x.flatten().tolist()}).json()
        b = requests.post(base + '/infer_raw', data=x.astype(np.float32).tobytes(),
                          headers={'X-Dtype': 'float32'}).json()
        c = requests.post(base + '/infer_raw', data=np.round(x * 255).astype(np.uint8).tobytes(),
                          headers={'X-Dtype': 'uint8'}).json()
        assert a['prediction'] == b['prediction'] == c['prediction'] == 7
        assert a['confidence'] == b['confidence'] == c['confidence']
        assert requests.post(base + '/infer_raw', data=b'\x00' * 10, headers={'X-Dtype': 'uint8'}).status_code == 400
    finally:
        p.terminate(); p.wait(timeout=10)


# ── Server DOWN (R4) ─────────────────────────────────────────────────────────
def test_08_server_down_cloud_fails_edge_works(lab):
    dead = f'http://127.0.0.1:{free_port()}'                 # nothing listens here
    p = run(lab, 'cloud_client.py', env={'CLOUD_URL': dead}, ok=False)
    assert p.returncode == 1 and 'ERROR: start cloud_server.py first' in p.stdout
    out = run(lab, 'local_inference.py').stdout             # edge does not care
    assert number(out, 'Predicted class') == 7


def test_09_fallback_up_and_down(lab):
    with server(lab) as base:
        run(lab, 'extension_d_fallback.py', '--tag', 'up', '--url', base + '/infer')
    run(lab, 'extension_d_fallback.py', '--tag', 'down', '--url', f'http://127.0.0.1:{free_port()}/infer')
    up = json.load(open(lab / 'results/extension_d_up.json'))['results']
    down = json.load(open(lab / 'results/extension_d_down.json'))['results']
    assert [r['route'] for r in up] == ['cloud'] * 10
    assert [r['route'] for r in down] == ['edge-fallback'] * 10
    assert {r['prediction'] for r in up + down} == {7}


# ── Extensions A, C, E ───────────────────────────────────────────────────────
def test_10_extension_a_full_int8(lab):
    run(lab, 'extension_a_full_int8.py')
    a = json.load(open(lab / 'results/extension_a.json'))
    dyn, full = a['Dynamic-range (model.tflite)'], a['Full INT8 (model_int8.tflite)']
    assert full['input_dtype'] == 'uint8'
    assert abs(full['accuracy'] - dyn['accuracy']) < 0.01    # < 1 pp change on 1,000 images


def test_11_extension_c_full_test_set(lab):
    run(lab, 'extension_c_fp32_vs_int8.py')
    c = json.load(open(lab / 'results/extension_c.json'))
    assert abs(c['INT8 dynamic']['accuracy'] - c['FP32']['accuracy']) < 0.005
    assert c['FP32']['size_kb'] / c['INT8 dynamic']['size_kb'] > 3
    assert (lab / 'results/extension_c.png').exists()


def test_12_extension_e_latency_steps(lab):
    run(lab, 'extension_e_latency.py')
    e = json.load(open(lab / 'results/extension_e.json'))
    s = {x['key']: x for x in e['steps']}
    assert all(x['predictions'] == [7] for x in e['steps'])        # same answer at every step
    assert s['C5']['mean'] < s['C0']['mean']                        # optimisations helped
    assert s['C5']['bytes_sent'] == 784 and s['C0']['bytes_sent'] == 5687
    assert s['E1']['mean'] < s['C5']['mean']                        # edge still wins
