# SETUP — how to run Lab 1 from zero (read this first)

Everything you need to reproduce the lab, in order. Expect about 15 minutes the first time and
5 minutes after that.

## 0. Why WSL and not Windows

This laptop is **Windows on ARM64** (Snapdragon). TensorFlow publishes no Windows-ARM build, so
`pip install tensorflow` fails in Windows Python. **WSL Ubuntu 24.04 (aarch64)** has official
TensorFlow wheels, so the lab runs there. The folder is the same either way: WSL sees
`C:\dev\...` as `/mnt/c/dev/...`.

Other option, which needs no setup at all: upload `notebook/Lab1_Edge_vs_Cloud.ipynb` to
**Google Colab** and choose *Runtime → Run all*. Its first cell installs whatever is missing.

## 1. One-time setup (WSL)

Open **PowerShell** and start Ubuntu:

```powershell
wsl -d Ubuntu-24.04
```

Then, inside Ubuntu:

```bash
# uv is already installed at ~/.local/bin/uv. If it is missing:
#   curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv --python 3.12 ~/venvs/edgeai_lab1          # create a virtual environment
source ~/venvs/edgeai_lab1/bin/activate            # activate it (do this in every new terminal)
uv pip install "tensorflow>=2.13" fastapi uvicorn requests numpy psutil httpx \
               matplotlib pandas jupyter nbconvert ipykernel pytest markdown \
               uvloop httptools orjson    # the last three are for Extension E
python -c "import tensorflow as tf; print('TF', tf.__version__)"   # expect: TF 2.22.0
```

**Memory:** WSL is capped at about 7.5 GB, and TensorFlow, Jupyter and Chrome together can run the
PC out of RAM (one run was killed for this). **Close Chrome and other heavy apps before the long
runs in steps 3 and 4.**

## 2. Go to the lab folder

```bash
source ~/venvs/edgeai_lab1/bin/activate
cd "/mnt/c/dev/ai-ml/machine-learning-on-the-edge/assignments/lab-1-foundations-of-edge-ai"
```

## 3. Task 1, the terminal way (as the brief describes) — about 3 minutes

The brief runs the steps one by one, and Step 4 needs two terminals:

```bash
cd module1-lab
python build_model.py          # Step 1: train the CNN    -> mnist_model.keras, test_sample.npy
python convert_to_tflite.py    # Step 2: convert          -> model.tflite (+ model_fp32.tflite)
python local_inference.py      # Step 3: edge benchmark

# Step 4: open a SECOND Ubuntu terminal (activate the venv, cd to module1-lab) and run:
python cloud_server.py         #   terminal 2: leave it running
# back in terminal 1:
python cloud_client.py         # Step 4b: cloud benchmark
python compare_results.py      # Step 5: side-by-side table

# R4: press Ctrl+C in terminal 2 to stop the server, then
python cloud_client.py         #   -> fails: "ERROR: start cloud_server.py first"
python local_inference.py      #   -> still works
```

Or run **everything at once**, including Extensions A–E, the R4 test and the unit and end-to-end tests. It starts and
stops the server by itself:

```bash
bash run_all.sh                # every output is saved in module1-lab/results/logs/*.txt
```

## 3b. Tests — check that everything really works (about 2 minutes)

```bash
cd module1-lab
python -m pytest -q tests/test_lab.py tests/test_e2e.py   # 19 tests: unit + full end-to-end run in a fresh folder
python -m pytest -q tests/test_notebook.py                # 5 tests: run AFTER step 4 (checks the executed notebook + report)
```

`test_e2e.py` copies the scripts into an empty temporary folder and runs the whole lab for real: build, convert, edge, a real
server, the client, compare, 200 concurrent requests, the server-down case, the fallback, and Extensions A, B, C and E.
Expected result: **24 passed** in total.

## 4. The notebook (the .ipynb you submit) — about 6 minutes

```bash
cd ../notebook
python build_notebook.py       # writes Lab1_Edge_vs_Cloud.ipynb from the scripts
jupyter nbconvert --to notebook --execute --inplace \
        --ExecutePreprocessor.timeout=1500 Lab1_Edge_vs_Cloud.ipynb
```

To open it interactively instead, run `jupyter notebook` and open the link it prints (in
Windows Chrome), or open the `.ipynb` in VS Code.

**Check:** every code cell should have output and there should be no red error cells. The
charts are saved in `notebook/figures/`.

## 5. The report → PDF

```bash
cd ../report
python make_figures.py         # console images + charts from the EXECUTED notebook -> report/figures/
python build_html.py           # REPORT.md -> REPORT.html (single file, images embedded)
```

Open `report\REPORT.html` in Chrome or Edge, press **Ctrl+P**, choose *Save as PDF*, A4, and tick
*Background graphics*. Before printing:

- fill in **Name** and **BITS ID** at the top of `report/REPORT.md` (and in the notebook's first cell),
- search the report for **✏️**: every one of them marks something only you can provide (Task 2).

Re-run `build_html.py` after every edit to `REPORT.md`.

## 6. Task 2 — Edge Impulse (you, with your phone)

Follow `task2-edge-impulse/GUIDE.md`. It is click by click and needs an Edge Impulse login and your phone.
Save the screenshots in `report/screenshots/task2/` with the exact names in the guide's checklist.
They then show up in the PDF automatically, and until they exist the PDF shows a dashed
placeholder box. Fill in the Task 2 numbers table in `REPORT.md`.

## 7. What to submit on eLearn

1. `report/REPORT.pdf` — the PDF you printed in step 5
2. `notebook/Lab1_Edge_vs_Cloud.ipynb` — the executed notebook

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ERROR: start cloud_server.py first` | the server is not running. Start `python cloud_server.py` in the other terminal |
| `address already in use` on port 8000 | a server is still running: `pkill -f cloud_server.py` |
| `ModuleNotFoundError: tensorflow` | the venv is not active: `source ~/venvs/edgeai_lab1/bin/activate` |
| the run is killed or the PC freezes | out of memory. Close Chrome, then run it again |
| `tf.lite.Interpreter is deprecated` warning | harmless. TF 2.22 still ships the interpreter |
| latency numbers differ from the report | normal run-to-run noise. Accuracy, sizes and predictions stay identical (fixed seed) |
