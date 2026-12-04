"""
Builds Lab1_Edge_vs_Cloud.ipynb from the scripts in ../module1-lab, so the
notebook and the scripts can never drift apart.

Each stage cell is `%%writefile <script>.py` with the script's exact source,
followed by a cell that runs it. Analysis cells then load results/*.json and
draw the charts / tables. The notebook is self-contained: on Colab it writes
the scripts into the session and runs them there.

    python build_notebook.py                        # write the .ipynb
    jupyter nbconvert --to notebook --execute --inplace \
        --ExecutePreprocessor.timeout=1200 Lab1_Edge_vs_Cloud.ipynb
"""
import os

import nbformat as nbf

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(HERE, '..', 'module1-lab')
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip('\n')))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip('\n')))


def script(name):
    src = open(os.path.join(LAB, name), encoding='utf-8').read().rstrip('\n')
    code(f'%%writefile {name}\n{src}')


def run(cmd):
    code(f'!{{PY}} {cmd}')


# ───────────────────────────────────────────────────────────────── title
md(r"""
# Lab Experiment 1 — Build → Convert → Deploy → Measure → Compare
### The Foundations of Edge AI · AIML ZG535 / AML ZC421 — Machine Learning on Edge

| | |
|---|---|
| **Name** | _fill in_ |
| **BITS ID** | _fill in_ |
| **Module** | Module 1 — Foundations of Edge AI · Experiment 1 (EC-1) |
| **My question** | If the *same* model runs on the device (edge) or behind an HTTP API (cloud), what does the trip to the server cost me — in latency, bandwidth, privacy and availability? |

**How I organised this notebook.** For every stage I first write the lab script with `%%writefile`, so the exact source code is visible here, and then run it the way I would in a terminal. The scripts are the ones from the lab brief. Wherever I changed or added something, it is marked `[changed]` / `[added]` in the code, with a comment saying why. Each script also saves its numbers to `results/*.json`, and my analysis cells read those files to build the tables and charts, so no number is typed in by hand. After each stage I write down what I observed.

**My setup:** an ARM64 Windows laptop. TensorFlow has no Windows-ARM build, so I ran everything in WSL Ubuntu 24.04 (aarch64) with Python 3.12 and TensorFlow 2.22 (details in the next cell). Because the "cloud" server runs on the same laptop (localhost), my cloud numbers are a **best case**; a real cloud adds internet latency on top.

| Stage | Script | Edge-AI lifecycle role |
|---|---|---|
| 1 Build | `build_model.py` | train in the cloud / on a workstation |
| 2 Convert | `convert_to_tflite.py` | optimise for the device (TFLite + INT8 weights) |
| 3 Measure (edge) | `local_inference.py` | on-device inference, no network |
| 4 Deploy (cloud) | `cloud_server.py` + `cloud_client.py` | same model behind a REST API |
| 5 Compare | `compare_results.py` | side-by-side latency / throughput / bandwidth |
| Extensions A–D | `extension_*.py` | full INT8, concurrency, FP32 vs INT8, offline fallback |
""")

# ───────────────────────────────────────────────────────────────── setup
md("## 0. Environment")
code(r"""
# Colab already has TensorFlow / NumPy; install only what is missing.
import importlib.util, subprocess, sys
need = [p for p in ['fastapi', 'uvicorn', 'requests', 'httpx', 'psutil', 'pandas', 'matplotlib',
                    'uvloop', 'httptools', 'orjson']
        if importlib.util.find_spec(p) is None]
if need:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-q', *need])
PY = sys.executable          # used as  !{PY} script.py

import os, json, platform, time, signal
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['PYTHONWARNINGS'] = 'ignore'       # hide the tf.lite.Interpreter deprecation notice in child runs
import numpy as np, pandas as pd, matplotlib.pyplot as plt, tensorflow as tf, fastapi
print('Python    :', platform.python_version(), '|', platform.machine(), '|', platform.system())
print('CPU cores :', os.cpu_count())
print('TensorFlow:', tf.__version__, '| FastAPI:', fastapi.__version__, '| NumPy:', np.__version__)
""")
code(r"""
# Chart style used by every figure: Edge = blue, Cloud = orange, third series = aqua
# (validated categorical palette, fixed order). Bars carry their value as a label.
EDGE, CLOUD, THIRD = '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'figure.dpi': 110, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#e6e6e6', 'axes.axisbelow': True,
                     'font.size': 10, 'axes.titlesize': 11})
os.makedirs('figures', exist_ok=True)
def load(name):
    return json.load(open(f'results/{name}.json'))
def save(fig, name):
    fig.tight_layout(); fig.savefig(f'figures/{name}.png', dpi=160, bbox_inches='tight'); plt.show()
""")

