# LAB EXPERIMENT 1
## Build → Convert → Deploy → Compare: The Foundations of Edge AI

| Student details | |
|---|---|
| **Name** | ✏️ |
| **BITS ID** | ✏️ |
| **Course Name** | AIML ZG535 / AML ZC421 — Machine Learning on Edge |
| **Lab Assignment 1** | Module 1 — Foundations of Edge AI |

| Field | Details |
|---|---|
| Module | Module 1 — Foundations of Edge AI |
| Lab Number | Experiment 1 (EC-1) |
| Duration | 90 – 120 minutes |
| Submission | eLearn portal within 2 WEEKS of the session |
| Tools | Python 3.9+, TensorFlow 2.x, FastAPI, uvicorn, requests, NumPy |
| Lab Type | Build • Convert • Deploy • Measure • Compare |
| Primary Concept | Edge AI vs Cloud AI — latency, bandwidth, privacy |

### My results at a glance

<div class="tiles">
<div class="tile"><div class="v">0.021 ms</div><div class="l">Edge inference (mean, on-device TFLite)</div></div>
<div class="tile cloud"><div class="v">1.089 ms</div><div class="l">Cloud round trip (mean, localhost FastAPI)</div></div>
<div class="tile"><div class="v">52.8×</div><div class="l">Edge faster than the cloud round trip</div></div>
<div class="tile cloud"><div class="v">5,687 B</div><div class="l">Raw pixels sent per cloud call (edge: 0 B)</div></div>
<div class="tile"><div class="v">97.61 %</div><div class="l">Test accuracy (MNIST, 10,000 images)</div></div>
<div class="tile"><div class="v">54.6 KB</div><div class="l">TFLite model (INT8 weights, from 622.7 KB)</div></div>
<div class="tile fast"><div class="v">0.559 ms</div><div class="l">Tuned cloud path (Extension E): 2.2× faster, 784 B</div></div>
<div class="tile fast"><div class="v">24 / 24</div><div class="l">Automated tests passed (incl. 12 end-to-end)</div></div>
</div>

**Submitted with this report:** `Lab1_Edge_vs_Cloud.ipynb`, the executed notebook with all five stages, the extensions and the connectivity test. Every number, table and console output in this report comes from that one notebook run, so the two are consistent. An automated test checks this.

<!-- pagebreak -->

## 1. Objective and my approach

The lab asks one question: **if the same model runs on the device (edge) or behind a web API (cloud), what does the trip to the server cost?** I answered it by measurement. I trained one small CNN, converted it to TensorFlow Lite, ran it locally as the "edge device", served the *same* `.tflite` file through FastAPI as the "cloud", and measured latency, bandwidth, what happens when the server is down, and what happens under concurrent load.

I ran the brief's programs in the given order (Task 1), did all four extensions (A–D), added one of my own (**Extension E: how far can the latency be reduced?**), answered R1–R5 from my numbers, and did the Edge Impulse magic-wand activity on my phone (Task 2). To make sure everything really works end to end, I wrote automated tests that run the real scripts against a real server, starting from an empty folder (Section 9).

### 1.1 My environment

| Item | Value |
|---|---|
| Machine | Laptop, Windows 11 on **ARM64**, 8 CPU cores |
| Runtime | **WSL Ubuntu 24.04 (aarch64)**, Python 3.12.3 |
| Libraries | TensorFlow 2.22.0 (built-in TFLite interpreter), FastAPI, uvicorn, requests, httpx, NumPy, pandas, matplotlib; for Extension E: uvloop, httptools, orjson |
| Edge device (simulated) | the laptop CPU, running the TFLite interpreter in-process |
| Cloud server (simulated) | FastAPI + uvicorn on localhost, same laptop |

**Why WSL:** TensorFlow does not publish a build for Windows on ARM, so `pip install tensorflow` fails in native Windows Python on my laptop. Linux on ARM64 is supported, so I ran the lab in WSL Ubuntu. Both the edge and the cloud side run on the same CPU, so the comparison stays fair.

<div class="warn" markdown="1">
**Important limitation, which I keep in mind throughout:** my "cloud" runs on the same machine (localhost), with no real internet between client and server. As the brief says, every cloud latency I measured is therefore a **best case (lower bound)**. A real cloud region would add roughly 20–200 ms of network round trip on top.
</div>

### 1.2 Workspace

I kept the brief's layout. The notebook writes each file with `%%writefile` and then runs it, so the exact code is visible there.

```
module1-lab/
├── build_model.py              # Step 1: train the MNIST CNN
├── convert_to_tflite.py        # Step 2: convert to TFLite (+ FP32 reference)
├── local_inference.py          # Step 3: edge inference benchmark
├── cloud_server.py             # Step 4a: FastAPI inference server
├── cloud_client.py             # Step 4b: cloud benchmark client
├── compare_results.py          # Step 5: side-by-side comparison
├── extension_a_full_int8.py    # Extension A
├── extension_b_concurrent.py   # Extension B
├── extension_c_fp32_vs_int8.py # Extension C
├── extension_d_fallback.py     # Extension D
├── cloud_server_fast.py        # Extension E: tuned server
├── extension_e_latency.py      # Extension E: step-by-step latency benchmark
├── run_all.sh                  # runs everything in order, saves every console log
└── tests/                      # unit, end-to-end and notebook tests (24, all pass)
```


## 2. Task 1 — Executing the programs and my inference from each output

### 2.1 `build_model.py` — train the model (cloud training phase)

**What it does.** It loads MNIST (60,000 training and 10,000 test images of handwritten digits, 28×28 grey-scale), scales the pixels to 0–1, and builds a very small CNN: `Conv2D(8, 3×3) → MaxPool(2×2) → Flatten → Dense(32) → Dense(10, softmax)`. It trains for 5 epochs with Adam (batch 64, 10 % validation split), evaluates on the test set, and saves the model (`mnist_model.keras`) and one test image (`test_sample.npy`). All later steps classify that same image, so the comparison is fair. I added a fixed random seed (42) so the results can be reproduced.

