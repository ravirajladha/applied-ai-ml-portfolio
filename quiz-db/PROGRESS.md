# Quiz bank progress

Read this first in every quiz-creation session. Update it at the end.

## Round 2: deepen every subject (started 15-Nov-2026, finished 16-Nov-2026)

Target: 120-160 questions per subject, with more L3/L4, informative explanations and a real ML-code topic per subject.

| Rung | Subject | Round 1 | Round 2 | Status |
|------|---------|---------|---------|--------|
| Foundations | py-basics | 73 | 148 | done, pushed |
| Foundations | py-variables | 78 | 155 → 195 → 220 (round 3) | done, pushed |
| Foundations | py-strings | 87 | 153 → 193 → 233 (round 3) | done, pushed |
| Foundations | py-lists | 80 | 158 → 198 → 228 (round 3) | done, pushed |
| Foundations | py-dicts | 70 | 146 → 186 → 226 (round 3) | done, pushed |
| Foundations | py-conditions | 71 | 151 → 191 → 231 → 261 (round 3) | done, pushed |
| Foundations | py-loops | 73 | 149 | done, pushed |
| Foundations | py-functions | 67 | 150 → 190 → 231 (round 3) | done, pushed |
| Foundations | py-comprehensions | 61 | 136 | done, pushed |
| Foundations | py-errors | 104 | 167 | done, pushed |
| Foundations | py-classes | 108 | 192 → 233 → 273 (round 3) | done, pushed |
| Foundations | np-arrays, np-operations | 139, 153 | 203 → 243, 215 → 255 (round 3) | done, pushed |
| Foundations | pd-dataframes, pd-cleaning | 151, 163 | 194 → 234 → 274, 208 → 248 → 288 (round 3) | done, pushed |
| Foundations | plotting | 99 | 152 → 192 → 233 (round 3) | done, pushed |
| L1 | ml-what | 69 | 126 | done, pushed |
| L1 | ml-types | 65 | 122 | done, pushed |
| L1 | ml-data | 72 | 159 | done, pushed |
| L1 | ml-splits | 90 | 160 | done, pushed |
| L1 | ml-overfitting | 76 | 130 | done, pushed |
| L1 | ml-metrics | 94 | 148 | done, pushed |
| L1 | ml-models | 88 | 157 | done, pushed |
| L2 | dl-neuron, dl-loss-gd | 77, 76 | 132 → 148, 128 → 154 (round 3) | done, pushed |
| L2 | dl-training | 85 | 144 | done, pushed |
| L3 | nlp-tokens, nlp-embeddings | 98, 95 | 139, 137 | done, pushed |
| L3 | tf-attention, tf-generation | 86, 83 | 131, 131 | done, pushed |
| L4 | llm-prompting, llm-rag | 65, 65 | 130, 130 | done, pushed |
| L4 | llm-finetuning | 63 | 131 | done, pushed |
| L5 | ops-serving, ops-monitoring | 91, 80 | 134, 137 | done, pushed |

Pushed: commit `64243d4` on branch `quiz-db` (7,335 questions). The `aiml_quiz` database is loaded from that commit (16-Nov-2026).

**Round 2 is complete for all 35 ladder subjects.** Next: new subjects from the course material (llm-engineering, nlp-applications, machine-learning-on-the-edge, api-driven-cloud-native-solutions). Each needs a structure.py entry and a spec built from its materials folder.

## Course banks: LLMs for Generative AI (AIMLCZG536), started 16-Nov-2026

Category `courses` (ladder_level 6), section `llm4genai`, 11 subjects in structure.py. Sources: session notes 0-3, current decks, complete old-batch slides and 8 past papers. Text extracts live in `C:/dev/quizdb-tools/llm-src/`, outside the repo; the writer brief is `C:/dev/quizdb-tools/llm-course-brief.md`. Target is 80-100 questions each.

| Module | Subject | Count | Status |
|--------|---------|-------|--------|
| M1 | llmc-foundations | 96 → 116 → 128 → 132 | done, pushed (top-up 07-Dec, transcripts + re-issued decks 23-Dec) |
| M2 | llmc-pretraining | 98 → 123 → 137 | done, pushed (top-up 07-Dec, transcripts 23-Dec) |
| M3 | llmc-architecture | 92 → 138 → 172 → 178 | done, pushed (top-up 07-Dec, transcripts + re-issued decks 23-Dec) |
| M4-5 | llmc-inference | 99 → 154 → 188 → 254 → 263 | done, pushed (top-ups 07-Dec, 08-Dec, transcripts + re-issued decks 23-Dec) |
| M6 | llmc-finetuning | 96 → 127 → 166 → 184 | done, pushed (1A top-up 08-Dec, graded run 14-Dec, transcripts 23-Dec) |
| M6 | llmc-alignment | 91 → 126 | done, pushed (deepened 14-Dec) |
| M7 | llmc-prompting | 100 → 132 | done, pushed (deepened 14-Dec) |
| M8 | llmc-rag | 100 → 134 | done, pushed (deepened 14-Dec) |
| M9 | llmc-agents | 105 → 135 | done, pushed (deepened 14-Dec) |
| M10 | llmc-eval | 92 → 128 | done, pushed (deepened 14-Dec) |
| M11 | llmc-safety | 92 → 127 | done, pushed (deepened 14-Dec) |

All 11 were pushed together in `4a44ea7` (1,061 questions).



**Current-batch top-up, 07-Dec-2026, pushed `542b4e6`.** New material: the CS-4 deck and its numerical-examples deck, CS 5, CS 6, CS 7, CS-8 Sample QA, the learner's Session 4-8 notes and the Kaplan vs Chinchilla notes PDF. Extracts are in `C:/dev/quizdb-tools/llm-src/decks2/`; the writer brief is `C:/dev/quizdb-tools/llm-topup-brief.md`. +146: llmc-architecture +46, llmc-inference +55 (new topics `chat-templates`, `mqa-gqa-mla`), llmc-pretraining +25 (scaling laws), llmc-foundations +20 (LM head, weight tying). Each spec has a "Current-batch top-up (Dec-2026)" section. Material slips the explanations state:

- **CS-4 numerical examples:** attention weights are rounded before multiplying by V, so several outputs are off by 0.01 (exact values used). Step 4 says "scale by d_k" (it is sqrt(d_k)). RMSNorm speed-up is now 7-64% (old batch said ~7-15%). Active experts are fixed per model (the old batch said thinking mode uses more).

- **CS 5:** the T = 1.5 slide (gold 40% → 20%, magic 3% → 15%) is impossible; the real values are about 30.8% / 5.5%, and the slide's logits don't give 40% / 3% either. 1/36 is printed 2.77% (2.78%).

- **CS 6:** the KV table mixes GiB (cache) with decimal GB (weights); Qwen3-8B totals about 21.2 GB, not 20.9. "Quantization needs fewer FLOPs" holds only when activations are quantized too (W8A8/FP8), not for weight-only W4A16.

- **CS 7:** "b = number of bytes" should be bits; `round(11.76 × -1.93)` should be 11.76 × -1.95 (the final -23 / -1.96 are right). MLA is "~10×" on slides 32-33 and "≈55×" on slide 49 (DeepSeek-V2: 32,768/576 ≈ 56.9×). Slide 33 credits MLA with per-head Q; the real point is per-head K/V.

