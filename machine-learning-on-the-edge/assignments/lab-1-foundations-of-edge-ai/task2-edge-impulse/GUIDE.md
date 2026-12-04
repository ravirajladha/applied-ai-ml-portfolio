# Task 2 — Edge Impulse "Magic Wand" (do this yourself, with your phone)

**What the brief asks:** collect **20 samples per class** for 4 gesture classes with the phone's
accelerometer, train a neural network, **download the `.tflite` model and view it in Netron**, then
**test / run inference in the cloud and locally on the mobile phone**. Every screenshot goes into the
report with a proper label.

Classes (label names must be exactly these, lower case):

| Class | Label | How to move the phone |
|---|---|---|
| 1 | `idle` | hold the phone still in your hand (also: lying on the table, slow natural drift) |
| 2 | `up-down` | wave the phone up and down, ~2 waves per second |
| 3 | `left-right` | wave the phone left and right, ~2 waves per second |
| 4 | `circle` | draw circles in the air (keep the same direction every time) |

Time needed: ~45 min (data collection ~20 min, the rest is clicking and screenshots).

Screenshots go in `../report/screenshots/task2/` with the **exact file names** in the checklist
at the bottom — the report already points at those names, so they show up in the PDF automatically.
Use the Windows Snipping Tool (`Win + Shift + S`) for the laptop, and the phone's screenshot button for the phone.

---

## Step 0 — Project and phone connection
1. Sign in at <https://studio.edgeimpulse.com> → **Create new project** → name it `magic-wand-lab1`
   (type: *Developer*, *Personal*). → screenshot **T2-01**
2. Left menu **Devices** → **Connect a new device** → **Use your mobile phone** → a QR code appears.
3. Scan it with the phone camera → it opens `smartphone.edgeimpulse.com` → allow motion-sensor access
   (iPhone: tap "Give access to the accelerometer").
4. Back in the browser, **Devices** shows your phone with a green dot. → screenshot **T2-02** (devices list)
   and **T2-03** (phone screen showing "Connected as phone_…").

## Step 1 — Data acquisition (20 × 4 = 80 samples)
1. **Data acquisition** → in *Collect data*: Device = your phone, Sensor = **Accelerometer**,
   **Sample length = 2000 ms**, Frequency = **62.5 Hz** (default), Label = `idle`.
2. Press **Start sampling**, do the movement for the whole 2 s. Repeat until you have **20 `idle`** samples.
   Tip: you can also press the record button on the phone itself — it uses the label you set in the browser.
3. Change the label to `up-down` → 20 samples; `left-right` → 20; `circle` → 20.
   Vary it a little (speed, wrist angle) — that is what makes the model generalise.
4. Split into train/test: **Dashboard → Danger zone → Perform train / test split** (makes it 80/20 ≈ 16 train / 4 test
   per class). If you prefer, record 4 extra samples per class directly into *Test data* instead.
5. Screenshots:
   - **T2-04** Data acquisition page showing the totals (80 items, 4 labels, train/test split).
   - **T2-05** one sample of each class opened (click a sample → its 3-axis plot). Four screenshots are
     best: `T2-05a-idle.png`, `T2-05b-up-down.png`, `T2-05c-left-right.png`, `T2-05d-circle.png`.
     What to notice for the report: `idle` is flat lines; `up-down` oscillates mainly on one axis;
     `left-right` on a different axis; `circle` shows two axes oscillating ~90° out of phase.
   - **T2-06** phone screen while recording a sample.

## Step 2 — Create the impulse
1. **Create impulse**:
   - Time series data: **Window size 2000 ms**, **Window increase 80 ms**, frequency 62.5 Hz, zero-pad on.
   - **Add a processing block** → **Spectral Analysis** (inputs accX, accY, accZ).
   - **Add a learning block** → **Classification**.
   - (Optional, bonus) also add **Anomaly Detection (K-means)**.
   - **Save Impulse**. → screenshot **T2-07**
2. **Spectral features** → keep defaults (filter low, FFT length 16) → **Save parameters** →
   **Generate features**. When it finishes, the **Feature explorer** shows the 4 classes as clusters.
   → screenshots **T2-08** (parameters + DSP result) and **T2-09** (feature explorer; well-separated
   clusters = the classifier will do well).

## Step 3 — Train the neural network
1. **Classifier**: default architecture is fine (Dense 20 → Dense 10 → 4-class softmax),
   **Number of training cycles 30**, learning rate 0.0005, (enable *Auto-balance dataset* if the counts differ).
2. **Save & train**. Wait for "Job completed".
3. Screenshot **T2-10**: the "Model" panel — validation **accuracy**, **loss**, **confusion matrix**,
   F1 scores, and the **on-device performance** estimate (inferencing time, peak RAM, flash).
   Switch the model version dropdown between *Quantized (int8)* and *Unoptimized (float32)* and take
   **T2-11** of the other one — the report compares them.