![build_model.py output](figures/console_01_build_model.png)
*Figure 1 — Console output of `build_model.py`: model summary, 5 training epochs and final test accuracy.*

![training curves](figures/fig01_training_curves.png)
*Figure 2 — Training and validation loss/accuracy per epoch.*

<div class="note" markdown="1">
**My inference from the output.**

- The model reached **97.61 % test accuracy** after 5 epochs. Validation accuracy rose every epoch (96.3 → 98.0 %), and validation loss stayed close to training loss, so the model is **not over-fitting**. The brief expected about 98.2 %; mine is slightly lower but reasonable for 8 filters and 5 epochs. Thanks to the fixed seed, I got exactly 97.61 % in every run.
- **Parameter count.** The brief says "≈5,900", but the summary shows **50,618**. I checked by hand: Conv2D (3·3·1+1)·8 = 80; Dense(32) on 14·14·8 = 1,568 inputs gives 1,568·32+32 = 50,208; Dense(10) gives 330; total 50,618. **99.2 % of the weights are in the Flatten→Dense layer**, which is where quantization saves the most (FP32: 50,618 × 4 B ≈ 198 KB).
- Training took 3–6 s per epoch on a laptop CPU. Training is the step that needs the "big" machine, which is why the lifecycle trains in the cloud and deploys to the edge.
</div>

### 2.2 `convert_to_tflite.py` — convert to an edge-deployable format

**What it does.** It converts the Keras model with `TFLiteConverter` using `Optimize.DEFAULT` (**dynamic-range quantization**: weights stored as INT8, activations FP32, no calibration data needed) into one FlatBuffer file, `model.tflite`. I also saved an un-optimised FP32 `.tflite`, so I could separate the effect of quantization from the effect of the file format.

![convert_to_tflite.py output](figures/console_02_convert_to_tflite.png)
*Figure 3 — Console output of `convert_to_tflite.py`.*

![model sizes](figures/fig02_model_sizes.png)
*Figure 4 — Model file sizes: Keras file vs FP32 TFLite vs INT8-weight TFLite.*

<div class="note" markdown="1">
**My inference from the output.**

- `.keras` **622.7 KB** → `model.tflite` **54.6 KB**, which the script reports as **11.4× compression**.
- FP32-TFLite (201.2 KB) vs INT8-TFLite (54.6 KB) shows that **quantization alone gives 3.7×**, close to the theoretical 4× for FP32 → INT8. The gap is graph structure and metadata, which are not quantized.
- The rest of the "11.4×" comes from the `.keras` file also storing the **Adam optimizer state** (two moment values per weight) and config, which an inference-only device never needs. So 11.4× is a file-to-file comparison, not something quantization did alone.
- At 54.6 KB, the model would fit in the flash memory of a small microcontroller.
</div>

### 2.3 `local_inference.py` — benchmark edge inference

**What it does.** It loads `model.tflite` into the TFLite interpreter, allocates all tensors once, runs one untimed warm-up and then 100 timed inferences, and reports mean, median, p95, max and throughput.

![local_inference.py output](figures/console_03_local_inference.png)
*Figure 5 — Console output of `local_inference.py` (edge).*

<div class="note" markdown="1">
**My inference from the output.**

- One inference takes **0.021 ms (21 µs)**, about **47,500 inferences per second**, and predicts **7 with confidence 0.9999**, which is correct.
- **Mean, median and p95 are almost the same** (0.021 / 0.021 / 0.024 ms), so the latency is very predictable. There is no network, and no memory is allocated during inference, because everything was allocated once in `allocate_tensors()`.
- A real micro-controller is much slower than my laptop CPU, so this would take milliseconds there instead of microseconds. It would still need **no network and send no data**.
</div>

### 2.4 `cloud_server.py` + `cloud_client.py` — benchmark cloud inference

