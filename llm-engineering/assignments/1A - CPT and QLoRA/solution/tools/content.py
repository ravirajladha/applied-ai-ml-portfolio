import json, os

BASE = r"C:\dev\ai-ml\llm-engineering\assignments\1A - CPT and QLoRA"
C = {
    "out": os.path.join(BASE, "submission", "Group102_LLM_Assignment_1A", "Assignment_1A_Report.docx"),
    "figures_dir": os.path.join(BASE, "workdir", "runs", "colab_bits_19dec", "figs"),
    "author": "Group 102: Ravi Raj Ladha, Pankaj Tiwari, Sihaam S, Thatikonda P Chander Rao",
    "title": "Assignment 1A: A Domain-Specific LLM for IT Helpdesk Work",
    "subtitle": "Large Language Models for Generative AI (AIMLCZG536) · Enterprise Variant 5: IT Helpdesk and Incident Resolution · December 2026",
}
B = []
h1 = lambda t: B.append({"type": "h1", "text": t})
h2 = lambda t: B.append({"type": "h2", "text": t})
p = lambda t: B.append({"type": "p", "text": t})
bl = lambda *items: B.append({"type": "bullets", "items": list(items)})
tb = lambda rows, widths: B.append({"type": "table", "rows": rows, "widths": widths})
fig = lambda f, cap, w, h: B.append({"type": "figure", "file": f, "caption": cap, "w": w, "h": h})

tb([["Group 102: member", "BITS ID"],
    ["Ravi Raj Ladha", "2025AA05974"],
    ["Pankaj Tiwari", "2025AA05300"],
    ["Sihaam S", "2025AA05354"],
    ["Thatikonda P Chander Rao", "2025AA05783"]], [0.6, 0.4])

h1("1. Summary")
p("We took the base model Qwen2.5-0.5B and adapted it to Linux server administration in two stages. First we "
  "continued its pre-training (CPT) on 25 official manuals: 24 Red Hat Enterprise Linux 9 guides and the Ubuntu "
  "Server guide. Then we trained a small QLoRA adapter on question and answer pairs so that the model answers "
  "questions instead of just continuing text. Everything runs in one notebook, and all the numbers below come from "
  "one clean run of it, top to bottom, on a Tesla T4 GPU in Google Colab (the instruction generator's outputs were "
  "produced earlier and are reused, see Section 2).")
tb([["Result", "Value"],
    ["Corpus after cleaning", "25 documents, 4,457 pages, 1.85M tokens"],
    ["Domain perplexity, base to CPT", "10.57 to 6.95 (34.2% lower)"],
    ["General English perplexity (WikiText-2)", "16.86 to 18.65 (+10.6%), all 3 general facts retained"],
    ["Instruction dataset", "195 pairs, each read by hand (156 train / 39 eval): 77 factual, 70 procedural, 48 comparative"],
    ["QLoRA adapter B, held-out answer loss", "2.266 to 1.877"],
    ["ROUGE-L on 39 held-out questions", "0.092 without adapter, 0.162 with adapter"]], [0.45, 0.55])
p("In short: CPT clearly taught the model the style and vocabulary of the manuals, and the adapter taught it to "
  "answer. Neither stage made its commands reliable. The model still mixes correct commands with invented options, "
  "which we discuss in Section 5.")

h1("2. Data and setup")
h2("Sources")
p("Variant 5 suggests ITIL, Microsoft Endpoint Manager, ServiceNow, the RHEL admin guides and the Ubuntu Server "
  "guide. We used the last two because they are complete, free PDFs with real commands and procedures. The others "
  "are mostly web pages, partly behind logins, or high-level overviews. So in practice our model is a Linux-server "
  "helpdesk assistant. The 25 PDFs add up to 39.2 MB and 4,864 pages, well above the 300-page minimum.")
h2("Where it ran")
p("The submitted run used a Google Colab Tesla T4 (16 GB), because the BITS virtual lab GPU could not be scheduled "
  "on 19-Dec (Kubeflow notebook llm1a: 'Unschedulable: Insufficient nvidia.com/gpu'; screenshots in "
  "lab_gpu_unavailable/). On the T4, CPT took 35.1 minutes in fp32, because the T4 has no bf16. Red Hat updates its guides from "
  "time to time, so for this run we used our saved copies of the original 25 PDFs; their MD5 checksums are in the "
  "notebook's PDF table (Step 1b). The instruction pairs were generated earlier with Qwen2.5-7B-Instruct, too large for a T4, and the notebook reuses those "
  "saved outputs, so the dataset is the one we reviewed.")