# ───────────────────────────────────────────────────────────────── stage 1
md(r"""
## 1. Build — train a compact MNIST CNN  (cloud training phase)

In the Edge AI lifecycle a model is always trained on a powerful machine, and only the finished model is shipped to the device. This stage is that training step.

I use MNIST: 70,000 grey-scale 28×28 handwritten digits (60k train / 10k test). The network is kept deliberately tiny so that it fits an edge device:
`Conv2D(8, 3×3, same) → MaxPool(2) → Flatten → Dense(32) → Dense(10, softmax)`. I train it with Adam and sparse categorical cross-entropy (the labels are plain integers), for 5 epochs at batch size 64, holding out 10 % of the training data for validation. I fixed the random seed (42) so that my numbers can be reproduced.
""")
script('build_model.py')
run('build_model.py')
md(r"""
**Checking the parameter count by hand.** The brief says "≈5,900", but `model.summary()` printed 50,618, so I worked it out layer by layer:

| Layer | Output | Parameters |
|---|---|---|
| Conv2D 8 filters 3×3×1 | 28×28×8 | (3·3·1 + 1)·8 = **80** |
| MaxPool 2×2 | 14×14×8 | 0 |
| Flatten | 1,568 | 0 |
| Dense 32 | 32 | 1,568·32 + 32 = **50,208** |
| Dense 10 | 10 | 32·10 + 10 = **330** |
| **Total** | | **50,618** → ×4 B = 197.7 KB as FP32 |

So the summary is right. 99.2 % of the weights sit in the Flatten→Dense layer: that is where small CNNs get expensive, and it is also where quantization saves the most.
""")
code(r"""
b = load('build'); h = b['history']; ep = range(1, len(h['accuracy']) + 1)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
ax[0].plot(ep, h['loss'], color=EDGE, lw=2, marker='o', ms=6, label='train')
ax[0].plot(ep, h['val_loss'], color=CLOUD, lw=2, marker='s', ms=6, label='validation')
ax[0].set(title='Loss per epoch', xlabel='epoch', ylabel='cross-entropy'); ax[0].legend(frameon=False)
ax[1].plot(ep, [a*100 for a in h['accuracy']], color=EDGE, lw=2, marker='o', ms=6, label='train')
ax[1].plot(ep, [a*100 for a in h['val_accuracy']], color=CLOUD, lw=2, marker='s', ms=6, label='validation')
ax[1].set(title='Accuracy per epoch (%)', xlabel='epoch', ylabel='%'); ax[1].legend(frameon=False)
fig.suptitle(f"Stage 1 — training curves (test accuracy {b['test_accuracy']*100:.2f} %)")
save(fig, 'fig01_training_curves')
pd.DataFrame(h, index=pd.Index(ep, name='epoch')).round(4)
""")
md(r"""
**Observation (Stage 1).** Training took only a few seconds per epoch on a laptop CPU. Validation accuracy rose every epoch, and validation loss stayed close to training loss, so the model is not over-fitting in 5 epochs. Final test accuracy is **97.61 %**, a little below the brief's expected ~98.2 %; with only 8 conv filters and 5 epochs this is reasonable. The test digit I saved for all later benchmarks is a **7**.
""")

