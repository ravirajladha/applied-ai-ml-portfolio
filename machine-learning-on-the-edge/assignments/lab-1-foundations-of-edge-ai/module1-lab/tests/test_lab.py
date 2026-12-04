"""
Checks for the Lab 1 artefacts and code. Run from module1-lab/ after run_all.sh
(or after Steps 1-2 plus Extension A):  python -m pytest -q tests
No running server is needed: the API is exercised in-process with TestClient.
"""
import importlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)
sys.path.insert(0, HERE)


@pytest.fixture(scope='module')
def sample():
    return np.load('test_sample.npy')


def load_server(lock):
    os.environ['INFER_LOCK'] = '1' if lock else '0'
    import cloud_server
    return importlib.reload(cloud_server)


def test_artifacts_exist_and_tflite_is_smaller():
    for f in ['mnist_model.keras', 'model.tflite', 'model_fp32.tflite', 'test_sample.npy']:
        assert os.path.exists(f), f
    conv = json.load(open('results/convert.json'))
    assert conv['tflite_int8_kb'] < conv['tflite_fp32_kb'] < conv['keras_kb']
    assert 3.0 < conv['compression_fp32_over_int8'] < 4.5   # ~4x from FP32 -> INT8 weights


def test_trained_model_accuracy():
    assert json.load(open('results/build.json'))['test_accuracy'] > 0.97


def test_health_and_infer(sample):
    from fastapi.testclient import TestClient
    c = TestClient(load_server(lock=True).app)
    assert c.get('/').json() == {'status': 'healthy'}
    body = c.post('/infer', json={'data': sample.flatten().tolist()}).json()
    assert body['prediction'] == 7
    assert body['payload_bytes'] == 784 * 4


def test_infer_rejects_wrong_shape():
    from fastapi.testclient import TestClient
    c = TestClient(load_server(lock=True).app)
    assert c.post('/infer', json={'data': [0.0] * 10}).status_code == 500


def test_concurrent_requests_are_safe_with_lock(sample):
    from fastapi.testclient import TestClient
    c = TestClient(load_server(lock=True).app)
    payload = {'data': sample.flatten().tolist()}
    with ThreadPoolExecutor(8) as ex:
        codes = list(ex.map(lambda _: c.post('/infer', json=payload).status_code, range(200)))
    assert codes.count(200) == 200


def test_fallback_uses_edge_when_cloud_unreachable(sample):
    from extension_d_fallback import EdgeFallbackClassifier
    clf = EdgeFallbackClassifier('http://127.0.0.1:9/infer', timeout_s=0.2, retries=2)
    r = clf.predict(sample)
    assert r['route'] == 'edge-fallback' and r['prediction'] == 7


def test_edge_and_cloud_agree():
    cmp = json.load(open('results/compare.json'))
    assert cmp['edge']['prediction'] == cmp['cloud']['prediction']
    assert cmp['edge']['mean'] < cmp['cloud']['mean']
