# Assignment 1B: setup and run steps

The full solution notebook is `submission/assignment_1b.ipynb`. It runs top to bottom on the BITS Prayogshala Kubeflow
server (A100 or L40S) with the course venv and `labkit.py`. Read `docs/1B-explained.pdf` first for the ideas.

## Files

| File | What it is |
|---|---|
| `submission/assignment_1b.ipynb` | The complete notebook to run and submit (first-person inferences drafted, `⟨…⟩` = fill from the run) |
| `docs/1B-explained.pdf` (+ `.html` source) | Detailed, simple explanation: every part, the maths, viva questions |
| `docs/1B-team-brief.pdf` (+ `.html` source) | Two-page plan for the team: who owns what, how to run, checklist |
| `practice.ipynb`, `explainer.html`, `guide.md` | The earlier Colab learning version (practice only, not for submission) |
| `../../../Prayogshala/` | `setup_env.sh`, `check_env.py`, `labkit.py` from the course |

## 1. Before you start: do 1A first on the same volume

1B reuses 1A's work on the 15 GB `data` volume:
- **PDFs:** `~/data/llm_assignment_1a/domain_pdfs/` (the 24 RHEL guides you downloaded in a browser + 7 automatic ones).
  If that folder is empty, 1B downloads only the 7 automatic PDFs (still ≥ 5, which the assignment requires).
- **Model cache:** `Qwen/Qwen2.5-1.5B` is already in `~/data/hf-cache`. 1B adds only `Qwen/Qwen2.5-0.5B` (≈ 1 GB).
- **Venv:** the same `./venv` and kernel "Python (LLM venv)". No new setup.

Disk: if 1A is submitted, delete `~/data/llm_assignment_1a/cpt_model/` (3.1 GB) first.

## 2. Run

1. Prayogshala → book a slot → start the notebook server (image `bits-sudo-jupyter-pytorch-cuda-full`, NFS volume `data`, A100 or L40S).
2. Upload `assignment_1b.ipynb` into `data/` next to `labkit.py`.
3. Open it → **Kernel → Change Kernel → Python (LLM venv)** → **Run All**.
4. The setup cell must print `device=cuda` and the GPU name.

| Part | Approx. time on an A100 |
|---|---|
| A1 corpus + A2 baseline | 5-10 min |
| B1 dataset + B2 QLoRA (2 epochs, ≤ 2,400 train pairs) + B3 | 15-25 min |
| C1 decoding (7 strategies × 3 prompts) | 3-5 min |
| C2 speculative + C3 three benchmarks on 10 prompts | 5-10 min |

**If the slot ends mid-run:** Run All again. The adapter in `qlora_adapter_B/` is found and reused (`RETRAIN = True` in B2
forces a new run). Everything else is quick to recompute.

**After C1:** read the decoding table. If you prefer another strategy than greedy, change `BEST = ...` in the cell after
the C1 analysis and re-run from there down (C2 and C3 use it).

## 3. Outputs (`~/data/llm_assignment_1b/`)

| Path | What |
|---|---|
| `domain_corpus/*.txt`, `domain_corpus.zip` | deliverable: cleaned corpus |
| `data/instruction_dataset.jsonl` | deliverable |
| `data/cleaning_stats.csv`, `baseline_outputs.csv`, `baseline_vs_adapter.csv` | Parts A, B |
| `data/decoding_results.csv`, `speculative_results.csv`, `cost_table.csv`, `cost_chart.png` | Part C |
| `data/qlora_loss.png`, `data/run_config.json` | training curve; every setting that produced the numbers |
| `qlora_adapter_B/` (≈ 10-20 MB) | the trained adapter |

## 4. Submit

1. Download the notebook (with outputs) and export HTML: `jupyter nbconvert --to html assignment_1b.ipynb`.
2. Download `domain_corpus.zip` and `data/instruction_dataset.jsonl`.
3. Replace every `⟨…⟩` in the inference cells (search for `⟨`). The C1 100-word analysis and the C3 recommendation
   carry the most marks; cite real numbers from your tables.

## 5. Notes on the choices

- **Rate.** The assignment gives ₹3.50/hr (T4) and ₹12.00/hr (A100). The notebook uses ₹12.00/hr for both A100 and L40S
  (the L40S is not listed; same class of GPU). Say so in C3 if you ran on an L40S.
- **Model size.** A 3B target with the 0.5B draft would show a bigger speculative-decoding gain, but 1A + 1B files would then
  overflow the 15 GB volume. To try it after 1A is cleaned up: set `TARGET = 'Qwen/Qwen2.5-3B'` in the setup cell.
- **4-bit on CPU.** The local dry run had no GPU, so its "4-bit" rows are full-precision stand-ins. On the GPU the
  real `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_compute_dtype=torch.bfloat16)` is used.

## 6. Local dry run (already done)

Executed on a laptop CPU with `A1B_SMOKE=1` (WSL venv with the same pins as Prayogshala: transformers 4.46.3,
trl 0.12.1, peft 0.13.2): real data pipeline (7 PDFs, 2,434 clean pages, 1,032 pairs), tiny random Qwen2 target and
draft models, every cell passes.