# ───────────────────────────────────────────────────────────────── stage 2
md(r"""
## 2. Convert — Keras → TensorFlow Lite with dynamic-range quantization

The `.keras` model needs the full TensorFlow library and keeps every weight as a 32-bit float, which is too heavy for an edge device. `TFLiteConverter` turns it into one FlatBuffer file that the small TFLite interpreter can memory-map directly. With `Optimize.DEFAULT` (dynamic-range quantization) the weights are stored as INT8, 1 byte instead of 4. Activations stay FP32, so no calibration data is needed. To see what quantization alone does, I also saved an un-optimised FP32 `.tflite`.
""")
script('convert_to_tflite.py')
run('convert_to_tflite.py')
code(r"""
c = load('convert')
sizes = {'.keras file\n(weights + Adam state)': c['keras_kb'], 'TFLite FP32\n(no optimisation)': c['tflite_fp32_kb'],
         'TFLite INT8 weights\n(model.tflite)': c['tflite_int8_kb']}
fig, ax = plt.subplots(figsize=(7.5, 3.4))
bars = ax.bar(list(sizes), list(sizes.values()), color=[THIRD, CLOUD, EDGE], width=0.55)
ax.bar_label(bars, labels=[f'{v:,.1f} KB' for v in sizes.values()], padding=3)
ax.set(title='Stage 2 — model file size', ylabel='KB')
save(fig, 'fig02_model_sizes')
print(f"Brief's compression figure (.keras / TFLite) : {c['compression_keras_over_tflite']:.1f}x")
print(f"What quantization alone does (FP32 / INT8)   : {c['compression_fp32_over_int8']:.1f}x  (theory: 4x, minus graph/metadata overhead)")
""")
md(r"""
**Observation (Stage 2).** The script reports **11.4×** compression, but when I compared the FP32 and INT8 TFLite files, quantization by itself accounts for only **3.7×** (201 KB → 55 KB). That is close to the theoretical 4× for FP32 → INT8; the small gap is the graph structure and metadata, which are not quantized. The rest of the "11×" comes from the `.keras` file, which also stores the Adam optimizer's two moment tensors (two extra copies of every weight) and the config. A device that only runs inference never needs any of that. So 11.4× is a file-to-file comparison, not a property of quantization. A 55 KB model would fit in the flash of even a small microcontroller.
""")

# ───────────────────────────────────────────────────────────────── stage 3
md(r"""
## 3. Measure on the edge — local TFLite inference

Here my laptop CPU plays the role of the edge device. The interpreter loads the FlatBuffer, allocates all its tensors once, and then runs completely offline. I make one warm-up call, which is not timed, followed by 100 timed calls (`set_tensor` + `invoke`) on the saved test digit.
""")
script('local_inference.py')
run('local_inference.py')
md(r"""
**Observation (Stage 3).** One inference takes about **0.02 ms** (20 µs), which is tens of thousands of inferences per second. The p95 is almost equal to the mean, so the latency is very **stable**: there is no network and no memory allocation inside the loop (everything was allocated once in `allocate_tensors()`). The model predicts **7** with confidence ≈ 0.9999, which is correct. A laptop CPU is much faster than a real micro-controller, so on a Cortex-M class device this would be roughly milliseconds rather than microseconds. It would still involve no network.
""")

# ───────────────────────────────────────────────────────────────── stage 4
md(r"""
## 4. Deploy to the "cloud" — FastAPI server + client

For the cloud scenario I wrap the **same** `model.tflite` in a FastAPI service (`POST /infer`). The client turns the 784 pixels into JSON, sends them over HTTP, and times the whole round trip (RTT). The server also reports its own compute time, so **RTT − server time = serialisation + transfer + framework overhead**.

My server runs on `localhost`, with no real internet in between, so every cloud number I measure is a **lower bound**. A real cloud region would add roughly 20–200 ms of network round trip on top.

*My change to the brief's server:* it holds a lock around the shared interpreter. Without the lock, concurrent requests fail. I found this in Extension B, where I also measure the original behaviour (`INFER_LOCK=0`).
""")
script('cloud_server.py')
script('cloud_client.py')
code(r"""
import subprocess, requests
def start_server(lock=True):
    env = {**os.environ, 'INFER_LOCK': '1' if lock else '0'}
    p = subprocess.Popen([PY, 'cloud_server.py'], env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(120):                       # wait until GET / answers
        try:
            requests.get('http://localhost:8000/', timeout=0.5); break
        except requests.exceptions.RequestException:
            time.sleep(0.5)
    print(f'server pid {p.pid} up (lock={"on" if lock else "OFF"}):', requests.get('http://localhost:8000/').json())
    return p
def stop_server(p):
    p.send_signal(signal.SIGINT); p.wait(timeout=10); print('server stopped')

server = start_server()      # "Terminal 1"
""")
run('cloud_client.py')       # "Terminal 2"
md(r"""
**Observation (Stage 4).** The server's own compute time is about the same as the edge (a few hundredths of a millisecond), because it is the same model on the same CPU. The round trip, however, was about **1.0 ms** in this run (1.0–1.9 ms across my runs), so **about 97 % of the cloud latency is not inference at all**: it is JSON encoding, HTTP, and FastAPI/pydantic validation and decoding. This happened on localhost, without any real network. The prediction is the same **7**, so moving the model to the server changed only the cost, not the answer.
""")