h1("3. Part A: Continued pre-training")
h2("Step 1: Extraction and cleaning")
p("We extracted each PDF page by page with PyMuPDF and cleaned pages, not whole documents, so one bad page never "
  "removes a 400-page guide. The filters, in order:")
tb([["Filter", "Pages removed", "Words removed", "What it caught"],
    ["Length (under 50 words)", "223", "3,889", "covers, blank pages, part dividers, figure-only pages"],
    ["Boilerplate / table of contents", "131", "77,621", "legal notices, dot-leader contents pages repeated in every guide"],
    ["Exact duplicates", "51", "12,103", "modules Red Hat reuses across guides, repeated warning boxes"],
    ["Language (langdetect, English)", "2", "201", "pages with almost no prose, such as tables of paths"]], [0.28, 0.14, 0.14, 0.44])
fig("cleaning_funnel.png", "Figure 1. Pages left after each cleaning step.", 894, 309)
p("4,457 pages (91.6%) survived and no document was lost, because we filter pages, not whole PDFs. The step with "
  "the greatest impact is the length filter: 223 pages (4.6%), mostly covers, blank pages and dividers. In words the "
  "boilerplate filter removes more (77,621, 6.6%), because contents pages and legal notices are dense text. We chose "
  "50 words as the minimum because that is about three sentences: lower lets title pages through, much higher "
  "throws away short but useful pages such as the last page of a procedure. Two gaps remain. Exact hashing does not "
  "catch near-duplicates (the same procedure for nmcli and nmtui); MinHash would. And some low-level noise is "
  "below what these filters target: the Ubuntu guide's per-page counter ('57 of 1178') and glossary stubs, about "
  "0.45% of the words, and about 2,400 words split at line-end hyphens. A page-counter pattern and re-joining "
  "hyphenated words when the whole word occurs elsewhere in the guide would remove both.")
h2("Step 2: Tokenization and packing")
p("We used the model's own tokenizer, because the embedding table is indexed by its token IDs. Documents were "
  "wrapped with the end-of-text token, joined into one stream and cut into 512-token blocks: 3,238 for training and "
  "372 for evaluation. Packing avoids padding, which would have wasted about 31% of the compute since the average "
  "page is only 414 tokens. For the evaluation split we held out one contiguous window of about 10% of every "
  "document, so all 25 guides are represented (10.3% of tokens), and the split happens before packing so no block "
  "mixes the two sets. We kept 512 tokens rather than the model's 32,768: attention cost grows with the square of "
  "the length, 32K blocks would not train on a 16 GB GPU, the whole corpus would make only about 56 such blocks, and "
  "the knowledge we need (commands, options, steps) is local.")
h2("Step 3: Model and baseline")
p("Qwen2.5-0.5B has 494M parameters, 24 layers, 14 attention heads with 2 key/value heads, hidden size 896 and "
  "head dimension 64. The output layer produces 151,936 scores, matching config.vocab_size; the input embedding and "
  "the output layer share one matrix (27.6% of all parameters). The T4 has no bf16, so weights and training stay in "
  "fp32 (bf16 weights would also round away the small updates of a 2e-5 learning rate). Before CPT the model mostly "
  "continued the prompt as if it were a forum post, and its commands were a mix of right and wrong (for nmcli it "
  "invented `nmcli device ipv4 address`; for dnf it suggested `dnf list installed | grep`, which does not find the "
  "package that owns a file).")
h2("Step 4: Training")
p("One epoch over 3,238 blocks: 203 steps of 16 blocks each (micro-batch 2 with gradient accumulation 8), peak "
  "learning rate 2e-5 with 10 warmup steps and cosine decay, weight decay 0.01, gradient clipping at 1.0. A custom "
  "callback recorded the loss at every step. Training took 35.1 minutes on the T4.")
fig("cpt_loss_curve.png", "Figure 2. CPT training loss (per step and smoothed) and held-out loss.", 1289, 374)
p("The loss started at 2.35, far below the 11.9 of an untrained model, which confirms the weights loaded properly. "
  "The held-out loss fell from 2.32 to 1.91. Almost all of that happened by step 120 (0.38 of the 0.41 drop), so "
  "the curve plateaus from about step 121. Training and held-out loss stay close and the held-out loss never went "
  "up, so we saw no sign of overfitting during this one epoch; a second epoch would mainly add forgetting.")
