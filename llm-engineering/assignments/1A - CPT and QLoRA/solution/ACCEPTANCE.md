# Assignment 1A: acceptance checklist

Every requirement of the brief (`../../Assignment 1A - CPT and SFT.pdf`), the Variant 5 sheet
(`../../Enterprise_Variants_All_Assignments.pdf`) and the instructor's note on the instruction dataset, with where the
notebook meets it and the evidence from the final run.

**Final run:** profile `full`, Tesla T4 (Google Colab, BITS account), 19-Dec-2026, code cells 1–30 executed in order,
no errors; original 8-Dec PDFs (MD5 checked), B1 reuses the saved 7B generator outputs. Raw outputs:
`../workdir/runs/colab_bits_19dec/`. Submission folder: `../submission/LLM_Assignment_1A/` (also
`Downloads\LLM_Assignment_1A.zip`).

Status: **Met** · **Met (deviation, justified)** · **Met (limitation disclosed)**

## General
| # | Requirement | Where | Evidence | Status |
|---|---|---|---|---|
| G1 | One domain from the Enterprise Variants, same corpus in Part A and B | title cell, Step 1, B1 | Variant 5, IT Helpdesk & Incident Resolution; B1 is generated from the Step 1 corpus | Met |
| G2 | Variant 5 data sources | Step 1 inference, report §2 | RHEL 9 admin guides + Ubuntu Server guide (two of the five listed); why the other three were not used is stated | Met |
| G3 | Model chosen for the GPU available | title cell, Step 3 | Qwen2.5-0.5B (494M) on an A100 | Met |
| G4 | One tokenizer throughout, never mixed | Step 2, B2 | Qwen2.5 tokenizer saved with the CPT checkpoint and reloaded for B2 | Met |
| G5 | Detailed inference and justification for every task | 8 Inference cells | Steps 1–5, B1–B3, all written from this run's outputs | Met |

## Part A: Continual Pre-Training (10 marks)
| # | Requirement | Where | Evidence | Status |
|---|---|---|---|---|
| 1.1 | Collect domain PDFs | Step 1a | 25 PDFs, 39.2 MB, 4,864 pages, MD5 manifest | Met |
| 1.2 | Extract text page by page, one `.txt` per document | Step 1b | PyMuPDF, `raw_txt/*.txt` | Met |
| 1.3 | Length filter, deduplication, language filter (English) | Step 1c | 4 filters + header/footer normalisation | Met |
| 1.4 | Document counts before and after each step | Step 1c table | documents, pages, words per step: 25 docs kept, 4,864 → 4,457 pages | Met |
| 1.5 | Step with the greatest impact | Step 1 inference | by pages: length filter (223); by words: boilerplate/TOC (77,621); both argued | Met |
| 2.1 | Pretrained tokenizer, no custom tokenizer | Step 2 | `AutoTokenizer.from_pretrained(MODEL_ID)` | Met |
| 2.2 | BOS/EOS around every document | Step 2, `doc_to_ids` | `[BOS_ID] + ids + [EOS_ID]`, asserted | Met |
| 2.3 | One flat stream, fixed-length chunks "matching the model's context window" | Step 2, `pack` | 512-token blocks instead of the 32,768-token window. Justified in Step 2: attention cost, T4/A100 memory, 1.85M-token corpus; a teammate's 32K trial gave 50 blocks and a 4.8% PPL gain vs 34.2% | Met (deviation, justified) |
| 2.4 | Save as Parquet | Step 2 | `cpt_train_512.parquet`, `cpt_eval_512.parquet` | Met |
| 2.5 | Total tokens, average document tokens, packed sequences | Step 2 table | 1,848,761 · 73,838 · 3,238 train + 372 eval | Met |
| 3.1 | `AutoModelForCausalLM.from_pretrained()`, precision, gradient checkpointing | Step 3, Step 4 | fp32 on the T4 (no bf16 on a T4; explained), gradient checkpointing on | Met |
| 3.2 | Trainable parameter count | Step 3 | 494,032,768 | Met |
| 3.3 | Layers, heads, hidden size, head dimension | Step 3 table | 24 · 14 (2 KV) · 896 · 64 | Met |
| 3.4 | lm_head output = vocabulary size | Step 3 | 151,936 = `config.vocab_size`, asserted | Met |
| 3.5 | Baseline on 3 domain prompts, saved | Step 3 | `reports/baseline_outputs.csv` | Met |
| 4.1 | PyTorch Dataset over the packed data, hyperparameters | Step 4, `PackedDataset` | lr 2e-5, warmup 10, cosine, 16 blocks/step (2 × 8), 1 epoch, 35.1 min | Met |
| 4.2 | Custom TrainerCallback capturing loss at every logging step | Step 4, `LossRecorder` | `logging_steps=1`, 203 losses + held-out losses | Met |
| 4.3 | Loss curve, start ≈ 2–4, plateau identified | Step 4 plot + inference | starts 2.352; plateau from step 121 | Met |
| 4.4 | Save final CPT model + tokenizer | Step 4 | `runs/full/cpt_model/` (1.99 GB) | Met |
| 5.1 | 10% held out, never seen in CPT | Step 2 split | 10.3% of tokens, one window per guide, split before packing | Met |
| 5.2 | Base PPL, CPT PPL, % drop (cross-entropy, no gradients) | Step 5A | 10.57 → 6.95, −34.2% on all 372 blocks, 95% CI | Met |
| 5.3 | 3 general prompts, side-by-side table with Retained/Degraded | Step 5B | 3 × Retained; WikiText-2 PPL +10.6% | Met |

