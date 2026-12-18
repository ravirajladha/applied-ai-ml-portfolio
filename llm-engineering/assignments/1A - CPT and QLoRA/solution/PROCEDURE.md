# Assignment 1A: procedure, decisions and run log

This file records **how** the assignment was done: the environment, every step's purpose, inputs, outputs and
checks, every decision with its reason, and the results of each run. The code itself is in `solution.ipynb`.
The original template (`../practice.ipynb`) is left untouched.

| File | Role |
|---|---|
| `solution.ipynb` | The deliverable notebook: all 17 TODOs implemented, plus evaluation extras |
| `run.py` | Runs the notebook headlessly (GPU server or laptop) and exports HTML |
| `requirements.txt` | Tested library versions |
| `runs/<profile>/` | Executed notebook, HTML export, reports, `run_info.json` for each run |
| `PROCEDURE.md` | This file |
| `STATUS.md` | Where work stopped and the next steps |
| `tools/build_notebook.py` | Source of `solution.ipynb`: edit cells there, then rebuild (written inferences are kept) |

---

## 1. Strategy

1. **One notebook, two run profiles.** `smoke` runs the identical code on a CPU laptop with short training and small
   evaluation samples. It exists to catch every bug before GPU time is spent. `full` is the graded run on a GPU.
   The profile is chosen automatically (GPU visible → `full`) or forced with `RUN_PROFILE`.
2. **Data steps are profile-independent.** Steps 1, 2 and B1 produce the same corpus, blocks and JSONL on any machine,
   so the numbers reported for them are final after the first run.
3. **Everything measurable is saved.** Each run writes CSV tables, PNG plots and `metrics.json` to
   `reports/<profile>/`, and `run.py` copies them into `runs/<profile>/reports/` next to the notebook.
4. **Go beyond the minimum where it makes the evidence stronger** (§4), without spending marks-free time on the
   optional extension.

## 2. Environments