h2("Step 5: Perplexity and forgetting")
tb([["Model", "Domain perplexity (372 blocks)", "95% CI", "WikiText-2 perplexity"],
    ["Base", "10.57", "10.10 to 11.06", "16.86"],
    ["After CPT", "6.95", "6.61 to 7.29", "18.65"]], [0.2, 0.32, 0.24, 0.24])
p("Domain perplexity dropped by 34.2%, near the top of the usual 10 to 40% range, and the CPT model is better on "
  "99% of the held-out blocks. The drop is large partly because the manuals are so regular: one vendor's style "
  "and the same Prerequisites / Procedure / Verification layout everywhere. All three general facts (Paris, 100 °C, "
  "300,000 km/s) were retained, but general English perplexity rose by 10.6%, and after 'Paris.' the CPT model "
  "continues with 'Open the terminal in your browser'. We kept forgetting low with a small learning rate, a single "
  "epoch and clipping. If it had been worse, the next step would be to mix some general text into the CPT data (replay).")
p("Lower perplexity did not make the answers correct. On the three test prompts the CPT model writes like the "
  "manual (numbered steps, # prompts, a Verification step) and gets the nmcli syntax right, but it tells the user to "
  "edit a firewalld file that does not exist and invents a `dnf --list-contents` option instead of `dnf provides`. "
  "Perplexity rewards text that looks like the manual, and a wrong option looks just like a right one.")

h1("4. Part B: Instruction tuning with QLoRA")
h2("B1: Instruction dataset")
p("Our first dataset turned section headings into questions and used the start of each section as the answer. "
  "After the instructor's guidance on dataset quality we replaced it: the answers were copied text, a few templates "
  "dominated, and there were no comparative questions. The new pairs were generated by an open model "
  "(Qwen2.5-7B-Instruct) from 355 passages across all 25 documents; the notebook reuses its saved outputs so the "
  "dataset is reproducible. The prompt asks for one factual, one procedural and one comparative question per passage "
  "and includes the required line 'Each response must be a concise 1–3 sentence answer in your own words. Do not "
  "copy text verbatim.'")
tb([["Check", "Pairs removed"],
    ["Response under 30 words", "448"],
    ["10 or more words copied from the passage", "55"],
    ["Missing field or unknown question type", "26"],
    ["File path or option not in the passage", "23"],
    ["Answer points elsewhere ('refer to the documentation')", "5"],
    ["Leftover JSON keys (a broken generation)", "5"],
    ["Question type above 40% (comparative was 261 of 484)", "68"],
    ["Question opening above 20% ('what is' flagged at 274)", "184"],
    ["Read by hand: wrong or not answering", "26"],
    ["Kept (from 1,046 generated)", "195"]], [0.7, 0.3])
p("The 30-word rule removed the most: even when asked for 35 to 60 words, the model often writes one short "
  "sentence. The opening limit was second, because the model starts most questions with 'What is'. The code checks "
  "form, not truth, so we then read all 232 pairs that passed, each next to its source passage, and removed 26 that "
  "were wrong: for example `sssdctl` instead of `sssctl`, `fips-mode-setup enable` without `--`, `selinux=0` given "
  "for permissive mode (it disables SELinux), and offline vs live migration the wrong way round. Each one is listed "
  "with its reason in the notebook, and the balance limits trimmed 11 more. The final 195 pairs cover all 25 documents, answers are 30 to 57 words (median "
  "34), no pair copies 10 or more words from its source, and they were split 156 / 39 with seed 42.")
p("The 15-pair spot-check is all correct; most answers are specific (Postfix inet_interfaces, ansible-vault create, "
  "firewalld rich rules for the LMTP port), and two comparisons are correct but generic. A second, independent "
  "check of the 195 kept pairs marked 6 (3%) for correction, such as `bacula-server` for `bacula`, listed in the "
  "notebook; the file is kept exactly as trained. Every two-word opening is at or below 20%; we flag one longer "
  "template, 'What is/are the difference(s) between', at 21% (41 of 195), the natural wording for comparative "
  "questions. About half the answers are 30 to 34 words, so more passages would add variety.")