# ───────────────────────────────────────────────────────────────── stage 5
md(r"""
## 5. Compare — edge vs cloud, back to back

`compare_results.py` runs both benchmarks one after the other in the same process, on the same image, so both are measured under the same conditions. I use this as my main comparison.
""")
script('compare_results.py')
run('compare_results.py')
code(r"""
r = load('compare'); e, cl = r['edge'], r['cloud']
table = pd.DataFrame({
    'Edge (local TFLite)': [f"{e['mean']:.3f}", f"{e['median']:.3f}", f"{e['p95']:.3f}", f"{e['throughput']:,.0f}", '0', 'No', e['prediction']],
    'Cloud (FastAPI RTT)': [f"{cl['mean']:.3f}", f"{cl['median']:.3f}", f"{cl['p95']:.3f}", f"{cl['throughput']:,.0f}", f"{r['payload_bytes']:,}", 'Yes', cl['prediction']],
}, index=['Mean latency (ms)', 'Median latency (ms)', 'p95 latency (ms)', 'Throughput (inferences/s)',
          'Bytes sent per inference', 'Network required', 'Prediction'])
table
""")
code(r"""
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw={'width_ratios': [1, 1.3]})
# (a) mean latency, split into its parts
parts = [('Edge', e['mean'], 0), ('Cloud RTT', cl['server_mean'], cl['mean'] - cl['server_mean'])]
for i, (lbl, compute, net) in enumerate(parts):
    ax[0].bar(i, compute, color=EDGE if i == 0 else CLOUD, width=0.5)
    if net:
        ax[0].bar(i, net, bottom=compute, color=CLOUD, alpha=0.45, width=0.5, edgecolor='white', lw=2)
    ax[0].text(i, compute + net, f'{compute + net:.3f} ms', ha='center', va='bottom')
ax[0].set_xticks([0, 1], ['Edge\n(on-device)', 'Cloud\n(round trip)'])
ax[0].set(title=f"Mean latency — edge is {r['speedup']:.0f}x faster", ylabel='ms')
ax[0].annotate(f"server compute {cl['server_mean']:.3f} ms\n+ JSON/HTTP overhead {cl['mean'] - cl['server_mean']:.3f} ms",
               xy=(1, cl['mean'] * 0.5), xytext=(0.25, cl['mean'] * 0.75), fontsize=9,
               arrowprops=dict(arrowstyle='->', color='#666666'))
# (b) distribution of all 100 calls (log scale: the two sit 2 orders of magnitude apart)
bins = np.logspace(np.log10(min(e['times_ms']) * 0.8), np.log10(max(cl['times_ms']) * 1.2), 60)
ax[1].hist(e['times_ms'], bins=bins, color=EDGE, label=f"Edge  p95 {e['p95']:.3f} ms")
ax[1].hist(cl['times_ms'], bins=bins, color=CLOUD, label=f"Cloud p95 {cl['p95']:.3f} ms")
ax[1].set_xscale('log'); ax[1].set(title='Latency of each of the 100 calls (log scale)', xlabel='ms per inference', ylabel='calls')
ax[1].legend(frameon=False)
save(fig, 'fig03_edge_vs_cloud_latency')
""")
md(r"""
**Observation (Stage 5).** The two latency distributions do not even overlap: every one of the 100 edge calls is faster than the fastest cloud call. On a log scale they sit about **two orders of magnitude apart**. The cloud distribution is also much wider, with a longer tail (higher p95), because the HTTP stack, Python's garbage collector and the OS scheduler all add jitter. The edge path has almost none. For a real-time system, that jitter matters as much as the mean.

### Results table (Section 5 of the brief), filled from my measurements
""")
code(r"""
c, b = load('convert'), load('build')
results = pd.DataFrame([
    ['Local TFLite inference (edge)', f"{e['mean']:.3f} ms", 'No', 'Pure on-device compute'],
    ['Cloud server compute only', f"{cl['server_mean']:.3f} ms", 'Server', 'Returned in JSON body'],
    ['Cloud total round-trip (RTT)', f"{cl['mean']:.3f} ms", 'Yes (full)', 'Upload + compute + download'],
    ['Edge advantage (RTT − local)', f"{r['edge_advantage_ms']:.3f} ms", '—', 'Network overhead quantified'],
    ['Bandwidth per request (bytes)', f"{r['payload_bytes']:,} B", '—', 'Size of JSON payload'],
], columns=['Measurement scenario', 'Value', 'Network?', 'Notes'])
checklist = pd.DataFrame([
    ['TFLite model file size (KB)', f"{c['tflite_int8_kb']:.1f}"],
    ['SavedModel (.keras) size (KB)', f"{c['keras_kb']:.1f}"],
    ['Compression ratio (.keras / TFLite)', f"{c['compression_keras_over_tflite']:.1f}x  (quantization alone: {c['compression_fp32_over_int8']:.1f}x)"],
    ['Model test-set accuracy (%)', f"{b['test_accuracy']*100:.2f}"],
    ['Edge speedup factor (cloud RTT mean / edge mean)', f"{r['speedup']:.1f}x"],
    ['Bandwidth per request (bytes)', f"{r['payload_bytes']:,}"],
    ['Equivalent bandwidth at 30 FPS (KB/s)', f"{r['bw_30fps_kbps']:.0f}"],
    ['Edge prediction matches cloud prediction?', 'Yes' if e['prediction'] == cl['prediction'] else 'No'],
], columns=['Item to record', 'Value'])
display(results.style.hide(axis='index')); display(checklist.style.hide(axis='index'))
""")

