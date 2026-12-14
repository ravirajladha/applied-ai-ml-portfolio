# Final run on the GPU server (about 1 hour)

What this run does: the whole notebook, top to bottom, on one GPU (L40S or A100). Part A gives the same kind of
results as before. B1 now generates the instruction pairs with `Qwen2.5-7B-Instruct`, then B2 (QLoRA) and B3 run on
the new pairs.

You need: the file `llm1a_server_bundle.zip` (in Downloads).

## 1. Open a GPU server (5 min)
Which GPU: **L40S** (48 GB) or **A100**. **Not RTX-6000**: it is a newer GPU generation that our PyTorch build
cannot run ("no kernel image is available for execution on the device").

If `llm1a` shows *Insufficient nvidia.com/gpu*, its GPU type is busy. Make a server on the L40S instead:
1. Kubeflow → Notebooks → **STOP** `llm1a` (its disk can only be attached to one server at a time).
2. **+ New Notebook**:
   - Name `llm1a-l40s`, type JupyterLab, image **jupyter-pytorch-cuda-full** (the same one as `llm1a`)
   - CPU 4, memory 8 Gi (or more, if the form allows)
   - GPUs: **1**, vendor **NVIDIA**
   - Affinity / Tolerations (or a GPU-type dropdown, whatever the form calls it): pick the **L40S** option
   - Data volumes: **Attach existing volume** → `llm1a-workspace`, mount path `/home/jovyan`
     (this brings back the PDFs, data and model cache from the earlier run)
   - **LAUNCH**, wait for the green tick, then **CONNECT**.
3. In JupyterLab: **File → New → Terminal**, and check the GPU: `nvidia-smi` should show `L40S`.

If you cannot attach `llm1a-workspace`, launch with a new empty volume instead. Everything is downloaded again
(PDFs and models, about 10 extra minutes), and step 2 then needs `mkdir -p ~/llm1a` first.

## 2. Upload the new code (2 min)
1. In the left file browser, open the folder `llm1a`, then drag `llm1a_server_bundle.zip` into it.
2. In the terminal:
```bash
cd ~/llm1a && unzip -o llm1a_server_bundle.zip && ls solution
```
   You should see `solution.ipynb  run.py  requirements.txt  setup_kubeflow.sh  tools`.

## 3. Install packages (10-15 min; needed every time the server restarts)
```bash
cd ~/llm1a/solution && bash setup_kubeflow.sh
```
It ends with a line starting `OK torch ... True`. If it says `False`, stop and send me the last 20 lines.

## 4. Check GPU and disk (1 min)
```bash
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
df -h ~ /tmp
```
The 7B generator needs about **16 GB free disk**. If the line for `~` (home) shows less than 20G available, run this
once so the model goes to `/tmp` instead:
```bash
export HF_HUB_CACHE=/tmp/hf_hub
```

## 5. Download the generator model first (3-6 min)
```bash
python -c "from huggingface_hub import snapshot_download as d; print(d('Qwen/Qwen2.5-7B-Instruct'))"
```
If it fails with `429` or a network error, wait a minute and run it again (finished files are kept).
If it still fails, use the smaller model and continue: `export GEN_MODEL=Qwen/Qwen2.5-3B-Instruct`

## 6. Quick test first (about 5 min)
The new B1 code has not run on a GPU yet, so a short test pass goes first:
```bash
cd ~/llm1a/solution
tmux new -s llm1a
export CC=$(which gcc) USE_HUB_KERNELS=NO
python run.py --profile debug --kernel llm1a 2>&1 | tee run_debug.log
```
The last line must say `ok in ... min`. If it says `failed`, send me `tail -30 run_debug.log` and stop here.

## 7. The real run (about 35-45 min)
In the same tmux window:
```bash
python run.py --profile full --kernel llm1a 2>&1 | tee run_full.log
```
- Leave it running. To step away: press `Ctrl-b`, then `d`. To come back: `tmux attach -t llm1a`.
- Each cell prints a line as it starts and finishes (`cell 12 (10/29) start`, `cell 12 done in 4.1 s`).
- It is finished when the last line says **`ok in NN min → solution_full.ipynb + HTML in ...`**.
  If it says `failed in ...` instead, go to "If something fails" below.
- If you used `export HF_HUB_CACHE` or `GEN_MODEL` in step 4 or 5, run them again inside tmux before `python run.py`.

## 8. Download the results (5 min)
```bash
cd ~/llm1a/solution && tar czf ~/llm1a/final_run.tar.gz runs/full run_full.log \
  -C ~/llm_assignment_1a data/instruction_dataset.jsonl data/instruction_train.jsonl data/instruction_eval.jsonl \
  data/instruction_raw_generations.jsonl domain_corpus.zip
ls -lh ~/llm1a/final_run.tar.gz
```
In the file browser, right-click `final_run.tar.gz` → **Download**. Save it in Downloads and tell me.

## 9. Stop the server
Kubeflow → Notebooks → **Stop** `llm1a`, so the slot's credits are not used up.

## If something fails
Copy the last 30 lines of `run_full.log` (`tail -30 run_full.log`) and send them. The notebook is saved up to
the failing cell, so nothing is lost.
