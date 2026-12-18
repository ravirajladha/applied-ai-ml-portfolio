# Rerun after the B1 parser fix (about 30 min on an A100)

Why: 9 of the 195 pairs in the 15-Dec dataset had other generated pairs glued into their answer (the JSON repair
read past a missing `}`). The parser is fixed and a filter now rejects any pair with leftover JSON keys. Replaying the
filter on the saved 15-Dec generator outputs plus a hand review of every pair (26 wrong ones removed) gives **195 checked pairs from all 25 documents**. The dataset changed, so B2
and B3 must be trained and scored again.

The notebook **reuses the saved generator outputs** (`instruction_raw_generations.jsonl` + `.meta.json`), so the 7B
model is not downloaded or run, and the dataset is exactly the 195 pairs checked offline.

You need: `llm1a_rerun_bundle.zip` (in Downloads).

## 1. Server and code (as before)
Open `llm1a` (A100 or L40S, not RTX-6000), open a terminal, drag the zip into `~/llm1a`, then:
```bash
cd ~/llm1a && unzip -o llm1a_rerun_bundle.zip
mkdir -p ~/llm_assignment_1a/data && cp solution/seed_data/* ~/llm_assignment_1a/data/
ls -l ~/llm_assignment_1a/data/instruction_raw_generations*
cd ~/llm1a/solution && bash setup_kubeflow.sh          # 10-15 min, ends with "OK torch ... True"
```
If home has less than 20 GB free: `export HF_HUB_CACHE=/tmp/hf_hub`.

## 2. Debug pass, then the full run
```bash
cd ~/llm1a/solution
tmux new -s llm1a
export CC=$(which gcc) USE_HUB_KERNELS=NO
python run.py --profile debug --kernel llm1a 2>&1 | tee run_debug.log      # ~5 min, must end "ok in"
python run.py --profile full  --kernel llm1a 2>&1 | tee run_full.log       # ~20 min
grep -m1 "reusing 355 saved generator outputs" runs/full/solution_full.html >/dev/null && echo REUSED_OK
```
`REUSED_OK` must print. If it does not, the run generated new pairs instead; tell me before going further.

On Colab T4 instead of the lab GPU: set `GEN_MODEL=Qwen/Qwen2.5-7B-Instruct` before the run (the T4 profile would
otherwise switch to the 3B generator and not reuse the saved outputs).

## 3. Download
```bash
cd ~/llm1a/solution && tar czf ~/llm1a/final_run.tar.gz runs/full run_full.log \
  -C ~/llm_assignment_1a data/instruction_dataset.jsonl data/instruction_train.jsonl data/instruction_eval.jsonl \
  data/instruction_raw_generations.jsonl domain_corpus.zip
```
Download `final_run.tar.gz` into Downloads, then stop the server.