# ───────────────────────────────────────────────────────────────── bandwidth / R3
md(r"""
### Bandwidth: what leaves the device

The edge sends **nothing**. The cloud client sends the raw pixels as JSON text, with every float written out in decimal (e.g. `0.3294117748737335`). So the 784 × 4 B = 3,136 B of binary data became **5,687 B** of JSON, about 1.8× bigger. Here I scale that up to the smart-city scenario from R3 of the brief:
""")
code(r"""
cams, fps, kf = 500, 25, 50 * 1000          # 500 cameras, 25 FPS, 50 KB per H.264 frame
cloud_Bps = cams * fps * kf                  # bytes/s if every frame goes to the cloud
edge_Bps = cams * fps * 1                    # 1-byte class label per frame
bw = pd.DataFrame({
    'Per camera': [f'{fps*kf/1e6:.2f} MB/s = {fps*kf*8/1e6:.0f} Mbit/s', f'{fps} B/s = {fps*8} bit/s'],
    'All 500 cameras': [f'{cloud_Bps/1e6:,.0f} MB/s = {cloud_Bps*8/1e9:.1f} Gbit/s', f'{edge_Bps/1e3:.1f} KB/s = {edge_Bps*8/1e3:.0f} kbit/s'],
    'Per day': [f'{cloud_Bps*86400/1e12:.1f} TB', f'{edge_Bps*86400/1e9:.2f} GB'],
}, index=['Cloud inference (send frames)', 'Edge inference (send label)'])
display(bw)
print(f'Reduction: {cloud_Bps/edge_Bps:,.0f}x  -> {100*(1-edge_Bps/cloud_Bps):.4f} % of uplink saved')
print(f'This lab at 30 FPS: {r["payload_bytes"]*30/1024:.0f} KB/s for ONE 28x28 grey image stream')
""")