- **CS-8 Sample QA:** Chinchilla's equal growth is √10 = 3.16×, not 3.1×. "Same compute as Gopher" is 17% off by 6ND (5.04e23 vs 5.88e23). Kaplan's 5×/2× rounds 5.4×/1.9×. Q1's tying benefits (generalisation, convergence) are tendencies; tying does not cut logit FLOPs.

Course-material quirks the explanations point out:
- The BM25 slide drops the (k+1) factor and states the wrong final ranking.
- The slides round the MLA saving of about 57x to 55x.
- The KV-cache table says GB where it means GiB.
- The ShopSmart answer key calls an adversarial suffix "prompt injection".

Topics the slides barely cover use standard practice, flagged in each spec: differential privacy, Self-RAG token names, text-to-SQL safety.

**Assignment top-up, 08-Dec-2026, pushed `8263e1d`.** llmc-finetuning +31 from the Assignment 1A brief and the Enterprise Variants guide (new topic `cpt-practice`). It was written on 07-Dec but had stayed on disk only, and it is now pushed. llmc-inference +34 from Assignment 1B Part C: decoding table, speculative decoding with a Qwen2.5-0.5B draft, 4-bit NF4, cost per 1M tokens. Both specs list the brief's slips: bf16 on a T4, the 10.8 random-start loss, no BOS in Qwen, Adapter C's α/r = 1, the cost formula assuming batch 1.

**Graded-run top-up, 14-Dec-2026.** llmc-finetuning +39 (127 -> 166) from the learner's graded Assignment 1A full run (A100, 09-Dec) and its gap review. Two new topics: `run-readout` (real numbers: PPL 10.57 -> 6.96, WikiText +10.8%, NF4 0.72 GB, LoRA 1,081,344 with GQA v_proj, ROUGE-L vs unsupported options, the invented `--add-rule`) and `data-quality` (how the 2,000 pairs were built, the B1/B3/A5 fixes: procedure answers, per-guide cap, rubric + command check, replay maths).

**Round-2 deepening, 14-Dec-2026, pushed `48a407f`.** No new material had arrived, so llmc-alignment, llmc-eval and llmc-safety were taken above the 120 floor from the old-batch slides and the 8 past papers (brief: `C:/dev/quizdb-tools/llm-deepen-brief.md`). +106, mostly L3/L4: Bradley-Terry/DPO/GRPO/KL by hand and RLVR verifier flaws; BLEU/ROUGE-L/pass@k/kappa/A-B sizing by hand and judge-prompt flaws; attack classification, guardrail and agent-permission flaws, ASR and bias by hand. Each spec has a "Round-2 deepening (14-Dec-2026)" section. Slide slips found: "Direct Policy Optimization" (it is Preference), BT "score difference closer to 1" (sigma of it), PPO-KL anchor called the old policy, Big-Bench Hard listed as a live benchmark (it is static). Second pass, pushed `0413367` (brief: `C:/dev/quizdb-tools/llm-deepen-brief-2.md`): llmc-prompting 132 (+32: technique choice, self-consistency votes and cost, ICL leakage/order, retry loops), llmc-rag 134 (+34, 13 L4: weighted RRF, chunk/overlap and index-memory maths, recall@k/MRR with a reranker, stage diagnosis, Self-RAG/CRAG/CoVe), llmc-agents 135 (+30, new topic `agent-eval`: ReAct trace, quadratic loop cost, tool-schema flaws, retries/idempotency, memory types, pass^k, approval gates). No new slide errors. **All 11 llmc banks are now 116-188.**

**Transcript top-up, 23-Dec-2026, pushed `32174ed`** (brief: `C:/dev/quizdb-tools/llm-transcripts-brief.md`). Source: the class transcripts for sessions 4-8 (`llm-engineering/transcript/LLM Session 04-08`; rewrapped text, one speaker turn per paragraph, in `C:/dev/quizdb-tools/llm-src/transcripts/s04-s08.txt`, made by `wrap_transcript.py`). The file numbers lag the deck numbers: s04 is QLoRA + attention/norms, s05 is RoPE/MoE + sampling, s06 is KV cache + speculative decoding, s07 is paged/flash/GQA/MLA/quantization, s08 is the Sample-QA walk-through. +144: llmc-inference +66 (two writers one after the other: sessions 5-6, then 7-8; `mqa-gqa-mla` 5 → 14), llmc-architecture +34, llmc-finetuning +18, llmc-pretraining +14, llmc-foundations +12. No new topics. 67 of the 144 are by-hand computations. Each spec has a "Transcript top-up (23-Dec-2026)" section.
- **Coverage:** every transcript line was read in full by the writer that owned its range (this closes the keyword-only gap of the NLP top-up). The pretraining/foundations writer read s08 in full and only the recaps and keyword hits of s04-s07.
- **Exam hints recorded in the specs:** about 6 focused questions with sub-parts for 30 marks, reasoning plus numericals in case-study style, topics weighted about equally, "use the correct technical terms"; quantization and distillation are end-sem, not mid-sem; long formulas such as the KV-cache one need not be memorised; "write N × d in and N × d out for every sub-layer and match dimensions".
- **Where the class was loose or wrong** (each explanation states the correct fact):
  - **Sampling:** top-p was stated three ways (slide "exceeds", class "does not exceed", then corrected to "sum ≥ p"); sampling inside the nucleus was called "normal random, not weighted" (it is proportional to the renormalised probabilities); "a small T decreases the logit" (T < 1 enlarges the gaps).
  - **Speculative decoding:** "2 of 5 verified → 2 tokens" (it is 3, the corrected token comes from the same pass); "the target resamples all remaining tokens" (it emits one and the draft restarts); "cuts compute by 50-67%" (it cuts big-model passes).
  - **KV cache / paging:** "KV heads = attention heads" (not under GQA); the totals were first called the minimum (they are the maximum); the external-fragmentation example used a request above the total free memory (that is plain OOM).
  - **MLA / quantization:** the MLA down-projection was said to lose no information (it is lossy); asymmetric α/β were swapped against the deck; bitsandbytes was called an organisation.
  - **QLoRA:** "dequantise ... no loss of information" (the loss stays); "no dequantisation in the backward pass" (gradients for earlier adapters still flow through frozen layers); paged optimizers described as paging weights (it is optimizer state); "ensembling and merging are theoretically the same".
  - **Architecture:** causal mask "we make it infinity" (−∞ before softmax); "each head gets its own slice of the input embedding" (project first, then split); "FFN is where learning happens"; a student's "12 heads in the original Transformer" went uncorrected (8).
  - **Foundations / pretraining:** "token ID 3 is the third row" (IDs are 0-based); "the LM head picks the highest-probability token" (picking is decoding); "50,000 probability distributions" (one distribution of 50,000 values); "an LLM can process 1 trillion tokens" of context; Chinchilla quoted as 3.1× again (3.16×); "Kaplan and Chinchilla are no more in use" (the 20× split is not followed, the law is still the yardstick: Llama 3 8B at 15T tokens is 93.75× the rule).
  - **Captions:** "fill in the code" in s08 is a mis-hearing of "prefill and decode"; there is no fill-in-the-code question.
