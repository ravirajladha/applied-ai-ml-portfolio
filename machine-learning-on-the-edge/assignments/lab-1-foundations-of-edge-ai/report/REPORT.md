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

**Submitted with this report:** `Lab1_Edge_vs_Cloud.ipynb`. It is the executed notebook containing all five stages, the extensions and the connectivity test. Every number, table and console output in this report comes from that same notebook run, so the two are consistent.

<!-- pagebreak -->

## 1. Objective and my approach

The lab asks one question: **if the same model runs on the device (edge) or behind a web API (cloud), what does the trip to the server cost?** I answered it by measurement, not from the slides. I trained one small CNN, converted it to TensorFlow Lite, ran it locally as the "edge device", served the *same* `.tflite` file through FastAPI as the "cloud", and measured latency, bandwidth, behaviour when the server is down, and behaviour under concurrent load.

I ran the brief's programs in the given order (Task 1), then did all four extensions (A–D), answered the reflection questions R1–R5 from my own numbers, and did the Edge Impulse magic-wand activity on my phone (Task 2).

### 1.1 My environment

| Item | Value |
|---|---|
| Machine | Laptop, Windows 11 on **ARM64**, 8 CPU cores |
| Runtime | **WSL Ubuntu 24.04 (aarch64)**, Python 3.12.3 |
| Libraries | TensorFlow 2.22.0 (with its built-in TFLite interpreter), FastAPI, uvicorn, requests, httpx, NumPy, pandas, matplotlib |
| Edge device (simulated) | the laptop CPU, running the TFLite interpreter in-process |
| Cloud server (simulated) | FastAPI + uvicorn on `localhost:8000`, same laptop |

**Why WSL:** TensorFlow does not publish a build for Windows on ARM, so `pip install tensorflow` fails in native Windows Python on my laptop. Linux on ARM64 (aarch64) is supported, so I ran the whole lab inside WSL Ubuntu. This does not change the experiment: both the edge and the cloud side run on the same CPU, so the comparison stays fair.

**Important limitation, which I keep in mind throughout:** my "cloud" is on the same machine (localhost), so there is no real internet between client and server. As the brief points out, every cloud latency I measured is therefore a **best case (lower bound)**. A real cloud region would add roughly 20–200 ms of network round-trip time on top of it.

### 1.2 Workspace

I kept the brief's workspace layout. The notebook writes each of these files with `%%writefile` and then runs it, so the exact source code is visible in the notebook.

```
module1-lab/
├── build_model.py            # Step 1: train the MNIST CNN
├── convert_to_tflite.py      # Step 2: convert to TFLite (+ FP32 reference)
├── local_inference.py        # Step 3: edge inference benchmark
├── cloud_server.py           # Step 4a: FastAPI inference server
├── cloud_client.py           # Step 4b: cloud benchmark client
├── compare_results.py        # Step 5: unified side-by-side comparison
├── extension_a_full_int8.py  # Extension A
├── extension_b_concurrent.py # Extension B
├── extension_c_fp32_vs_int8.py # Extension C
├── extension_d_fallback.py   # Extension D
├── run_all.sh                # runs everything in order, saves all console logs
└── tests/test_lab.py         # 7 automated checks (all pass)
```


## 2. Task 1 — Executing the programs and my inference from each output

### 2.1 `build_model.py` — train the model (cloud training phase)

**What it does.** It loads MNIST (60,000 training and 10,000 test images of handwritten digits, 28×28 grey-scale), scales the pixels to 0–1, and builds a very small CNN: `Conv2D(8 filters, 3×3) → MaxPool(2×2) → Flatten → Dense(32) → Dense(10, softmax)`. It trains for 5 epochs with Adam (batch 64, 10 % validation split), evaluates on the test set, and saves the model (`mnist_model.keras`) plus one test image (`test_sample.npy`). All later steps classify that same image, which keeps the comparison fair. I added a fixed random seed (42) so my results can be reproduced.

![build_model.py output](figures/console_01_build_model.png)
*Figure 1 — Console output of `build_model.py`: model summary, 5 training epochs and final test accuracy.*

![training curves](figures/fig01_training_curves.png)
*Figure 2 — Training and validation loss/accuracy per epoch.*

**My inference from the output.**

- The model reached **97.61 % test accuracy** after 5 epochs. Validation accuracy rose every epoch (96.3 → 98.0 %), and validation loss stayed close to training loss, so the model is **not over-fitting**. The brief expected about 98.2 %; my result is slightly lower but reasonable for 8 conv filters and 5 epochs.
- **Parameter count.** The brief says "≈5,900 parameters", but the summary shows **50,618**. I checked this by hand: Conv2D (3·3·1+1)·8 = 80; Dense(32) on 14·14·8 = 1,568 inputs gives 1,568·32+32 = 50,208; Dense(10) gives 32·10+10 = 330; total 50,618. So the summary is correct, and **99.2 % of the weights are in the Flatten→Dense layer**. That is where small CNNs become expensive, and also where quantization helps most. In FP32 this is 50,618 × 4 B ≈ 198 KB of weights.
- Training took only 3–6 s per epoch on a laptop CPU. Training is the one step that does need a "big" machine compared with an edge device, and that is why the lifecycle trains in the cloud and deploys to the edge.