# ───────────────────────────────────────────────────────────────── extensions
md(r"""
## 6. Extensions
### Extension A — full integer quantization (weights **and** activations INT8)
Here I quantize the activations as well. A representative dataset of 200 training images lets the converter measure the range of every activation (calibration). The model's input and output become `uint8`, so my runner has to quantize the image before inference and de-quantize the scores afterwards.
""")
script('extension_a_full_int8.py')
run('extension_a_full_int8.py')
md(r"""
**Observation (Extension A).** The full-INT8 model is **not smaller**: about 55 KB, the same as dynamic-range. The weights were already INT8, and activations are computed at run time, so they don't take up file space. It is roughly **2× faster**, though, because the whole computation now runs in integer arithmetic instead of converting weights back to float on every call. Accuracy on 1,000 test images did not drop, and was even 0.1 pp higher, which is within noise. This is the format that integer-only hardware (micro-controllers, Edge TPU, NPUs) needs.

### Extension B — 4 cameras sharing one cloud endpoint (asyncio + httpx)
I simulate 4 cameras sending requests at the same time and compare against 1 camera sending the same total number of requests one after another. I ran it twice, against the brief's original server (no lock, `INFER_LOCK=0`) and against my fixed server.
""")
script('extension_b_concurrent.py')
run('extension_b_concurrent.py --tag lock')
code(r"""
stop_server(server)
server = start_server(lock=False)     # the brief's original server
""")
run('extension_b_concurrent.py --tag nolock')
code(r"""
stop_server(server)
server = start_server(lock=True)
rows = []
for tag, label in [('nolock', 'Brief server (no lock)'), ('lock', 'Fixed server (lock)')]:
    d = load(f'extension_b_{tag}')
    for k, sc in [('baseline', '1 camera'), ('concurrent', '4 cameras')]:
        m = d[k]
        rows.append([label, sc, f"{m['ok']}/{m['requests']}", m['failed'], round(m['mean_ms'], 2),
                     round(m['p95_ms'], 2), round(m['throughput_ok_rps'])])
extb = pd.DataFrame(rows, columns=['Server', 'Load', 'OK / total', 'HTTP 500', 'Mean ms', 'p95 ms', 'Good answers / s'])
display(extb.style.hide(axis='index'))
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
x = np.arange(2); w = 0.36
# (a) scalability: the correct (locked) server, 1 vs 4 cameras — mean and p95 per request
d = load('extension_b_lock')
for i, (key, col, lbl) in enumerate([('mean_ms', EDGE, 'mean'), ('p95_ms', THIRD, 'p95')]):
    vals = [d['baseline'][key], d['concurrent'][key]]
    bars = ax[0].bar(x + (i - .5) * w, vals, w, color=col, label=lbl, edgecolor='white', lw=2)
    ax[0].bar_label(bars, fmt='%.1f ms', padding=2)
ax[0].set_ylim(0, max(d['concurrent']['p95_ms'], d['baseline']['p95_ms']) * 1.2)
ax[0].set(title='Latency per request (fixed server)', ylabel='ms')
# (b) correctness: failed requests, both servers
fails = {}
for i, (tag, col, lbl) in enumerate([('nolock', CLOUD, "brief's server (no lock)"), ('lock', EDGE, 'fixed server (lock)')]):
    dd = load(f'extension_b_{tag}')
    fail = [dd[s]['failed'] / dd[s]['requests'] * 100 for s in ('baseline', 'concurrent')]
    fails[tag] = fail
    bars = ax[1].bar(x + (i - .5) * w, fail, w, color=col, label=lbl, edgecolor='white', lw=2)
    ax[1].bar_label(bars, fmt='%.0f%%', padding=2)
ax[1].set_ylim(0, max(max(fails['nolock']), 5) * 1.35)
ax[1].set(title='Requests that failed with HTTP 500', ylabel='% of 200 requests')
for a in ax:
    a.set_xticks(x, ['1 camera\n(sequential)', '4 cameras\n(concurrent)']); a.legend(frameon=False, loc='upper left')
fig.suptitle('Extension B — four cameras sharing one cloud endpoint')
save(fig, 'fig05_extension_b_concurrency')
""")
md(r"""
**Observation (Extension B).** This is where I found a real bug in the brief's server. With 4 concurrent cameras, a sizeable fraction of requests (14–19 % across my runs) came back as **HTTP 500** with *"There is at least 1 reference to internal data in the interpreter…"*. FastAPI runs a normal `def` endpoint in a thread pool, so several requests used the single shared TFLite interpreter at the same moment, and the interpreter is not thread-safe. With 1 camera this never happens.

With a lock around the interpreter, all 200 requests succeed. Per-request latency still grows about 2.4–3.3× with 4 cameras, because the requests now queue for the one interpreter, and total throughput rises only about 1.15–1.7× instead of the 4× that four independent devices would give. The lesson for cloud AI is that one endpoint shared by many devices either breaks or makes everyone wait. Scaling it means more server replicas, which cost money. Edge devices scale for free, because each camera brings its own compute.

### Extension C — FP32 vs INT8 on the full 10,000-image test set
""")
script('extension_c_fp32_vs_int8.py')
run('extension_c_fp32_vs_int8.py')
code(r"""
from IPython.display import Image
import shutil; shutil.copy('results/extension_c.png', 'figures/fig04_extension_c_fp32_vs_int8.png')
display(Image('results/extension_c.png'))
pd.DataFrame(load('extension_c')).T.assign(accuracy=lambda d: (d.accuracy * 100).round(2)).round(4)
""")
md(r"""
**Observation (Extension C).** On all 10,000 test images, INT8 quantization cost **no accuracy**: dynamic-range matches FP32 exactly, and full-INT8 is within ±0.05 pp. The model is still **3.7× smaller**, and full-INT8 runs about 2× faster than FP32. For this simple task quantization is a free win. **When would INT8 be unacceptable?** I would set the limit by the application rather than by a fixed number. For a digit-reading or keyword-spotting toy, a 1–2 pp drop is fine. For a safety system (pedestrian detection, medical triage), I would not accept any measurable drop in recall on the critical class, so I would check per-class recall, not only overall accuracy, before shipping an INT8 model.

### Extension D — retry with local fallback (graceful degradation)
My client tries the cloud first (2 attempts, 0.5 s timeout each). If both fail, it runs the same model locally and logs the decision. With the server **up**, every request should be answered by the cloud:
""")
script('extension_d_fallback.py')
run('extension_d_fallback.py --tag server_up')