## Part B: QLoRA instruction fine-tuning (5 marks)
| # | Requirement | Where | Evidence | Status |
|---|---|---|---|---|
| B1.1 | Source = cleaned Step 1 `.txt` files, suitable size | B1 | 355 passages from the 25 cleaned documents → 1,046 generated → 195 pairs | Met |
| B1.2 | JSONL with `instruction` / `response` | B1 | keys asserted; file has exactly these two keys | Met |
| B1.3 | Method stated; if an LLM, the exact prompt | B1 | Qwen2.5-7B-Instruct (saved outputs reused), `GEN_PROMPT` printed in the notebook | Met |
| B1.4 | 80/20 split, counts reported | B1 | 156 / 39, seed 42 | Met |
| B2.1 | transformers + peft + bitsandbytes 4-bit | B2 | NF4 + double quant, `prepare_model_for_kbit_training` | Met |
| B2.2 | One adapter from the table | B2 | Adapter B: r=16, alpha=32, q_proj+v_proj | Met |
| B2.3 | SFTTrainer with the model's chat template | B2 | prompt/completion chat messages, loss on answer tokens only | Met |
| B3.1 | Adapter on the same 3 domain prompts, observations | B3 | four-way comparison + 39 held-out questions: ROUGE-L 0.092 → 0.162, wins 32/39, loops 32 → 19 | Met |

## Instructor's note on the instruction dataset
| # | Requirement | Evidence | Status |
|---|---|---|---|
| N1 | At least 300 PDF pages used | 4,864 pages (4,457 after cleaning) | Met |
| N2 | At least 40–50 quality pairs | 195 pairs | Met |
| N3 | Spot-check 10–15 random pairs | 15-pair table + every one of 232 filtered pairs read against its passage (26 removed, listed with reasons) | Met |
| N4 | Responses concise, in own words, not lifted text | copy filter: any run of ≥10 words from the passage is rejected (55 removed); longest copied run in the final set is 9 words | Met |
| N5 | Question types factual / procedural / comparative, across all source documents | 77 factual / 70 procedural / 48 comparative, no type above 40%; 25 of 25 documents | Met |
| N6 | LLM prompt includes the required "concise 1–3 sentence ... Do not copy text verbatim." line | in `GEN_PROMPT`, word for word | Met |
| N7 | Minimum response length ≥ 30 words | filter + assert; shortest response is 30 words | Met |
| N8 | Flag any template above 20% | "what is" flagged at 274 pairs, trimmed; top openings 20.0 / 20.0 / 19.0% | Met |
| N9 | Avoid repetitive templates | 20% opening cap; the old 3-template heuristic dataset was replaced | Met |
| N10 | Quality issues found | 26 wrong pairs found by reading all 232 and removed; 0 leftover-JSON pairs (parser fixed + filter); remaining weakness (short answers, filler) disclosed | Met |

## Deliverables (submission folder)
| # | Deliverable | File | Status |
|---|---|---|---|
| D1 | Notebook with outputs | `Assignment_1A_CPT_QLoRA.ipynb` | Met |
| D2 | HTML export with outputs | `Assignment_1A_CPT_QLoRA.html` | Met |
| D3 | `instruction_dataset.jsonl` | `instruction_dataset.jsonl` (195 lines, identical in order to the run's file) | Met |
| D4 | `domain_corpus/*.txt` | `domain_corpus/` (25 `.txt` files) | Met |
| extra | Report | `Assignment_1A_Report.docx` (6 pages) | Done |

## Still to do (Ravi)
1. Upload the submission on Taxila by **Sat 19-Dec-2026**.
2. Optional: teammates read the 15 spot-check pairs.
