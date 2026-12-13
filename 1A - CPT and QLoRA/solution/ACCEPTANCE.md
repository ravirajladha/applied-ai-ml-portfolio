# Assignment 1A: acceptance checklist

Every requirement of the brief (`../../Assignment 1A - CPT and SFT.pdf`), where the notebook meets it, and the
evidence from the graded run. **Graded run:** `runs/full/solution_full.ipynb` / `.html`, profile `full`,
NVIDIA A100-SXM4-80GB (BITS virtual lab, Kubeflow), 09-Dec-2026, run v2 (28 min).

Status: ✅ met and verified in the run · 🔄 met, numbers refreshed after the second full run · ⏳ still to do

## General
| # | Requirement | Where | Evidence | Status |
|---|---|---|---|---|
| G1 | One domain from the Enterprise Variants, the same corpus in Part A and B | title cell, Step 1, B1 | Variant 5, IT Helpdesk & Incident Resolution; B1 is built from the Step 1 corpus | ✅ |
| G2 | Model chosen for the GPU available | title cell, Step 3 | Qwen2.5-0.5B (494M); fits a T4, trained on an A100 | ✅ |
| G3 | One tokenizer throughout, never mixed | Step 2, B2 | Qwen2.5 tokenizer saved with the CPT checkpoint and reloaded for B2 | ✅ |
| G4 | Detailed inference and justification for every task | 8 ✍️ Inference cells | Steps 1–5, B1–B3, all written from the run's outputs | ✅ |

## Part A: Continual Pre-Training (10 marks)
| # | Requirement | Where | Evidence | Status |
|---|---|---|---|---|
| 1.1 | Collect domain PDFs | Step 1a | 25 PDFs (24 RHEL 9 guides + Ubuntu Server), 39.2 MB, MD5 manifest | ✅ |
| 1.2 | Extract text page by page, one `.txt` per document | Step 1b | PyMuPDF, 4,864 pages, `raw_txt/*.txt` | ✅ |
| 1.3 | Length filter, deduplication, language filter (English) | Step 1c | 4 filters + header/footer normalisation | ✅ |
| 1.4 | Document counts before and after each step | Step 1c table | documents, pages and words per step: 25 docs kept, 4,864 → 4,457 pages | ✅ |
| 1.5 | Step with the greatest impact | Step 1 inference | length filter, −223 pages | ✅ |
| 2.1 | Pretrained tokenizer, no custom tokenizer | Step 2 | `AutoTokenizer.from_pretrained(MODEL_ID)` | ✅ |
| 2.2 | BOS/EOS around every document | Step 2, `doc_to_ids` | asserted: first token BOS, last token EOS | ✅ |
| 2.3 | Pack into one stream, fixed-length chunks | Step 2, `pack` | 512-token blocks, every block length asserted | ✅ |
| 2.4 | Save as Parquet | Step 2 | `data/cpt_train_512.parquet`, `cpt_eval_512.parquet` | ✅ |
| 2.5 | Report total tokens, average document tokens, packed sequences | Step 2 table | 1,848,761 · 73,838 · 3,238 train + 372 eval | ✅ |
| 3.1 | `AutoModelForCausalLM.from_pretrained()`, precision and gradient checkpointing | Step 3, Step 4 | fp32 weights + bf16 mixed precision on A100, gradient checkpointing; the bf16-on-T4 deviation is justified | ✅ |
| 3.2 | Trainable parameter count | Step 3 | 494,032,768 | ✅ |
| 3.3 | Layers, heads, hidden size, head dimension | Step 3 table | 24 · 14 (2 KV) · 896 · 64 | ✅ |
| 3.4 | lm_head output = vocabulary size | Step 3 | 151,936 = `config.vocab_size`, asserted | ✅ |
| 3.5 | Baseline on 3 domain prompts, saved | Step 3 | `reports/baseline_outputs.csv` | ✅ |
| 4.1 | PyTorch Dataset over the packed data | Step 4, `PackedDataset` | input_ids, attention_mask, labels | ✅ |
| 4.2 | Custom TrainerCallback capturing loss at every logging step | Step 4, `LossRecorder` | `logging_steps=1`, 203 losses + 11 held-out losses | ✅ |
| 4.3 | Loss curve, start ≈ 2–4, plateau identified | Step 4 plot + inference | starts 2.353; plateau from step 121 | ✅ |
| 4.4 | Save final CPT model + tokenizer | Step 4 | `runs/full/cpt_model/` (1.99 GB) | ✅ |
| 5.1 | 10% held out, never seen in CPT | Step 2 split | 10.3% of tokens, one window per manual, split before packing | ✅ |
| 5.2 | Base PPL, CPT PPL, % drop (cross-entropy, no gradients) | Step 5A | 10.57 → 6.96, −34.2% on all 372 blocks, 95% bootstrap CI | ✅ |
| 5.3 | 3 general prompts, side-by-side table with Retained/Degraded verdicts | Step 5B | 3 × Retained + WikiText-2 PPL +10.7% | ✅ |

## Part B: QLoRA instruction fine-tuning (5 marks)
| # | Requirement | Where | Evidence | Status |
|---|---|---|---|---|
| B1.1 | Source = cleaned Step 1 `.txt` files, suitable size | B1 | 2,000 pairs from `domain_corpus/` | ✅ |
| B1.2 | JSONL with `instruction` / `response` | B1 | keys asserted; `instruction_dataset.jsonl` | ✅ |
| B1.3 | Method stated (heuristic or LLM + exact prompt) | B1 + collapsible cell | heuristic; the LLM prompt template is included as the alternative | ✅ |
| B1.4 | 80/20 split, counts reported | B1 | 1,600 / 400, seed 42 | ✅ |
| B2.1 | transformers + peft + bitsandbytes 4-bit | B2 | NF4 + double quant, `prepare_model_for_kbit_training` | ✅ |
| B2.2 | One adapter from the table | B2 | Adapter B: r=16, α=32, q_proj+v_proj | ✅ |
| B2.3 | SFTTrainer with the model's chat template | B2 | prompt/completion format, loss on answer tokens only | ✅ |
| B3.1 | Adapter on the same 3 domain prompts, observations | B3 | four-way comparison + 100 held-out questions scored, every answer in `b3_answers.csv` | ✅ |

## Deliverables
| # | Deliverable | File | Status |
|---|---|---|---|
| D1 | Notebook with outputs | `runs/full/solution_full.ipynb` (inferences merged by `tools/finalize.py`) | ✅ |
| D2 | HTML export with outputs | `runs/full/solution_full.html` | ✅ |
| D3 | `instruction_dataset.jsonl` | work dir `data/instruction_dataset.jsonl` (not in git) | ✅ |
| D4 | `domain_corpus/*.txt` | work dir `domain_corpus/` and `domain_corpus.zip` (not in git) | ✅ |

## Still to do (Ravi)
1. ✅ Run 2 (v2) downloaded; Step 5 and B3 refreshed; `tools/finalize.py` run (09-Dec).
2. ✅ Group names and BITS IDs in the title cell (09-Dec).
3. ⏳ Decide on the version to submit (recommended: this `solution/`, not the older `submission/` on the branch).
4. ⏳ Approve the commit and push (branch `llm/assignment-1a`; corpus and JSONL stay out of the public repo).
5. ⏳ Submit D1–D4 on Taxila by **Sat 19-Dec-2026**. Ready-made bundle (run 5): `Downloads\LLM_Assignment_1A_submission\`.