# ───────────────────────────────────────────────────────────────── R4
md(r"""
## 7. Connectivity failure (R4 and Extension D) — stop the server
""")
code("stop_server(server)   # the equivalent of Ctrl+C in Terminal 1")
md("Cloud client with the server down — **fails, no prediction at all**:")
run('cloud_client.py')
md("Local edge inference with the server down — **works unchanged**:")
run('local_inference.py')
md("Extension D client with the server down — **every request still answered, via the edge fallback**:")
run('extension_d_fallback.py --tag server_down --timeout 0.5 --retries 2')
code(r"""
rows = []
for tag in ['server_up', 'server_down']:
    d = load(f'extension_d_{tag}'); res = d['results']
    rows.append([tag.replace('_', ' '), len(res), sum(x['route'] == 'cloud' for x in res),
                 sum(x['route'] == 'edge-fallback' for x in res), {x['prediction'] for x in res},
                 round(np.mean([x['latency_ms'] for x in res]), 2)])
pd.DataFrame(rows, columns=['Scenario', 'Requests', 'Answered by cloud', 'Answered by edge fallback',
                            'Predictions', 'Mean ms']).style.hide(axis='index')
""")
md(r"""
**Observation (R4 / Extension D).** With the server stopped, the cloud-only client gives **no answer at all**: it can only print an error. The edge script runs exactly as before, because it never needed the network. My fallback client answered **10 out of 10** requests with the server down, every one through the local model with the same prediction (7), and logged each fallback decision. Because the connection was refused immediately, the fallback added almost no delay. With a server that hangs instead, the worst-case delay would be the timeout × retries (here 2 × 0.5 s), which is why the timeout has to be short for real-time use.
""")

# ───────────────────────────────────────────────────────────────── extension E
md(r"""
## 8. Extension E (my own) — how far can I cut the latency?

Stage 4 showed that about 98 % of the cloud round trip is overhead and only about 2 % is the model. So I asked: how much of that overhead can I remove **without changing the model or the answer**? I built a tuned server (`cloud_server_fast.py`) and measured one change at a time, each step adding to the previous one:

| Step | Change | Why it should help |
|---|---|---|
| C0 | brief setup: new TCP connection per call, JSON floats, threaded endpoint | baseline |
| C1 | keep-alive (`requests.Session`) | no TCP handshake per request |
| C2 | uvloop + httptools | faster event loop and HTTP parser (C code) |
| C3 | `async def` endpoint + orjson | no thread-pool hop; faster JSON. Also thread-safe without a lock, since the event loop is one thread |
| C4 | raw float32 bytes | no JSON text: 3,136 B instead of 5,687 B, and no parsing of 784 list items |
| C5 | raw **uint8** pixels | MNIST pixels are 0–255 integers anyway: 784 B, divided by 255 on the server, exactly as in training |
| E0 → E1 | edge: dynamic-range → full-INT8 model, 1 thread | integer-only arithmetic (Extension A) |

The script starts each server configuration itself, one at a time, so they never compete for the CPU. It runs 30 warm-up calls and then 300 timed calls per cloud step. It also checks that **every step still predicts 7**.
""")
script('cloud_server_fast.py')
script('extension_e_latency.py')
run('extension_e_latency.py')
code(r"""
shutil.copy('results/extension_e.png', 'figures/fig06_extension_e_latency.png')
display(Image('results/extension_e.png'))
ee = load('extension_e')
c0 = ee['steps'][0]
tbl = pd.DataFrame([[s['key'], s['label'], round(s['mean'], 4), round(s['p95'], 4), f"{s['bytes_sent']:,}",
                     f"{c0['mean']/s['mean']:.1f}x", s['predictions']] for s in ee['steps']],
                   columns=['Step', 'Change', 'Mean ms', 'p95 ms', 'Bytes sent', 'Faster than C0', 'Prediction'])
display(tbl.style.hide(axis='index'))
display(pd.DataFrame(ee['edge_threads']).pivot(index='threads', columns='model', values='mean').round(4)
        .rename_axis('interpreter threads').style.set_caption('Edge mean latency (ms) vs number of interpreter threads'))
""")
md(r"""
**Observation (Extension E).**

- **Cloud.** Together, the five changes roughly **halve the cloud round trip**, with the same model and the same prediction. The biggest single win was **reusing the connection** (C1), because opening a new TCP connection for every request is expensive. The faster HTTP stack (C2) and the **async endpoint** (C3, no thread-pool hop) each saved a further ~0.15 ms. The raw-bytes steps (C4, C5) save little *time* on localhost, but they cut the **bytes per inference 7.3×** (5,687 → 784 B). On a real network that is where they would pay off, because transfer time grows with size.
- **Edge.** The full-INT8 model takes about 0.012 ms, about **2× faster** than the Task 1 model.
- **Threads.** My first attempt surprised me: more interpreter threads made the edge **slower** (about 0.10 ms with 4 threads vs 0.012 ms with 1). For a model this small, waking up and synchronising worker threads costs more than the work itself, so **1 thread is the right setting** for tiny models.
- **The gap remains.** Even fully optimised, the cloud path is still **tens of times slower** than the edge. The remaining ~0.5 ms is the irreducible cost of going through an HTTP request at all: two system calls per direction, the HTTP parser, and Python request handling. And that is with zero network distance. Optimisation narrows the gap but cannot close it, because the edge has no trip to make.
""")