- **Type mix:** the second inference writer's batch is 35% `out` (target 22%); the bank as a whole is fine.

**Re-issued decks, 23-Dec-2026, pushed `70f73e6`.** Source: the 20-Dec deck re-issue (`llm-engineering/materials/lecture-slides/latest-2026-12-20`; extracts in `C:/dev/quizdb-tools/llm-src/decks3/`). +19: llmc-inference +9 (stop criteria and which limit binds, template tokens in the window, the "The cat" KV toy), llmc-architecture +6 (SwiGLU counts, activation slopes), llmc-foundations +4 (weight-tying trade-off). The re-issue adds little: Sample QA v1's Q7/Q8 were already in the first extract (only the LM-head and weight-tying slides are new), the CS-6 text is unchanged, the new 4-slide KV deck is the same toy as the Session 8 walk-through, and the "annotated in class" CS-7 has no text changes. Slips: v1 contradicts itself on weight tying (new slide: "almost always worse training performance"; Q1(d) answer: "typically improves generalization" and convergence), so the questions treat the parameter saving as certain and the loss effect as empirical; the KV deck's "constant compute per token" holds only for the projections. Unused, and derived from the 8 past papers already mined: the learner's `Midsem-Past-Papers-Solved.md`, `99-Revision-Pack.md`, `PYQ-index` and `Quick-Sheets-Midsem.md`.

**Next (course banks):** top up course banks as new material arrives. Done as of 23-Dec: NLP classes 1-8 and the mid-sem notes, the LLM session 4-8 transcripts and the 20-Dec deck re-issue. **next:** check `materials/`, `lecture-slides/` and the `transcript/` folders of all four courses for anything newer than 23-Dec (LLM session 9+ / post-mid-sem distillation, NLP class 9+ which starts privacy/ethics and MT). Use targeted `ls`, not `find` over the course folders (the Assignment 1A workdir makes it take minutes). If nothing new: cloud-native Lecture 7+ decks (S7-15 subjects; not yet in `materials/` as of 08-Dec). After that, the edge Lab 1 Task 2 numbers once the learner fills them in (questions test concepts only), then LLM sessions 9+ (llmc-alignment onward are still old-batch only, but every llmc bank is now above 115; with no new material, the type-mix follow-up was done 14-Dec; dl-neuron and plotting type mix done too. **Next fallback:** NLP banks done 14-Dec (`c8f92e2`); every course bank is now ≥ 116. Next fallback is round 3 type mix for the ~45-47% out banks: np-arrays, np-operations, dl-training, then py-conditions, py-dicts, pd-cleaning). Assignment 1A run outputs are done (14-Dec); 1B run outputs could add the same kind of questions once its graded run exists. Edge M1-M8 slides are done (08-Dec). Plus the Known follow-ups below.

## Course banks: NLP Applications (AIMLCZG519), started 16-Nov-2026

Section `nlpapps` under `courses`, with 9 subjects in structure.py, all marked `ready`. Ship them together, or set unfinished ones to `planned`. Sources: current S1-S2 slides and notebook, two old-batch slide sets, 10 past papers and lecture 1-2 transcripts. Text extracts are in `C:/dev/quizdb-tools/nlp-src/`; the writer brief is `C:/dev/quizdb-tools/nlp-course-brief.md`.

| Sessions | Subject | Count | Status |
|----------|---------|-------|--------|
| S1 | nlpa-overview | 87 → 121 → 153 → 156 | done, pushed (deepened 14-Dec, class top-up + mid-sem revision 23-Dec) |
| S2 | nlpa-spellgrammar | 100 → 128 → 148 → 166 | done, pushed (class top-up 21-Dec, mid-sem revision 23-Dec) |
| S3-4 | nlpa-rag | 90 → 125 → 158 → 175 | done, pushed (class top-up 21-Dec, mid-sem revision 23-Dec) |
| S5-6 | nlpa-qa-conv | 90 → 122 → 158 → 175 | done, pushed (class top-up 21-Dec, mid-sem revision 23-Dec) |
| S7 | nlpa-sentiment | 100 → 128 → 158 → 171 | done, pushed (deepened 14-Dec, class top-up 21-Dec, mid-sem revision 23-Dec) |
| S8 | nlpa-ethics | 93 → 125 | done, pushed (deepened 14-Dec) |
| S10-12 | nlpa-mt | 100 → 127 | done, pushed (deepened 14-Dec) |
| S13-14 | nlpa-ie | 100 → 128 | done, pushed (deepened 14-Dec) |
| S15 | nlpa-efficient | 88 → 122 | done, pushed (deepened 14-Dec) |

**Round-2 deepening, 14-Dec-2026, pushed `c8f92e2`** (brief: `C:/dev/quizdb-tools/nlp-deepen-brief.md`). +183 from the old slides and past papers, mostly L3/L4: weighted per-language accuracy, bot-type choice, Hinglish token LID, `\w+` splitting Devanagari vowel signs (overview); speculative-decoding GPU count, Little's law, Q4 GGUF size, 2:4 sparsity, dedup/Jaccard (efficient); prompt-injection substring detector and its evasions, fairness-metric conflicts, DP composition, DPDP-aware LLM calls (ethics); NB with NOT_ and priors, AUC by pairs, VADER 'but', Twitter case-study throughput (sentiment); NER span P/R/F1 with planted traps, Snowball confidence, fiscal-quarter time normalisation (ie); BLEU brevity penalty, TER, log-linear weights, tokeniser-dependent BLEU, register loss via pivot (mt). New source slips: RWKV called a 'linear-time approximation' of attention (it is recurrent); the RE-evaluation slide says precision both can't and can be approximated; Mar 2026 Q4 gives P(service|class) but not P(NOT_service|class).

All 9 were pushed together in `64243d4` (848 questions). The writers found these course-material errors; each explanation states the correct fact:
- **Spellcheck:** d(speling, spring) is 2, not 3. d(pulp, hello) is 4. d(bok, cake) is 3. The F-score formula is missing its factor of 2. "fone/phone" is not a Soundex match. The Dec 2025 paper's "recieved" case is really a transposition plus a deletion.
- **MT:** the EM slide counts only 1-to-1 alignments, so it is wrong from iteration 2. The BLEU r should be the closest reference length. rivière and fleuve are swapped.
- **Sentiment:** the MCC slide is missing its square root.
- **Ethics:** the slides mislabel Amazon Rekognition, the cropping model and Clearview, and give the GDPR fine in $ instead of EUR.

**Revision-notes top-up, 14-Dec-2026.** Source: the study group's "NLP & RAG: Revision Notes" (4-page PDF, 12-Dec; text in `C:/dev/quizdb-tools/nlp-rag/notes.txt`). +95: nlpa-rag +35 (Graph RAG local/global, adaptive RAG, golden dataset, P@k/R@k/MRR/nDCG, new topic `hybrid-search` for BM25 + dense + RRF), nlpa-qa-conv +32 (QA vs conversational AI, answer-type detection, dialogue-system evolution), nlpa-spellgrammar +28 (GECToR edit tags, non-word vs real-word, noisy channel). Points where the notes are loose, as the explanations state them: GECToR's tag is `$TRANSFORM_VERB_VB_VBZ` in the paper; a context-free P(w) can't fix real-word errors; the Adaptive-RAG paper routes by query complexity, not by retrieval method; nDCG's ideal ranking uses all relevant items; MRR counts misses as 0; When -> DATE (some schemes use TIME).

