# Assignment 1A: where we stopped

## PARKED (19-Dec-2026): submitted on Taxila as Group 102, done
- **Submitted:** `Group102_LLM_Assignment_1A.zip` (notebook + HTML, report, `instruction_dataset.jsonl` with 195 pairs, `domain_corpus/` with 25 files, `lab_gpu_unavailable/` screenshots).
  Graded run: Colab T4, PPL 10.57 → 6.95 (−34.2%), WikiText +10.6%, B1 195 pairs, B2 loss 2.266 → 1.877, B3 ROUGE-L 0.092 → 0.162. Estimated 13.5/15.
- Copy of what was submitted (without dataset and corpus): `solution/runs/submitted/`.
- **To learn from it later** (Ravi will study it when time allows), read in this order:
  `../overview.html` (team guide) → `../explainer.html` + `../practice.ipynb` (template with TODOs) → `solution/runs/submitted/*.html` (what we handed in) → `PROCEDURE.md` (every decision and its reason).
- **Not run yet, kept for a future rerun:** `tools/build_notebook.py` has three fixes that passed debug but never had a GPU run: better cleaning, the 190-pair reviewed B1, and EOS-terminated SFT, which should stop B3's looping answers. Run it in the `full` profile on any 16 GB GPU (about 60 min); steps in `RERUN-COLAB-19DEC.md`.
- Raw data and checkpoints live only in the local `../workdir/` (git-ignored).

