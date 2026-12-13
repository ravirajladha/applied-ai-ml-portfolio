# Assignment 1A: solution

A domain LLM for **IT helpdesk work**: `Qwen/Qwen2.5-0.5B` is continually pre-trained on 25 Linux administration
manuals (Part A), then instruction-tuned with a QLoRA adapter (Part B).

| File | What it is |
|---|---|
| [`solution.ipynb`](solution.ipynb) | The full notebook: all steps, all 17 TODOs implemented, evaluation, inferences |
| [`STATUS.md`](STATUS.md) | **Start here when resuming:** where work stopped, next steps |
| [`PROCEDURE.md`](PROCEDURE.md) | **How it was done:** environments, step-by-step procedure, decisions, GPU-server runbook, results, issues |
| [`run.py`](run.py) | Runs the notebook headlessly and exports HTML (for the GPU server or a long local run) |
| [`requirements.txt`](requirements.txt) | Tested library versions |
| [`tools/build_notebook.py`](tools/build_notebook.py) | Source of the notebook: edit cells there, then rebuild |
| `runs/smoke/` | The CPU validation run: executed notebook, HTML, plots, tables, `metrics.json` |
| `runs/full/` | The graded GPU run (after Pragyoshala) |

The template the team learns from is `../practice.ipynb`, with its explainer and guide. Its TODOs are untouched; only its PDF download cell was fixed, because Red Hat blocks Python's downloader (see PROCEDURE §7).

## Run it

```bash
pip install -r requirements.txt            # on a GPU server, install a CUDA build of torch first
python run.py                              # 'full' on a GPU, 'smoke' on a CPU-only machine
python run.py --profile full --workdir ~/llm_assignment_1a
```
Or open `solution.ipynb` in Jupyter or Colab and run all cells. The setup cell picks the profile.

| Profile | Use | CPT | Part B | Evaluation |
|---|---|---|---|---|
| `full` | GPU (graded run) | 1 epoch, AdamW, effective batch 16 × 512 tokens | 4-bit NF4 QLoRA, Adapter B, 2 epochs | 300 held-out blocks, 100 WikiText blocks, 50 held-out Q&A |
| `smoke` | CPU laptop (pipeline check) | 30 steps, Adafactor, batch 2 × 512 | LoRA Adapter B on fp32, 30 steps | 20 / 10 blocks, 5 Q&A |

Data steps (cleaning, tokenization, the instruction dataset) are identical in both profiles.

## Deliverables (after the `full` run)
1. `runs/full/solution_full.ipynb`: the notebook with outputs
2. `runs/full/solution_full.html`: the HTML export
3. `<workdir>/data/instruction_dataset.jsonl`
4. `<workdir>/domain_corpus.zip`: the cleaned `.txt` files

The corpus and the JSONL are built from Red Hat and Ubuntu documentation, so they stay in the work directory and are
not committed here.