**Current-batch top-up, 21-Dec-2026, pushed `f93bcf5`** (brief: `C:/dev/quizdb-tools/nlp-current-brief.md`). New material: this semester's class transcripts (classes 1-7, text in `C:/dev/quizdb-tools/nlp-src/current-dec/class1-7.txt`) and the learner's Session 01-06 notes plus the Prerequisites note (same folder). +119: nlpa-rag +33, nlpa-qa-conv +36, nlpa-sentiment +30, nlpa-spellgrammar +20; no new topics. The mid-sem is closed book with numericals on evaluation measures, so 55 of the 119 are by-hand computations: RAGAS in the class's claim-count form and the library form, P@k / R@k / MRR / MAP / nDCG, EM, token F1, BLEU-2, slot error rate, confusion-matrix metrics with macro and micro F1, F0.5, noisy channel with bigram context. The rest cover what was stressed in class: naive → graph → agentic RAG order, faithfulness is against the context and not the truth, workflow vs agent, tiered bots and their cost, hybrid sentiment systems, the opinion quintuple.
- **Coverage limit:** the writers read the session notes in full but only searched the transcripts by keyword (exam hints, worked examples, doubts). Anything said in class that the notes don't carry may be untested.
- **Not topped up on 21-Dec:** nlpa-overview and the Prerequisites note (both done on 23-Dec, see below).
- **Where the class differs from the standard definition** (each explanation states both): answer relevancy and context precision were worked as plain ratios, while RAGAS uses generated-question cosine similarity and a rank-aware precision; slot error rate was phrased over detected slots, the textbook divides by reference slots; the nDCG ideal list was built from the returned grades only; RRF was described as 1/rank, libraries use 1/(k + rank); EM normalisation removes case, punctuation and articles, not stop words; "grammar check needs an encoder-decoder" is too strong (GECToR is encoder-only); retrieved context goes into the prompt as text, not as embeddings.
- **Small source errors:** 1M tweets at 50 ms is 13.9 hours, not 13.8; the Soundex digit range in the notes should be 1-6; the notes call Mistral a mixture-of-experts model (that is Mixtral; not tested).

**nlpa-overview top-up, 23-Dec-2026, pushed `32174ed`.** Sources: the Session 01 notes, the class 1 transcript (read in full) and the Prerequisites note. +32 (121 → 153), no new topics, 8 by-hand computations (precision / recall / F1 / F0.5, macro recall, cosine, token counts). Covers the hybrid-approach theme, cost and latency as the deciding factors, POC vs production and the four release gates, human in the loop for MT, why language detection is needed, and the assumed prerequisites (static vs contextual embeddings, encoder-only vs decoder-only). From the Prerequisites note, softmax, perplexity, the attention example and decoding were left out (no matching topic; the llmc banks cover them).
- **Source slips:** NLTK and spaCy were said to do machine translation (neither ships a translation model); GIZA and Moses were named as speech-recognition tools (they are statistical MT tools); keeping a term untranslated was called "transliteration"; the notes list a PDF text-extraction library as OCR.

**Mid-sem revision top-up, 23-Dec-2026, pushed `70f73e6`** (brief: `C:/dev/quizdb-tools/nlp-midsem-brief.md`). Sources: the class 8 transcript (19-Dec mid-sem revision, read in full by both writers) and the learner's four mid-sem notes (recap and exam plan, sample papers, solved past papers, quick sheets); text in `C:/dev/quizdb-tools/nlp-src/midsem/`. +68: nlpa-spellgrammar +18, nlpa-rag +17, nlpa-qa-conv +17, nlpa-sentiment +13, nlpa-overview +3; no new topics; 34 by-hand computations. Each spec has a "Mid-sem revision top-up (23-Dec-2026)" section.
- **Exam pattern (in the specs):** 30 marks at about 4 minutes per mark, split 5 spell check / 4 grammar check / 6 RAG (case study + RAGAS numerical with weakest metric and one fix) / 5 QA / 5 conversational AI (architecture + slot error rate) / 5 sentiment (rule-based score, Naive Bayes, ABSA, evaluation measures). Not in the mid-sem: MT, IE, code, tool names, research papers, GLEU, ROUGE / BLEU / BERTScore calculations, named agentic patterns.
- **Class 8 slips** (each explanation states the correct fact): faithfulness described as "is the retrieved chunk used in the answer" (it is supported answer claims / answer claims); context precision phrased over relevant chunks; MRR motivated as "all top chunks relevant" (first relevant hit only); slot error rate called "related to answer relevancy"; exact match as "how many words match"; MAP as "precision@k across queries"; spoken TN / FN definitions jumbled; "rank ascending and take the highest"; F0.5 called "the harmonic mean" (weighted); GLEU called "like a human evaluation"; the prior's denominator given as unique words (it is total tokens); a lexicon said to be needed for "all the advanced methods".
- **Notes slip:** the recap and quick sheets put P = 8/10 and R = 14/20 into one F0.5 = 0.778; the two come from different examples and cannot be one run (a single run with 20 real errors gives R = 0.40, F0.5 = 0.667). Worth fixing in `Midsem Quick Sheets`.
- **Key conventions kept in view:** one official key scores an out-of-lexicon phrase as -2 without saying so (the bank scores it 0 unless an assumption is stated); average precision is divided by retrieved relevant items in the class example and by all relevant items in the standard definition.
- **Thin spots:** class 8 gave sentiment four minutes and the introduction two, so those questions lean on the sample papers and quick sheets.

Thin-slide topics use the textbook (J&M) and say so in each spec: Graph RAG internals, dialogue state tracking, HMM/CRF, DP/model cards, S15 compression.

## Course banks: Machine Learning on the Edge (AIMLCZG535), started 16-Nov-2026

Section `mledge` under `courses`, 8 subjects (one per handout module) in structure.py, all `ready`. Sources: the current handout (16-session plan, 7 labs) and 4 past papers (Jun 2026 midsem sets 1-2, Sep 2026 endsem sets 1-2). **No slides exist yet**, so the material beyond the handout and papers is standard practice or textbook T1, flagged in each spec. Text extracts are in `C:/dev/quizdb-tools/edge-src/` (the .doc papers were converted with antiword); the writer brief is `C:/dev/quizdb-tools/edge-course-brief.md`.