## 19-Dec 05:00: SUBMIT THIS: text-only fix, no rerun (Ravi's choice)
- Graded run unchanged (Colab T4, outputs byte-identical). Rewritten: Step 1 inference (one answer: the length filter; residual noise as a limitation plus its fix), B1 inference (second read = 6 rows marked, 3%; the 21% template *flagged* as the instructor's rule asks), B3 headings, and a Hardware row in the title (lab GPU unschedulable). Report updated to match.
- Zip `../submission/Group102_LLM_Assignment_1A.zip` = `Downloads\Group102_LLM_Assignment_1A.zip` (Taxila group 102) (34 files, adds `lab_gpu_unavailable/` with 2 Kubeflow screenshots). Backup of the previous zip is in `workdir/scratch/review4/final/`.
- NOTE: `tools/build_notebook.py` now also holds **code fixes that were never run** (new cleaning, 190-pair B1, EOS-terminated SFT; debug passed). `solution.ipynb` therefore no longer matches the submitted run. Rerun it before using it as a source for the executed notebook.

## 19-Dec (later): why the estimate is 13.2/15, not 15 (review of the final zip)
Marks lost are mostly in places where the notebook itself says something is still wrong:
1. B3: 19/39 adapter answers loop with junk tokens and 2 of the 3 domain prompts are wrong. Cause: `<|im_end|>` is untrained in the base model and q/v-only LoRA can't learn it.
   Fix: `modules_to_save=['embed_tokens','lm_head']` or end answers with `<|endoftext|>`, then rerun B2/B3.
2. B1: the dataset ships known-wrong rows (14, 28, 48, 181, 124, 125) and the "difference between" template is at 21%, over the instructor's 20% limit.
   Fix: drop the rows and cap 4-word openings, then rerun B2/B3. The saved 7B generations are still reused.
3. Step 1: the inference lists cleaning defects that were not fixed (page counters, TOC pages, about 2,400 hyphen splits) and gives two different answers for the "greatest impact" filter.
4. Steps 2/3: two justified deviations: 512-token blocks instead of the context window, and fp32 instead of bf16 on the T4.
**04:50: all fixes are in the builder, debug passed (30/30, 4.7 min). Waiting for Ravi's Colab T4 full run** (`RERUN-COLAB-19DEC.md`, notebook `Downloads\Assignment_1A_CPT_QLoRA.ipynb`).
- Step 1: page counters, dot leaders, section-number lines and WIP stubs are removed; line-end hyphens are re-joined, checked against the document's own vocabulary. Biggest impact is now one answer, by words (debug: boilerplate/TOC, 31,751 words).
- Step 3: gradient checkpointing is switched on at load.
- B1: the saved 7B passages and outputs are reused as saved, because the new cleaning changed the passages. 10 more removals from the second read, plus a 20% cap on the "difference between" template → **190 pairs (75/69/46), 25 docs, 152/38**. The 5 pairs that entered the set were hand-checked: all correct.
- B2: answers end with `<|endoftext|>` (`<|im_end|>` is untrained in the base model). A CPU test was too slow to finish, so the Colab run shows the effect. `trainable_token_indices` can't be used because the TRL 1.20 fused lm_head breaks it.
- After the run: rewrite all 8 inferences (Part A numbers change too), `finalize.py` on the downloaded notebook, report (`tools/content.py`), ACCEPTANCE, submission zip.

## 19-Dec: FINAL = Colab T4 run under the BITS account (submit this)
- Lab GPU queue full, so the graded run is Google Colab T4, BITS Google account (`2025aa05974@wilp...`), notebook in
  that Drive. Red Hat had changed the PDFs (fresh download 4,909 pages), so the original 8-Dec PDFs were uploaded to
  the BITS Drive (`llm_assignment_1a/domain_pdfs`, MD5 set checksum fe3f5011...) and the A100 generator outputs to
  `data/` (+ meta). Run: 30 code cells 1–30 in order, no errors, CPT 35.1 min.
- Results: PPL 10.57 → 6.95 (−34.2%), WikiText +10.6%; B1 195 pairs all hand-checked (77/70/48, 25 docs, 156/39);
  B2 2.266 → 1.877; B3 ROUGE-L 0.092 → 0.162, wins 32/39, loops 32 → 19, unsupported 10.8% → 14.1%.
- Steps 3–5 + B1–B3 inferences and the report rewritten from this run; finalize.py fixed (emoji heading match).
  Submission rebuilt (`../submission/`, zip 29 files); 15-Dec version backed up in `workdir/scratch/submission_15dec_backup/`.
- Second independent grader review of the final zip: est. 13.2/15. Verified and fixed in text only (no rerun, dataset
  left exactly as trained): hand-review claim softened + residual bad rows listed (14, 28, 48, 181, 124, 125, overlaps),
  21% "difference between" template disclosed, funnel row "+11 re-cap", B3 stop-token diagnosis (`<|im_end|>` untrained
  in base Qwen2.5: embedding norm 0.301 = padding rows vs 0.461 median), hyphenation splits disclosed (~2,400),
  unverifiable report claims removed. finalize.py now copies all markdown when code is identical.
- Final zip: `../submission/LLM_Assignment_1A.zip` = `Downloads\LLM_Assignment_1A.zip` (29 files, hashes match).
- Left: Ravi uploads on Taxila today (19-Dec); commit on `llm/assignment-1a` (ask before push).

**Updated 09-Dec-2026, about 19:45 · due Sat 19-Dec-2026**
Resume with the skill **`/llm-assignment-1a`** (it reads this file first).

## One-line status
**09-Dec 21:15: DONE except submission.** Graded run = v2 (`runs/full/`, A100, 26/26, 28 min); every ✍️ Inference
written from it and merged (`tools/finalize.py`); group names in the title cell; `ACCEPTANCE.md` all ✅.
Submission bundle: `Downloads\LLM_Assignment_1A_submission(.zip)`. Left: team review, commit + push (ask Ravi), submit by 19-Dec.

## 18-Dec: review fixes, GPU rerun of Part B needed (submit by 19-Dec)
Outside review of the 15-Dec submission (6 points). Done in the builder and the report source:
- **Glued pairs: 9 of 195, not 2.** The fallback regex in `parse_pairs` read an answer up to the next `}`, so an object
  with a missing `}` swallowed the next pairs. Fixed with a lookahead (the answer ends before `}`, `]`, `{` or the next
  `"type"`), plus a filter that rejects any pair still containing `"type":`/`"instruction":`/`"response":` (5 caught).
  Offline replay on the saved A100 generator outputs (`workdir/scratch/glue_fix/replay.py`): 1,046 pairs read (was
  925), 0 passages lost, **237 pairs (90 fact / 82 proc / 65 comp), 25 of 25 docs, 0 glued**.
- B1 now **reuses saved generator outputs** when the passages and generator match (`instruction_raw_generations.meta.json`);
  test profiles write `instruction_raw_generations_<profile>.jsonl`, so debug never overwrites them.
- "No overfitting" softened to "no sign of overfitting during this one epoch / in these steps" (notebook + report).
- Not changed: corpus stays a `domain_corpus/` folder (the brief asks for `domain_corpus/*.txt`); model weights are not
  a deliverable in the brief; junk tokens and wrong command options were already disclosed in B3.
- **Grader review (separate reviewer, whole files):** est. 12.75/15 before fixes. Verified and fixed in the builder:
  B1 hand review of all 232 pairs against their passages (26 wrong/non-answer, e.g. `sssdctl`, `selinux=0` for
  permissive, `ca: ipa`, offline/live migration backwards), listed in a new review cell, caps re-applied → **195 pairs,
  all read, 25 docs, 156/39, 0 rule violations** (`workdir/scratch/glue_fix/replay2.py`, `final_pairs.json`,
  `factcheck/verdicts.json`); non-answer filter; `max_colwidth=None`; GEN_PROMPT printed; B3 prints median ROUGE-L,
  loop count and per-question wins (loops on 15-Dec answers: 34/39 → 11/39); TODO markers stripped; final cells name
  only submitted files; 2.7× → 3.3×; tokens_seen fixed; 32K and Colab claims removed; Step 1 reports both units and
  discloses the Ubuntu page counters/TOC/WIP stubs (~4,900 words, 0.45%; Ravi chose not to rerun Part A for it).
- **After the run, rewrite:** B1 inference (old text still says "2 of 195" and quotes old pairs), B2, B3 (drop the
  "2,000 pairs" claim; use printed stats only), Step 4/5 if numbers moved, report (`tools/content.py`), ACCEPTANCE N3/N10/B1.
- **Next:** Ravi runs `RERUN-B1-FIX.md` on the lab GPU (bundle `Downloads\llm1a_rerun_bundle.zip`) → download
  `final_run.tar.gz` → check Part A numbers match 15-Dec → rewrite B1/B2/B3 inferences + report + ACCEPTANCE N10/B1 rows
  → finalize.py → new submission zip. Fallback if no GPU: Colab T4 with `GEN_MODEL=Qwen/Qwen2.5-7B-Instruct`.

## 15-Dec 00:30: FINAL = A100 run (submit this)
- Prayogshala A100, one clean run, 17.8 min, cells 1–29 in order, no errors. Part A identical to 09-Dec v2 (same PDFs):
  PPL 10.57 → 6.96 (−34.2%), WikiText +10.8%. B1: 7B generator, 355 passages, 925 → 195 pairs (78 fact / 66 proc /
  51 comp), 24 of 25 docs, 2 pairs with glued JSON (noted honestly). B2: 2.367 → 1.979 (30 steps). B3: ROUGE-L 0.092 → 0.160.
- All 8 inferences + report rewritten from this run. Submission: `../submission/LLM_Assignment_1A/` and
  `Downloads\LLM_Assignment_1A.zip`. Colab version kept as `Downloads\LLM_Assignment_1A_colab_backup.zip`.
- Raw results: `../workdir/runs/a100_final/`. Left: team spot-check read, submit on Taxila by 19-Dec, commit (ask before push).

## 15-Dec ~00:00: optional Prayogshala (A100, 7B generator) rerun (done, see above)
- Lab GPU free late 14-Dec. Bundle uploaded and set up; home disk is only 20 GB, so models live in `/tmp/hf_hub`
  (`export HF_HUB_CACHE=/tmp/hf_hub`; /tmp is wiped on restart). Debug profile passed on the server (all 29 cells,
  after relaxing the 80/20 assert for <20 pairs: done on the server with sed and in the builder).
- Next session: setup_kubeflow.sh → tmux → export HF_HUB_CACHE/CC/USE_HUB_KERNELS → download 7B + 0.5B → full run →
  tar final_run.tar.gz → Ravi downloads → rewrite Part A + B inferences, report, submission zip from that run.
- If it does not happen before 19-Dec: submit the Colab version below (`Downloads\LLM_Assignment_1A.zip`).

## 14-Dec 23:05: FINAL RUN DONE, submission folder built
- Final run: Google Colab free T4 (lab GPU queue blocked), notebook in Ravi's Drive. Part A: PPL 10.67 → 6.93 (−35.1%),
  WikiText +9.9%. B1 v2: Qwen2.5-3B-Instruct (auto on 16 GB GPU), tolerant JSON parser, joint 40% type / 20% opening caps
  → 120 pairs (48 comp / 41 fact / 31 proc), all 25 docs. B2: loss 2.594 → 2.259 (18 steps). B3: ROUGE-L 0.080 → 0.155.
  B1 filter + later cells were re-run in the same session after the parser fix (execution counts jump; noted in report).
- All inferences rewritten from this run (plain wording). Merged notebook = Colab outputs + builder markdown (code identical).
- **Submission:** `../submission/LLM_Assignment_1A/` (ipynb, html, report docx, instruction_dataset.jsonl, domain_corpus.zip)
  and `Downloads\LLM_Assignment_1A.zip`. Report source: `tools/content.py` + `tools/make_report.js` (scratch/docxgen has node_modules).
- Raw results: `../workdir/runs/colab_final/`.
- Left: team reads the 15 spot-check pairs, Ravi submits on Taxila by 19-Dec, commit (ask before push).

## 14-Dec update (B1 redo, run pending)
- Instructor note: pairs must be concise, own words, ≥30 words, no template >20%, factual/procedural/comparative, spot-check
  10–15. Old B1 failed (verbatim section text, 3 templates at ~25%, no comparative). **B1 rewritten** in
  `tools/build_notebook.py`: Qwen2.5-7B-Instruct generates 3 typed pairs per passage (prompt includes the required line),
  filters in code (≥30 words, ≤3 sentences, no 10-word copied run, paths/options must be in the passage, dedup, 20%
  opening cap), 15-pair spot-check table. Full profile: 600 pairs max, SFT 3 epochs. Emojis removed. B1/B2/B3 inferences
  reset to `_pending run_` (old text in `workdir/scratch/build_notebook.before_b1v2.py`).
- Not run anywhere yet (Ravi: runs only on the GPU server). Static checks pass (cells parse, filter unit test).
- Upload bundle: `Downloads\llm1a_server_bundle.zip`; steps in `RUN-ON-PRAYOGSHALA.md` (debug first, then full).
- Kubeflow: GPU busy ("Insufficient nvidia.com/gpu"); quota 8 CPU / 16 Gi total, so one server at a time; L40S needs a
  GPU-type toleration we have not found in the form. Retry `llm1a` at 22:00 on 14-Dec. Extra server `llm1a-l40s` to delete.
- Pankaj's 32K run reviewed: not used (50 blocks, notebook only displays CSVs). Comparison: `../team/comparison-512-vs-32k.png`.
- Next: run on GPU → download `final_run.tar.gz` → write B1–B3 inferences from real outputs (+ a short "Challenges and
  experiments" note crediting the 32K trial) → team spot-check → clean submission folder.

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
