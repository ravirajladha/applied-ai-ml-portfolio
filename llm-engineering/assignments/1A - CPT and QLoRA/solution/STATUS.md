# Assignment 1A: where we stopped

**Updated 09-Dec-2026, about 19:45 · due Sat 19-Dec-2026**
Resume with the skill **`/llm-assignment-1a`** (it reads this file first).

## One-line status
**09-Dec 21:15: DONE except submission.** Graded run = v2 (`runs/full/`, A100, 26/26, 28 min); every ✍️ Inference
written from it and merged (`tools/finalize.py`); group names in the title cell; `ACCEPTANCE.md` all ✅.
Submission bundle: `Downloads\LLM_Assignment_1A_submission(.zip)`. Left: team review, commit + push (ask Ravi), submit by 19-Dec.

## Done
- [x] `solution/` folder, kept separate from the template: `solution.ipynb` (all 17 TODOs + extras), `run.py`,
      `PROCEDURE.md`, `README.md`, `requirements.txt`, `tools/build_notebook.py` (the notebook's source)
- [x] Laptop environment: `~/.venvs/llm1a-x64` (Anaconda x64 Python 3.13 + full stack), Jupyter kernel `llm1a`
- [x] Benchmarks: CPT step (1×256 tokens) ≈ 14 s on CPU; 4-bit QLoRA on CPU = 226 s/step (so CPU uses LoRA on fp32)
- [x] Fixed: Red Hat blocks Python downloads (HTTP 403), so the notebook uses `curl` (also fixed in the template `../practice.ipynb`)
- [x] Fixed: `huggingface_hub` needs Brotli ≥ 1.2; nbconvert templates; runner survives a dead kernel
- [x] **09-Dec: held-out split = one contiguous ~10% page window per document** (PROCEDURE §5 decision 10); eval blocks shuffled (seeded)
- [x] **09-Dec: debug profile passes end to end** (CPT kernel crash gone); `run.py` UTF-8 log fix
- [x] 09-Dec: B1 question titles keep their real casing (decision 11); Step 1 + Step 2 inferences written
- [x] Team guide `../overview.html` (Start here, Story, Overview, Part A/B deep dives, Teamwork, Glossary); 09-Dec: a note on the split size added

## Verified results so far (final: the data steps are deterministic)
| | |
|---|---|
| PDFs | 25 of 25, 39.2 MB, 4,864 pages |
| Cleaning (pages) | 4,864 → length 4,641 (−223, the biggest cut) → boilerplate/TOC 4,510 (−131) → dedup 4,459 (−51) → language 4,457 (−2) |
| Tokens | 1,848,761 total · 1.72 tokens per word · average document 73,838 tokens (Ubuntu guide 553,477 = 30% of the corpus) |
| Packed blocks (512) | 3,238 train · **372 eval** (10.3% of tokens, every manual) |
| Padding waste avoided | 31.5% (average cleaned page = 414 tokens) |
| Instruction pairs | 2,000 (1,600 / 400), 100% grounded, avg 204 tokens |
| Full-profile CPT size | 3,238 blocks ÷ 16 per step ≈ **202 steps per epoch** |

## Next steps, in order
1. Team reviews the zip (message sent by Ravi); apply their corrections in `tools/build_notebook.py` → rebuild →
   `python tools/finalize.py` → refresh the bundle in Downloads.
2. **Commit** on branch `llm/assignment-1a` (worktree `C:\dev\ai-ml-llm1a`): copy `solution/` (with `runs/full/`,
   `git add -f` for the HTML), `../overview.html`, `../.gitignore`, the template fix. **Ask Ravi before pushing.**
   Corpus/JSONL/workdir stay out. Then the worktree can be removed.
3. Submit D1–D4 on Taxila by **19-Dec** (see `ACCEPTANCE.md`).

Earlier runbook notes (GPU server):
- Kubeflow `kubeflow-csisrlab.bits-pilani.ac.in` → Notebooks → `llm1a` (image jupyter-pytorch-cuda-full, 1 GPU, 4 CPU,
  8 Gi, workspace volume `llm1a-workspace` at /home/jovyan, which keeps code, PDFs, data and the HF cache). Book a
  Prayogshala slot first. Packages in /opt/conda reset with the server: `bash setup_kubeflow.sh` (~10–15 min), then
  `nohup env CC=$(which gcc) USE_HUB_KERNELS=NO python run.py --profile full --kernel llm1a > run_full.log 2>&1 &`.

## Commands
```bash
X=~/.venvs/llm1a-x64/Scripts/python.exe          # laptop Python (Git Bash path)
cd "/c/dev/ai-ml/llm-engineering/assignments/1A - CPT and QLoRA/solution"
$X tools/build_notebook.py                        # rebuild solution.ipynb after editing cells
$X run.py --profile debug --kernel llm1a          # ~5 min: every cell, 2 steps
$X run.py --profile smoke --kernel llm1a          # ~1-1.5 h on the laptop CPU
```

## Where things are
| What | Path |
|---|---|
| Solution (in git) | `llm-engineering/assignments/1A - CPT and QLoRA/solution/` |
| Work directory (data, checkpoints, reports; git-ignored) | `1A - CPT and QLoRA\workdir\` (laptop; found through the user env var `LLM1A_WORKDIR`. On the GPU server it is `~/llm_assignment_1a`) (`domain_pdfs`, `raw_txt`, `domain_corpus`, `data`, `runs/<profile>`, `reports/<profile>`) |
| Executed notebooks + HTML | `solution/runs/<profile>/` (debug run present, partial) |
| Scratch (benchmarks, logs, dumps, server bundles) | `workdir\scratch\` |
| Hugging Face cache | `C:\Users\ravir\.cache\huggingface\hub\models--Qwen--Qwen2.5-0.5B` |

## Not committed yet
`solution/` (all of it), the template download fix in `practice.ipynb`, and `overview.html`. All of these are
in the working tree of the `ai-ml` repo, which was on branch `api-driven/assignment-1` with unrelated work in progress.
The repo's `.gitignore` excludes `*.html`, so `overview.html` and the HTML exports in `solution/runs/` need `git add -f`
(that's how `explainer.html` was added).