| Module | Subject | Count | Status |
|--------|---------|-------|--------|
| M1 | edge-foundations | 145 → 160 → 180 | done, pushed (top-up 17-Nov, Lab 1 07-Dec, slides 08-Dec) |
| M2 | edge-hardware | 102 → 142 | done, pushed (top-up 17-Nov, slides 08-Dec) |
| M3 | edge-data-iot | 95 → 115 → 150 | done, pushed (Lab 1 07-Dec, slides 08-Dec) |
| M4 | edge-deployment | 114 → 139 → 169 | done, pushed (webinar 19-Nov, Lab 1 07-Dec, slides 08-Dec) |
| M5 | edge-mlops | 95 → 140 | done, pushed (slides 08-Dec) |
| M6 | edge-optimization | 115 → 135 → 175 | done, pushed (webinar 19-Nov, Lab 1 07-Dec, slides 08-Dec) |
| M7 | edge-security | 94 → 144 | done, pushed (slides 08-Dec) |
| M8 | edge-benchmarking | 120 → 145 → 180 | done, pushed (webinar 19-Nov, Lab 1 07-Dec, slides 08-Dec) |

**Top-up, 17-Nov-2026, pushed `50aea96`.** New material: the CS1 slides (Module 1, 39 slides), transcripts for S1-3 and the learner's S1-3 notes (extracts in `C:/dev/quizdb-tools/edge-src/new/`). edge-foundations went 90 → 145 (+55, 21 edited), edge-hardware 90 → 102 (+12).
- **Framework resolved:** the paper's "five-question deployment framework" is BLERP (bandwidth, latency, economics, reliability, privacy) applied letter by letter; connectivity sits under Reliability. The decision questions now use BLERP.
- **Still unconfirmed:** the five pipeline stages (acquisition → preprocessing → inference → post-processing → action) appear in no slide or transcript. The course teaches sensing → inference → actuation plus a five-step development lifecycle. The bank keeps the five stages as a refinement because the papers ask for five.
- **Material slips:** the S2 recording is dated 31-Oct-2026 (notes say ~8-Nov). The professor said "activation" for actuation, "transmitting signal" for transforming signals, and "LoRa, low range". Optimisation was announced for S13-14 (the handout says S11-12). The slide framework list includes the retired Google Cloud IoT Core, and Azure Data Box Edge is now Azure Stack Edge.
- When the Module 2+ slides arrive, top up the other `edge-*` subjects the same way.

