"""
extension_d_fallback.py
Lab 1 — Extension D: retry with local fallback (graceful degradation).

For each request the client tries the cloud endpoint up to RETRIES times with
a TIMEOUT_S timeout. If every attempt fails it runs the same model locally with
the TFLite interpreter and logs the decision. Run it twice:
    server up   -> every result has route=cloud
    server down -> every result has route=edge-fallback, and nothing is lost

Usage:  python extension_d_fallback.py [--timeout 0.5] [--retries 2] [--n 10]
"""
import argparse
import json
import logging
import os
import time

import numpy as np
import requests

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)-7s %(message)s',
                    datefmt='%H:%M:%S')
log = logging.getLogger('fallback')


class EdgeFallbackClassifier:
    def __init__(self, url, model_path='model.tflite', timeout_s=0.5, retries=2):
        self.url, self.timeout_s, self.retries = url, timeout_s, retries
        self.it = Interpreter(model_path=model_path)
        self.it.allocate_tensors()
        self.inp = self.it.get_input_details()[0]
        self.out = self.it.get_output_details()[0]

    def _local(self, x):
        self.it.set_tensor(self.inp['index'], x.astype(np.float32))
        self.it.invoke()
        y = self.it.get_tensor(self.out['index'])
        return int(np.argmax(y)), float(np.max(y))

    def predict(self, x):
        t0 = time.perf_counter()
        payload = {'data': x.flatten().tolist()}
        for attempt in range(1, self.retries + 1):
            try:
                r = requests.post(self.url, json=payload, timeout=self.timeout_s)
                r.raise_for_status()
                body = r.json()
                return {'route': 'cloud', 'attempts': attempt, 'prediction': body['prediction'],
                        'confidence': body['confidence'],
                        'latency_ms': (time.perf_counter() - t0) * 1000}
            except requests.exceptions.RequestException as e:
                log.warning('cloud attempt %d/%d failed: %s', attempt, self.retries, type(e).__name__)
        pred, conf = self._local(x)
        log.info('FALLBACK -> edge inference (prediction=%d)', pred)
        return {'route': 'edge-fallback', 'attempts': self.retries, 'prediction': pred,
                'confidence': conf, 'latency_ms': (time.perf_counter() - t0) * 1000}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', default=os.environ.get('CLOUD_URL', 'http://localhost:8000') + '/infer')
    ap.add_argument('--timeout', type=float, default=0.5)
    ap.add_argument('--retries', type=int, default=2)
    ap.add_argument('--n', type=int, default=10)
    ap.add_argument('--tag', default='run')
    a = ap.parse_args()

    clf = EdgeFallbackClassifier(a.url, timeout_s=a.timeout, retries=a.retries)
    x = np.load('test_sample.npy')
    results = [clf.predict(x) for _ in range(a.n)]
    routes = {r: sum(1 for x in results if x['route'] == r) for r in {x['route'] for x in results}}
    lat = np.array([r['latency_ms'] for r in results])
    print(f'\n  Requests: {a.n}   routes: {routes}   '
          f'mean latency {lat.mean():.2f} ms   all answered: {len(results) == a.n}')
    os.makedirs('results', exist_ok=True)
    with open(f'results/extension_d_{a.tag}.json', 'w') as f:
        json.dump({'timeout_s': a.timeout, 'retries': a.retries, 'results': results}, f, indent=2)
