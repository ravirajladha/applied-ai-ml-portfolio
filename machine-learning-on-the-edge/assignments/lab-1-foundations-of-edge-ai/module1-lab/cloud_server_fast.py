"""
cloud_server_fast.py
Lab 1 — Extension E: the same cloud inference API, tuned for latency.

After Task 1 showed that ~98 % of the cloud round trip is overhead (not model
compute), I wanted to see how much of that overhead I can remove while
keeping the same model and the same answer. Compared with cloud_server.py:

  1. `async def` endpoints. A plain `def` endpoint is handed to a thread pool
     on every request (a thread switch each way). An `async def` endpoint runs
     directly on the event loop. Bonus: the event loop is a single thread, so
     only one request touches the interpreter at a time -> thread-safe
     WITHOUT a lock (the Extension B bug cannot happen here).
  2. orjson for the reply — a much faster JSON encoder than the standard one.
  3. /infer_raw accepts the image as raw BYTES instead of JSON text:
        X-Dtype: float32 -> 784 x 4 B = 3,136 B
        X-Dtype: uint8   -> 784 x 1 B =   784 B  (MNIST pixels ARE 0..255
                            integers, so nothing is lost; the server divides
                            by 255 exactly as build_model.py did)
     No JSON parsing, no pydantic validation of 784 list items.
  4. Run it with uvicorn's fast stack (uvloop event loop + httptools parser):
        python -m uvicorn cloud_server_fast:app --port 8001 --loop uvloop --http httptools
"""
import os
import time

import numpy as np
import orjson
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

app = FastAPI(title='Lab1 Cloud Inference (fast)')

interpreter = Interpreter(model_path=os.environ.get('MODEL_PATH', 'model.tflite'))
interpreter.allocate_tensors()
inp = interpreter.get_input_details()[0]
out = interpreter.get_output_details()[0]


def _run(x):
    """Same inference as everywhere else in the lab; returns prediction + compute time."""
    t0 = time.perf_counter()
    interpreter.set_tensor(inp['index'], x)
    interpreter.invoke()
    server_ms = (time.perf_counter() - t0) * 1000
    y = interpreter.get_tensor(out['index'])
    return {'prediction': int(np.argmax(y)), 'confidence': round(float(np.max(y)), 4),
            'server_latency_ms': round(server_ms, 4)}


def _json(d):
    return Response(orjson.dumps(d), media_type='application/json')


@app.get('/')
async def health():
    return _json({'status': 'healthy'})


@app.post('/infer')
async def infer(request: Request):
    """Same contract as cloud_server.py (JSON {"data": [784 floats]}), but async + orjson."""
    try:
        data = orjson.loads(await request.body())['data']
        x = np.asarray(data, dtype=np.float32).reshape(1, 28, 28, 1)
        return _json(_run(x))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post('/infer_raw')
async def infer_raw(request: Request):
    """Body = raw pixel bytes. Header X-Dtype says how to read them (uint8 or float32)."""
    body = await request.body()
    dtype = request.headers.get('x-dtype', 'uint8')
    try:
        if dtype == 'uint8':
            # exactly the preprocessing of build_model.py: pixel / 255.0 as float32
            x = (np.frombuffer(body, dtype=np.uint8).astype(np.float32) / 255.0).reshape(1, 28, 28, 1)
        elif dtype == 'float32':
            x = np.frombuffer(body, dtype=np.float32).reshape(1, 28, 28, 1)
        else:
            raise ValueError(f'unsupported X-Dtype {dtype!r}')
        return _json(_run(x))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