**Slides top-up, 08-Dec-2026, pushed `74c3acf`.** Source: this semester's full deck `MLonEdgeCombinedPPT.pdf` (620 slides, M1-M7, in Downloads since 28-Nov) plus `BITS_WILP_output_MLonEdge.pdf` (379-page notes version; only its M8 "Benchmarking and Future Directions" part, pages 302-379, is not in the deck). Per-subject extracts are in `C:/dev/quizdb-tools/edge-src/combined/` (split by `split_edge_combined.py`); the writer brief is `C:/dev/quizdb-tools/edge-combined-brief.md`. +295: edge-security +50, edge-mlops +45, edge-hardware +40, edge-optimization +40, edge-data-iot +35, edge-benchmarking +35, edge-deployment +30, edge-foundations +20. New topics: `toolchain` (hardware), `pipelines` (data-iot), `feasibility` (foundations). Each spec has a "Slides top-up (Dec-2026)" section saying what the slides confirm or change (Movidius discontinued, Coral legacy; distillation α sits on the soft term, α = 0.7; TensorRT implicit calibration deprecated in favour of Q/DQ). Existing questions fixed: SGX "on NUC-class gateways" (deprecated on 11th/12th-gen client CPUs), the rounding-defence claims softened to the measured 98.1% vs 97.0% agreement, and the TVM `relay.build` explanation (Relax is current). Material slips the explanations state:
  - **Hardware:** Coral listed as "GPU-based" (it is an ASIC, per the deck's own Coral slide). Orin Nano Super "~$199" (launched at $249). "65,000x" add-vs-DRAM energy credited to Horowitz (his 45 nm figures give ~1,400x). BCM2837 is the Pi 3 chip. TVM called a "virtual machine" (it is a compiler).
  - **Data/IoT:** MQTT spelt out as "Message Queuing Telemetry Transport" (the name is historical; the broker is not a queue). "Redis (embedded mode)" (Redis is a server). The EdgeX vs ASA table rows are shifted by one. Kafka vs MQTT "fire-and-forget" ignores QoS 1/2. SQLite "on microcontrollers" needs a VFS and is rare below Linux-class.
  - **Deployment:** `tflite_runtime` is replaced by LiteRT. OpenVINO `'MYRIAD'` is gone after 2022.3. `trtexec --calib` reads a calibration cache, not a dataset. ORT assigns nodes per provider in priority order, not "first available". TFLite Micro is "the only choice below 256 KB" but ExecuTorch also targets Cortex-M.
  - **MLOps:** MDE scales with 1/sqrt(n), not 1/n. K3s HA also works with embedded etcd. Mender `batch_size` is a percentage. The psi() 1e-4 floor changes PSI (0.759 vs 1.221 at 1e-6). MLflow stages are deprecated in favour of aliases.
  - **Optimization:** the outlier example's "S grows 8x, loses 3 bits" is the symmetric figure (asymmetric: 5.4x, ~2.4 bits). "22,400 GPU-hours" should be GPU-days. MnasNet 78.1% (A1 is 75.2%). DistilBERT memory and latency figures don't match 40% / 60%. Attention share is T/(6d+T), not T/(6d). A100 312/624 are FP16 TFLOPS.
  - **Benchmarking:** sleep is 0.13% of charge, not 0.04%. TinyML activations are 4.5-6.8x over 520 KB (13.9x is against 256 KB). "Better median, worse tail" fits MobileNetV3-L vs MobileNetV2, not ShuffleNetV2. Split vs FL break-even is N ≥ 95.
  - **Security:** the FL bandwidth slide's 384,800 B counts upload plus download (upload alone is 192,400 B). PQ-TLS "1184 + 1088 − 32 − 32 ≈ +2272 B" (the subtraction gives 2,208; +2,272 is right because the hybrid keeps the X25519 shares). AES-GCM "0.77 µs per KiB (9 GB/s)" is really 1.33 GB/s.
  - **Foundations:** "privacy via FL without edge tooling" contradicts M7's "FL keeps data local, not private". The healthcare case credits blockchain with confidentiality (it gives tamper-evidence).

**Lab 1 top-up, 07-Dec-2026, pushed `1e59282`.** Source: Lab Experiment 1 (EC-1) brief, the learner's report, code and Extensions A-E, and the Task 2 Edge Impulse guide (`machine-learning-on-the-edge/assignments/lab-1-foundations-of-edge-ai/`; brief text in `C:/dev/quizdb-tools/edge-src/lab1/brief.txt`; writer brief `C:/dev/quizdb-tools/edge-lab1-brief.md`). +105: edge-deployment +25 (new topic `serving-api`), edge-benchmarking +25, edge-optimization +20, edge-data-iot +20 (Task 2 magic wand), edge-foundations +15 (R1-R5). Each spec has a "Lab 1 top-up (Dec-2026)" section. Material slips the explanations state:
  - The brief says ~5,900 parameters; the model has 50,618 (43,706 with 'valid' padding).
  - It saves `mnist_model.keras` but prints `mnist_model/`, asks for a "SavedModel directory size", and Extension A loads the non-existent `'mnist_model'`. The task list says `/predict`; the code uses `/infer`.
  - The warm-up comment says "JIT compilation"; the TFLite interpreter does not JIT.
  - The server's `payload_bytes` is len×4 = 3,136 B, while the real JSON body is 5,687 B. "Network overhead" on localhost is serialisation plus HTTP stack, not network.
  - The brief's server shares one interpreter across FastAPI's thread pool (HTTP 500 under concurrency), and its client uses a bare `except:`.
  - "4-15× smaller" mixes in the .keras optimizer state; quantization alone is ~3.7×.
  - R5 asks for a "5-question framework" but "four constraints"; the course framework is BLERP.
  - Task 2 numbers are not filled in yet, so its questions test concepts (39 features is given as an example only).

**Webinar top-up, 19/20-Nov-2026, pushed `c5fa429`.** Source: Webinar Experiment 1, edge vs cloud inference (`machine-learning-on-the-edge/webinars/01 Edge AI Experiment 1/`, guide + notebook). +20 each to edge-deployment (TFLite/LiteRT interpreter, FastAPI serving), edge-optimization (param counts, dynamic-range quant, the 11.39x ratio) and edge-benchmarking (warm-up, median/P95 vs mean, RTT vs server time, payload bytes, localhost bias). Material slips stated in the explanations and specs:
  - The 11.39x .keras → .tflite ratio is file-to-file: 3.15x from dropping the Adam state and metadata times 3.62x from int8. It is not the quantization gain.
  - The 67x edge speedup is a lower bound, since the "cloud" was localhost with no real network or TLS.
  - `tf.lite.Interpreter` is deprecated in favour of `ai_edge_litert`.
  - Accuracy after quantization was never measured.
  - Guide rounding: the HTTP+JSON overhead is 97.6% and the JSON overhead 81.3%. Mean > P95 means at most 5 outlier runs, not fewer than 5.

All 8 were pushed together in `14015da` (753 questions, 8,088 total). The DB is reloaded from that commit. Issues in the course material that the explanations point out:
- **No slides.** Both frameworks below were rebuilt from the papers, and the questions test the reasoning, not one exact wording. Replace them when the slides arrive.
  - Five pipeline stages: acquisition, preprocessing, inference, post-processing, action.
  - Five deployment questions: latency, connectivity, bandwidth/cost, privacy, power/autonomy.
- **Papers:**
  - "6 hours every 4 hours" overlaps and sends 1.5x the data.
  - The fleet costs come to only a few rupees a day, so the rebuttal must rest on latency, connectivity and privacy.
  - Option C's extra chip is an accelerator in Set 1 but a BLE radio in Set 2.
  - The 3.5 to 0.7 MB pruning shrink needs compressed or sparse storage.
  - The papers assume an ONNX Runtime CPU fallback that isn't guaranteed in every version.
- **Handout:** PyTorch Mobile is deprecated in favour of ExecuTorch. OpenVINO dropped Movidius (MYRIAD) after 2022.3 LTS.
- **Conventions:**
  - PSI uses the natural log, with bands at 0.1 and 0.25.
  - 1 MB = 10^6 bytes.
  - The Krum guarantee needs n > 2f + 2, which no attacker count meets with only 4 banks. One question covers this.

## Course banks: API-driven Cloud Native Solutions (AIMLCZG549), started 17-Nov-2026

Section `cloudnative` under `courses`, with 9 subjects in structure.py, all `ready`. Sources: the older-batch handout (S2-25) and the complete old-batch deck (430 slides). **No past papers and no current-batch slides.** Text extracts are in `C:/dev/quizdb-tools/cloud-src/` (one file per subject, split by slide page); the writer brief is `C:/dev/quizdb-tools/cloud-course-brief.md`.

| Sessions | Subject | Count | Status |
|----------|---------|-------|--------|
| S1 | cnas-apis | 90 → 121 | done, pushed (top-up 06-Dec) |
| S1 | cnas-api-styles | 88 → 118 | done, pushed (top-up 06-Dec) |
| S2-3 | cnas-cloudnative | 85 → 120 | done, pushed (top-up 06-Dec) |
| S4-6 | cnas-data-pipelines | 100 → 146 | done, pushed (top-up 06-Dec) |
| S6-7 | cnas-ml-pipelines | 92 → 122 | done, pushed (top-up 06-Dec) |
| S8 | cnas-ai-services | 98 → 128 | done, pushed (deepened 08-Dec) |
| S9-11 | cnas-llm-rag | 96 → 127 | done, pushed (deepened 08-Dec) |
| S12 | cnas-containers-k8s | 85 → 123 | done, pushed (deepened 08-Dec) |
| S13-15 | cnas-iot-analytics | 100 → 125 | done, pushed (deepened 08-Dec) |

All 9 were pushed together in `ba42aa3` (834 questions, 8,922 total; the commit message says 830 by mistake). The DB is reloaded from that commit (student row kept). The writers found these slide errors; each explanation states the correct fact:
- **APIs:** "synchronous" is defined as waiting for the previous request (it means the caller blocks on its own reply). PUT is described as update only (it replaces; partial is PATCH). Semver PATCH is said to add features (it is fixes only). The movies example puts full versions in URIs (MAJOR only). gRPC uses HTTP/2 "instead of HTTP" (instead of HTTP/1.1).
- **Cloud-native/K8s:** blue = staging, green = production clashes with the usual convention, so questions test the mechanism. The Deployment YAML lacks the required `spec.selector`. The app and MySQL share one container.
- **Data/ML pipelines:** the Covid SEMMA slide puts feature engineering under Model (it belongs in Modify). The Covid MLflow summary's metrics don't add up (accuracy 194/243 = 0.798; positive-class recall 0.04) and it reads whole-machine system metrics as the model's. "768 hidden layers" means hidden size 768. GitHub-hosted jobs run on a VM, not a container. `--workspace-key` is not a Prefect CLI option. MLflow stages are deprecated in favour of aliases (both taught).
- **AI services/LLM-RAG:** the SLM size range is outdated (the course's own demo SLM is ~3.8B). Temperature 0.5 "for grounding" confuses randomness with grounding. The QA stage uses a summarize chain. Fine-tuning is said to improve interpretability.
- **IoT/analytics:** prescriptive analytics is captioned "what might happen?" (it is "what should we do?"). The box-plot whisker slides contradict each other (Tukey convention used). Woebot is listed as prescriptive (it is cognitive).

**Current-batch top-up, 06-Dec-2026.** New material: this semester's Lecture 1, 2&3, 4 and 5&6 decks (280 slides), the session 4 and 5 transcripts, the learner's CS01-CS06 notes, the assigned paper "Hidden Technical Debt in ML Systems" (NIPS 2015) and the learner's Assignment 1 (Prefect Cloud pipeline + REST API + Postman). Extracts are in `C:/dev/quizdb-tools/cloud-src/new/`; the writer brief is `C:/dev/quizdb-tools/cloud-topup-brief.md`. +172 questions: cnas-apis +31 (new topic `api-testing`), cnas-api-styles +30, cnas-cloudnative +35, cnas-data-pipelines +46 (new topics `reliable-pipelines`, `pipeline-observability`), cnas-ml-pipelines +30 (new topic `ml-tech-debt`). Each spec has a "Current-batch top-up (Dec-2026)" section. Material slips the explanations state:
- **Lecture 1:** the Calculator proto uses `int` (not a proto3 type) and returns `MultiplyResponse` but defines `MultipleResponse`. "3.63.10a" is Google's convention, not valid semver. The patch slide still says patches add non-breaking functionality. The response slide dropped 204 (the old questions keep it as a standard fact).
- **Lecture 2&3:** the formula now has Agile in front (Agile + DevOps + Microservices + Containers + Cloud); the old-batch fill question is labelled as such. Prime Video left microservices for one workload (video-quality monitoring), not the whole service. "3,500 microservices per week" means deployments. CNCF counts are a dated snapshot.
- **Lecture 5&6:** slide 41 says jobs run in a container (GitHub-hosted jobs run on a VM). The slide 36 main.yaml has mis-indented steps, an unused WORKSPACE_KEY, the non-existent `--workspace-key` option and `@v2` actions. Slides 62-89 repeat 42-61 with small differences (the fuller wording is used).
- **Paper summary:** says NeurIPS (it was NIPS in 2015) and "5% ML code" (the paper says at most 5%, for systems built on generic packages).
- **Assignment 1:** the median fill (1,397) has the same problem the report blames on the mean; all 11 blanks have tenure 0, so 0 is the faithful fill.

Image-only slides (technologies pyramid, DevOps dimensions, DataOps architectures, Bedrock, IoT stacks) and handout-only topics (MMLU, RAG metrics, speech APIs, device APIs) were written from standard practice; each spec says which.

**Round-2 deepening, 08-Dec-2026.** No new material had arrived, so the four old-batch-only banks were brought above the 120 floor from the old-batch deck and handout plus standard practice (brief: `C:/dev/quizdb-tools/cloud-deepen-brief.md`). +124 questions, mostly L3/L4 scenarios: ai-services +30 (WER per accent, ROUGE-1, API vs small model in ₹, DPDP PII masking), llm-rag +31 (RPM vs TPM limits, hybrid BM25 + dense, re-ranking, index sizing, MRR, hosted vs self-hosted break-even), containers-k8s +38 (requests vs usage scheduling, CPU throttle vs OOMKill, probe and Dockerfile flaws, HPA and rolling-update maths), iot-analytics +25 (buffer and volume sizing, percentiles, rolling median vs mean, MQTT wildcards, idempotent commands). Each spec has a "Round-2 deepening (08-Dec-2026)" section. No new slide errors found.

## Known follow-ups
- The seed creates student 1 (Ravi) itself, so restoring a students dump fails with a duplicate key; use `REPLACE INTO students ...` to keep the original row.
- Writers stall if they write a whole question block in one edit. Tell them to append at most 10 questions per edit.
- New questions in dl-neuron and dl-loss-gd are about 42-45% `out`, and in plotting about 57% `out` (targets 35% / 30%). A later pass can turn some into code mcqs.
- The Python core banks are too `out`-heavy (STANDARD.md wants about 35%). Round 3 appends conceptual mcq/tf/fill, never converts. Pass 1 (18-Nov-2026, `f1056e8`): +40 each to py-conditions (now 62% out), py-dicts (56%), py-strings (54%), py-lists (52%). Pass 2 (18-Nov-2026, `fc57c1c`): +40-41 each to py-classes (233, 51% out), py-variables (195, 48%), py-functions (190, 46%), py-loops (189, 44%), py-errors (208, 42%), py-basics (188, 42%), py-comprehensions (176, 41%). Pass 3 (18-Nov-2026, `2745db9`): +40 each to np-arrays (243, 37% out), np-operations (255, 35%), pd-dataframes (234, 50%), pd-cleaning (248, 52%). Pass 4 (19/20-Nov-2026, `c5fa429`): +40 each to py-conditions (231, 52% out), py-dicts (226, 46%), py-strings (233, 45%), py-classes (273, 43%), pd-cleaning (288, 45%), pd-dataframes (274, 42%). Pass 5 (21-Nov-2026, `a0a7e4f`): +30 py-conditions (261, 46% out), +30 py-lists (228, 45%), +40 plotting (192, 46%), +25 py-variables (220, 43%). Every bank is now at or below ~46% out. **Type-mix work is done** unless a later pass wants to push toward 35%. Pass 6 (14-Dec-2026, `c043d5c`): +41 py-functions (231, 38% out), +26 dl-loss-gd (154, 37% out, fill 6 → 15). Pass 7 (14-Dec-2026, `f622fe5`): +41 plotting (233, 38% out), +16 dl-neuron (148, 37% out). Still ~45-47% out (by a line-start count of builders): np-arrays, np-operations, dl-training, py-conditions, py-dicts, pd-cleaning, py-strings, py-lists. Unrun facts to spot-check: PyTorch `state_dict` aliasing, `model.eval()` vs `no_grad()`, forward-hook `handle.remove()` (py-loops/py-functions L4), TabError and stale .pyc answers (py-basics L4).
- Python 3.12+ `sum()` of floats is compensated: `sum([0.1]*10) == 1.0` is True. Explanations must contrast it with a `+=` loop.
- Cloud-native: S1-S6 are topped up from current-batch material (06-Dec-2026). Still old-batch only (deepened to 123-128 on 08-Dec from old sources): cnas-ai-services, cnas-llm-rag, cnas-containers-k8s, cnas-iot-analytics. Top them up when the Lecture 7+ decks and transcripts arrive. There are still no past papers. Edge M1-M8 slides are used (08-Dec); the remaining edge source is the Lab 1 Task 2 numbers and future labs.

## Log
| Date | What happened |
|------|---------------|
| 15-Nov-2026 | Round 1 (earlier): 35 subjects, 3,238 questions, pushed. |
| 15-Nov-2026 | Round 2: Python core and six ML fundamentals subjects deepened, 4,450 questions, pushed `f941be6`. Stopped early to save tokens. ml-models is half-reviewed on disk. |
| 16-Nov-2026 | Round 2: ml-models committed, and all L2-L5 subjects deepened to 128-144 each (5,159 questions). Vendor names removed from tf-generation and nlp-embeddings. Pushed `779e5dd`, DB reloaded. |
| 16-Nov-2026 | NumPy and Pandas subjects deepened with L3/L4 and ML topics (`ml-arrays`, `ml-numpy`, `ml-features`, `windows`). 5,373 questions, pushed `71dcb2e`, DB reloaded. Plotting is next; then course-material subjects. |
| 16-Nov-2026 | plotting deepened to 152 (new topics scales-ticks, color-images, ml-plots, reading-charts). Round 2 done: 5,426 questions, pushed `59b790a`, DB reloaded. |
| 16-Nov-2026 | Added the `courses` category and 11 llmc-* subjects from the LLMs for GenAI course (notes, decks, old-batch slides, 8 past papers): 1,061 questions, 6,487 total. Pushed `4a44ea7`, DB reloaded. |
| 16-Nov-2026 | Added the NLP Applications course: 9 nlpa-* subjects, 848 questions, 7,335 total. Pushed `64243d4`, DB reloaded. |
| 17-Nov-2026 | Added the Machine Learning on the Edge course: 8 edge-* subjects (handout + 4 past papers, no slides), 753 questions, 8,088 total. Pushed `14015da`, DB reloaded (student row kept). |
| 17-Nov-2026 | Added the API-driven Cloud Native Solutions course: 9 cnas-* subjects (old-batch handout + 430-slide deck, no papers), 834 questions, 8,922 total. Pushed `ba42aa3`, DB reloaded (student row kept). |
| 17-Nov-2026 | Edge top-up from the CS1 slides, S1-3 transcripts and notes: edge-foundations 145, edge-hardware 102, BLERP replaces the reconstructed framework. 8,989 total. Pushed `50aea96`, DB reloaded (student row kept). |
| 18-Nov-2026 | Round 3 (type mix): +40 conceptual mcq/tf/fill each to py-conditions, py-dicts, py-strings, py-lists. 9,149 total. Pushed `f1056e8`, DB reloaded (student row kept). Fixed stale cnas pipeline rows. |
| 18-Nov-2026 | Round 3 pass 2: +282 conceptual mcq/tf/fill across py-classes, py-errors, py-variables, py-basics, py-functions, py-comprehensions, py-loops. 9,431 total. Pushed `fc57c1c`, DB reloaded (student row kept). |
| 18-Nov-2026 | Round 3 pass 3: +160 conceptual mcq/tf/fill across np-arrays, np-operations, pd-dataframes, pd-cleaning. 9,591 total. Pushed `2745db9`, DB reloaded (student row kept). |
| 20-Nov-2026 | Edge webinar 1 top-up (+60 across edge-deployment/optimization/benchmarking) and round 3 pass 4 (+240 conceptual mcq/tf/fill across py-conditions, py-dicts, py-strings, py-classes, pd-cleaning, pd-dataframes). 9,891 total. Pushed `c5fa429`, DB reloaded (student row kept). |
| 21-Nov-2026 | Round 3 pass 5: +125 conceptual mcq/tf/fill across py-conditions, py-lists, plotting, py-variables. 10,016 total. Pushed `a0a7e4f`, DB reloaded (student row kept). |
| 06-Dec-2026 | Cloud-native current-batch top-up (Lectures 1-6, S4-5 transcripts, CS01-06 notes, tech-debt paper, Assignment 1): +172 across cnas-apis, cnas-api-styles, cnas-cloudnative, cnas-data-pipelines, cnas-ml-pipelines; 4 new topics. 10,188 total. Pushed `95a0c6e`, DB reloaded (student row kept). |
| 07-Dec-2026 | LLM course current-batch top-up (CS-4..CS-8 decks, Session 4-8 notes, scaling-laws notes): +146 across llmc-architecture, llmc-inference, llmc-pretraining, llmc-foundations; 2 new topics. 10,334 total. Pushed `542b4e6`, DB reloaded (student row kept). |
| 07-Dec-2026 | Edge Lab 1 top-up (brief, report, Extensions A-E, Task 2 guide): +105 across edge-deployment, edge-benchmarking, edge-optimization, edge-data-iot, edge-foundations; 1 new topic. 10,439 total. Pushed `1e59282`, DB reloaded (student row kept). |
| 08-Dec-2026 | Edge slides top-up (full M1-M8 deck + notes PDF): +295 across all 8 edge-* subjects; 3 new topics; 4 existing questions fixed. 10,734 total. Pushed `74c3acf`, DB reloaded (student row kept). |
| 08-Dec-2026 | LLM assignment top-up: llmc-finetuning +31 (1A brief, was on disk only since 07-Dec) and llmc-inference +34 (1B Part C). 10,799 total. Pushed `8263e1d`, DB reloaded (student row kept). |
| 08-Dec-2026 | No new material, so the four old-batch-only cnas banks were deepened above 120 (+124: ai-services 128, llm-rag 127, containers-k8s 123, iot-analytics 125). 10,923 total. Pushed `c271f4d`, DB reloaded (student row kept). |
| 14-Dec-2026 | LLM 1A graded-run top-up: llmc-finetuning +39 (166), new topics `run-readout`, `data-quality`. 10,962 total. Pushed `d64a103`, DB reloaded (student row kept). Cloud-native Lecture 7+ still not in materials. |
| 14-Dec-2026 | NLP & RAG revision-notes top-up: nlpa-rag 125 (+35, new topic `hybrid-search`), nlpa-qa-conv 122 (+32), nlpa-spellgrammar 128 (+28). 11,057 total. Pushed `edeaf11`, DB reloaded (student row kept). |
| 14-Dec-2026 | LLM M6/M10/M11 round-2 deepening from old-batch slides + past papers: llmc-alignment 126 (+35), llmc-eval 128 (+36), llmc-safety 127 (+35). 11,163 total. Pushed `48a407f`, DB reloaded (student row kept). |
| 14-Dec-2026 | LLM M7-M9 round-2 deepening: llmc-prompting 132 (+32), llmc-rag 134 (+34), llmc-agents 135 (+30, new topic `agent-eval`). 11,259 total. Pushed `0413367`, DB reloaded (student row kept). |
| 14-Dec-2026 | Round 3 pass 6 (type mix): py-functions 231 (+41, 38% out), dl-loss-gd 154 (+26, 37% out). 11,326 total. Pushed `c043d5c`, DB reloaded (student row kept). |
| 14-Dec-2026 | Round 3 pass 7 (type mix): plotting 233 (+41, 38% out), dl-neuron 148 (+16, 37% out). 11,383 total. Pushed `f622fe5`, DB reloaded (student row kept). |
| 14-Dec-2026 | NLP course round-2 deepening: nlpa-overview 121 (+34), nlpa-efficient 122 (+34), nlpa-ethics 125 (+32), nlpa-sentiment 128 (+28), nlpa-ie 128 (+28), nlpa-mt 127 (+27). 11,566 total. Pushed `c8f92e2`, DB reloaded (student row kept). |
| 21-Dec-2026 | NLP current-batch top-up (class 1-7 transcripts, Session 01-06 notes): nlpa-rag 158 (+33), nlpa-qa-conv 158 (+36), nlpa-sentiment 158 (+30), nlpa-spellgrammar 148 (+20); 55 by-hand evaluation numericals. 11,685 total. Pushed `f93bcf5`, DB reloaded (student row kept). |
| 23-Dec-2026 | LLM session 4-8 transcript top-up (+144: llmc-inference 254, llmc-architecture 172, llmc-finetuning 184, llmc-pretraining 137, llmc-foundations 128) and nlpa-overview 153 (+32, class 1 + Session 01 notes). 11,861 total. Pushed `32174ed`, DB reloaded (student row kept). |
| 23-Dec-2026 | NLP mid-sem revision top-up (class 8 + mid-sem notes): nlpa-spellgrammar 166, nlpa-rag 175, nlpa-qa-conv 175, nlpa-sentiment 171, nlpa-overview 156 (+68). LLM 20-Dec deck re-issue: llmc-inference 263, llmc-architecture 178, llmc-foundations 132 (+19). 11,948 total. Pushed `70f73e6`, DB reloaded (student row kept). |
