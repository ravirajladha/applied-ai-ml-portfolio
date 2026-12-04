# Lab Experiment 1 — Build → Convert → Deploy → Compare: The Foundations of Edge AI

AIML ZG535 / AML ZC421 — Machine Learning on Edge · Module 1 · Experiment 1 (EC-1)
Submission: eLearn, within 2 weeks of the session — **a PDF report + an `.ipynb` notebook**.

## What is in this folder

| Path | What it is | Deliverable? |
|---|---|---|
| `materials/` | the lab brief (`.docx`) — private, synced via `materials.sh`, not in the public repo | — |
| `module1-lab/` | the lab's workspace exactly as the brief lays it out: the 6 Task-1 scripts, Extensions A–E (`cloud_server_fast.py` for E), `run_all.sh`, `tests/` (unit, end-to-end, notebook) | source |
| `notebook/Lab1_Edge_vs_Cloud.ipynb` | the executed notebook — all 5 stages + extensions + R4, with outputs, tables and charts | **yes (.ipynb)** |
| `notebook/build_notebook.py` | generates the notebook from the scripts (`%%writefile` + run), so the two never drift | — |
| `report/REPORT.md` | the full report, written to the brief's submission template | **yes → PDF** |
| `report/figures/` | charts and console "screenshots" generated from the executed notebook | in the PDF |
| `report/screenshots/task2/` | your Edge Impulse / Netron / phone screenshots (Task 2) | in the PDF |
| `task2-edge-impulse/GUIDE.md` | click-by-click instructions + screenshot checklist for Task 2 | — |

## Status

- **Task 1 — done and measured.** All scripts run. Extensions A–D are done, plus my own **Extension E** (latency tuning: cloud 2.2× faster and 7.3× fewer bytes, full-INT8 edge 1.9× faster). The notebook is executed from a clean folder. **24 automated tests pass**, including 12 end-to-end tests that run the real scripts against a real server in a fresh folder. The report has every table, chart, reflection answer (R1–R5) and observation filled in from the measured numbers.
- **Task 2 — yours to do** (it needs your phone and your Edge Impulse login). Follow `task2-edge-impulse/GUIDE.md`, drop the screenshots into `report/screenshots/task2/` with the names given there, and fill in the Task 2 table in the report. Every place in the report that still needs input is marked ✏️.
- **Fill in** Name and BITS ID at the top of `report/REPORT.md` and in the notebook's first cell.

## Environment used

This laptop is Windows on **ARM64**, and TensorFlow has no Windows-ARM wheel, so the lab runs in **WSL Ubuntu 24.04 (aarch64)**. It uses Python 3.12, TensorFlow 2.22, FastAPI and uvicorn, in a venv at `~/venvs/edgeai_lab1`. The notebook also runs on Google Colab without changes: its first cell installs whatever is missing.

```bash
# one-time setup (WSL)
uv venv --python 3.12 ~/venvs/edgeai_lab1 && source ~/venvs/edgeai_lab1/bin/activate
uv pip install "tensorflow>=2.13" fastapi uvicorn requests numpy psutil httpx matplotlib pandas jupyter nbconvert ipykernel pytest markdown uvloop httptools orjson

# A) the terminal way, as the brief describes (logs -> module1-lab/results/logs/)
cd module1-lab && bash run_all.sh

# B) the notebook (the submitted .ipynb)
cd notebook && python build_notebook.py
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1500 Lab1_Edge_vs_Cloud.ipynb

# C) report figures from the executed notebook, then the printable HTML
cd report && python make_figures.py && python build_html.py
```

**The numbers in the report come from the notebook run (B).** Run A is a separate terminal run whose logs are kept in `module1-lab/results/logs/` as a reproducibility check. It gives the same accuracy, sizes and predictions, and latencies within normal run-to-run noise.

## Making the PDF

Run `python report/build_html.py`. It writes `report/REPORT.html` with the figures embedded. Open that file in Chrome or Edge, press **Ctrl+P → Save as PDF**, and choose A4 with *Background graphics* ticked. The page breaks are already set. If you prefer Word, paste `REPORT.md` into it, or convert it with pandoc if you install it.

## Changes from the brief's code (all marked `[changed]` / `[added]` in the source)

| Where | Change | Why |
|---|---|---|
| all scripts | write their numbers to `results/*.json` | the notebook charts and the report read them, so nothing is retyped by hand |
| `build_model.py` | fixed seed (42); `tf.keras.Input` layer; messages say `mnist_model.keras` | reproducible numbers; Keras 3 style; the brief's messages said `mnist_model/`, which is not the file actually saved |
| `convert_to_tflite.py` | also saves an FP32 `.tflite` | to separate "quantization saves 3.7×" from the brief's "11×", which mostly comes from the `.keras` file's optimizer state |
| `cloud_server.py` | **lock around the shared interpreter** (`INFER_LOCK=0` restores the original); port from `PORT` env | the original server fails on concurrent requests with HTTP 500 — found in Extension B, see report §6.2 |
| `cloud_client.py` | `except requests.exceptions.RequestException` instead of a bare `except:` | a bare `except` also swallows Ctrl+C |
| Extension A | loads `mnist_model.keras` | the brief's snippet loads `mnist_model`, which does not exist |
| endpoint | kept `/infer` | the brief's task list says `/predict`, but its code uses `/infer` |