## Step 4 — Download the `.tflite` model and view it in Netron
1. **Dashboard** → scroll to **Download block output** → download
   **TensorFlow Lite (int8 quantized)** (and, optionally, *TensorFlow Lite (float32)*).
   → screenshot **T2-12** (that download list).
2. Put the file in `task2-edge-impulse/model/` (e.g. `ei-magic-wand-classifier-tensorflow-lite-int8-quantized-model.lite`).
3. Open <https://netron.app> → **Open Model…** → choose the file.
   - **T2-13**: the whole graph (input → FullyConnected → … → Softmax → output).
   - **T2-14**: click the **input** node → side panel shows the input tensor (shape `[1, 39]` or similar =
     the spectral features, dtype `int8`, quantization scale / zero-point).
   - **T2-15**: click one **FullyConnected** node → weights tensor shape and `int8` type.
   What to write: the model does **not** take raw accelerometer data — the DSP block runs first (outside
   the `.tflite`) and the network only sees the spectral features; all weights are int8.

## Step 5 — Testing and inference in the cloud
1. **Model testing** → **Classify all** (runs the held-out test set in Edge Impulse's cloud).
   → screenshot **T2-16** (test accuracy + confusion matrix).
2. **Live classification** → with the phone connected, record a new 2 s sample of e.g. `circle` →
   result table per window. → screenshot **T2-17** (do 2–3 gestures; one screenshot is enough).
   Note: here the **raw data goes up to the cloud** and the result comes back — that is the cloud path of
   Task 1, with your gesture instead of an MNIST digit.

## Step 6 — Inference locally on the mobile phone (edge)
1. **Deployment** → search/select **Mobile phone** (or "WebAssembly" → *Launch in browser*) →
   **Build**. A QR code appears.
2. Scan it with the phone → the phone downloads the model compiled to WebAssembly and runs **classification
   on the phone itself**, live, every window. Do each gesture and watch the top label change.
   (Proof it is local: put the phone in **airplane mode** after the page has loaded — it keeps classifying.)
3. Screenshots on the phone: **T2-18** `idle`, **T2-19** `up-down`, **T2-20** `left-right`, **T2-21** `circle`,
   **T2-22** the same page still classifying in airplane mode.
4. Screenshot **T2-23**: the Deployment page on the laptop with the build options (and the
   *EON Compiler* / int8 selection and its RAM/ROM/latency estimates if shown).

## Step 7 — Note the numbers (fill this in; the report has the same table)

| Item | Value |
|---|---|
| Samples per class (train / test) | |
| Window size / increase | 2000 ms / 80 ms |
| DSP block / features per window | Spectral Analysis / |
| Training cycles, learning rate | 30, 0.0005 |
| Validation accuracy — int8 / float32 | |
| Test accuracy (Model testing) | |
| Most-confused pair of classes | |
| On-device estimate: inference time / peak RAM / flash | |
| `.tflite` file size (int8) | |
| Phone local inference worked in airplane mode? | Yes / No |

---

## Screenshot checklist (save in `report/screenshots/task2/`)

| File | Shows |
|---|---|
| `T2-01-project.png` | new project created |
| `T2-02-devices.png` | phone listed under Devices (green dot) |
| `T2-03-phone-connected.png` | phone screen "connected" |
| `T2-04-data-acquisition.png` | 80 samples, 4 labels, train/test split |
| `T2-05a-idle.png` … `T2-05d-circle.png` | one raw sample per class |
| `T2-06-phone-recording.png` | phone while sampling |
| `T2-07-impulse.png` | impulse design (window, Spectral Analysis, Classification) |
| `T2-08-spectral.png` | spectral features parameters / output |
| `T2-09-feature-explorer.png` | feature explorer clusters |
| `T2-10-training-int8.png` | accuracy, confusion matrix, on-device performance (int8) |
| `T2-11-training-float32.png` | same, float32 |
| `T2-12-download-tflite.png` | Dashboard download block outputs |
| `T2-13-netron-graph.png` | Netron: full graph |
| `T2-14-netron-input.png` | Netron: input tensor properties |
| `T2-15-netron-fc.png` | Netron: a FullyConnected node (int8 weights) |
| `T2-16-model-testing.png` | Model testing: test accuracy + confusion matrix |
| `T2-17-live-classification.png` | cloud live classification of a new gesture |
| `T2-18-phone-idle.png` … `T2-21-phone-circle.png` | on-phone inference, one per class |
| `T2-22-phone-airplane.png` | on-phone inference still working in airplane mode |
| `T2-23-deployment.png` | Deployment page / build options |

When the screenshots are in place, send me the Step 7 numbers. I'll then write the
Task 2 observations in the report (the placeholders there are marked ✏️).
