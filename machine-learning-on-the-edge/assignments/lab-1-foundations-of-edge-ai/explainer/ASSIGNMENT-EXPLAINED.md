# Lab 1 — Explained from scratch
## Machine Learning on Edge (AIML ZG535) · Lab Experiment 1 — for someone who missed the webinar

<div class="warn" markdown="1">
**Read this first.** This document is for *you*, not for submission. It explains what the assignment asks, every idea behind it in plain words, what each program does, what your results mean, and what Task 2 (the phone part) involves. At the end there are likely viva questions with answers, and a glossary. The submission files are `report/REPORT.pdf` and `notebook/Lab1_Edge_vs_Cloud.ipynb`.
</div>

### Contents

1. The assignment on one page
2. The big idea: why "Edge AI" exists
3. The concepts you need (from zero)
4. Task 1, program by program, with your results
5. The extensions (A–E) in plain words
6. The reflection questions R1–R5: what they ask
7. Task 2 (Edge Impulse "magic wand") explained
8. What is done and what you still have to do
9. Likely viva / exam questions, with answers
10. Glossary

<!-- pagebreak -->

## 1. The assignment on one page

**One sentence:** take one small AI model and run it two ways, **on the device itself** ("edge") and **on a server you call over the internet** ("cloud"), then *measure* what the trip to the server costs.

**You submit two files** on eLearn, within 2 weeks of the session:

| File | What it is | Status |
|---|---|---|
| **PDF report** | the write-up in the brief's template: method, tables, screenshots, analysis, answers | ✅ ready (`report/REPORT.pdf`). Name/BITS ID and Task 2 still to add |
| **Jupyter notebook (.ipynb)** | all the code, run, with outputs and charts | ✅ ready (`notebook/Lab1_Edge_vs_Cloud.ipynb`) |

**The two tasks:**

| Task | What you do | Who does it |
|---|---|---|
| **Task 1 — Edge vs Cloud on a laptop** | run 6 Python programs the brief gives (train → convert → run locally → run as a web service → compare), and explain each output | ✅ **done**: run, measured, written up |
| **Task 2 — Edge Impulse "magic wand"** | record phone-motion gestures, train a tiny model on a website, look at it in Netron, test it in the cloud and on the phone | ⏳ **you**: needs your phone and an Edge Impulse login |

The brief also has **5 reflection questions (R1–R5)** and **4 optional extensions (A–D)**. All of them are answered and done, plus one extra extension (E) on reducing latency.

<!-- pagebreak -->

## 2. The big idea: why "Edge AI" exists

The brief opens with a story. A **factory camera** checks every part on a conveyor belt for defects. The belt delivers **one part every 100 ms** (600 per minute).

<div class="flow">
<div class="c"><b>Day 1 — Cloud</b>camera → send image over the internet → GPU server 800 km away → answer back<br><b>350 ms per part</b></div>
<div class="arrow">vs</div>
<div><b>Day 2 — Edge</b>the same model, shrunk, running <i>inside the camera</i><br><b>8 ms per part</b></div>
</div>

With the cloud, the answer arrives after the part has already gone past, so defects slip through. With the model in the camera, it keeps up easily. **That is Edge AI: run the AI where the data is created, instead of sending the data away.**

There are four reasons ("drivers") to do this, and the lab measures each one:

| Driver | Plain meaning | How the lab measures it |
|---|---|---|
| **Latency** | how long until you get the answer | time per inference, on the device vs over HTTP |
| **Bandwidth** | how much data you must send | bytes per request to the server |
| **Privacy** | does sensitive raw data leave the device? | what is inside the request (raw pixels!) |
| **Connectivity** | does it still work without a network? | switch the server off and see what still works |

**Edge vs Fog vs Cloud.** These are three places a model can run, from nearest to farthest:

<div class="flow">
<div><b>Edge</b>on the device itself (camera, phone, sensor, car)</div>
<div class="arrow">→</div>
<div class="g"><b>Fog</b>a nearby box (factory server, cell tower, regional data centre)</div>
<div class="arrow">→</div>
<div class="c"><b>Cloud</b>a big remote data centre (AWS, Azure, GCP)</div>
</div>

The usual pattern is **train in the cloud, run (infer) at the edge**. Training needs lots of compute once; running needs to be fast, private and always available.

<!-- pagebreak -->

## 3. The concepts you need (from zero)