# ───────────────────────────────────────────────────────────────── summary
md(r"""
## 9. Summary of my evidence
""")
code(r"""
a, cc = load('extension_a'), load('extension_c')
print(f"Edge mean latency            : {e['mean']:.3f} ms   (p95 {e['p95']:.3f} ms)")
print(f"Cloud RTT mean (localhost)   : {cl['mean']:.3f} ms   (p95 {cl['p95']:.3f} ms) -> edge {r['speedup']:.0f}x faster")
print(f"  of which server compute    : {cl['server_mean']:.3f} ms -> {100*(1-cl['server_mean']/cl['mean']):.0f} % of RTT is pure overhead")
print(f"Bytes leaving device / call  : edge 0  vs  cloud {r['payload_bytes']:,} (raw pixels, JSON)")
print(f"Model                        : {b['test_accuracy']*100:.2f} % test acc, {c['tflite_int8_kb']:.1f} KB as TFLite INT8 weights")
print(f"FP32 vs INT8 dynamic vs full : " + ', '.join(f"{k} {v['accuracy']*100:.2f} %" for k, v in cc.items()))
print(f"Concurrency (brief server)   : {load('extension_b_nolock')['concurrent']['failed']} of 200 requests failed with 4 cameras")
print(f"Server down                  : cloud client fails, edge + fallback client answer 10/10")
st = {s['key']: s for s in ee['steps']}
print(f"Latency tuning (Extension E) : cloud {st['C0']['mean']:.3f} -> {st['C5']['mean']:.3f} ms, "
      f"{st['C0']['bytes_sent']:,} -> {st['C5']['bytes_sent']:,} B; edge {st['E0']['mean']:.4f} -> {st['E1']['mean']:.4f} ms "
      f"(edge still {st['C5']['mean']/st['E1']['mean']:.0f}x faster)")
""")
md(r"""
**My conclusion.** Running the same model on the same laptop, the edge path was about two orders of magnitude faster than the cloud path. It sent zero bytes instead of ~5.7 KB of raw pixels per image, it kept working with the server off, and it scaled with the number of devices. The cloud path's cost was almost entirely overhead, not inference. And this is the cloud's best case, on localhost; a real WAN adds tens to hundreds of milliseconds more. INT8 quantization made the model 3.7× smaller with no loss of accuracy, which is what makes on-device deployment practical. The cloud still has a place, for training, for heavy models and for batch analytics, but for real-time, private or offline inference my measurements support doing it at the edge.
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={
    'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'},
    'language_info': {'name': 'python'}})
out = os.path.join(HERE, 'Lab1_Edge_vs_Cloud.ipynb')
nbf.write(nb, out)
print('wrote', out, len(cells), 'cells')