### 2.2 `convert_to_tflite.py` — convert to an edge-deployable format

**What it does.** It loads the Keras model and converts it with `TFLiteConverter` using `Optimize.DEFAULT`, which is **dynamic-range quantization**: weights are stored as INT8 (1 byte instead of 4), while activations stay FP32, so no calibration data is needed. The result is one FlatBuffer file, `model.tflite`, which the small TFLite interpreter can memory-map. I also saved an un-optimised FP32 `.tflite`, so that I could separate the effect of quantization from the effect of the file format.

![convert_to_tflite.py output](figures/console_02_convert_to_tflite.png)
*Figure 3 — Console output of `convert_to_tflite.py`.*

![model sizes](figures/fig02_model_sizes.png)
*Figure 4 — Model file sizes: Keras file vs FP32 TFLite vs INT8-weight TFLite.*

**My inference from the output.**

- The `.keras` file is **622.7 KB** and `model.tflite` is **54.6 KB**, which the script reports as **11.4× compression**.
- When I compared FP32-TFLite (201.2 KB) with INT8-TFLite (54.6 KB), **quantization alone gives 3.7×**. That is close to the theoretical 4× for FP32 → INT8; the small gap is the graph structure and metadata, which are not quantized.
- The rest of the "11.4×" comes from the `.keras` file also storing the **Adam optimizer state** (two moment values for every weight) and the model config. An inference-only device never needs these. So 11.4× is a file-to-file comparison, not something quantization did by itself. I think this distinction matters when quoting compression numbers.
- At 54.6 KB, the model would fit in the flash memory of even a small microcontroller.

### 2.3 `local_inference.py` — benchmark edge inference

**What it does.** It loads `model.tflite` into the TFLite interpreter, allocates all tensors once, runs one untimed warm-up, and then times 100 inferences (`set_tensor` + `invoke`). It reports mean, median, p95 and max latency, plus throughput.

![local_inference.py output](figures/console_03_local_inference.png)
*Figure 5 — Console output of `local_inference.py` (edge).*

**My inference from the output.**

- One inference takes about **0.022 ms (22 µs)**, about **44,500 inferences per second**, and the prediction is **7 with confidence 0.9999**, which is correct.
- **Mean, median and p95 are almost identical** (0.022 / 0.022 / 0.023 ms), so the latency is very predictable. There is no network in the path, and no memory is allocated during inference, because everything was allocated once in `allocate_tensors()`.
- My laptop CPU is far faster than a real edge micro-controller, so on a Cortex-M class device the same model would take milliseconds instead of microseconds. The important point is that it would still involve **no network and send no data**.

### 2.4 `cloud_server.py` + `cloud_client.py` — benchmark cloud inference