### 3.1 Model, training, inference
- A **model** is a function with many adjustable numbers (**parameters** or **weights**). Here it takes an image and outputs 10 probabilities, one per digit 0–9.
- **Training** means showing the model thousands of labelled examples and adjusting the weights until it gets them right. It is slow and needs a strong machine, and it is done once.
- **Inference** means using the trained model on a new input to get an answer. It is fast, and it is done millions of times. **This lab is all about where inference happens.**

### 3.2 MNIST and the CNN
- **MNIST** is a classic dataset of 70,000 small (28×28 pixel) grey images of handwritten digits. 60,000 are used for training and 10,000 for testing.
- A **CNN (Convolutional Neural Network)** is a model type for images. Its first layer slides small 3×3 "filters" over the image to detect strokes and edges. Then the image is shrunk (**MaxPool**), flattened into a list of numbers, and passed through ordinary "dense" layers that decide which digit it is.
- The lab's CNN is **tiny on purpose** (8 filters), so it fits a small device. It has **50,618 parameters** (the brief says about 5,900, which is wrong; the report shows the calculation).
- **Accuracy** is the percentage of test images classified correctly. Yours is **97.61 %**.

### 3.3 TensorFlow Lite (TFLite) and conversion
- **TensorFlow** is Google's library for building and training models. It is huge and made for big machines.
- **TensorFlow Lite** (now also called **LiteRT**) is the small version for phones and microcontrollers. You **convert** the trained model into one compact file, `model.tflite` (a "FlatBuffer"), which a small program called the **interpreter** can run with very little memory.
- The converter also tidies the model: it merges layers (**operator fusion**) and pre-computes fixed parts (**constant folding**).

### 3.4 Quantization: FP32 → INT8

Normally every weight is stored as a 32-bit decimal number (**FP32**, 4 bytes). **Quantization** stores it as an 8-bit integer (**INT8**, 1 byte) plus a scale factor:

<div class="flow">
<div><b>FP32 weight</b>0.4231 (4 bytes)</div>
<div class="arrow">→</div>
<div class="g"><b>INT8 weight</b>store 54 and the scale 0.0078 (1 byte)<br>54 × 0.0078 ≈ 0.42</div>
</div>

The model becomes **about 4× smaller** and often faster, usually with almost no loss of accuracy. There are two kinds:

| Kind | What becomes INT8 | Needs sample data? | In the lab |
|---|---|---|---|
| **Dynamic-range** | weights only; the maths still runs in float | no | Step 2 (`model.tflite`) |
| **Full integer** | weights **and** the intermediate values (activations) | yes, ~200 sample images for "calibration" | Extension A (`model_int8.tflite`) |

### 3.5 Measuring latency: mean, median, p95, throughput
You time the same thing 100 times and summarise:

- **Mean**: the average. **Median**: the middle value, which ignores a few odd slow runs.
- **p95 (95th percentile)**: 95 % of runs were at least this fast. Real-time systems are designed around p95 (the slow tail), not the average, because one late answer can mean a missed defect.
- **Throughput**: how many inferences per second (= 1000 / mean in ms).
- **Warm-up**: the first run is always slower (caches are cold), so it is not counted.

### 3.6 The "cloud" part: API, FastAPI, JSON, round trip
- An **API** here is a web address you send data to and get an answer back from. **REST** means it uses normal web requests (`POST /infer`).
- **FastAPI** is a Python library for writing such a server. **uvicorn** is the program that actually runs it.
- **JSON** is the text format the image is sent in: `{"data": [0.0, 0.33, ...784 numbers]}`. Text is bulky: the 784 pixels become **5,687 bytes**.
- The **round-trip time (RTT)** is everything the client waits for: turning the image into JSON, sending it, the server's work, and the reply.
- **localhost**: in the lab the "cloud" server runs **on your own laptop**, so there is no real internet delay. Every cloud number is therefore the *best case*; a real cloud would add 20–200 ms more. **Remember this; examiners like it.**

<!-- pagebreak -->

## 4. Task 1, program by program, with your results

The brief gives 6 programs. Run in this order, they form a pipeline:

<div class="flow">
<div><b>1 Build</b>train the CNN</div><div class="arrow">→</div>
<div><b>2 Convert</b>to TFLite + INT8</div><div class="arrow">→</div>
<div><b>3 Edge</b>run it locally</div><div class="arrow">→</div>
<div class="c"><b>4 Cloud</b>same model behind a web API</div><div class="arrow">→</div>
<div class="g"><b>5 Compare</b>side by side</div>
</div>

### Step 1 — `build_model.py` (training)