### 2a. Development laptop (smoke profile)
| | |
|---|---|
| CPU | Snapdragon X (ARM64, 8 cores), 15.6 GB RAM, **no CUDA GPU** |
| Python env | `~/.venvs/llm1a-x64`: Anaconda Python 3.13 (x64, runs under Windows' x64 emulation) with the packages in `requirements.txt`; Jupyter kernel `llm1a` |
| Why x64 and not native ARM | Native ARM PyTorch works, but **PyArrow has no Windows-ARM build**, and `datasets` (needed by `trl`'s `SFTTrainer`) requires it. Measured speed was equal or better under emulation (one 1×256-token training step: 14 s x64 vs 16 s native), so the full stack runs unchanged |
| 4-bit on CPU | `bitsandbytes` 0.50 loads NF4 on CPU (0.45 GB, 1,081,344 trainable = 0.218%), but one training step took **226 s** vs ~14 s unquantized. So the smoke profile trains Adapter B on the fp32 model and only *measures* the 4-bit footprint |
| Memory | About 3.5 GB of RAM was free with a browser and an editor open. The smoke profile therefore uses the Adafactor optimizer for CPT (no ~4 GB AdamW state) and loads one model at a time in evaluation |

Set up the laptop environment:
```bash
C:\ProgramData\anaconda3\python.exe -m venv --system-site-packages %USERPROFILE%\.venvs\llm1a-x64
%USERPROFILE%\.venvs\llm1a-x64\Scripts\python.exe -m pip install transformers peft trl datasets accelerate pymupdf langdetect bitsandbytes ipykernel nbclient
%USERPROFILE%\.venvs\llm1a-x64\Scripts\python.exe -m ipykernel install --user --name llm1a
%USERPROFILE%\.venvs\llm1a-x64\Scripts\python.exe run.py --profile smoke --kernel llm1a
```

### 2b. GPU server runbook (Pragyoshala, full profile)
```bash
# 1. a clean environment (conda shown; venv works the same)
conda create -n llm1a python=3.11 -y && conda activate llm1a
# 2. a CUDA build of PyTorch matching the server's driver (check: nvidia-smi), e.g.
pip install torch --index-url https://download.pytorch.org/whl/cu121
# 3. the rest
pip install -r requirements.txt
python -m ipykernel install --user --name llm1a
# 4. sanity check: GPU visible, bf16 support, free memory
python -c "import torch;print(torch.cuda.get_device_name(0), torch.cuda.get_device_capability(), torch.cuda.mem_get_info())"
# 5. run inside tmux (or nohup) so a dropped SSH session does not kill training
tmux new -s llm1a
python run.py --profile full --kernel llm1a --workdir ~/llm_assignment_1a 2>&1 | tee run_full.log
#    detach: Ctrl-b d · re-attach: tmux attach -t llm1a
# 6. collect: runs/full/solution_full.ipynb + .html, ~/llm_assignment_1a/data/instruction_dataset.jsonl,
#    ~/llm_assignment_1a/domain_corpus.zip
```
If the server has no internet access, copy `~/llm_assignment_1a/domain_pdfs/` and the Hugging Face cache
(`~/.cache/huggingface/hub/models--Qwen--Qwen2.5-0.5B`) over first. Downloads are skipped when the files exist.

The setup cell sizes the CPT micro-batch from the GPU's memory and keeps the effective batch at 16 sequences:
| GPU memory | micro-batch × accumulation |
|---|---|
| ≥ 40 GB (A100 40/80 GB) | 8 × 2 |
| ≥ 20 GB (A10, L4, RTX 4090) | 4 × 4 |
| < 20 GB (T4, V100 16 GB) | 2 × 8 |

---

## 3. Step-by-step procedure

### Step 1: Data collection, extraction, cleaning (2 marks)
- **Input:** 25 public PDFs (24 RHEL 9 guides, the Ubuntu Server guide), listed in the notebook's `SOURCES`.
- **Do:** download with retries and a check that each file really is a PDF; save a manifest with MD5s; extract each
  page with PyMuPDF; normalise (remove lines repeated on ≥ 30% of a document's pages, re-join wrapped lines); filter
  pages by length (≥ 50 words), boilerplate/TOC, exact duplicates (MD5 of normalised text) and language (`langdetect` = `en`).
- **Check:** the page count never rises from one filter to the next (assert); the audit table shows 3 removed pages
  per filter; the per-document table shows nothing was wiped out by mistake.
- **Output:** `domain_corpus/*.txt` (deliverable 4), `reports/cleaning_stats.csv`, `cleaning_funnel.png`, `pdf_manifest.csv`.
- **Decisions:** filter *pages*, not documents (one bad page should not drop a 400-page guide). 50 words ≈ 3–4
  sentences: lower keeps title pages, much higher drops short but useful command pages. Exact dedup only; near-duplicate
  detection (MinHash/Jaccard) is noted as a limitation.

### Step 2: Tokenization and packed dataset (2 marks)
- **Do:** load the Qwen2.5 tokenizer (never a new one); *before* packing, hold out one **contiguous window of pages
  worth ~10% of the tokens from every document** (seeded position; the pages before and after it become two training
  segments); wrap each document in BOS/EOS (`<|endoftext|>`, which Qwen uses for both); concatenate; cut into
  512-token blocks, dropping the short tail; save as Parquet.
- **Check:** asserts on the first/last token and on every block's length; tokens ÷ 512 = block count; the held-out
  share of tokens is 8–12%. The eval blocks are shuffled (seeded) so any first-N slice samples every manual.
- **Output:** `data/cpt_train_512.parquet`, `data/cpt_eval_512.parquet`, `reports/tokenization_stats.csv`
  (includes the compute that per-page padding would have wasted).
- **Decisions:** 512 tokens: attention memory grows with length², and 512 keeps a T4 comfortable. Splitting whole pages
  before packing prevents eval leakage inside a block (see decision 10 for why not whole documents).

### Step 3: Model loading and architecture inspection (2 marks)
- **Do:** `AutoModelForCausalLM.from_pretrained` in fp32; count trainable parameters; read the architecture from the
  config; check that the lm_head rows equal `vocab_size`, and whether lm_head shares memory with the input embedding (tied);
  estimate full fine-tuning memory; generate 3 baseline answers (greedy, so repeatable).
- **Output:** architecture table, `reports/baseline_outputs.csv`.
- **Decisions:** fp32 master weights everywhere (bf16 *storage* would round away 2e-5 updates; a T4 has no bf16);
  bf16 *mixed precision* on Ampere+.

### Step 4: CPT training loop and loss analysis (2 marks)
- **Do:** `PackedDataset` returns `input_ids`, an all-ones `attention_mask`, `labels = input_ids`; `LossRecorder`
  (a `TrainerCallback`) captures the training loss, learning rate and held-out loss; a step-0 evaluation records the
  pretrained starting point; then one epoch with AdamW, LR 2e-5, 5% warmup, cosine decay, weight decay 0.01,
  gradient clipping 1.0, effective batch 16, and gradient checkpointing.
- **Check:** the first loss is about 2–4 (≈ 11.9 = ln(151,936) would mean random weights); held-out loss falls with training loss.
- **Output:** `runs/<profile>/cpt_model/` (checkpoint + tokenizer + `cpt_training_summary.json`),
  `reports/cpt_loss_curve.png`, `cpt_log_history.csv`.

### Step 5: Perplexity and catastrophic forgetting (2 marks)
- **Do:** per-block cross-entropy on the held-out blocks for base and CPT (one model in memory at a time);
  PPL = e^mean loss; % drop; 95% bootstrap CI; share of blocks where CPT is better; general-English PPL on WikiText-2
  (quantitative forgetting); 3 general prompts with a fact-check rule (Degraded only if base had the fact and CPT lost it).
- **Output:** `reports/perplexity.csv`, `baseline_vs_cpt_outputs.csv`, `forgetting_check.csv`.

### B1: Instruction dataset (2 marks)
- **Do:** split the cleaned manuals at numbered headings; restore the real spelling of ALL-CAPS RHEL titles from the
  document's running text (NetworkManager, SELinux, BIND); question from the title (seeded templates), answer = the first
  ~160 words of the section, cut at a sentence end; skip generic titles (Prerequisites, Verification…), sections under 40
  words, sections that are mostly code/tables, and repeated questions; shuffle (seed 42); cap at 2,000; write JSONL; 80/20 split.
- **Check:** keys are exactly `instruction`/`response`; the split is 80/20; **every response is found verbatim in its
  source document** (grounding = 100%).
- **Output:** `data/instruction_dataset.jsonl` (deliverable 3), `instruction_train.jsonl`, `instruction_eval.jsonl`,
  `reports/instruction_lengths.png`.

### B2: QLoRA fine-tuning, Adapter B (2 marks)
- **Do:** load the CPT checkpoint in 4-bit NF4 with double quantization (GPU) and `prepare_model_for_kbit_training`;
  LoRA r=16, α=32 on `q_proj`/`v_proj`, dropout 0.05; `SFTTrainer` with the chat template and a fixed system prompt,
  prompt/completion data so that **loss is on answer tokens only**; LR 2e-4, cosine, 2 epochs, max length 512; held-out answer
  loss measured **before** (adapter disabled) and **after** training.
- **Output:** `runs/<profile>/qlora_adapter_B/`, `reports/sft_loss_curve.png`, `sft_log_history.csv`.

### B3: Evaluation analysis (1 mark)
- **Do:** the 3 domain prompts through base (raw), CPT (raw), CPT + chat without adapter, and CPT + Adapter B; then on
  held-out pairs: ROUGE-L F1 against the manual's answer, and a hallucination proxy (the share of options/commands
  in the answer that never occur in the corpus), with the adapter off vs on.
- **Output:** `reports/final_comparison.csv`, `b3_scores.csv`.

---

## 4. What goes beyond the template, and why

| Addition | Why it strengthens the submission |
|---|---|
| Run profiles + headless `run.py` | The same code is validated on a laptop and then run on the server without edits; a dropped SSH session can't kill it (tmux) |
| Download retries + PDF check + MD5 manifest | Reproducible corpus; silent HTML error pages can't sneak in |
| Cleaning audit (removed examples, per-document table) | Shows the filters remove junk, not content |
| Padding-waste measurement | Answers the "packing vs padding" question with a number |
| Held-out loss during CPT, step-0 evaluation, LR plot | Shows generalisation, not just training loss, and the schedule actually used |
| Bootstrap CI + % of blocks improved | Says whether the PPL drop is larger than noise |
| WikiText-2 perplexity | Measures forgetting with a number, not only 3 prompts |
| Answer-only loss, fixed system prompt | The standard SFT practice; the model is trained on answering, and train/inference formats match |
| Adapter on/off evaluation, ROUGE-L, hallucination proxy | Isolates what the adapter adds, with numbers |

## 5. Decision log

| # | Decision | Reason |
|---|---|---|
| 1 | Domain: Variant 5 (IT helpdesk), 24 RHEL 9 guides + the Ubuntu Server guide | Free, public, clean, well-structured; numbered sections make grounded Q&A pairs easy |
| 2 | Model: `Qwen/Qwen2.5-0.5B` base | Fits a T4 for *full* CPT; ungated; has a chat template for Part B |
| 3 | Block size 512 | Attention memory grows with length²; keeps a T4 comfortable |
| 4 | fp32 weights, bf16 mixed precision only on Ampere+ | bf16 storage rounds away small updates; T4 lacks bf16 |
| 5 | CPT LR 2e-5, 5% warmup, cosine, 1 epoch | Adapt without erasing general knowledge (re-warm / re-decay) |
| 6 | Adapter B (r=16, α=32, q/v) | The stated quality/cost balance; the assignment needs one |
| 7 | Heuristic instruction data, not LLM-generated | Free, reproducible, 100% grounded; its weaknesses are discussed |
| 8 | Smoke profile: Adafactor, LoRA without 4-bit on CPU | Laptop RAM and the lack of CPU 4-bit kernels; the GPU profile uses AdamW + true QLoRA |
| 9 | Laptop Python env: x64 under emulation | Windows-ARM has no PyArrow build; emulation was not slower |
| 10 | Held-out set = a contiguous ~10% window of pages from **every** document, not 10% of documents (09-Dec) | 10% of documents = 2 small manuals = 0.75% of tokens (27 blocks) on two topics only: a noisy, unrepresentative perplexity. Per-document windows give ~10% of tokens over all 25 manuals. Contiguous windows touch training text only at two page boundaries per manual, which keeps leakage small, and whole pages mean no block mixes train and eval |
| 11 | B1 question titles: restore each word's casing from the document body (09-Dec) | RHEL headings are ALL CAPS in the PDFs; `capitalize()` produced "configuring networkmanager", "pcp archives". The most common spelling in running text (headings and sentence starts excluded) restores product names and acronyms, so questions read like real user questions and match the casing used in answers |
| 12 | B1 reuses saved generator outputs when the passages and generator match; the parser stops an answer at the next pair's `"type"` key, and pairs with leftover JSON keys are rejected (18-Dec) | An outside review found 9 of 195 pairs with other pairs glued into the answer. Generation is sampled, so regenerating would change the whole dataset; reusing the 15-Dec outputs means only the parser/filter fix changes it (195 → 237 clean pairs, 25 of 25 documents) |
| 13 | Every B1 pair that passes the filters is read against its passage; wrong ones are listed in the notebook and removed, then the balance caps run again (18-Dec) | Code filters check form, not truth: 26 of 232 pairs had wrong commands or facts. Removing after the caps and re-capping can only drop pairs, so every kept pair has been read |

## 6. Run log and results

| Run | Date | Machine | Profile | Status | Duration |
|---|---|---|---|---|---|
| 1 | 08-Dec-2026 | laptop, CPU | debug | data steps + model audit OK; kernel died in the CPT cell (see STATUS.md) | ~2 min to the crash |
| 2 | 09-Dec-2026 | laptop, CPU | debug | **all 26 cells OK** after the new eval split; CPT cell no longer kills the kernel (Chrome still open, ~1.5 GB free at start) | 11.5 min |
| 3 | 09-Dec-2026 | laptop, CPU | smoke | stopped on purpose during CPT (laptop RAM); debug already covers every cell, so we go straight to the GPU | ~15 min |
| 4 | 09-Dec-2026 | BITS virtual lab (Kubeflow), A100-SXM4-80GB | debug | **26/26 OK** after the lab environment fixes (§7) | 3.6 min |
| 5 | 09-Dec-2026 | same | full | **26/26 OK**: 203 CPT steps, 200 QLoRA steps; PPL on 300 held-out blocks, B3 on 50 pairs | 17.0 min |
| 6 | 09-Dec-2026 | same | full (v2) | **26/26 OK, the graded run**: PPL on all 372 blocks (10.57 → 6.96, −34.2%) + 200 WikiText-2 blocks (+10.8%); B3 on 100 pairs (ROUGE-L 0.114 → 0.175; unsupported options 21.5% → 26.3%; junk-token loops 62 → 0), every answer in `b3_answers.csv`. Training numbers equal run 5 (seeded); a few greedy answers differ (GPU non-determinism). Run 5 kept in `workdir/scratch/run5_full/` | 28.0 min |

Results (from `runs/<profile>/reports/metrics.json`; full = run 5):

| Measure | full (GPU, run 5) |
|---|---|
| raw → clean pages | 4,864 → 4,457 (length filter −223 is the biggest cut) |
| total tokens · train/eval blocks | 1,848,761 · 3,238 / 372 (held-out = 10.3% of tokens, all 25 manuals) |
| trainable parameters | 494,032,768 (24 layers, 14 heads / 2 KV, hidden 896, head dim 64) |
| CPT first → last loss · steps · time | 2.353 → 1.842 (held-out 2.322 → 1.910) · 203 · 1.4 min; plateau from step 121 |
| domain PPL base → CPT (% drop) | 10.69 → 7.09 (−33.6%); CPT better on 99.7% of blocks |
| general PPL change | WikiText-2 17.32 → 19.18 (+10.7%) |
| forgetting verdicts | Retained × 3 |
| pairs · train/eval | 2,000 · 1,600 / 400, 100% grounded, avg 203 tokens |
| LoRA trainable % | 0.218% (1,081,344), adapter 2.2 MB, NF4 base 0.72 GB, peak 2.27 GB |
| held-out answer loss, no adapter → adapter B | 2.159 → 1.879 |
| ROUGE-L / unsupported options, no adapter → adapter B | 0.119 → 0.175 / 27.8% → 39.1% (50 pairs) |

## 7. Issues met and how they were solved

| Issue | Fix |
|---|---|
| No PyArrow wheel for Windows-ARM, so `datasets`/`trl` cannot install natively | x64 Python under emulation (same speed) |
| 4-bit training on CPU: 226 s per step | Smoke profile trains LoRA unquantized; 4-bit footprint still measured; true QLoRA on the GPU |
| Only ~3.5 GB of RAM free on the laptop | Adafactor for smoke CPT; one model in memory at a time during evaluation |
| `docs.redhat.com` returns **HTTP 403** to Python's `urllib` (and to browser-like headers), so every PDF download failed (the template has the same problem) | Download with `curl`, which the server accepts and which ships with Windows 10+, Linux and Colab; `urllib` only as a fallback; every file is checked to start with `%PDF`. Fixed in the template's download cell too |
| `huggingface_hub` 2.6 crashed while downloading the tokenizer (`TypeError: process() takes no keyword arguments`): its HTTP client needs **Brotli ≥ 1.2**, but the environment saw Anaconda's Brotli 1.0.9 | `pip install "brotli>=1.2"` inside the venv (pinned in `requirements.txt`) |
| HTML export: nbconvert's `lab` template not found (templates sat in Anaconda's folder, outside the venv) | Re-installed nbconvert inside the venv; `run.py` now falls back to the `classic` template and never loses a finished run over an export error |
| `run.py` crashed on its final log line (`UnicodeEncodeError`, cp1252 can't print "→") when stdout was redirected to a file on Windows; the notebook itself had finished | `run.py` reconfigures stdout/stderr to UTF-8 |
| BITS virtual lab (Kubeflow, A100 80 GB, driver 535 = CUDA 12.2): `pip install -r requirements.txt` pulled torch 2.15 built for **CUDA 13**, which this driver cannot run | Stopped it; torch pinned to **2.6.0+cu124** (trl 1.19 needs ≥ 2.6) with matching torchvision/torchaudio, locked with a constraints file (`-c keep_torch.txt`) |
| Image's SciPy failed on import (`All ufuncs must have type numpy.ufunc`), then pyarrow 26 refused NumPy 1.26 | NumPy 2.2.6 + SciPy 1.15.3 (`--no-deps`) |
| Triton (first optimizer step) `Failed to find C compiler` | `conda install -c conda-forge gcc gxx`, `export CC=$(which gcc)` |
| `apply_chat_template requires jinja2>=3.1.6` (image has 3.1.5) | `pip install -U "jinja2>=3.1.6"`, added to `requirements.txt` |
| Lab packages live in `/opt/conda`, outside the workspace volume, so they reset when the server stops | `setup_kubeflow.sh` redoes every fix above in one command; data, checkpoints and the HF cache stay on the volume (`~`) |
| `HfHubHTTPError 429 Too Many Requests` on `kernels-community/activation` during B3 generation: transformers 5 fetches "hub kernels" for GPU layers, and the lab shares one IP | `USE_HUB_KERNELS=NO` set in the setup cell (plain PyTorch layers, same as on CPU, no Hub calls) |
| A rebuild kept the notebook's old inference text over newer text in the builder (an added Step 1 sentence was silently dropped) | The builder is now the source of truth; notebook text is kept only where the builder cell is still `_pending run_` |
| A late-cell bug would waste a long run | A `debug` profile (2 steps everywhere, a few minutes) runs every cell before any long run |
| B1 fallback regex read an answer lazily up to the next `}` or `]`; when the generator dropped a `}`, the next two pairs became part of the answer (9 of 195 pairs; our spot-check had counted 2) | Lookahead on the answer's end (`}`, `]`, `{` or the next `"type"`) + a leftover-JSON filter; replayed offline on the saved outputs before any GPU run |
| Red Hat updated its guides between 8-Dec and 19-Dec: a fresh download gave 39.4 MB / 4,909 pages instead of 39.2 MB / 4,864, which changes the corpus, the passages and therefore the reviewed dataset | Run interrupted; the original PDFs (MD5 identical to the A100 manifest) copied into the run's `domain_pdfs/` first, since only the download step is cached. Reproducible runs need a pinned copy of the source PDFs |
| `finalize.py` matched headings `#### ✍️ Inference` after the emoji was removed, so it would have replaced nothing, silently | Matches `#### Inference` and asserts all 8 cells were replaced |
