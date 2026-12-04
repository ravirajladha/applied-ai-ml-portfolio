"""
cloud_server.py
Lab 1 — Step 4a: FastAPI server simulating a cloud inference API.
Run this FIRST in Terminal 1, then run cloud_client.py in Terminal 2.

This is the "cloud" side: the SAME model.tflite as the edge, but wrapped in a
REST API. In production it would sit in AWS/Azure/GCP; I run it on localhost,
so the network part of my measurement is the best case (no WAN at all).

My changes to the brief's code, marked [changed]/[added]:
  * the model path can be overridden with MODEL_PATH (used by my tests),
  * the request model is called InferRequest so it does not clash with
    starlette's own Request class in error messages,
  * [added] a lock around the interpreter. While doing Extension B (several
    cameras at once) I found the brief's server returns HTTP 500 for many
    requests: "There is at least 1 reference to internal data in the
    interpreter...". Reason: FastAPI runs a plain `def` endpoint in a thread
    pool, so parallel requests use the ONE shared TFLite interpreter at the
    same time, and the interpreter is not thread-safe. The lock lets one
    request use it at a time. INFER_LOCK=0 switches the lock off so the
    original bug can still be reproduced and measured.
Note: the brief's task list calls the endpoint /predict, but its own code and
clients use /infer, so I kept /infer.
"""
import contextlib
import os
import threading
import time

import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

app = FastAPI(title='Lab1 Cloud Inference')

# Load model once at server startup — loading per request would add tens of
# milliseconds to every call; real inference servers keep the model in memory.
interpreter = Interpreter(model_path=os.environ.get('MODEL_PATH', 'model.tflite'))  # [changed]
interpreter.allocate_tensors()
inp = interpreter.get_input_details()[0]
out = interpreter.get_output_details()[0]
USE_LOCK = os.environ.get('INFER_LOCK', '1') != '0'                 # [added]
_lock = threading.Lock() if USE_LOCK else contextlib.nullcontext()  # [added]
print(f'✔ Model ready on port {os.environ.get("PORT", 8000)}  (interpreter lock: {"on" if USE_LOCK else "OFF"})')


# Pydantic validates the incoming JSON body: it must be {"data": [...]}.
class InferRequest(BaseModel):  # [changed] name
    data: list  # 784 float values (1×28×28×1 flattened)


# Health check — the client calls this first to see if the "cloud" is reachable.
@app.get('/')
def health():
    return {'status': 'healthy'}


@app.post('/infer')
def infer(req: InferRequest):
    try:
        # The JSON list arrives as Python floats; rebuild the 4-D tensor the model expects.
        # (This de-serialisation is pure overhead that the edge path never pays.)
        x = np.array(req.data, dtype=np.float32).reshape(1, 28, 28, 1)
        with _lock:                                                  # [added] one request at a time
            # server_ms measures ONLY the model compute, so the client can
            # subtract it from the round-trip time to get the network/HTTP overhead.
            t0 = time.perf_counter()
            interpreter.set_tensor(inp['index'], x)
            interpreter.invoke()
            server_ms = (time.perf_counter() - t0) * 1000
            y = interpreter.get_tensor(out['index'])
        pred = int(np.argmax(y))
        conf = float(np.max(y))
        return {'prediction': pred, 'confidence': round(conf, 4),
                'server_latency_ms': round(server_ms, 3),
                'payload_bytes': len(req.data) * 4}
    except Exception as e:
        # e.g. wrong number of values -> reshape fails -> the client gets HTTP 500 with the reason
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == '__main__':
    import uvicorn
    # [changed] PORT env lets my end-to-end tests start the server on a free port (default 8000 as in the brief)
    uvicorn.run(app, host='0.0.0.0', port=int(os.environ.get('PORT', 8000)), log_level='warning')