- **Does:** downloads MNIST, builds the tiny CNN, trains it for 5 rounds (**epochs**), tests it, and saves `mnist_model.keras` plus one test image (`test_sample.npy`, a handwritten **7**) that every later step uses.
- **Your result:** **97.61 %** test accuracy. Training and validation curves move together, which means **no over-fitting** (the model didn't just memorise the training data).
- **Takeaway:** training is the "cloud" part of the lifecycle. It is done once, on a strong machine.

### Step 2 — `convert_to_tflite.py` (shrinking for the device)

- **Does:** converts the model to `model.tflite` with dynamic-range INT8 quantization.
- **Your result:** `.keras` **622.7 KB** → `.tflite` **54.6 KB**, which the script prints as **"11.4× compression"**.
- **The subtle point (good for a viva):** quantization alone gives only **3.7×** (an FP32 `.tflite` is 201 KB). The rest of the 11.4× is because the `.keras` file also stores the **optimizer's memory** from training, which inference never needs.

![model sizes](../report/figures/fig02_model_sizes.png)
*Model file sizes.*

### Step 3 — `local_inference.py` (the edge)

- **Does:** loads `model.tflite` into the TFLite interpreter on your laptop (which plays the "device"), and times 100 predictions of the test image.
- **Your result:** **0.021 ms per prediction** (21 microseconds, about 48,000 per second). It predicts **7** with 99.99 % confidence, and the time is almost identical every run (p95 ≈ mean).
- **Takeaway:** no network, no data sent, and very stable timing.

### Step 4 — `cloud_server.py` + `cloud_client.py` (the cloud)

- **Does:** `cloud_server.py` puts the *same* model behind a web API, like a cloud service. `cloud_client.py` sends the image 100 times as JSON and times the round trip. You need **two terminals**: the server runs in one and the client in the other.
- **Your result:** the server's own work takes only **~0.03 ms** (same model, same CPU), but the round trip takes **~1.0 ms**. So **~97 % of the cloud time is overhead** (packing JSON, HTTP, unpacking), not AI. Each request sends **5,687 bytes** of raw pixels.
- **Takeaway:** even with *zero* distance (localhost), going through a server costs far more than the AI itself.

### Step 5 — `compare_results.py` (side by side)

- **Does:** runs both benchmarks back to back and prints one table.

| | Edge | Cloud |
|---|---|---|
| Mean latency | **0.021 ms** | **1.089 ms** |
| p95 latency | 0.023 ms | 1.419 ms |
| Throughput | 48,489 / s | 919 / s |
| Data sent per image | **0 bytes** | **5,687 bytes** |
| Needs network | No | Yes |
| Prediction | 7 | 7 |

**→ The edge is 52.8× faster**, sends nothing, and gives the same answer.

![edge vs cloud](../report/figures/fig03_edge_vs_cloud_latency.png)
*Left: the cloud bar is almost all overhead (light part). Right: the edge and cloud timings don't even overlap.*

**And the server-down test (R4):** with the server stopped, the cloud client just prints an **error** and gives no answer at all, while the edge program works exactly as before.

<!-- pagebreak -->

## 5. The extensions (A–E) in plain words

| Ext. | Question | What you found |
|---|---|---|
| **A** | What if *everything* is INT8 (full integer quantization)? | Same size (the weights were already INT8), about **2× faster**, no accuracy loss. This is the format small chips need. |
| **B** | What if 4 cameras call the one server at the same time? | **Found a bug in the brief's server:** ~15 % of requests failed (HTTP 500), because the server shares one model object between threads unsafely. Fixed with a lock, but then each camera waits about 3× longer. The lesson: **a shared cloud endpoint doesn't scale for free; every edge device brings its own compute.** |
| **C** | Does INT8 hurt accuracy? (tested on all 10,000 images) | **No.** FP32 97.61 %, INT8 97.61 %, full INT8 97.63 %, and 3.7× smaller. |
| **D** | Can the client survive the server going down? | Yes, with **"retry, then fall back to the local model"**: with the server off, 10/10 requests were still answered, locally. |
| **E** *(extra)* | How much can the cloud latency be reduced? | Reusing the connection, a faster web stack, an async endpoint and sending raw bytes cut the cloud round trip **1.22 → 0.56 ms** and the data **5,687 → 784 bytes**. Even then **the edge (0.012 ms) is still 47× faster**, because you can't optimise away the trip itself. Also found: more CPU threads made the tiny model *slower*. |

## 6. The reflection questions R1–R5: what they ask

All five are answered in the report (Section 5). Here is what each one is getting at:

| Q | Asks | Core of the answer |
|---|---|---|
| **R1** Latency | Which system meets the 100 ms factory deadline, and what about a car that needs < 10 ms? | On localhost both meet 100 ms, but a real cloud (350 ms in the story) doesn't. For a car, any network trip uses up the 10 ms, so safety AI must run **in the car**. |
| **R2** Privacy | Name 3 applications where sending raw data is a privacy risk, with the law. | Home camera → **GDPR Art. 25** (privacy by design); wearable ECG → **HIPAA** (US health data); shopping-mall CCTV → **PDPA** (Singapore). Edge = raw data never leaves the device. |
| **R3** Bandwidth | 500 HD cameras at 25 fps, 50 KB per frame: how much uplink if everything goes to the cloud? | **≈ 5 Gbit/s** (625 MB/s, 54 TB/day) vs **100 kbit/s** if each camera sends just a 1-byte label: **50,000× less**. |
| **R4** Connectivity | Stop the server: what fails, and where must AI work offline? | The cloud client fails; the edge works. Offline-critical: mines/tunnels, aircraft/ships, disaster zones. |
| **R5** Continuum | Pick Edge / Fog / Cloud for 4 cases. | Smart-speaker wake word → **Edge** (privacy); monthly patient analytics → **Cloud** (no latency need); robot-arm collision → **Edge** (latency); card fraud at a terminal → **Fog/Cloud** (needs global history), with an offline fallback. |

<!-- pagebreak -->

## 7. Task 2 (Edge Impulse "magic wand") explained

### What it is
**Edge Impulse** is a website for building tiny AI models for devices without much coding. The **"magic wand"** exercise turns your **phone into a gesture sensor**: its **accelerometer** (the motion sensor that knows which way the phone is tilted and moving, on 3 axes x/y/z) records how you move it, and a tiny model learns to recognise 4 gestures:

| Class | Gesture |
|---|---|
| `idle` | hold still |
| `up-down` | wave up and down |
| `left-right` | wave left and right |
| `circle` | draw circles |

It is the same idea as Task 1 (train → shrink → run on device vs cloud), but with **your own data and a real device**.

### The pipeline in Edge Impulse

<div class="flow">
<div><b>1 Collect</b>phone records 2-s motion clips, 20 per gesture</div><div class="arrow">→</div>
<div><b>2 Features</b>"Spectral Analysis" turns each clip into frequency numbers</div><div class="arrow">→</div>
<div><b>3 Train</b>small neural network learns the 4 classes</div><div class="arrow">→</div>
<div class="g"><b>4 Inspect</b>download <code>.tflite</code>, open in Netron</div><div class="arrow">→</div>
<div class="c"><b>5 Test</b>in the cloud, and live on the phone</div>
</div>

- **Window (2000 ms) and stride (80 ms):** the model looks at 2-second slices of motion, sliding forward 80 ms at a time.
- **Spectral Analysis (the DSP block):** a gesture is a *repeating* motion, so it describes each slice by **how fast** and **on which axis** the phone oscillates (frequencies). The network only sees these few numbers, not the raw signal, which is why it can be tiny.
- **Feature explorer:** a scatter plot where each dot is a sample. If the 4 gestures form 4 separate clusters, the model will do well.
- **Confusion matrix:** a table of which true gesture was predicted as which. The diagonal shows correct predictions; anything off the diagonal shows what gets confused (often `idle` vs slow movements, or `circle` vs the others).
- **Netron** (netron.app): a free viewer that draws a model's layers. You open the downloaded `.tflite` file and screenshot the graph, the input (its shape and int8 type) and a layer's int8 weights.
- **Cloud vs phone testing:** *Live classification* sends your motion to Edge Impulse's servers (the cloud path). *Deployment → Mobile phone* (a QR code) runs the model **inside your phone's browser** (the edge path), and it keeps working **in airplane mode**. That is your proof that it runs locally.

### What you need to do
Follow `task2-edge-impulse/GUIDE.md` (click by click, ~45 min). Save the screenshots in `report/screenshots/task2/` with the names it lists; the report picks them up when the PDF is regenerated.

## 8. What is done and what you still have to do

| Item | Status |
|---|---|
| Task 1: all 6 programs run, outputs explained | ✅ done |
| Results table, checklist, comparison, charts | ✅ done |
| R1–R5 answered | ✅ done |
| Extensions A–D (+ E) | ✅ done |
| Notebook (.ipynb), executed, no errors | ✅ done |
| Automated tests (24, incl. end-to-end) | ✅ all pass |
| Report PDF | ✅ generated |
| **Name + BITS ID** on the report cover and in the notebook's first cell | ⏳ **you**: send them to me or type them in |
| **Task 2** (Edge Impulse, phone, screenshots, numbers) | ⏳ **you**: ~45 min with `task2-edge-impulse/GUIDE.md` |
| Regenerate the PDF after the above, then submit the PDF + .ipynb on eLearn | ⏳ after Task 2 |

How to re-run anything is in `SETUP.md`.

## 9. Likely viva / exam questions, with answers

<div class="note" markdown="1">

**Q: What is Edge AI, in one line?** Running the trained model on the device that produces the data, instead of sending the data to a remote server.

**Q: Why was the edge 50× faster when the server ran on the same laptop?** The model takes ~0.03 ms either way. The cloud path adds ~1 ms of overhead: converting the image to JSON text, the HTTP request and response, and the server framework. A real network would add 20–200 ms more.

**Q: What is quantization and what did it do here?** Storing weights as 8-bit integers instead of 32-bit floats. The model became 3.7× smaller (201 → 55 KB) with no accuracy loss.

**Q: The script says 11.4× compression. Is that from quantization?** Only 3.7× is. The rest is because the `.keras` file also contains the optimizer's training state, which TFLite drops.

**Q: Dynamic-range vs full-integer quantization?** Dynamic-range quantizes the weights only and needs no data. Full-integer also quantizes the activations, needs a small calibration set, and runs all-integer maths (faster; required by microcontrollers and NPUs).

**Q: Why report p95 and not just the mean?** Real-time deadlines are missed by the slow runs, and p95 captures that tail.

**Q: How many parameters does the model have?** 50,618: conv 80 + dense 50,208 + output 330. 99 % of them are in the Flatten→Dense layer.

**Q: What leaves the device in the cloud version?** The raw image pixels (5,687 bytes of JSON per image). That is the privacy and bandwidth problem.

**Q: What happens when the network is down?** Cloud-only inference fails completely; edge inference is unaffected. A fallback client can use the local model when the cloud is unreachable.

**Q: What bug did you find?** Under concurrent requests the brief's FastAPI server returned HTTP 500 for ~15 % of calls, because one TFLite interpreter was shared by several threads. Fixed with a lock (or an async endpoint).

**Q: When is the cloud still the right choice?** For training, for models too big for the device, and for batch analytics that need global data (e.g. monthly hospital analysis, fraud detection across merchants).

**Q: In Edge Impulse, why use spectral features instead of raw accelerometer data?** Gestures are repetitive motions, so frequency and axis describe them compactly. That keeps the network tiny enough for a phone or a microcontroller.

</div>

<!-- pagebreak -->

## 10. Glossary

| Term | Meaning |
|---|---|
| **Accelerometer** | motion sensor measuring acceleration on 3 axes (x, y, z); in every phone |
| **Activation** | the intermediate numbers a model computes between layers |
| **API / REST** | a web address that programs call to get a service (here: send an image, get a digit back) |
| **Calibration / representative dataset** | a few sample inputs used to find value ranges for full-integer quantization |
| **CNN** | Convolutional Neural Network, a model type for images |
| **Confusion matrix** | table of true vs predicted classes |
| **DSP block** | signal-processing step (e.g. Spectral Analysis) that turns raw sensor data into features |
| **Edge / Fog / Cloud** | on the device / nearby server / remote data centre |
| **Epoch** | one full pass over the training data |
| **FastAPI / uvicorn** | Python web framework / the server program that runs it |
| **FlatBuffer** | the compact file format of `.tflite` models |
| **FP32 / INT8** | 32-bit floating-point number (4 bytes) / 8-bit integer (1 byte) |
| **Inference** | using a trained model to make a prediction |
| **Interpreter** | the small TFLite program that runs a `.tflite` model |
| **JSON** | text format for data (`{"data": [...]}`) |
| **Latency** | time from request to answer |
| **localhost** | your own computer acting as the server (no internet involved) |
| **MNIST** | dataset of 70,000 handwritten digit images (28×28) |
| **Netron** | free model viewer (netron.app) |
| **Over-fitting** | model memorises training data and does worse on new data |
| **p95** | 95th-percentile latency: 95 % of calls are faster than this |
| **Parameters / weights** | the numbers a model learns during training |
| **Quantization** | storing numbers with fewer bits (e.g. FP32 → INT8) to shrink and speed up a model |
| **RTT** | round-trip time: send the request and get the reply |
| **TFLite / LiteRT** | TensorFlow's small runtime and file format for devices |
| **Throughput** | inferences per second |
| **TinyML** | machine learning on microcontrollers (milliwatts, kilobytes of memory) |
| **WSL** | Windows Subsystem for Linux, used because TensorFlow has no Windows-ARM build |
