import json, os

BASE = r"C:\dev\ai-ml\llm-engineering\assignments\1A - CPT and QLoRA"
C = {
    "out": os.path.join(BASE, "submission", "LLM_Assignment_1A", "Assignment_1A_Report.docx"),
    "figures_dir": os.path.join(BASE, "workdir", "runs", "a100_final", "runs", "full", "reports"),
    "author": "Group: Ravi Raj Ladha, Pankaj Tiwari, Sihaam S, Thatikonda P Chander Rao",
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

tb([["Group member", "BITS ID"],
    ["Ravi Raj Ladha", "2025AA05974"],
    ["Pankaj Tiwari", "2025AA05300"],
    ["Sihaam S", "2025AA05354"],
    ["Thatikonda P Chander Rao", "2025AA05783"]], [0.6, 0.4])

h1("1. Summary")
p("We took the base model Qwen2.5-0.5B and adapted it to Linux server administration in two stages. First we "
  "continued its pre-training (CPT) on 25 official manuals: 24 Red Hat Enterprise Linux 9 guides and the Ubuntu "
  "Server guide. Then we trained a small QLoRA adapter on question and answer pairs so that the model answers "
  "questions instead of just continuing text. Everything runs in one notebook, and all the numbers below come from "
  "one clean run of it on an A100 GPU in the BITS virtual lab.")
tb([["Result", "Value"],
    ["Corpus after cleaning", "25 documents, 4,457 pages, 1.85M tokens"],
    ["Domain perplexity, base to CPT", "10.57 to 6.96 (34.2% lower)"],
    ["General English perplexity (WikiText-2)", "16.86 to 18.67 (+10.8%), all 3 general facts retained"],
    ["Instruction dataset", "195 pairs (156 train / 39 eval): 78 factual, 66 procedural, 51 comparative"],
    ["QLoRA adapter B, held-out answer loss", "2.367 to 1.979"],
    ["ROUGE-L on 39 held-out questions", "0.092 without adapter, 0.160 with adapter"]], [0.45, 0.55])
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
p("The final run used an NVIDIA A100 (80 GB) on the BITS Kubeflow lab and took 17.8 minutes end to end. Getting a GPU "
  "was the hardest part: for one evening our server waited in the queue ('Insufficient nvidia.com/gpu'), so we also "
  "ran the whole notebook on a free Google Colab T4 as a backup. That run gave very similar Part A results (perplexity "
  "35.1% lower) but needed 39 minutes for CPT, and the T4 could only hold a smaller 3B model for generating the "
  "instruction data. The lab server's 20 GB home disk was also too small for the 7B generator, so we kept the "
  "downloaded models on the server's temporary disk.")

h1("3. Part A: Continued pre-training")
h2("Step 1: Extraction and cleaning")
p("We extracted each PDF page by page with PyMuPDF and cleaned pages, not whole documents, so one bad page never "
  "removes a 400-page guide. The filters, in order:")
tb([["Filter", "Pages removed", "What it caught"],
    ["Length (under 50 words)", "223", "covers, blank pages, part dividers, figure-only pages"],
    ["Boilerplate / table of contents", "131", "legal notices, dot-leader contents pages repeated in every guide"],
    ["Exact duplicates", "51", "modules Red Hat reuses across guides, repeated warning boxes"],
    ["Language (langdetect, English)", "2", "pages with almost no prose, such as tables of paths"]], [0.32, 0.16, 0.52])
fig("cleaning_funnel.png", "Figure 1. Pages left after each cleaning step.", 1080, 384)
p("4,457 pages (91.6%) survived and no document was lost. We chose 50 words as the minimum because that is "
  "about three sentences: lower lets title pages through, much higher throws away short but useful pages such as "
  "the last page of a procedure. Exact hashing does not catch near-duplicates (the same procedure for nmcli and "
  "nmtui, for example); MinHash would, and we list that as a limitation.")
h2("Step 2: Tokenization and packing")
p("We used the model's own tokenizer, because the embedding table is indexed by its token IDs. Documents were "
  "wrapped with the end-of-text token, joined into one stream and cut into 512-token blocks: 3,238 for training and "
  "372 for evaluation. Packing avoids padding, which would have wasted about 31% of the compute since the average "
  "page is only 414 tokens. For the evaluation split we held out one contiguous window of about 10% of every "
  "document, so all 25 guides are represented (10.3% of tokens), and the split happens before packing so no block "
  "mixes the two sets.")
p("Pankaj also tried 32,768-token blocks (the model's maximum context) on the lab A100. That leaves only 50 training "
  "blocks and 5 eval blocks, needed special memory-saving code to evaluate, and lowered domain perplexity by only "
  "4.8%. We kept 512 tokens: it is longer than an average page and the knowledge we need (commands, options, steps) "
  "is local.")
h2("Step 3: Model and baseline")
p("Qwen2.5-0.5B has 494M parameters, 24 layers, 14 attention heads with 2 key/value heads, hidden size 896 and "
  "head dimension 64. The output layer produces 151,936 scores, matching config.vocab_size; the input embedding and "
  "the output layer share one matrix (27.6% of all parameters). We kept the weights in fp32 and trained with bf16 "
  "mixed precision. Before CPT the model mostly continued the prompt as if it were a forum post, and its commands "
  "were a mix of right and wrong (for nmcli it invented `nmcli device ipv4 address`; for dnf it suggested "
  "`dnf list installed | grep`, which does not find the package that owns a file).")
h2("Step 4: Training")
p("One epoch over 3,238 blocks: 203 steps of 16 blocks each (micro-batch 8 with gradient accumulation 2), peak "
  "learning rate 2e-5 with 10 warmup steps and cosine decay, weight decay 0.01, gradient clipping at 1.0. A custom "
  "callback recorded the loss at every step. Training took 87 seconds.")
fig("cpt_loss_curve.png", "Figure 2. CPT training loss (per step and smoothed) and held-out loss.", 1560, 480)
p("The loss started at 2.35, far below the 11.9 of an untrained model, which confirms the weights loaded properly. "
  "The held-out loss fell from 2.32 to 1.91. Almost all of that happened by step 120 (0.38 of the 0.41 drop), so "
  "the curve plateaus from about step 121. Training and held-out loss stay close, so there is no overfitting, and "
  "a second epoch would mainly add forgetting.")
h2("Step 5: Perplexity and forgetting")
tb([["Model", "Domain perplexity (372 blocks)", "95% CI", "WikiText-2 perplexity"],
    ["Base", "10.57", "10.10 to 11.06", "16.86"],
    ["After CPT", "6.96", "6.62 to 7.30", "18.67"]], [0.2, 0.32, 0.24, 0.24])
p("Domain perplexity dropped by 34.2%, near the top of the usual 10 to 40% range, and the CPT model is better on "
  "370 of the 372 held-out blocks. The drop is large partly because the manuals are so regular: one vendor's style "
  "and the same Prerequisites / Procedure / Verification layout everywhere. All three general facts (Paris, 100 °C, "
  "300,000 km/s) were retained, but general English perplexity rose by 10.8%, and after 'Paris.' the CPT model "
  "continues with 'Open the terminal in your browser'. We kept forgetting low with a small learning rate, a single "
  "epoch and clipping. If it had been worse, the next step would be to mix some general text into the CPT data (replay).")
p("Lower perplexity did not make the answers correct. On the three test prompts the CPT model writes like the "
  "manual (numbered steps, # prompts, a Verification step) and gets the nmcli syntax right, but it tells the user to "
  "edit a firewalld file that does not exist and invents a `dnf --list-contents` option instead of `dnf provides`. "
  "Perplexity rewards text that looks like the manual, and a wrong option looks just like a right one.")

h1("4. Part B: Instruction tuning with QLoRA")
h2("B1: Instruction dataset")
p("Our first dataset turned section headings into questions and used the start of each section as the answer. "
  "After the instructor's guidance on dataset quality we replaced it: the answers were copied text, three templates "
  "made up about a quarter each, and there were no comparative questions. The new version is generated inside the "
  "notebook by an open model (Qwen2.5-7B-Instruct, on the same GPU) from 355 passages across all 25 documents. The "
  "prompt asks for one factual, one procedural and one comparative question per passage and includes the required "
  "line 'Each response must be a concise 1–3 sentence answer in your own words. Do not copy text verbatim.'")
tb([["Check (in code)", "Pairs removed"],
    ["Response under 30 words", "372"],
    ["10 or more words copied from the passage", "52"],
    ["Missing field or unknown question type", "26"],
    ["More than 3 sentences", "24"],
    ["File path or option not in the passage", "23"],
    ["Question type above 40% (comparative was 225 of 428)", "59"],
    ["Question opening above 20% ('what is' flagged at 239)", "174"],
    ["Kept (from 925 generated)", "195"]], [0.7, 0.3])
p("The 30-word rule removed the most: even when asked for 35 to 60 words, the model often writes one short "
  "sentence. The opening limit was the second biggest cut, because the model starts most questions with 'What is'. "
  "The model also writes slightly broken JSON now and then (a missing quote, a trailing comma); the notebook repairs "
  "those, so only 3 of 355 outputs were lost. The final 195 pairs cover 24 of the 25 documents (the 6-page "
  "security-updates guide gave none that passed), the median answer is 35 words, and they were split 156 / 39 with "
  "seed 42.")
p("Our spot-check of 15 random pairs: about 11 are good (for example signing a kernel with pesign, the vmail "
  "permissions and SELinux context for /var/mail, `useradd -M`), a few are vague or half right, and one is broken: "
  "the JSON repair glued two more pairs into its answer. Two of the 195 pairs have that problem. The rules are met, "
  "but quality is uneven.")
h2("B2: QLoRA fine-tuning")
p("We trained Adapter B: rank 16, alpha 32, on q_proj and v_proj, with the CPT model frozen in 4-bit NF4 (0.72 GB "
  "instead of 1.98 GB). That is 1,081,344 trainable parameters, 0.218% of the model. Training used the chat "
  "template, loss on the answer tokens only, learning rate 2e-4 (LoRA weights start at zero and need bigger steps; "
  "the frozen base cannot be damaged), batch 16 and 3 epochs = 30 steps, 18 seconds on the A100.")
fig("sft_loss_curve.png", "Figure 3. Adapter B training and held-out loss.", 1080, 420)
p("The held-out answer loss went from 2.367 (no adapter) to 1.979 and never rose, so there was no overfitting; it "
  "flattened during the third epoch, so more data would help more than more epochs. The adapter file is 2.2 MB, so "
  "many adapters can share one base model and be swapped or rolled back cheaply.")
h2("B3: Evaluation")
tb([["39 held-out questions", "No adapter", "Adapter B"],
    ["ROUGE-L F1 (mean)", "0.092", "0.160"],
    ["Questions where it scores higher", "8%", "92%"],
    ["Answers with junk tokens", "20", "12"],
    ["Option terms used / share not in the corpus", "45 / 2.2%", "76 / 18.4%"]], [0.5, 0.25, 0.25])
p("The adapter's main effect is behaviour. Without it, the CPT model given a question mostly writes more questions "
  "or falls into a loop of a junk token, because the base (non-Instruct) model never learned to fill an assistant "
  "turn. With it, the model starts with a direct answer, ROUGE-L goes up by about 75%, and it wins on 36 of 39 "
  "questions. The facts did not improve: on the three test prompts the nmcli answer has the right core command, but "
  "the firewalld and dnf answers are wrong, and 12 of 39 answers still do not stop cleanly. It also uses more option "
  "names, and a larger share of them do not exist in the manuals. With 156 training pairs it learned how to start an "
  "answer, not reliably how to end one; an earlier run with 2,000 (copied) pairs did not have these loops.")

h1("5. Challenges, limitations and next steps")
bl("**Dataset rules vs size.** Following the quality rules cut 925 generated pairs to 195. Generating over more "
   "passages, or two rounds per passage, should give 500 to 1,000 clean pairs, which is the most useful single "
   "improvement.",
   "**Generator output.** The generator's JSON needed repairing, and the repair let 2 broken pairs through. A check "
   "that rejects answers containing leftover JSON keys would remove them.",
   "**Compute.** The lab GPU queue and the 20 GB disk cost us an evening; the Colab T4 backup run worked but was "
   "slower and limited the generator to 3B. Pankaj's 32K-context trial showed that very long blocks do not suit a "
   "1.8M-token corpus.",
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