**What it does.** `cloud_server.py` wraps the same `model.tflite` in a FastAPI REST service (`POST /infer`; the brief's task list says `/predict`, but its code uses `/infer`, so I kept that). The server loads the model once at start-up and returns the prediction together with its own compute time. `cloud_client.py` sends the test image as JSON 100 times and measures the full round-trip time (RTT). I started the server in the background ("terminal 1") and then ran the client ("terminal 2").

![cloud_client.py output](figures/console_04_cloud_client.png)
*Figure 6 — Console output of `cloud_client.py` (cloud, server running on localhost).*

**My inference from the output.**

- The **server compute is only 0.05 ms**, about the same as the edge, because it is the same model on the same CPU. The **round trip is 1.70 ms**, though, and the client calculates **1.65 ms of it as overhead** (JSON encoding and decoding, HTTP, loopback TCP, FastAPI/pydantic validation). So **about 97 % of the cloud latency is not inference at all**, and this is without any real network.
- Every request carries **5,687 bytes** of JSON. The raw pixels are 784 × 4 B = 3,136 B, but JSON writes every float as decimal text (e.g. `0.3294117748737335`), which makes it about 1.8× bigger. At 30 FPS that is **167 KB/s** for one tiny 28×28 grey-scale stream.
- The prediction is again **7**, so moving the model to a server changed the cost, not the answer.

### 2.5 `compare_results.py` — unified comparison

**What it does.** It runs both benchmarks back to back in one process, on the same image (100 calls each), and prints a side-by-side table with the edge speed-up and bandwidth figures. Because both are measured at the same moment under the same CPU load, I use this as my main comparison.

![compare_results.py output](figures/console_05_compare_results.png)
*Figure 7 — Console output of `compare_results.py`.*

![edge vs cloud latency](figures/fig03_edge_vs_cloud_latency.png)
*Figure 8 — Left: mean latency, with the cloud bar split into server compute and JSON/HTTP overhead. Right: latency of each of the 100 calls (log scale).*

**My inference from the output.**

- **Edge: 0.021 ms mean. Cloud: 1.322 ms mean. The edge is 63.8× faster**, and its throughput is 48,300 vs 757 inferences/s.
- The two distributions **do not overlap at all**: the slowest edge call (0.036 ms) was still faster than the fastest cloud call (0.86 ms). On the log scale they sit about two orders of magnitude apart.
- The cloud distribution is also **wider** (p95 1.636 ms vs mean 1.322 ms), because the HTTP stack, Python's garbage collector and the OS scheduler add jitter. A real-time system has to be designed around this tail, not around the mean.
- Both paths predicted **7**, so the edge result is identical to the cloud result.
- *Note on run-to-run variation:* the standalone client in 2.4 measured 1.70 ms and the comparison script measured 1.32 ms. Over several runs I saw cloud RTT between about 1.3 and 1.9 ms, while edge latency stayed at 0.020–0.022 ms. The conclusion is the same in every run.

<!-- pagebreak -->

## 3. Comparison table

### 3.1 Results table (Section 5 of the brief), from `compare_results.py`

| Measurement Scenario | Value (ms) | Network? | Notes |
|---|---|---|---|
| Local TFLite inference (edge) | **0.021** | No | Pure on-device compute |
| Cloud server compute only | **0.032** | Server | Returned in JSON body |
| Cloud total round-trip (RTT) | **1.322** | Yes (full) | Upload + compute + download |
| Edge advantage (RTT − local) | **1.301** | — | Network overhead quantified |
| Bandwidth per request (bytes) | **5,687 B** | — | Size of JSON payload |

### 3.2 Side-by-side comparison

| Metric | Edge (local TFLite) | Cloud (FastAPI RTT) |
|---|---|---|
| Mean latency (ms) | 0.021 | 1.322 |
| Median latency (ms) | 0.020 | 1.292 |
| p95 latency (ms) | 0.022 | 1.636 |
| Throughput (inferences/s) | 48,300 | 757 |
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
| Edge speedup factor (cloud RTT mean / edge mean) | **63.8×** |
| Bandwidth per request (bytes) | **5,687** |
| Equivalent bandwidth at 30 FPS (KB/s) | **167** |
| Edge prediction matches cloud prediction? | **Yes** (both 7) |

<!-- pagebreak -->

## 4. Analysis by driver

| Driver | What I measured | What it means |
|---|---|---|
| **Latency** | edge 0.021 ms vs cloud 1.322 ms (63.8×); ~98 % of the cloud time is overhead, not compute | even with *zero* network distance the cloud path is two orders of magnitude slower; a real WAN only adds to this |
| **Bandwidth** | edge 0 B vs cloud 5,687 B per image (167 KB/s at 30 FPS) | cost grows with frame size × frame rate × number of devices (see R3) |
| **Privacy** | the cloud request body contains the **raw pixel values** of the image | in the cloud design the raw sensor data leaves the device on every inference; in the edge design it never does (see R2) |
| **Connectivity** | server stopped → cloud client fails, edge keeps working, fallback client answers 10/10 | the cloud design is only as available as the network and the server (see R4, Extension D) |
| **Scalability** (Extension B) | 4 concurrent cameras → requests queue; without a lock, 15 % fail | one shared endpoint becomes a bottleneck; edge compute scales with the number of devices |

## 5. Reflection questions

### R1 — Latency and real-time constraints

The factory line needs one verdict every **100 ms**. In my lab **both** systems meet it: edge 0.021 ms, and cloud 1.32 ms (p95 1.64 ms) on localhost. But my cloud number has **no network distance in it**. The story's real cloud took **350 ms**, and the brief puts production WAN plus queuing at 50–500 ms. My measurements show that the model itself needs only about 0.03 ms, so almost the whole cloud budget is spent on transport. Once a real network is added, the cloud system misses the 100 ms deadline, and its tail latency (p95, spikes) makes it miss unpredictably, which is worse than missing consistently. The edge system has about 4,700× head-room (100 ms / 0.021 ms) and a p95 almost equal to its mean.

For an **autonomous vehicle that needs pedestrian detection in under 10 ms**, my experiment implies that cloud inference is not an option. My localhost "cloud" already spent 1.3 ms, about 13 % of the budget, on overhead alone, with zero distance. A real cellular round trip (typically tens of milliseconds on 4G/5G, with spikes and dead zones) would use up the whole 10 ms before inference even started, and a safety function cannot depend on coverage. Safety-critical perception has to run **on the vehicle**. The cloud can still help with non-real-time work such as map updates, fleet learning and retraining.

### R2 — Privacy and data sovereignty

In my cloud run, every request body contained the **raw pixel values** of the image. Whoever operates the server, the network path or the logs could reconstruct the image. Three applications where this would be unacceptable:

| Application | Raw data that would leave the device | Regulation | How on-device inference removes the exposure |
|---|---|---|---|
| **Smart home security camera / video doorbell** (EU household) | continuous video of residents, visitors and passers-by, including faces | **GDPR Article 25** (data protection by design and by default) and data minimisation | the camera classifies locally (person / package / nothing) and sends only an event label, or nothing. Raw video is never transmitted, so there is no personal data in transit or in a cloud store to protect, breach or transfer across borders. Minimisation is built into the architecture instead of being enforced by policy. |
| **Wearable ECG / fall-detection device for patients** (US hospital or insurer) | continuous ECG waveform and motion data linked to a patient, which is protected health information (PHI) | **HIPAA** (Privacy and Security Rules) | the arrhythmia or fall model runs on the wearable and sends only an alert ("possible AF episode at 14:02"). Raw PHI never goes to a third-party server, which removes a whole class of transmission and storage safeguards and business-associate exposure. |
| **Footfall and demographic analytics in a shopping mall** (Singapore) | CCTV frames of identifiable shoppers | **PDPA** (Singapore Personal Data Protection Act) — consent, purpose limitation, protection obligation | the camera counts people and estimates dwell time on the device and uploads only aggregate counts. Identifiable images never reach the cloud, so there is far less personal data being collected, disclosed or stored. |

**Why "architecturally".** In the cloud design, privacy depends on promises: encryption, access control, retention policies, a vendor contract. In the edge design, the raw data **physically never leaves** the device, so there is nothing in transit to intercept and nothing in the cloud to breach. That is data protection *by design*, the idea in GDPR Art. 25. *My caveat:* edge inference reduces exposure but does not remove every obligation. Data stored on the device and the transmitted labels (e.g. "patient X: fall") can still be personal data, so they still need protecting.

### R3 — Bandwidth economics

My MNIST image needed **5,687 B** of JSON (about 6 KB, as the brief says). For the smart-city scenario (500 cameras, 1080p at 25 FPS, 50 KB per frame after H.264):

| | Per camera | All 500 cameras | Per day |
|---|---|---|---|
| **Cloud inference** (send every frame) | 25 × 50 KB = 1.25 MB/s = **10 Mbit/s** | 500 × 1.25 MB/s = **625 MB/s ≈ 5.0 Gbit/s** | ≈ **54 TB** |
| **Edge inference** (send a 1-byte label per frame) | 25 B/s = 200 bit/s | 12.5 KB/s = **100 kbit/s** | ≈ **1.08 GB** |

**Edge AI reduces the uplink by 50,000×, which saves 99.998 % of the bandwidth.**

*Implications.* The cloud design needs a sustained **5 Gbit/s** uplink from the city to the data centre: dedicated fibre or many leased lines, aggregation switches, and enough cloud GPU capacity to decode and infer on 12,500 frames per second. It also produces about 54 TB/day of video to store or discard, and every link is a single point of failure. The edge design's 100 kbit/s for the whole city fits on cheap 4G/NB-IoT modems or even LoRa, so cameras can go where there is no fibre. The cost moves from recurring OPEX (bandwidth, cloud GPU hours, storage) to a one-time CAPEX for slightly smarter cameras, plus the work of managing and updating models on 500 devices.

**One assumption I noted:** treating every frame as a 50 KB keyframe is pessimistic, because real H.264 sends much smaller inter-frames between keyframes. Real cloud bandwidth would be lower, but still in the Gbit/s range, and the difference of several orders of magnitude holds.

### R4 — Connectivity and resilience

I stopped the server and re-ran both programs (notebook section 7):

![cloud client with server down](figures/console_11_cloud_client.png)
*Figure 9 — `cloud_client.py` with the server stopped: `ConnectionError`, no prediction.*

![local inference with server down](figures/console_12_local_inference.png)
*Figure 10 — `local_inference.py` with the server stopped: works exactly as before.*

**What this shows.** The cloud system has **no degraded mode**: when the server or the network is unavailable, it produces no answer at all. Its availability is roughly the product of the device's, the network's and the server's availability, so it is always lower than any one of them. The edge system depends only on the device itself. For anything that must keep working, a design that depends on the network has to plan for those failures explicitly (timeouts, retries, a local fallback, as in my Extension D), or simply run on the device.

Three operational environments where offline operation is non-negotiable, besides an ordinary outage:

1. **Underground mines and tunnels.** There is no reliable radio coverage, yet gas detection, collision avoidance for vehicles and worker-safety vision must work every second.
2. **Aircraft in flight and ships at sea.** Connectivity is intermittent, slow or very expensive (satellite), but engine-health monitoring and on-board vision or sensing systems cannot wait for a link.
3. **Disaster response and remote field sites** (earthquake zones, oil rigs, agricultural fields, military operations). Networks are destroyed, jammed or never existed, which is exactly when drones, sensors and medical devices are most needed.

### R5 — Edge–Cloud continuum

I applied Module 1's decision framework by asking five questions for each case: (1) how fast must the answer be, (2) how much raw data is produced, (3) how sensitive is the data, (4) can we rely on connectivity, and (5) how much compute or context does the model need?

| Scenario | Recommended tier | Primary decision driver | My reasoning |
|---|---|---|---|
| **(a) Always-on keyword spotting on a smart speaker** | **Edge** | **Privacy** (latency and bandwidth also favour edge) | The microphone listens all the time. Streaming every second of household audio to the cloud would be a privacy failure and a large waste of bandwidth. A tiny on-device model only has to detect the wake word, and only the request spoken *after* it goes to the cloud for full speech recognition. This is a hybrid design whose always-on part is edge. |
| **(b) Monthly batch analysis of patient outcome records** | **Cloud** | **Latency is not a constraint**, which removes the main reason for edge | There is no real-time requirement. The job needs a lot of compute and the full dataset across hospitals, which fits the cloud. Privacy is handled by a HIPAA-compliant cloud setup (encryption, access control, a business-associate agreement), not by moving to the edge. |
| **(c) Industrial robot arm collision avoidance** | **Edge** | **Latency** (with connectivity close behind) | It needs millisecond, deterministic reaction times, and safety cannot depend on a network. My measurements showed that even a localhost round trip adds jitter, so the model has to run on the robot controller or next to it. |
| **(d) Real-time credit-card fraud detection at a payment terminal** | **Fog / cloud** (payment-network data centre), with an edge rule-based fallback | **Latency** (the score must arrive within the authorisation window, a few hundred ms) | Good fraud detection needs **global context** (the card's history at other merchants, velocity across countries) that a single terminal does not have. A regional (fog) or cloud scoring service can return a score within the authorisation time. The terminal keeps simple offline rules (floor limits) for when the link is down, so connectivity is the secondary driver. |

<!-- pagebreak -->

## 6. Extensions

### 6.1 Extension A — full integer quantization (INT8 weights *and* activations)

I calibrated the converter with 200 training images (a representative dataset) and set the input and output types to `uint8`. My runner quantizes the image before inference (`q = x / scale + zero_point`) and de-quantizes the scores afterwards.

![extension A output](figures/console_06_extension_a_full_int8.png)
*Figure 11 — Dynamic-range vs full-INT8 model.*

| Model | Size (KB) | Mean latency (ms) | Accuracy (first 1,000 test images) | Input type |
|---|---|---|---|---|
| Dynamic-range (`model.tflite`) | 54.6 | 0.0238 | 97.80 % | float32 |
| Full INT8 (`model_int8.tflite`) | 54.9 | **0.0117** | **97.90 %** | uint8 |

**Observation.** Full INT8 is **not smaller**. The weights were already INT8, and activations are computed at run time, so they take no file space (the extra 0.3 KB is the quantization parameters). It is about **2× faster**, though, because all the arithmetic is now integer: dynamic-range models have to convert weights back to float on every call. Accuracy did not drop (+0.1 pp on 1,000 images, which is within noise). Full INT8 is also the format that integer-only hardware (microcontrollers, Coral Edge TPU, most NPUs) requires.

### 6.2 Extension B — concurrent cloud requests, and a bug I found

I used `asyncio` + `httpx` to simulate **4 cameras** sending requests at the same time (50 requests each), and compared this with **1 camera** sending the same 200 requests one after another.

**While doing this I found a real bug in the brief's server.** With 4 concurrent cameras, many requests came back as **HTTP 500**: *"There is at least 1 reference to internal data in the interpreter in the form of a numpy array or slice…"*. The cause is that FastAPI runs a normal `def` endpoint in a **thread pool**, so several requests used the **single shared TFLite interpreter** at the same time, and the interpreter is **not thread-safe**. I fixed it with a `threading.Lock` around the inference call (one request uses the interpreter at a time). I kept the original behaviour available (`INFER_LOCK=0`) so that I could measure both.

![extension B nolock](figures/console_08_extension_b_concurrent_nolock.png)
*Figure 12 — Brief's original server: 30 of 200 concurrent requests failed.*

![extension B chart](figures/fig05_extension_b_concurrency.png)
*Figure 13 — Left: per-request latency with the fixed server. Right: failed requests for both servers.*

| Server | Load | OK / total | Mean (ms) | p95 (ms) | Successful requests/s |
|---|---|---|---|---|---|
| Brief's server (no lock) | 1 camera | 200/200 | 2.07 | 3.12 | 484 |
| Brief's server (no lock) | 4 cameras | **170/200 (15 % failed)** | 7.21 | 12.17 | 437 |
| Fixed server (lock) | 1 camera | 200/200 | 2.49 | 6.24 | 401 |
| Fixed server (lock) | 4 cameras | **200/200** | 5.90 | 7.68 | 670 |

**Observation.** With the fix, every request succeeds, but **each camera now waits about 2.4× longer** (2.49 → 5.90 ms mean) because the requests queue for the one interpreter. Total throughput rises only **1.7×** instead of the 4× that four independent devices would give. Across my runs, 15–19 % of concurrent requests failed on the unfixed server. This is the scalability limit of cloud AI in miniature: a shared endpoint either breaks under concurrency or makes everybody wait, and scaling it means more server replicas, which cost money. With edge AI, every camera brings its own compute, so capacity grows with the number of devices automatically.

### 6.3 Extension C — FP32 vs INT8 on the full 10,000-image test set

![extension C chart](figures/fig04_extension_c_fp32_vs_int8.png)
*Figure 14 — Top-1 accuracy, mean latency and file size for FP32, INT8 dynamic-range and full-INT8 models.*

| Model | Top-1 accuracy (10k) | Mean latency (ms) | Size (KB) |
|---|---|---|---|
| FP32 (no optimisation) | 97.61 % | 0.0229 | 201.2 |
| INT8 dynamic-range | 97.61 % | 0.0199 | 54.6 |
| INT8 full-integer | 97.63 % | 0.0114 | 54.9 |

**Observation.** On all 10,000 images, quantization cost **no accuracy**: dynamic-range matches FP32 exactly, and full INT8 is within 0.02 pp. The INT8 models are **3.7× smaller**, and full INT8 is about **2× faster** than FP32. For this task quantization is a free improvement.

**At what accuracy threshold would INT8 become unacceptable?** I would not use one fixed number; the threshold comes from the application. For a digit reader or keyword spotting, a 1–2 pp drop would be acceptable in exchange for 4× less memory. For a safety or medical system (pedestrian detection, arrhythmia detection), I would accept **no measurable drop in recall on the critical class**, because the cost of a missed detection is much higher than the saving in memory. That means checking per-class recall and false-negative rate on a representative test set before deploying an INT8 model, not only overall accuracy. If INT8 fails that check, quantization-aware training or keeping sensitive layers in higher precision are the next steps.

### 6.4 Extension D — retry with local fallback (graceful degradation)

My client tries the cloud first (2 attempts, 0.5 s timeout each). If both fail, it runs the same `model.tflite` locally and logs the decision.

![extension D server down](figures/console_13_extension_d_fallback_server_down.png)
*Figure 15 — Fallback client with the server stopped: each request logs two failed cloud attempts, then falls back to the edge.*

| Scenario | Requests | Answered by cloud | Answered by edge fallback | Prediction | Mean latency |
|---|---|---|---|---|---|
| Server up | 10 | 10 | 0 | 7 | 4.69 ms |
| Server down | 10 | 0 | **10** | 7 | 1.26 ms |

**Observation.** With the server down, **no request was lost**: all 10 were answered locally with the same prediction, and each fallback was logged. Here the connection was refused immediately, so the fallback was fast. If the server *hangs* instead, the worst case is timeout × retries (2 × 0.5 s = 1 s), so for real-time use the timeout must be short, or the device should run the local model by default and use the cloud only as an optional second opinion.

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
*Figure 16 — Edge Impulse project created.*

![devices](screenshots/task2/T2-02-devices.png)
*Figure 17 — My phone connected as a data-collection device.*

![data acquisition](screenshots/task2/T2-04-data-acquisition.png)
*Figure 18 — Data acquisition: 80 samples across 4 classes, with train/test split.*

![idle](screenshots/task2/T2-05a-idle.png)
*Figure 19a — Raw accelerometer sample: `idle`.*

![up-down](screenshots/task2/T2-05b-up-down.png)
*Figure 19b — Raw accelerometer sample: `up-down`.*

![left-right](screenshots/task2/T2-05c-left-right.png)
*Figure 19c — Raw accelerometer sample: `left-right`.*

![circle](screenshots/task2/T2-05d-circle.png)
*Figure 19d — Raw accelerometer sample: `circle`.*

**What the raw data shows.** `idle` is almost flat on all three axes, apart from gravity on one axis. `up-down` and `left-right` each oscillate strongly on a *different* axis. `circle` shows two axes oscillating together, about a quarter-cycle (90°) apart. ✏️ *Check this against your own plots and adjust the axis names if needed.*

### 7.2 Impulse design and feature extraction

The impulse uses a **2000 ms window with an 80 ms stride**, a **Spectral Analysis** processing block (frequency-domain features per axis), and a **Classification** (neural network) learning block.

![impulse](screenshots/task2/T2-07-impulse.png)
*Figure 20 — Impulse design.*

![spectral](screenshots/task2/T2-08-spectral.png)
*Figure 21 — Spectral Analysis parameters and generated features.*

![feature explorer](screenshots/task2/T2-09-feature-explorer.png)
*Figure 22 — Feature explorer: each class forms its own cluster.*

**Why spectral features.** A gesture is a repeated motion, so *how fast* and *on which axis* the phone oscillates separates the classes better than the raw samples do. The spectral block turns each 2 s window into a small, fixed-size feature vector (power in frequency bands per axis), so the network can stay tiny. In the feature explorer, ✏️ *(describe: e.g. "idle sits apart from all moving classes; up-down and left-right are separated along different axes; circle lies between them")*.

### 7.3 Training the neural network

The classifier trained for ✏️ 30 cycles (learning rate 0.0005).

![training int8](screenshots/task2/T2-10-training-int8.png)
*Figure 23 — Training result (quantized int8): accuracy, loss, confusion matrix and on-device performance estimate.*

![training float32](screenshots/task2/T2-11-training-float32.png)
*Figure 24 — Training result (float32) for comparison.*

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

I downloaded the **TensorFlow Lite (int8 quantized)** model from the project Dashboard and opened it at netron.app.

![download](screenshots/task2/T2-12-download-tflite.png)
*Figure 25 — Downloading the TFLite model from the Dashboard.*

![netron graph](screenshots/task2/T2-13-netron-graph.png)
*Figure 26 — Model graph in Netron.*

![netron input](screenshots/task2/T2-14-netron-input.png)
*Figure 27 — Input tensor properties (shape, int8 type, quantization scale and zero-point).*

![netron fc](screenshots/task2/T2-15-netron-fc.png)
*Figure 28 — A FullyConnected layer with int8 weights.*

**What Netron shows.** The network is a short chain of **FullyConnected** layers ending in **Softmax**. Its input is **not the raw accelerometer signal** but the spectral feature vector (shape ✏️ `[1, N]`); the DSP block runs before the model and is not part of the `.tflite`. All weights are **int8**, and each tensor carries a scale and zero-point, the same dynamic-range idea I measured in Task 1, Step 2. The whole model is only ✏️ KB, small enough for a microcontroller.

### 7.5 Testing and inference in the cloud

![model testing](screenshots/task2/T2-16-model-testing.png)
*Figure 29 — Model testing on the held-out test set (run in the Edge Impulse cloud).*

![live classification](screenshots/task2/T2-17-live-classification.png)
*Figure 30 — Live classification: a new gesture recorded on the phone and classified in the cloud.*

In *Live classification* the phone **uploads the raw sensor data** to Edge Impulse, the cloud runs the DSP block and the model, and the result comes back. This is the cloud path from Task 1, with my gestures in place of an MNIST digit. ✏️ *(test accuracy and which gestures, if any, were misclassified)*

### 7.6 Inference locally on the mobile phone

I deployed the model to my phone (*Deployment → Mobile phone*, QR code). The browser downloads the model compiled to WebAssembly and runs **classification on the phone itself**, continuously, one window at a time.

![phone idle](screenshots/task2/T2-18-phone-idle.png)
*Figure 31 — On-phone inference: idle.*

![phone up-down](screenshots/task2/T2-19-phone-up-down.png)
*Figure 32 — On-phone inference: up-down.*

![phone left-right](screenshots/task2/T2-20-phone-left-right.png)
*Figure 33 — On-phone inference: left-right.*

![phone circle](screenshots/task2/T2-21-phone-circle.png)
*Figure 34 — On-phone inference: circle.*

![phone airplane](screenshots/task2/T2-22-phone-airplane.png)
*Figure 35 — Still classifying with the phone in airplane mode.*

**Cloud vs on-phone.** Locally, the prediction updates continuously as I move the phone, with no upload, and it **keeps working in airplane mode**. That is the same result as my R4 experiment in Task 1: the edge model does not depend on the network, and no raw motion data leaves the phone. ✏️ *(add anything you noticed, e.g. which gesture was hardest to recognise, or how it behaved during transitions between gestures)*

<!-- pagebreak -->

## 8. Observations and conclusions

1. **Latency.** With the same model on the same CPU, edge inference took **0.021 ms** and the cloud round trip **1.322 ms**, a **63.8×** speed-up, even though my "cloud" was on localhost. About 98 % of the cloud time was overhead (serialisation, HTTP, framework), not inference. A real network would add tens to hundreds of milliseconds more, which decides real-time cases such as the 100 ms factory line and the 10 ms vehicle (R1).
2. **Predictability.** Edge latency was almost constant (p95 ≈ mean). Cloud latency had a wider tail, and real-time guarantees are written against the tail.
3. **Bandwidth.** The edge sends nothing; the cloud sent **5,687 B per 28×28 image** (167 KB/s at 30 FPS). For 500 HD cameras the difference is about **5 Gbit/s vs 100 kbit/s** (50,000×) (R3).
4. **Privacy.** The cloud request contained the raw image. Edge inference keeps raw data on the device by design, which is the core idea of GDPR Art. 25 and greatly reduces HIPAA and PDPA exposure (R2).
5. **Availability.** With the server stopped, the cloud client produced nothing, while the edge program and my fallback client (Extension D) answered every request (R4).
6. **Optimisation.** TFLite with INT8 weights made the model **3.7× smaller with no loss of accuracy** on 10,000 images, and full INT8 made it about **2× faster** (Extensions A and C). The brief's "11×" compression is mostly from dropping the optimizer state stored in the `.keras` file, not from quantization alone.
7. **Scalability, and a bug.** One shared cloud endpoint did not scale to 4 concurrent cameras. The brief's server even returned **HTTP 500 for 15–19 % of concurrent requests** because the TFLite interpreter is not thread-safe. My fix (a lock) made it correct, but each camera then waited about 2.4× longer (Extension B).
8. **Task 2** reproduced the same edge-vs-cloud picture on real hardware, my phone: the gesture model ran locally, without network, from a few-KB int8 `.tflite` file.

**Overall conclusion.** My measurements support the Module 1 argument for Edge AI with concrete numbers: for real-time, private or offline inference, running the model on the device wins on every driver I measured. The cloud remains the right place for training, for heavy models that do not fit on a device, and for batch analytics that need global data, such as R5(b) and R5(d). In practice the answer is a **continuum**: train in the cloud, infer at the edge, and use the fog or cloud where global context matters more than milliseconds.

## 9. Changes I made to the brief's code, and why

| Where | Change | Reason |
|---|---|---|
| All scripts | save their numbers to `results/*.json` | the notebook tables and charts read them, so no number is copied by hand |
| `build_model.py` | fixed seed 42; `tf.keras.Input` layer; messages name `mnist_model.keras` | reproducibility; Keras 3 style; the brief printed `mnist_model/`, which is not the file actually saved |
| `convert_to_tflite.py` | also saves an FP32 `.tflite` | to separate quantization (3.7×) from the file-format effect (11.4×) |
| `cloud_server.py` | **lock around the shared interpreter** | fixes HTTP 500 under concurrent requests (Extension B) |
| `cloud_client.py` | catch `requests.exceptions.RequestException` instead of a bare `except:` | a bare `except` also catches Ctrl+C |
| Extension A | loads `mnist_model.keras` | the brief's snippet loads `mnist_model`, which does not exist |
| Endpoint | kept `/infer` | the task list says `/predict`, but the brief's code uses `/infer` |

I also wrote 7 automated tests (`tests/test_lab.py`: artifacts, accuracy, health and infer endpoints, bad input, 200 concurrent requests with the lock, fallback, edge/cloud agreement). All of them pass.

## 10. References

1. Situnayake, D., & Plunkett, J. (2023). *AI at the Edge*. O'Reilly Media. Ch. 1 and 3.
2. Rao, M., et al. (2022). *Edge AI: Convergence of Edge Computing and Artificial Intelligence*. Springer. Ch. 1 and 9.
3. Shi, W., Cao, J., Zhang, Q., Li, Y., & Xu, L. (2016). Edge Computing: Vision and Challenges. *IEEE Internet of Things Journal*, 3(5), 637–646.
4. Howard, A., et al. (2017). MobileNets: Efficient CNNs for Mobile Vision Applications. arXiv:1704.04861.
5. Google. TensorFlow Lite (LiteRT) guide and post-training quantization documentation. https://ai.google.dev/edge/litert
6. FastAPI documentation. https://fastapi.tiangolo.com/
7. Edge Impulse documentation — continuous motion recognition tutorial. https://docs.edgeimpulse.com/
8. Regulation (EU) 2016/679 (GDPR), Article 25 — Data protection by design and by default.
9. U.S. HIPAA Privacy and Security Rules (45 CFR Parts 160 and 164).
10. Singapore Personal Data Protection Act 2012 (PDPA).