h2("B2: QLoRA fine-tuning")
p("We trained Adapter B: rank 16, alpha 32, on q_proj and v_proj, with the CPT model frozen in 4-bit NF4 (0.72 GB "
  "instead of 1.98 GB). That is 1,081,344 trainable parameters, 0.218% of the model; Adapter C would have about 3.3 "
  "times as many. Training used the chat template, loss on the answer tokens only, learning rate 2e-4 (LoRA weights "
  "start at zero and need bigger steps; the frozen base cannot be damaged), batch 16 and 3 epochs = 30 steps, fp16 "
  "compute, 0.5 minutes and 1.6 GB of GPU memory on the T4.")
fig("sft_loss_curve.png", "Figure 3. Adapter B training and held-out loss.", 889, 340)
p("The held-out answer loss went from 2.266 (no adapter) to 1.877 and never rose, so we saw no sign of overfitting "
  "in these steps; it flattened during the third epoch, so more data would help more than more epochs. Token "
  "accuracy on the held-out answers rose from 51.8% to 58.9%. The adapter file is 4.3 MB, so many adapters can share "
  "one base model and be swapped or rolled back cheaply.")
h2("B3: Evaluation")
tb([["39 held-out questions", "No adapter", "Adapter B"],
    ["ROUGE-L F1 (mean / median)", "0.092 / 0.085", "0.162 / 0.158"],
    ["Questions where it scores higher", "7 of 39", "32 of 39"],
    ["Answers that loop (3-word sequence repeated 3+ times)", "32 of 39", "19 of 39"],
    ["Option terms used / share not in the corpus", "93 / 10.8%", "71 / 14.1%"]], [0.5, 0.25, 0.25])
p("The adapter's main effect is behaviour. Without it, the CPT model given a question mostly lists steps or repeats "
  "the question and then loops on a junk token, because the base (non-Instruct) model never learned to fill an "
  "assistant turn. With it, the model starts with a direct answer, ROUGE-L rises by 76%, it scores higher on 32 of "
  "39 questions, and looping answers fall from 32 to 19. The facts did not improve much: on the three test prompts "
  "the nmcli answer is right apart from the final `nmcli connection up` (it now includes ipv4.method manual, the gateway and DNS), but the firewalld answer gives an "
  "invalid command and the dnf answer uses dnf info instead of dnf provides. A larger share of its option names is "
  "not in the manuals (14.1% vs 10.8%), and 19 of 39 answers still do not stop cleanly. The likely cause is the "
  "end-of-turn token <|im_end|>: in the base checkpoint its embedding was never trained (its norm equals that of the "
  "unused padding rows), and an adapter on q_proj and v_proj alone cannot teach the model to predict it. Training the "
  "embedding and output rows as well, or ending answers with <|endoftext|>, is the fix we would try first.")

h1("5. Challenges, limitations and next steps")
bl("**Dataset quality vs size.** The code rules and the hand review cut 1,046 generated pairs to 195. The hand review "
   "mattered: 26 of the 232 pairs that passed every code check were wrong, and a second read marked 6 more for correction. Generating over more passages, or two "
   "rounds per passage, should give 500 to 1,000 clean pairs, which is the most useful single improvement.",
   "**Generator output.** Many generator outputs were not strictly valid JSON. An earlier version of our reader glued "
   "neighbouring pairs into one answer; the reader now stops at the next pair's keys and rejects any pair that still "
   "contains them.",
   "**Compute.** The lab GPU could not be scheduled near the deadline (screenshots in lab_gpu_unavailable/), so the final run moved to a Colab T4: slower (35 minutes "
   "of CPT in fp32) and too small for the 7B generator, which is why its saved outputs are reused.",
   "**Wrong commands.** Neither CPT nor the adapter makes the model's option names reliable. Retrieval (giving the "
   "model the matching manual page at answer time) is the natural next step for that.",
   "**Metrics.** ROUGE-L rewards word overlap, not correct commands, and our check for invented options only asks "
   "whether a term appears in the corpus. A small hand-graded test set would be a better measure.")

h1("6. Submission contents")
tb([["File", "What it is"],
    ["Assignment_1A_CPT_QLoRA.ipynb", "the notebook with all outputs (deliverable 1)"],
    ["Assignment_1A_CPT_QLoRA.html", "HTML export of the notebook (deliverable 2)"],
    ["instruction_dataset.jsonl", "the 195 instruction / response pairs (deliverable 3)"],
    ["domain_corpus/", "the 25 cleaned .txt documents (deliverable 4)"],
    ["Assignment_1A_Report.docx", "this report"]], [0.42, 0.58])

C["blocks"] = B
json.dump(C, open(os.path.join(os.path.dirname(__file__), "content.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("content.json written,", len(B), "blocks")