**What it does.** `cloud_server.py` wraps the same `model.tflite` in a FastAPI REST service (`POST /infer`; the brief's task list says `/predict`, but its code uses `/infer`, so I kept that). It loads the model once at start-up and returns the prediction together with its own compute time. `cloud_client.py` sends the test image as JSON 100 times and measures the full round trip (RTT). I started the server first ("terminal 1"), then ran the client ("terminal 2").

![cloud_client.py output](figures/console_04_cloud_client.png)
*Figure 6 — Console output of `cloud_client.py` (cloud, server running on localhost).*

<div class="note" markdown="1">
**My inference from the output.**

- **Server compute is only 0.029 ms**, about the same as the edge, because it is the same model on the same CPU. The **round trip is 1.006 ms**, though, of which **0.977 ms is overhead** (JSON encoding and decoding, HTTP, TCP, FastAPI/pydantic validation). So **about 97 % of the cloud latency is not inference at all**, even without a real network.
- Every request carries **5,687 bytes** of JSON. The raw pixels are 784 × 4 B = 3,136 B, but JSON writes every float as decimal text (e.g. `0.3294117748737335`), about 1.8× bigger. At 30 FPS that is **167 KB/s** for one tiny 28×28 grey-scale stream.
- The prediction is again **7**: moving the model to a server changed the cost, not the answer.
</div>

### 2.5 `compare_results.py` — unified comparison

**What it does.** It runs both benchmarks back to back in one process, on the same image (100 calls each), and prints a side-by-side table with the speed-up and bandwidth figures. Because both are measured at the same moment under the same CPU load, this is my main comparison.

![compare_results.py output](figures/console_05_compare_results.png)
*Figure 7 — Console output of `compare_results.py`.*

![edge vs cloud latency](figures/fig03_edge_vs_cloud_latency.png)
*Figure 8 — Left: mean latency, with the cloud bar split into server compute and JSON/HTTP overhead. Right: latency of each of the 100 calls (log scale).*

<div class="note" markdown="1">
**My inference from the output.**

- **Edge 0.021 ms vs cloud 1.089 ms, so the edge is 52.8× faster.** Throughput is 48,489 vs 919 inferences/s.
- The two distributions **do not overlap**: the slowest edge call (0.040 ms) was still faster than the fastest cloud call (0.79 ms). On the log scale they are about two orders of magnitude apart.
- The cloud distribution is **wider** (p95 1.419 ms vs mean 1.089 ms), because the HTTP stack, the garbage collector and the OS scheduler add jitter. Real-time guarantees are written against this tail, not against the mean.
- Both paths predicted **7**.
- *Run-to-run variation:* across all my runs, the cloud RTT ranged between about 1.0 and 1.9 ms and the edge stayed at 0.020–0.022 ms. The conclusion was the same every time.
</div>

<!-- pagebreak -->

## 3. Comparison table

### 3.1 Results table (Section 5 of the brief), from `compare_results.py`

| Measurement Scenario | Value (ms) | Network? | Notes |
|---|---|---|---|
| Local TFLite inference (edge) | **0.021** | No | Pure on-device compute |
| Cloud server compute only | **0.031** | Server | Returned in JSON body |
| Cloud total round-trip (RTT) | **1.089** | Yes (full) | Upload + compute + download |
| Edge advantage (RTT − local) | **1.068** | — | Network overhead quantified |
| Bandwidth per request (bytes) | **5,687 B** | — | Size of JSON payload |

### 3.2 Side-by-side comparison

| Metric | Edge (local TFLite) | Cloud (FastAPI RTT) |
|---|---|---|
| Mean latency (ms) | 0.021 | 1.089 |
| Median latency (ms) | 0.020 | 0.998 |
| p95 latency (ms) | 0.023 | 1.419 |
| Throughput (inferences/s) | 48,489 | 919 |
| Data sent per inference | 0 bytes | 5,687 B |
| Network required | No | Yes |
| Works when server is down | Yes | No (see R4) |
| Prediction | 7 | 7 |

### 3.3 Quick-reference checklist

| Item to Record | My Value |
|---|---|
| TFLite model file size (KB) | **54.6** |
| SavedModel (.keras) size (KB) | **622.7** |
| Compression ratio (SavedModel / TFLite) | **11.4×** (quantization alone, FP32→INT8 TFLite: 3.7×) |
| Model test set accuracy (%) | **97.61** |
| Edge speedup factor (cloud RTT mean / edge mean) | **52.8×** |
| Bandwidth per request (bytes) | **5,687** |
| Equivalent bandwidth at 30 FPS (KB/s) | **167** |
| Edge prediction matches cloud prediction? | **Yes** (both 7) |

## 4. Analysis by driver

| Driver | What I measured | What it means |
|---|---|---|
| **Latency** | edge 0.021 ms vs cloud 1.089 ms (52.8×); ~97 % of the cloud time is overhead | even with *zero* network distance, the cloud path is two orders of magnitude slower; a real WAN only adds to this |
| **Bandwidth** | edge 0 B vs cloud 5,687 B per image (167 KB/s at 30 FPS) | cost grows with frame size × frame rate × number of devices (R3) |
| **Privacy** | the cloud request body contains the **raw pixel values** | in the cloud design raw sensor data leaves the device on every inference; in the edge design it never does (R2) |
| **Connectivity** | server stopped → cloud client fails, edge works, fallback answers 10/10 | the cloud design is only as available as the network and the server (R4, Ext. D) |
| **Scalability** | 4 concurrent cameras → requests queue; without a lock 14–19 % fail | one shared endpoint becomes a bottleneck; edge compute scales with the number of devices (Ext. B) |

<!-- pagebreak -->

## 5. Reflection questions

### R1 — Latency and real-time constraints

The factory line needs one verdict every **100 ms**. In my lab **both** systems meet it: edge 0.021 ms, and cloud 1.09 ms (p95 1.42 ms) on localhost. But my cloud number has **no network distance in it**. The story's real cloud took **350 ms**, and the brief puts production WAN plus queuing at 50–500 ms. My measurements show that the model itself needs only about 0.03 ms, so almost the whole cloud budget is transport. Once a real network is added, the cloud system misses the 100 ms deadline, and its tail latency makes it miss *unpredictably*. The edge has about 4,800× head-room (100 / 0.021 ms) and a p95 almost equal to its mean.

For an **autonomous vehicle that needs pedestrian detection in under 10 ms**, cloud inference is not an option. My localhost "cloud" already used about 1.1 ms (about 11 % of the budget) on overhead, at zero distance. A real cellular round trip (tens of ms on 4G/5G, with spikes and dead zones) would use up the whole 10 ms before inference even started, and a safety function cannot depend on coverage. Even my best tuned cloud path from Extension E (0.56 ms on localhost) does not change this, because the network distance is the problem. Safety-critical perception must run **on the vehicle**; the cloud can still handle map updates, fleet learning and retraining.

### R2 — Privacy and data sovereignty

In my cloud run, every request body contained the **raw pixel values** of the image, so whoever operates the server, the network path or the logs could reconstruct the image. Three applications where this would be unacceptable:

| Application | Raw data that would leave the device | Regulation | How on-device inference removes the exposure |
|---|---|---|---|
| **Smart home security camera / video doorbell** (EU household) | continuous video of residents, visitors and passers-by, including faces | **GDPR Article 25** (data protection by design and by default) and data minimisation | the camera classifies locally (person / package / nothing) and sends only an event label. Raw video is never transmitted, so there is no personal data in transit or in a cloud store to breach or transfer across borders. Minimisation is built into the architecture instead of enforced by policy. |
| **Wearable ECG / fall-detection device** (US hospital or insurer) | continuous ECG and motion data linked to a patient, which is protected health information (PHI) | **HIPAA** (Privacy and Security Rules) | the arrhythmia or fall model runs on the wearable and sends only an alert ("possible AF episode at 14:02"). Raw PHI never reaches a third-party server, which removes a whole class of transmission and storage safeguards and business-associate exposure. |
| **Footfall and demographic analytics in a shopping mall** (Singapore) | CCTV frames of identifiable shoppers | **PDPA** (Singapore) — consent, purpose limitation, protection obligation | the camera counts people and dwell time on-device and uploads only aggregate counts. Identifiable images never reach the cloud. |

**Why "architecturally".** In the cloud design, privacy depends on promises: encryption, access control, retention policies, a contract. In the edge design, the raw data **physically never leaves** the device, so there is nothing in transit to intercept and nothing in the cloud to breach. That is data protection *by design* (GDPR Art. 25). **My caveat:** this reduces exposure but does not remove every obligation. Data stored on the device and the transmitted labels (e.g. "patient X: fall") can still be personal data.

### R3 — Bandwidth economics

My MNIST image needed **5,687 B** of JSON (about 6 KB, as the brief says). For the smart city (500 cameras, 1080p at 25 FPS, 50 KB per frame after H.264):

| | Per camera | All 500 cameras | Per day |
|---|---|---|---|
| **Cloud inference** (send every frame) | 25 × 50 KB = 1.25 MB/s = **10 Mbit/s** | 500 × 1.25 MB/s = **625 MB/s ≈ 5.0 Gbit/s** | ≈ **54 TB** |
| **Edge inference** (1-byte label per frame) | 25 B/s = 200 bit/s | 12.5 KB/s = **100 kbit/s** | ≈ **1.08 GB** |

<div class="obs" markdown="1">
**Edge AI reduces the uplink by 50,000×, which saves 99.998 % of the bandwidth.**
</div>

**Implications.** The cloud design needs a sustained **5 Gbit/s** uplink from the city to the data centre: dedicated fibre or many leased lines, plus cloud GPU capacity to decode and infer on 12,500 frames per second. It also produces about 54 TB/day of video to store or discard, and every link is a single point of failure. The edge design's 100 kbit/s for the whole city fits on cheap 4G/NB-IoT or even LoRa modems, so cameras can go where there is no fibre. The cost moves from recurring OPEX (bandwidth, cloud GPU hours, storage) to a one-time CAPEX for smarter cameras, plus the work of managing models on 500 devices. **One assumption I noted:** treating every frame as a 50 KB keyframe is pessimistic, because real H.264 sends much smaller inter-frames. The real cloud figure would be lower, but still in the Gbit/s range, and the difference of several orders of magnitude holds.

### R4 — Connectivity and resilience

I stopped the server and re-ran both programs (notebook section 7):

![cloud client with server down](figures/console_11_cloud_client.png)
*Figure 9 — `cloud_client.py` with the server stopped: `ConnectionError`, no prediction.*

![local inference with server down](figures/console_12_local_inference.png)
*Figure 10 — `local_inference.py` with the server stopped: works exactly as before.*

**What this shows.** The cloud system has **no degraded mode**: without the server or the network it produces no answer at all. Its availability is roughly the product of the device's, network's and server's availability, so it is always lower than any one of them. The edge system depends only on the device. Anything that must keep working has to plan for these failures (timeouts, retries, a local fallback, as in my Extension D) or simply run on the device.

Three environments where offline operation is non-negotiable, besides an ordinary outage:

1. **Underground mines and tunnels.** There is no reliable radio coverage, yet gas detection, vehicle collision avoidance and worker-safety vision must work every second.
2. **Aircraft in flight and ships at sea.** Connectivity is intermittent, slow or expensive (satellite), but engine-health monitoring and on-board sensing cannot wait for a link.
3. **Disaster response and remote field sites** (earthquake zones, oil rigs, farms, military operations). Networks are destroyed, jammed or never existed, which is exactly when drones, sensors and medical devices are most needed.

### R5 — Edge–Cloud continuum

For each case I applied Module 1's decision framework with five questions: (1) how fast must the answer be, (2) how much raw data is produced, (3) how sensitive is it, (4) can we rely on connectivity, (5) how much compute or context does the model need?

| Scenario | Recommended tier | Primary decision driver | My reasoning |
|---|---|---|---|
| **(a) Always-on keyword spotting on a smart speaker** | **Edge** | **Privacy** (latency and bandwidth also favour edge) | The microphone listens all the time. Streaming household audio to the cloud would be a privacy failure and a waste of bandwidth. A tiny on-device model only detects the wake word, and only the request spoken *after* it goes to the cloud. This is a hybrid design whose always-on part is edge. |
| **(b) Monthly batch analysis of patient outcome records** | **Cloud** | **Latency is not a constraint**, which removes the main reason for edge | There is no real-time requirement. The job needs heavy compute and the full multi-hospital dataset, which fits the cloud. Privacy is handled by a HIPAA-compliant cloud setup, not by moving to the edge. |
| **(c) Industrial robot arm collision avoidance** | **Edge** | **Latency** (with connectivity close behind) | It needs millisecond, deterministic reactions, and safety cannot depend on a network. Even my localhost round trip added jitter, so the model has to run on or next to the robot controller. |
| **(d) Real-time credit-card fraud detection at a payment terminal** | **Fog / cloud** (payment-network data centre), with an edge rule-based fallback | **Latency** (the score must arrive within the authorisation window, a few hundred ms) | Good fraud detection needs **global context** (the card's history at other merchants, velocity across countries) that one terminal does not have. A regional (fog) or cloud service can score within the authorisation time. The terminal keeps simple offline rules (floor limits) for when the link is down, so connectivity is the secondary driver. |

<!-- pagebreak -->

## 6. Extensions

### 6.1 Extension A — full integer quantization (INT8 weights *and* activations)

I calibrated the converter with 200 training images (a representative dataset) and set the input and output types to `uint8`. My runner quantizes the image before inference (`q = x / scale + zero_point`) and de-quantizes the scores afterwards.

![extension A output](figures/console_06_extension_a_full_int8.png)
*Figure 11 — Dynamic-range vs full-INT8 model.*

| Model | Size (KB) | Mean latency (ms) | Accuracy (first 1,000 test images) | Input type |
|---|---|---|---|---|
| Dynamic-range (`model.tflite`) | 54.6 | 0.0210 | 97.80 % | float32 |
| Full INT8 (`model_int8.tflite`) | 54.9 | **0.0111** | **97.90 %** | uint8 |

<div class="obs" markdown="1">
**Observation.** Full INT8 is **not smaller**: the weights were already INT8, and activations are computed at run time, so they take no file space (the extra 0.3 KB is the quantization parameters). It is about **1.9× faster**, though, because all arithmetic is now integer, whereas dynamic-range models convert weights back to float on every call. Accuracy did not drop (+0.1 pp on 1,000 images, within noise). Full INT8 is also the format that integer-only hardware (microcontrollers, Edge TPU, most NPUs) requires.
</div>

### 6.2 Extension B — concurrent cloud requests, and a bug I found

I used `asyncio` + `httpx` to simulate **4 cameras** sending requests at the same time (50 each), and compared this with **1 camera** sending the same 200 requests one after another.

<div class="warn" markdown="1">
**While doing this I found a real bug in the brief's server.** With 4 concurrent cameras, many requests came back as **HTTP 500**: *"There is at least 1 reference to internal data in the interpreter in the form of a numpy array or slice…"*. FastAPI runs a normal `def` endpoint in a **thread pool**, so several requests used the **single shared TFLite interpreter** at the same time, and the interpreter is **not thread-safe**. I fixed it with a `threading.Lock` around the inference call, and kept the original behaviour switchable (`INFER_LOCK=0`) so that I could measure both.
</div>

![extension B nolock](figures/console_08_extension_b_concurrent_nolock.png)
*Figure 12 — Brief's original server: 29 of 200 concurrent requests failed.*

![extension B chart](figures/fig05_extension_b_concurrency.png)
*Figure 13 — Left: per-request latency with the fixed server. Right: failed requests for both servers.*

| Server | Load | OK / total | Mean (ms) | p95 (ms) | Successful requests/s |
|---|---|---|---|---|---|
| Brief's server (no lock) | 1 camera | 200/200 | 2.25 | 3.30 | 443 |
| Brief's server (no lock) | 4 cameras | **171/200 (14.5 % failed)** | 6.47 | 8.23 | 519 |
| Fixed server (lock) | 1 camera | 200/200 | 2.36 | 3.46 | 424 |
| Fixed server (lock) | 4 cameras | **200/200** | 7.81 | 13.41 | 487 |

<div class="obs" markdown="1">
**Observation.** With the fix every request succeeds, but **each camera now waits about 3.3× longer** (2.36 → 7.81 ms mean), because the requests queue for the one interpreter. Total throughput rises only **1.15×** instead of the 4× that four independent devices would give. Across my runs, 14–19 % of concurrent requests failed on the unfixed server. This is the scalability limit of cloud AI in miniature: a shared endpoint either breaks under concurrency or makes everyone wait, and scaling it means more server replicas, which cost money. With edge AI, every camera brings its own compute. (The tuned server in Extension E avoids the bug in a different way: its `async def` endpoint runs on the single event-loop thread.)
</div>

### 6.3 Extension C — FP32 vs INT8 on the full 10,000-image test set

![extension C chart](figures/fig04_extension_c_fp32_vs_int8.png)
*Figure 14 — Top-1 accuracy, mean latency and file size for the FP32, INT8 dynamic-range and full-INT8 models.*

| Model | Top-1 accuracy (10k) | Mean latency (ms) | Size (KB) |
|---|---|---|---|
| FP32 (no optimisation) | 97.61 % | 0.0234 | 201.2 |
| INT8 dynamic-range | 97.61 % | 0.0208 | 54.6 |
| INT8 full-integer | 97.63 % | 0.0118 | 54.9 |

<div class="obs" markdown="1">
**Observation.** On all 10,000 images quantization cost **no accuracy**: dynamic-range equals FP32, and full INT8 is within 0.02 pp. The INT8 models are **3.7× smaller**, and full INT8 is about **2× faster** than FP32. For this task, quantization is a free improvement.

**At what accuracy threshold would INT8 become unacceptable?** I would let the application set it. For a digit reader or keyword spotting, a 1–2 pp drop is acceptable in exchange for 4× less memory. For a safety or medical system (pedestrian or arrhythmia detection), I would accept **no measurable drop in recall on the critical class**, because a missed detection costs far more than the memory saved. So I would check per-class recall and false-negative rate before deploying, not only overall accuracy. If INT8 failed that check, the next steps would be quantization-aware training or keeping the sensitive layers in higher precision.
</div>

### 6.4 Extension D — retry with local fallback (graceful degradation)

My client tries the cloud first (2 attempts, 0.5 s timeout each). If both fail, it runs the same `model.tflite` locally and logs the decision.

![extension D server down](figures/console_13_extension_d_fallback_server_down.png)
*Figure 15 — Fallback client with the server stopped: two failed cloud attempts per request, then the edge fallback.*

| Scenario | Requests | Answered by cloud | Answered by edge fallback | Prediction | Mean latency |
|---|---|---|---|---|---|
| Server up | 10 | 10 | 0 | 7 | 2.35 ms |
| Server down | 10 | 0 | **10** | 7 | 1.16 ms |

<div class="obs" markdown="1">
**Observation.** With the server down, **no request was lost**: all 10 were answered locally with the same prediction, and each fallback was logged. Here the connection was refused immediately, so the fallback was fast. If the server *hangs* instead, the worst case is timeout × retries (2 × 0.5 s = 1 s), so for real-time use the timeout must be short. Alternatively, the device could run locally by default and use the cloud only as an optional second opinion.
</div>

### 6.5 Extension E (my own) — how far can the latency be reduced?

Task 1 showed that about 97 % of the cloud round trip is overhead and only about 3 % is the model. So I tried to remove that overhead **without changing the model or the answer**, measuring one change at a time. Each step adds to the previous one. The script starts each server configuration itself, one at a time, so they never compete for the CPU, and it checks that every step still predicts 7. Each cloud step has 30 warm-up calls and 300 timed calls; each edge step has 200 warm-up calls and 2,000 timed calls.

| Step | Change | Why it should help |
|---|---|---|
| C0 | the brief's setup: new TCP connection per call, JSON floats, threaded endpoint | baseline |
| C1 | keep-alive connection (`requests.Session`) | no TCP handshake per request |
| C2 | uvloop + httptools | faster event loop and HTTP parser (written in C) |
| C3 | `async def` endpoint + orjson (`cloud_server_fast.py`) | no thread-pool hop per request; faster JSON. It is also thread-safe without a lock, because the event loop is one thread |
| C4 | raw float32 bytes in the body | no JSON text: 3,136 B instead of 5,687 B, and no parsing of 784 list items |
| C5 | raw **uint8** pixels | MNIST pixels are 0–255 integers anyway: 784 B, divided by 255 on the server exactly as in training, so the input is bit-for-bit identical |
| E0 → E1 | edge: dynamic-range → full-INT8 model, 1 thread | integer-only arithmetic (Extension A) |

![extension E output](figures/console_14_extension_e_latency.png)
*Figure 16 — Console output of `extension_e_latency.py`.*

![extension E chart](figures/fig06_extension_e_latency.png)
*Figure 17 — Left: mean latency per step (log scale; tick = p95). Right: bytes sent per inference.*

| Step | Mean (ms) | p95 (ms) | Bytes sent | vs C0 |
|---|---|---|---|---|
| C0 Brief setup | 1.221 | 1.513 | 5,687 | 1.0× |
| C1 + keep-alive | 0.954 | 1.231 | 5,687 | 1.3× |
| C2 + uvloop + httptools | 0.794 | 1.126 | 5,687 | 1.5× |
| C3 + async endpoint, orjson | 0.624 | 0.884 | 5,687 | 2.0× |
| C4 + binary float32 body | 0.621 | 0.868 | 3,136 | 2.0× |
| C5 + uint8 pixels | **0.559** | **0.795** | **784** | **2.2×** |
| E0 Edge: dynamic-range INT8 | 0.0224 | 0.0210 | 0 | — |
| E1 Edge: full INT8 | **0.0118** | **0.0117** | 0 | — |

| Interpreter threads | `model.tflite` mean (ms) | `model_int8.tflite` mean (ms) |
|---|---|---|
| 1 | **0.0205** | **0.0118** |
| 2 | 0.0351 | 0.0257 |
| 4 | 0.1461 | 0.1004 |

<div class="obs" markdown="1">
**Observation.**

- **Cloud: 1.221 → 0.559 ms (2.2× lower), p95 1.513 → 0.795 ms, and 5,687 → 784 B per call (7.3× less)**, with the same model and the same prediction at every step. The biggest single win was **reusing the connection** (C1), because opening a new TCP connection per request is expensive. The faster HTTP stack (C2) and the async endpoint (C3, no thread-pool hop) each saved about another 0.15 ms. The raw-bytes steps (C4, C5) save little *time* on localhost (their order even swapped between runs, so that difference is noise), but they cut the data **7.3×**. On a real network that is where they would pay off, because transfer time grows with size.
- **Edge: 0.022 → 0.012 ms (1.9× lower)** with the full-INT8 model.
- **Threads.** My first attempt surprised me: **more interpreter threads made the edge slower** (4 threads: 0.10–0.15 ms vs 0.012–0.021 ms with 1). For a model this small, waking up and synchronising worker threads costs more than the work itself, so **1 thread is the right setting** for tiny models. During this extension I also caught a measurement mistake of my own: I had first timed the result read and `argmax` inside the edge loop with too short a warm-up, which made full INT8 look slower than it is. I fixed it to time exactly what Task 1 times.
- **The gap remains.** Even the tuned cloud path (0.559 ms) is still **47× slower** than the tuned edge path (0.0118 ms). The remaining ~0.5 ms is the cost of going through an HTTP request at all (system calls, the HTTP parser, Python request handling), with zero network distance. Optimisation narrows the gap but cannot close it, because the edge has no trip to make.
</div>

<!-- pagebreak -->

## 7. Task 2 — Edge Impulse "magic wand" activity

**Goal.** I collected accelerometer gestures with my phone, trained a neural network in Edge Impulse, downloaded the `.tflite` model and inspected it in Netron, then tested inference in the Edge Impulse cloud and locally on the phone.

### 7.1 Data collection (20 samples per class)

I connected my phone to Edge Impulse Studio by scanning the QR code under *Devices → Connect a new device → Use your mobile phone*. In *Data acquisition* I recorded 2-second accelerometer samples at 62.5 Hz, **20 per class**:

| Class | Label | Movement |
|---|---|---|
| 1 | `idle` | phone held still |
| 2 | `up-down` | phone waved up and down |
| 3 | `left-right` | phone waved left and right |
| 4 | `circle` | phone moved in circles |

![project](screenshots/task2/T2-01-project.png)
*Figure 18 — Edge Impulse project created.*

![devices](screenshots/task2/T2-02-devices.png)
*Figure 19 — My phone connected as a data-collection device.*

![data acquisition](screenshots/task2/T2-04-data-acquisition.png)
*Figure 20 — Data acquisition: 80 samples across 4 classes, with train/test split.*

![idle](screenshots/task2/T2-05a-idle.png)
*Figure 21a — Raw accelerometer sample: `idle`.*

![up-down](screenshots/task2/T2-05b-up-down.png)
*Figure 21b — Raw accelerometer sample: `up-down`.*

![left-right](screenshots/task2/T2-05c-left-right.png)
*Figure 21c — Raw accelerometer sample: `left-right`.*

![circle](screenshots/task2/T2-05d-circle.png)
*Figure 21d — Raw accelerometer sample: `circle`.*

**What the raw data shows.** `idle` is almost flat on all three axes, apart from gravity on one axis. `up-down` and `left-right` each oscillate strongly on a *different* axis. `circle` shows two axes oscillating together, about a quarter-cycle (90°) apart. ✏️ *Check this against your plots and adjust the axis names if needed.*

### 7.2 Impulse design and feature extraction

The impulse uses a **2000 ms window with an 80 ms stride**, a **Spectral Analysis** processing block (frequency-domain features per axis) and a **Classification** (neural network) learning block.

![impulse](screenshots/task2/T2-07-impulse.png)
*Figure 22 — Impulse design.*

![spectral](screenshots/task2/T2-08-spectral.png)
*Figure 23 — Spectral Analysis parameters and generated features.*

![feature explorer](screenshots/task2/T2-09-feature-explorer.png)
*Figure 24 — Feature explorer: each class forms its own cluster.*

**Why spectral features.** A gesture is a repeated motion, so *how fast* and *on which axis* the phone oscillates separates the classes better than the raw samples do. The spectral block turns each 2 s window into a small, fixed-size feature vector, so the network can stay tiny. In the feature explorer, ✏️ *(describe: e.g. "idle sits apart from all moving classes; up-down and left-right are separated along different axes; circle lies between them")*.

### 7.3 Training the neural network

The classifier trained for ✏️ 30 cycles (learning rate 0.0005).

![training int8](screenshots/task2/T2-10-training-int8.png)
*Figure 25 — Training result (quantized int8): accuracy, loss, confusion matrix and on-device performance estimate.*

![training float32](screenshots/task2/T2-11-training-float32.png)
*Figure 26 — Training result (float32) for comparison.*

| Item | Value |
|---|---|
| Samples per class (train / test) | ✏️ |
| Window size / increase | 2000 ms / 80 ms |
| Features per window (spectral) | ✏️ |
| Training cycles, learning rate | ✏️ 30, 0.0005 |
| Validation accuracy — int8 / float32 | ✏️ / ✏️ |
| Test accuracy (Model testing) | ✏️ |
| Most-confused pair of classes | ✏️ |
| On-device estimate: inference time / peak RAM / flash | ✏️ |
| `.tflite` file size (int8) | ✏️ |

### 7.4 The `.tflite` model in Netron

I downloaded the **TensorFlow Lite (int8 quantized)** model from the Dashboard and opened it at netron.app.

![download](screenshots/task2/T2-12-download-tflite.png)
*Figure 27 — Downloading the TFLite model from the Dashboard.*

![netron graph](screenshots/task2/T2-13-netron-graph.png)
*Figure 28 — Model graph in Netron.*

![netron input](screenshots/task2/T2-14-netron-input.png)
*Figure 29 — Input tensor properties (shape, int8 type, quantization scale and zero-point).*

![netron fc](screenshots/task2/T2-15-netron-fc.png)
*Figure 30 — A FullyConnected layer with int8 weights.*

**What Netron shows.** The network is a short chain of **FullyConnected** layers ending in **Softmax**. Its input is **not the raw accelerometer signal** but the spectral feature vector (shape ✏️ `[1, N]`); the DSP block runs before the model and is not part of the `.tflite`. All weights are **int8**, and each tensor carries a scale and zero-point, the same idea I measured in Task 1, Step 2. The whole model is only ✏️ KB, small enough for a microcontroller.

### 7.5 Testing and inference in the cloud

![model testing](screenshots/task2/T2-16-model-testing.png)
*Figure 31 — Model testing on the held-out test set (run in the Edge Impulse cloud).*

![live classification](screenshots/task2/T2-17-live-classification.png)
*Figure 32 — Live classification: a new gesture recorded on the phone and classified in the cloud.*

In *Live classification* the phone **uploads the raw sensor data**, and the cloud runs the DSP block and the model and sends the result back. This is the cloud path from Task 1, with my gestures instead of an MNIST digit. ✏️ *(test accuracy and which gestures, if any, were misclassified)*

### 7.6 Inference locally on the mobile phone

I deployed the model to my phone (*Deployment → Mobile phone*, QR code). The browser downloads the model compiled to WebAssembly and runs **classification on the phone itself**, continuously.

![phone idle](screenshots/task2/T2-18-phone-idle.png)
*Figure 33 — On-phone inference: idle.*

![phone up-down](screenshots/task2/T2-19-phone-up-down.png)
*Figure 34 — On-phone inference: up-down.*

![phone left-right](screenshots/task2/T2-20-phone-left-right.png)
*Figure 35 — On-phone inference: left-right.*

![phone circle](screenshots/task2/T2-21-phone-circle.png)
*Figure 36 — On-phone inference: circle.*

![phone airplane](screenshots/task2/T2-22-phone-airplane.png)
*Figure 37 — Still classifying with the phone in airplane mode.*

**Cloud vs on-phone.** Locally, the prediction updates continuously as I move the phone, with no upload, and it **keeps working in airplane mode**. That is the same result as my R4 experiment: the edge model does not depend on the network, and no raw motion data leaves the phone. ✏️ *(add anything you noticed, e.g. which gesture was hardest, or how it behaved during transitions)*

<!-- pagebreak -->

## 8. Observations and conclusions

<div class="obs" markdown="1">

1. **Latency.** With the same model on the same CPU, edge inference took **0.021 ms** and the cloud round trip **1.089 ms**, so the edge was **52.8×** faster, even with the "cloud" on localhost. About 97 % of the cloud time was overhead, not inference. A real network adds tens to hundreds of milliseconds more, which decides cases like the 100 ms factory line and the 10 ms vehicle (R1).
2. **Predictability.** Edge latency was almost constant (p95 ≈ mean). The cloud had a wider tail, and real-time guarantees are written against the tail.
3. **Bandwidth.** The edge sends nothing; the cloud sent **5,687 B per 28×28 image** (167 KB/s at 30 FPS). For 500 HD cameras the difference is **about 5 Gbit/s vs 100 kbit/s** (R3).
4. **Privacy.** The cloud request contained the raw image. Edge inference keeps raw data on the device by design (GDPR Art. 25; it greatly reduces HIPAA and PDPA exposure) (R2).
5. **Availability.** With the server stopped, the cloud client produced nothing, while the edge program and my fallback client answered every request (R4, Ext. D).
6. **Optimisation.** INT8 made the model **3.7× smaller with no accuracy loss** on 10,000 images, and full INT8 made it about 2× faster (Ext. A, C). The brief's "11×" mostly comes from dropping the optimizer state stored in the `.keras` file.
7. **Scalability, and a bug.** One shared endpoint did not scale to 4 concurrent cameras, and the brief's server returned **HTTP 500 for 14–19 % of concurrent requests** (a thread-safety bug). My lock fixed it, but each camera then waited about 3× longer (Ext. B).
8. **Reducing latency.** Tuning the cloud path (keep-alive, faster HTTP stack, async endpoint, binary uint8 payload) cut it **2.2× (1.22 → 0.56 ms)** and the data **7.3×**. Full INT8 with a single thread cut the edge to **0.012 ms**. **The edge was still 47× faster**: optimisation narrows the gap but cannot remove the trip itself (Ext. E).
9. **Task 2** reproduced the same edge-vs-cloud picture on real hardware, my phone: the gesture model ran locally, without network, from a few-KB int8 `.tflite` file.

</div>

**Overall conclusion.** My measurements support the Module 1 argument for Edge AI with concrete numbers: for real-time, private or offline inference, running the model on the device wins on every driver I measured, and that remained true after I optimised the cloud path as far as I could on one machine. The cloud remains the right place for training, for models too big for a device, and for batch analytics that need global data (R5 b and d). In practice the answer is a **continuum**: train in the cloud, infer at the edge, and use the fog or cloud where global context matters more than milliseconds.

## 9. How I tested it (end to end)

I did not want to rely on one manual run, so I wrote three sets of automated tests (`module1-lab/tests/`). **All 24 pass.**

| Test file | What it checks | Result |
|---|---|---|
| `test_e2e.py` (12 tests) | copies the scripts into an **empty folder** and runs them as real processes in the brief's order: build → convert → edge → **real uvicorn server** → cloud client → compare → 200 concurrent requests on the real server → Ext. B without the lock → the tuned server returns identical answers in all three input formats → **server down**: cloud client exits with the error, edge still predicts 7 → fallback answers through the cloud when the server is up and through the edge when it is down → Extensions A, C and E | **12 passed** (≈70 s) |
| `test_lab.py` (7 tests) | artifacts and sizes, accuracy, health and infer endpoints, bad input returns HTTP 500, 200 threaded requests with the lock, fallback on an unreachable URL, edge and cloud agree | **7 passed** |
| `test_notebook.py` (5 tests) | the **submitted notebook**: every code cell executed, no errors or tracebacks, every script cell printed output; the report's numbers come from the same notebook run; every figure linked in this report exists | **5 passed** |
| `run_all.sh` | the whole lab from the terminal, as the brief describes, saving every console output to `results/logs/` | all steps exit 0, except R4's cloud client, which is *expected* to exit 1 |

In addition, the notebook was executed from a clean folder with `jupyter nbconvert --execute`, without errors.

## 10. Changes I made to the brief's code, and why

| Where | Change | Reason |
|---|---|---|
| All scripts | save their numbers to `results/*.json` | the notebook tables and charts read them, so no number is copied by hand |
| `build_model.py` | fixed seed 42; `tf.keras.Input` layer; messages name `mnist_model.keras` | reproducibility; Keras 3 style; the brief printed `mnist_model/`, which is not the file actually saved |
| `convert_to_tflite.py` | also saves an FP32 `.tflite` | to separate quantization (3.7×) from the file-format effect (11.4×) |
| `cloud_server.py` | **lock around the shared interpreter**; port from `PORT` env | fixes HTTP 500 under concurrent requests (Ext. B); lets the tests use a free port |
| `cloud_client.py` | catches `requests.exceptions.RequestException` instead of a bare `except:` | a bare `except` also catches Ctrl+C |
| Extension A | loads `mnist_model.keras` | the brief's snippet loads `mnist_model`, which does not exist |
| Endpoint | kept `/infer` | the task list says `/predict`, but the brief's code uses `/infer` |
| New files | `cloud_server_fast.py`, `extension_e_latency.py`, `tests/` | Extension E and the automated testing |

## 11. References

1. Situnayake, D., & Plunkett, J. (2023). *AI at the Edge*. O'Reilly Media. Ch. 1 and 3.
2. Rao, M., et al. (2022). *Edge AI: Convergence of Edge Computing and Artificial Intelligence*. Springer. Ch. 1 and 9.
3. Shi, W., Cao, J., Zhang, Q., Li, Y., & Xu, L. (2016). Edge Computing: Vision and Challenges. *IEEE Internet of Things Journal*, 3(5), 637–646.
4. Howard, A., et al. (2017). MobileNets: Efficient CNNs for Mobile Vision Applications. arXiv:1704.04861.
5. Google. LiteRT (TensorFlow Lite) guide and post-training quantization. https://ai.google.dev/edge/litert
6. FastAPI documentation (async endpoints, thread pool for `def` endpoints). https://fastapi.tiangolo.com/
7. Uvicorn documentation (uvloop, httptools). https://www.uvicorn.org/
8. Edge Impulse documentation — continuous motion recognition. https://docs.edgeimpulse.com/
9. Regulation (EU) 2016/679 (GDPR), Article 25 — Data protection by design and by default.
10. U.S. HIPAA Privacy and Security Rules (45 CFR Parts 160 and 164).
11. Singapore Personal Data Protection Act 2012 (PDPA).
