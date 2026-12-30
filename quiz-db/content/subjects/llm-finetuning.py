from helpers import mcq, tf, out, fill, lesson

SUBJECT = "llm-finetuning"

TOPICS = [
    ("when-to-finetune", "Fine-tune vs prompt vs RAG"),
    ("full-vs-peft", "Full fine-tuning vs PEFT"),
    ("lora", "LoRA"),
    ("qlora", "QLoRA"),
    ("sft-data", "SFT data format"),
    ("data-quality", "Dataset quality"),
    ("cpt", "Continued pre-training vs SFT"),
    ("preference", "Preference tuning (RLHF, DPO)"),
    ("hyperparams", "Learning rate, epochs, batch, accumulation"),
    ("eval-forgetting", "Evaluating a fine-tune, catastrophic forgetting"),
    ("memory", "GPU memory estimation"),
    ("distill-serve", "Distillation and serving adapters"),
    ("lora-pytorch", "LoRA and freezing in PyTorch code"),
    ("special-tokens", "Special tokens, EOS/padding and embeddings"),
    ("train-efficiency", "Mixed precision, checkpointing and packing"),
]

LESSONS = {
    "when-to-finetune": lesson(
        "Fine-tuning is the slowest and costliest way to change what a model does. Knowing when it is the "
        "right tool, and when a prompt or retrieval is enough, saves weeks of work.",
        ["Fine-tuning keeps training an existing model on your examples, so its weights (the learned numbers "
         "inside it) change. Prompting only changes the text you send.",
         "Try a strong prompt with a few examples first and measure it on your eval set. It is the cheapest "
         "experiment and gives the baseline a fine-tune must beat.",
         "Use RAG (retrieval-augmented generation: look up documents at request time) for knowledge, above "
         "all for facts that change. It updates by re-indexing and can cite its source.",
         "Fine-tune for behaviour: a strict output format, a tone, a domain style or a narrow task done at "
         "scale. Once the behaviour is in the weights, a long few-shot prompt can often be dropped.",
         "The two combine well: RAG supplies the changing facts and a fine-tune keeps the format and style "
         "consistent."],
        example="""
Need                               Reach for first
Try a new instruction              prompt
This month's IRCTC refund rules    RAG (look it up)
Live share price                   tool call or RAG
Same 3-part reply format, always   fine-tune
Fresh facts in a fixed style       RAG + fine-tune
""",
        lang="text",
        trap="\"Fine-tune it on our documents so it knows the facts\" works badly: the model recalls facts "
             "unreliably, cannot cite them, and needs retraining on every change. Put the facts in RAG."),
    "full-vs-peft": lesson(
        "There are two ways to fine-tune: update every weight, or freeze the model and train a small add-on. "
        "The choice decides how much GPU memory and storage the job needs.",
        ["Full fine-tuning updates every weight of the model, so each one needs a gradient and optimizer "
         "state, and the result is a full-size copy of the model.",
         "PEFT (parameter-efficient fine-tuning) freezes the base model and trains only a small set of new "
         "or selected parameters. LoRA is the most common PEFT method.",
         "In PyTorch a parameter is trained only if its `requires_grad` is True, so you count trainable "
         "parameters by summing `p.numel()` over those parameters.",
         "A PEFT adapter file is tiny next to the model: tens of MB against about 14 GB for a 7B model in "
         "16-bit. One base model can serve many adapters, one per task or customer.",
         "Full fine-tuning is worth its cost for large shifts with lots of data, such as teaching a new "
         "language. For most format and instruction tasks PEFT gets similar quality."],
        example="""
import torch.nn as nn
body = nn.Linear(8, 8)     # stands in for the big model
head = nn.Linear(8, 2)     # small new part
body.requires_grad_(False)             # freeze the body
ps = list(body.parameters()) + list(head.parameters())
total = sum(p.numel() for p in ps)
train = sum(p.numel() for p in ps if p.requires_grad)
print(train, total)        # 18 90
""",
        trap="\"Efficient\" in PEFT is about parameters, not data. PEFT does not mean training with fewer "
             "examples or training every weight faster, and frozen weights still take memory in the "
             "forward pass."),
    "lora": lesson(
        "LoRA (Low-Rank Adaptation) is the standard cheap way to fine-tune an LLM. If you can count its "
        "parameters and explain its scale factor, you can size and debug most fine-tunes.",
        ["LoRA freezes a weight matrix `W` and learns a small update next to it: `W' = W + (alpha / r) * B @ A`. "
         "Only `A` and `B` are trained.",
         "For a `W` of shape (d, k), `A` has shape (r, k) and `B` has shape (d, r). The small number `r` is "
         "called the rank, and it sets the adapter's size and capacity.",
         "The trainable count per matrix is `r * (d + k)`: `r * k` entries in `A` plus `d * r` in `B`. That "
         "is usually well under 1% of the `d * k` entries in `W`.",
         "`alpha` sets how strongly the update counts, because the update is multiplied by `alpha / r`. "
         "Changing `r` while keeping `alpha` fixed changes that scale.",
         "`B` starts at zero, so `B @ A` is zero and the model starts exactly equal to the base. The update "
         "`B @ A` can never have rank above `r`."],
        example="""
d, k, r, alpha = 1024, 1024, 4, 8
full = d * k              # entries in the frozen W
A = r * k                 # A has shape (r, k)
B = d * r                 # B has shape (d, r)
print(full)               # 1048576
print(A + B)              # 8192
print(alpha / r)          # 2.0, the scale on B @ A
""",
        trap="Counting LoRA parameters as `r * d * k` gives a number bigger than the matrix itself. It is "
             "`r * (d + k)`. Also keep the `alpha / r` scale when you merge, or the merged model behaves "
             "differently."),
    "qlora": lesson(
        "QLoRA lets you fine-tune a large model on one modest GPU by shrinking the part that is not being "
        "trained. It is how a 7B model fits on a 16 GB card.",
        ["QLoRA is LoRA on top of a base model whose frozen weights are stored in 4 bits each, about half a "
         "byte per parameter instead of 2 bytes in 16-bit.",
         "Only the frozen base is quantised (stored with fewer bits). The LoRA adapters are still trained "
         "in 16-bit precision.",
         "The 4-bit data type is NF4 (4-bit NormalFloat). Its 16 levels sit where normally distributed "
         "weights actually fall, so it loses less accuracy than evenly spaced 4-bit integers.",
         "The 4-bit weights are converted back to 16-bit on the fly for each computation, so a QLoRA step "
         "is slower than a plain 16-bit LoRA step. You trade speed for memory.",
         "Memory splits into the 4-bit base, the small adapter with its gradients and optimizer state, and "
         "activations. Paged optimisers let optimizer state spill to CPU RAM during a brief spike."],
        example="""
8B model, rough GPU memory for the weights
base in bf16:   8e9 * 2 bytes   = 16 GB
base in 4-bit:  8e9 * 0.5 byte  =  4 GB  (frozen)
adapter: 20e6 params, with its
  gradients and Adam state     ~  0.3 GB (trained)
plus activations, which grow with sequence length
""",
        lang="text",
        trap="\"QLoRA trains a 4-bit model\" is wrong: the base is frozen in 4-bit and the adapters train in "
             "16-bit. And do not merge the adapter straight into the 4-bit base; merge into a "
             "higher-precision copy or you lose precision."),
    "sft-data": lesson(
        "Supervised fine-tuning (SFT) shows the model a request together with the answer you want. How "
        "each example is laid out as tokens and labels decides what the model actually learns.",
        ["One SFT example is an instruction (or a chat) plus the ideal response, usually stored one JSON "
         "object per line (JSONL).",
         "A chat template turns the messages into one string with role markers and special tokens, ending "
         "with an open assistant turn. Train and serve with the same template.",
         "The model reads prompt and answer together, but the labels for prompt tokens are set to -100, so "
         "only answer tokens are scored. It learns to answer, not to repeat prompts.",
         "-100 is the default `ignore_index` of PyTorch's cross-entropy. Ignored positions are left out of "
         "the average; they are not counted as zero loss.",
         "The answer's final end-of-sequence token keeps its label, because stopping is something the "
         "model has to learn too."],
        example="""
import torch, torch.nn.functional as F
prompt, answer = [5, 6, 7], [8, 9, 2]   # 2 = EOS
labels = [-100] * len(prompt) + answer
print(labels)        # [-100, -100, -100, 8, 9, 2]
logits = torch.zeros(6, 10)   # 6 positions, vocab of 10
loss = F.cross_entropy(logits, torch.tensor(labels))
print(round(loss.item(), 4))  # 2.3026 = ln(10)
# the mean is over the 3 answer tokens, not all 6
""",
        trap="Training with one prompt layout and serving with another gives rambling, off-format output. "
             "The model learned to respond after an exact pattern of tokens that it no longer sees."),
    "data-quality": lesson(
        "A fine-tuned model copies its training data, mistakes included. A few checks on the dataset do "
        "more for the result than any hyperparameter.",
        ["Fine-tuning learns every pattern you show it, so wrong answers, sloppy formatting and odd "
         "phrasing in the data come back in the model's output.",
         "A small, clean and varied dataset usually beats a large noisy one. Clean a big scraped set "
         "before you use it.",
         "Duplicates make the model over-learn those cases. Normalise text (trim spaces, lower-case) "
         "before comparing, because an exact match misses near-copies.",
         "Leakage means the same example, or a light rewording of it, sits in both the training set and "
         "the eval set. The score then measures memory and comes out too high.",
         "Remove duplicates across the splits, not just inside each one, and keep rows from the same "
         "source document on one side of the split."],
        example="""
train = ["Reset my UPI PIN", "reset my upi pin ",
         "Refund status?", "Close account"]
evals = ["refund status?", "Change mobile number"]
norm = lambda s: s.strip().lower()
uniq = sorted({norm(s) for s in train})
print(len(train), len(uniq))            # 4 3
leak = [e for e in evals if norm(e) in uniq]
print(leak)                             # ['refund status?']
""",
        trap="\"More data always wins\" fails when the extra rows are duplicates or wrong: they teach the "
             "wrong thing. And an exact-text hash misses near-duplicates that differ only in case, spaces "
             "or a few words."),
    "cpt": lesson(
        "There are two different kinds of extra training: reading a lot of domain text, and practising "
        "answers. Mixing them up leads to the wrong dataset and a model that will not follow instructions.",
        ["Continued pre-training (CPT) is plain next-token prediction on raw domain text such as manuals, "
         "judgments or code. It needs no labels.",
         "SFT trains on instruction and response examples. It teaches the model how to respond, not new "
         "domain language.",
         "CPT adapts the model to a domain's vocabulary and knowledge, and it needs far more data and "
         "compute than SFT: millions to billions of tokens.",
         "CPT is worth it when the domain's language is far from what the model saw in pre-training. For "
         "a format or tone change, SFT alone is enough.",
         "CPT on raw text can wear away chat behaviour such as following instructions and stopping at the "
         "end of a turn, so the usual order is CPT first, then SFT."],
        example="""
CPT row: raw text, no labels
  "Section 138 of the Negotiable Instruments Act
   deals with dishonour of a cheque ..."
SFT row: instruction plus the ideal response
  {"instruction": "Explain Section 138 simply.",
   "response": "It covers cheque bounce cases ..."}
Usual order: base model -> CPT -> SFT
""",
        lang="text",
        trap="Expecting CPT to produce a helpful assistant. After CPT alone the model writes fluent domain "
             "text but may ignore instructions and run past the end of its turn. It still needs SFT."),
    "preference": lesson(
        "Some qualities, such as helpfulness or safety, are easier to judge by comparing two answers than "
        "by writing one perfect answer. Preference tuning trains on those comparisons.",
        ["A preference example is a prompt with two answers: the better one is called chosen and the worse "
         "one rejected.",
         "RLHF (reinforcement learning from human feedback) first trains a reward model that gives a "
         "(prompt, response) pair one score, then uses RL to push the LLM towards high scores.",
         "DPO (direct preference optimisation) skips the reward model and the RL loop. It trains directly "
         "on the pairs with a simple loss, which is simpler and more stable.",
         "DPO compares the model being trained with a frozen copy of the starting model, called the "
         "reference. This anchor stops the model drifting far from where it began.",
         "The DPO loss is `-log(sigmoid(beta * gap))`, where the gap is how much more the model now "
         "favours chosen over rejected than the reference does. At the start the gap is 0 and the loss "
         "is ln 2."],
        example="""
import math
beta = 0.1
def dpo(pc, pr, rc, rr):
    # log-probs of chosen and rejected answers:
    # pc, pr from the model; rc, rr from the reference
    gap = (pc - rc) - (pr - rr)
    return -math.log(1 / (1 + math.exp(-beta * gap)))
print(round(dpo(-10, -12, -10, -12), 3))  # 0.693 at start
print(round(dpo(-8, -15, -10, -12), 3))   # 0.474 gap = 5
""",
        trap="DPO only sees the gap between the two answers. The loss can fall while the chosen answer "
             "itself becomes less likely, as long as the rejected one falls faster. Check real outputs, "
             "not only the loss."),
    "hyperparams": lesson(
        "A few numbers decide whether a fine-tune learns, stalls or blows up. You should be able to work "
        "out the effective batch size and the step count before you start a run.",
        ["One epoch is one full pass over the training set. One step is one optimizer update, made from "
         "one effective batch of examples.",
         "Gradient accumulation adds up the gradients of several small batches before one optimizer step. "
         "It gives a large batch's update on a small GPU.",
         "Effective batch size = per-device batch * accumulation steps * number of GPUs. Steps per epoch = "
         "examples / effective batch, rounded up.",
         "1 to 3 epochs is the usual range for SFT. Beyond that the model tends to memorise its training "
         "answers, so choose the count from the eval curve.",
         "LoRA uses a much higher learning rate (about 1e-4 to 2e-4) than full fine-tuning (about 1e-5). "
         "Runs usually warm the rate up for a few steps and then decay it."],
        example="""
import math
examples, epochs = 6000, 3
per_gpu, accum, gpus = 8, 4, 1
eff = per_gpu * accum * gpus
steps = math.ceil(examples / eff) * epochs
print(eff)     # 32 examples per optimizer step
print(steps)   # 564 = 188 steps per epoch * 3
""",
        trap="Leaving accumulation or the GPU count out of the effective batch size gives wrong step "
             "counts. A warmup written as a fixed number of steps can then outlast the whole run, so the "
             "learning rate never reaches its peak."),
    "eval-forgetting": lesson(
        "A fine-tune is only better if you can show it on examples the model has not seen, and show that "
        "it did not lose what it could already do.",
        ["Hold some examples out of training as an eval set. A score on data the model trained on shows "
         "memory, not skill.",
         "Training loss almost always falls. Overfitting shows up when eval loss starts to rise while "
         "training loss keeps falling, so pick the checkpoint from the eval curve.",
         "Catastrophic forgetting means a narrow fine-tune makes the model worse at general things it "
         "used to do well.",
         "Measure before and after on two things: your task eval set and a general-ability check. "
         "Compare with the well-prompted base model too.",
         "Loss is an early warning and not the goal. A lower eval loss does not always mean a better "
         "task metric, so choose by the metric you ship on."],
        example="""
train = [1.9, 1.2, 0.8, 0.5]      # loss after each epoch
evals = [1.8, 1.4, 1.5, 1.9]      # held-out loss
best = evals.index(min(evals)) + 1
print(best)                       # 2, later is overfit
general = {"before": 0.70, "after": 0.58}
drop = general["after"] - general["before"]
print(round(drop, 2))             # -0.12, forgetting
""",
        trap="Testing only the target task. The task score climbs, everyone is happy, and the loss of "
             "general ability goes unnoticed until users hit it. Always re-run a general check."),
    "memory": lesson(
        "Before renting a GPU you should be able to estimate on paper whether the model fits. The sum is "
        "parameters times bytes per parameter, plus the extras that training adds.",
        ["Weight memory = number of parameters * bytes per parameter. fp32 takes 4 bytes, fp16 or bf16 "
         "takes 2, int8 takes 1 and 4-bit takes half a byte.",
         "So a 7B-parameter model needs about 14 GB for its weights in 16-bit and about 3.5 GB in 4-bit.",
         "Training needs far more than the weights. Full fine-tuning with Adam in mixed precision costs "
         "about 16 bytes per parameter: weights, gradients, an fp32 copy and two Adam states.",
         "With LoRA the frozen base needs no gradients or optimizer state. Only the tiny adapter pays the "
         "training cost, so the budget is roughly the base weights plus activations.",
         "Activations (the intermediate values kept for the backward pass) come on top and grow with "
         "batch size and sequence length, so every estimate is a lower bound."],
        example="""
params = 8e9
for name, b in [("fp32", 4), ("bf16", 2), ("4-bit", 0.5)]:
    print(name, params * b / 1e9)
# fp32 32.0 / bf16 16.0 / 4-bit 4.0   (GB, weights only)
full = 2 + 2 + 4 + 4 + 4   # w, grad, fp32 copy, Adam m, v
print(full, params * full / 1e9)   # 16 128.0
""",
        trap="Sizing a fine-tune from the weights alone. \"7B in 16-bit is 14 GB, so a 16 GB card will "
             "do\" ignores gradients, optimizer state and activations, which together are much larger "
             "in full fine-tuning."),
    "distill-serve": lesson(
        "After training comes serving. Two choices cut cost there: copying a big model's skill into a "
        "small one, and deciding whether an adapter is merged into the base or kept separate.",
        ["Knowledge distillation trains a smaller student model to imitate a larger teacher model's "
         "outputs, which cuts serving cost and latency for one task.",
         "For LLMs the common form is simple: let the teacher generate answers, then fine-tune the student "
         "on them.",
         "Merging an adapter folds the LoRA update into the base weights, `W + (alpha / r) * B @ A`. The "
         "result is one ordinary set of weights with the base model's latency.",
         "Kept unmerged, an adapter adds a little work per layer, but one base model in GPU memory can "
         "swap small adapters per request. That suits many tasks or customers on one base.",
         "Merge when one adapter serves a latency-critical endpoint. Keep adapters separate when many "
         "share a base."],
        example="""
import numpy as np
W = np.array([[1., 0.], [0., 1.]])
B = np.array([[1.], [2.]])       # d x r
A = np.array([[0.5, 0.5]])       # r x k
scale = 2.0                      # alpha / r
x = np.array([1., 3.])
unmerged = W @ x + scale * (B @ (A @ x))
merged = (W + scale * B @ A) @ x
print(unmerged.tolist(), merged.tolist())
# [5.0, 11.0] [5.0, 11.0]
""",
        trap="Distillation is not quantisation. Quantising keeps the same model and stores its weights in "
             "fewer bits; distilling trains a different, smaller model to behave like the big one."),
    "lora-pytorch": lesson(
        "Every PEFT setup rests on freezing parameters correctly in PyTorch. One wrong flag and you "
        "either train nothing or train the whole model without noticing.",
        ["`p.requires_grad = False` freezes a parameter: it still takes part in the forward pass, but it "
         "gets no gradient and the optimizer never updates it.",
         "`module.requires_grad_(False)` freezes every parameter of a module at once. `named_parameters()` "
         "yields (name, parameter) pairs, so you can print the names that are still trainable.",
         "`model.train()` and `model.eval()` only switch layer behaviour such as dropout. They never "
         "change `requires_grad`.",
         "A LoRA layer wraps a frozen `nn.Linear` and adds two `nn.Parameter` matrices: `A` of shape "
         "(r, in_features), small random, and `B` of shape (out_features, r), all zeros.",
         "Its forward pass returns `base(x) + (x @ A.T @ B.T) * (alpha / r)`. With `B` at zero the output "
         "equals the base output at step 0, and the trainable count is `r * (in + out)`."],
        example="""
import torch.nn as nn
m = nn.Linear(4, 2)
m.requires_grad_(False)       # freeze weight and bias
m.train()                     # does not unfreeze
print(sum(p.requires_grad for p in m.parameters()))  # 0
m.bias.requires_grad_(True)
names = [n for n, p in m.named_parameters()
         if p.requires_grad]
print(names)                  # ['bias']
""",
        trap="Setting both `A` and `B` to zeros. Each one's gradient is multiplied by the other, so both "
             "gradients stay zero and the adapter never learns. One of them must start random; LoRA "
             "uses random `A` and zero `B`."),
    "special-tokens": lesson(
        "A model that never stops talking, or that ignores a new marker token, usually has a special-token "
        "problem. These tokens are few, but training depends on them.",
        ["EOS (end-of-sequence) is a special token that marks the end of the text. Generation stops when "
         "the model produces it, or an end-of-turn token.",
         "Stopping is learned. Every training answer must end with EOS and that position must be scored, "
         "or the model runs on to the token limit and may invent the next user turn.",
         "Padding tokens fill short examples up to the batch length. They carry no meaning, so their "
         "labels are set to -100.",
         "Adding tokens to the tokenizer makes the vocabulary bigger, so the model's embedding matrix and "
         "output head must be resized to match. Otherwise the new ids point at rows that do not exist.",
         "The new rows start untrained. A LoRA on attention layers alone cannot fix them, so the "
         "embeddings and head must be trained as well, which is a large number of parameters."],
        example="""
eos = pad = 2                 # pad token reuses the EOS id
ids = [5, 6, 7, 2, 2, 2]      # answer, real EOS, 2 pads
real_len = 4
by_id = [-100 if t == pad else t for t in ids]
by_len = [t if i < real_len else -100
          for i, t in enumerate(ids)]
print(by_id)    # [5, 6, 7, -100, -100, -100]  EOS lost
print(by_len)   # [5, 6, 7, 2, -100, -100]     EOS kept
""",
        trap="Setting the pad token equal to EOS and then masking labels wherever the id is the pad id. "
             "The real EOS is masked too, so the model never learns to stop. Mask padding by position or "
             "by the attention mask."),
    "train-efficiency": lesson(
        "Three tricks make a fine-tune fit and run faster: 16-bit numbers, gradient checkpointing and less "
        "padding. Each one trades something, and you should know what.",
        ["Training in 16-bit uses 2 bytes per number instead of 4 and runs faster on modern GPUs. Mixed "
         "precision keeps a few sensitive values, such as optimizer state, in fp32.",
         "bf16 has the same huge range as fp32 with fewer digits of precision. fp16 overflows to infinity "
         "above 65,504, which turns the loss into NaN, so bf16 is the usual choice for LLMs.",
         "Gradient checkpointing stores fewer activations and recomputes them in the backward pass. It "
         "trades extra time per step for much less memory. It is unrelated to saving checkpoints to disk.",
         "Gradient accumulation saves memory only. The number of forward and backward passes stays the "
         "same, so training does not finish sooner.",
         "A batch is padded to its longest example, so one long row wastes compute on padding. Grouping "
         "by length or packing several examples into one sequence fixes that."],
        example="""
import torch
print(torch.finfo(torch.float16).max)    # 65504.0
x = torch.tensor(100000.0)
print(x.half().item())                   # inf
print(x.bfloat16().item())               # 99840.0
lengths = [50, 60, 40, 850]
slots = len(lengths) * max(lengths)
print(slots, sum(lengths))               # 3400 1000
print(round(100 * sum(lengths) / slots)) # 29 % real tokens
""",
        trap="Packing examples into one sequence with a plain causal mask lets each example attend to the "
             "unrelated ones before it, and quality drops. Packing needs a mask that keeps examples apart."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ L1
    mcq("What does fine-tuning change that prompting does not?",
        ["The model's weights",
         "The text you send to it",
         "The tokenizer's vocabulary",
         "The length of its context"], 0,
        "Which one produces a new model file?",
        "Fine-tuning keeps training an existing model on your examples, so the weights change. Prompting only changes the input.",
        topic="when-to-finetune", level=1,
        analogy="Prompting = passing different arguments; fine-tuning = recompiling the function."),
    mcq("Your support bot must always reply in a strict 3-part format and the brand's tone, across thousands of calls. A long prompt with examples works but is expensive. Which tool is designed for this?",
        ["Fine-tuning on examples in that format and tone",
         "RAG over the brand guidelines and old replies",
         "A higher temperature, so the tone sounds natural",
         "A bigger context window, to hold more examples"], 0,
        "Is this missing knowledge or a behaviour?",
        "Consistent format/tone is behaviour, which fine-tuning bakes in, letting you drop the long prompt. RAG is for knowledge the model must look up.",
        topic="when-to-finetune", level=1),
    mcq("What does PEFT (parameter-efficient fine-tuning) mean?",
        ["Training a small set of parameters while the rest stay frozen",
         "Training every parameter, but with a faster optimizer",
         "Training every parameter, but on far fewer examples",
         "Removing weak parameters first, then training the rest"], 0,
        "'Efficient' in parameters, not in data.",
        "PEFT methods (LoRA is the most common) freeze the base model and train a tiny fraction of parameters, so memory and storage drop sharply.",
        topic="full-vs-peft", level=1),
    tf("With LoRA, the original model weights stay frozen and you train small extra matrices on top.", True,
       "What does the 'adapter' attach to?",
       "LoRA leaves W untouched and learns a small update B @ A. The result is a small adapter file you can attach to the base model.",
       topic="lora", level=1,
       analogy="A patch/diff on top of a frozen binary."),
    fill("In LoRA, the small number `r` that controls the size of the adapter matrices is called the ____.", "rank",
         "Low-____ Adaptation.",
         "r is the rank of the update B @ A. Small r (8, 16) = few parameters; bigger r = more capacity.",
         topic="lora", level=1),
    mcq("In QLoRA, what is stored in 4-bit?",
        ["The weights of the frozen base model",
         "The LoRA adapters that are being trained",
         "The gradients of the LoRA adapters",
         "The optimizer states of the adapters"], 0,
        "Which part doesn't need fine-grained updates?",
        "QLoRA quantises the frozen base to 4-bit to save memory; the small LoRA adapters still train in 16-bit precision.",
        topic="qlora", level=1),
    mcq("What does one supervised fine-tuning (SFT) example usually look like?",
        ["An instruction plus the ideal response to it",
         "An unlabelled passage of text from the web",
         "An instruction plus two responses, ranked by people",
         "An instruction plus a score from 1 to 10 for its reply"], 0,
        "Show the model the right answer to a request.",
        "SFT data pairs a prompt with the target answer, e.g. {\"instruction\": \"Summarise...\", \"response\": \"...\"}, often stored as JSONL. Ranked pairs belong to preference tuning, and raw text to pre-training.",
        topic="sft-data", level=1,
        diagram='{"instruction": "Classify the ticket: \'App crashes on login\'", "response": "bug"}\n'
             '{"instruction": "Classify the ticket: \'Please add dark mode\'", "response": "feature"}'),
    out('rows = ["reset password", "Reset password ", "refund policy", "reset password"]\n'
        'clean = {r.strip().lower() for r in rows}\nprint(len(rows), len(clean))',
        ["4 2", "4 3", "4 4", "2 4"], 0,
        "strip() removes spaces, lower() fixes case.",
        "After normalising, three rows are the same example, so 4 rows hold only 2 unique ones. Duplicates make the model over-learn those cases.",
        topic="data-quality", level=1),
    mcq("What does a preference-tuning example look like?",
        ["A prompt with two answers, one marked as the better one",
         "A prompt with one ideal answer written by an expert",
         "A long passage of raw text, with no prompt in it at all",
         "A prompt with a list of the words an answer must avoid"], 0,
        "What can people give you when judging an answer is easier than writing one?",
        "Preference data (for RLHF or DPO) teaches the model which of two answers people prefer, e.g. more helpful or safer.",
        topic="preference", level=1),
    mcq("In training, what is one \"epoch\"?",
        ["One pass over the whole training set",
         "One update of the weights by the optimizer",
         "One batch sent through the model",
         "One check of the model on held-out data"], 0,
        "How many times has the model seen each example?",
        "3 epochs = every example was seen 3 times. Too many epochs on a small set makes the model memorise.",
        topic="hyperparams", level=1),
    mcq("Why keep some examples out of training as a held-out evaluation set?",
        ["To check the model on examples it hasn't memorised",
         "To make each epoch shorter, so that training is cheaper",
         "To have spare examples in case some turn out to be wrong",
         "To let the optimizer learn from them after the last epoch"], 0,
        "A test you've seen the answers to proves nothing.",
        "Held-out data measures generalisation. Training loss usually falls either way; eval loss and eval scores tell you if the model actually got better.",
        topic="eval-forgetting", level=1,
        analogy="Tests must not be hard-coded to the fixtures they check."),
    out('params = 7_000_000_000\nbytes_per_param = 2   # fp16\nprint(params * bytes_per_param / 1e9)',
        ["14.0", "7.0", "28.0", "3.5"], 0,
        "Multiply parameters by bytes each.",
        "7B parameters * 2 bytes = 14 GB just to hold the weights in fp16. Training needs much more.",
        question="How many GB do the weights of a 7B-parameter model take in fp16? What does this print?",
        topic="memory", level=1),
    mcq("How many bytes does one parameter take in fp16 (half precision)?",
        ["2", "4", "1", "0.5"], 0,
        "16 bits.",
        "16 bits = 2 bytes. fp32 is 4 bytes, int8 is 1 byte, 4-bit is half a byte.",
        topic="memory", level=1),
    tf("Fine-tuning a model on a narrow task can make it worse at things it used to do well.", True,
       "Training pushes weights toward the new data only.",
       "This is catastrophic forgetting. Always check general abilities after fine-tuning, not just the new task.",
       topic="eval-forgetting", level=1),
    mcq("Your fine-tune's training loss is dropping nicely. Is that enough to say the model improved?",
        ["No: the model may only be memorising, so check held-out data",
         "Yes: a lower training loss always means a better model",
         "Yes: as long as the training loss ends up below 1.0",
         "No: the loss of a language model carries no information"], 0,
        "Passing tests you wrote the answers for.",
        "Training loss measures fit to seen data. Overfitting shows up as eval loss rising while training loss falls.",
        topic="eval-forgetting", level=1),

    # ------------------------------------------------------------------ L2
    mcq("A teammate wants to fine-tune on the HR handbook so the bot \"knows\" the policies, which change every quarter. Best advice?",
        ["Use RAG for the policies, and fine-tune only for behaviour",
         "Fine-tune again each quarter, so the model stays up to date",
         "Fine-tune once, since the model will adapt to new policies",
         "Fine-tune with more epochs, so that the policies are kept"], 0,
        "What happens next quarter?",
        "Fine-tuning stores facts unreliably, can't cite them, and needs retraining on every change. RAG updates by re-indexing.",
        topic="when-to-finetune", level=2),
    mcq("Before fine-tuning, what's the cheapest experiment to run first?",
        ["Test a strong prompt with a few examples on your eval set",
         "Fine-tune the largest model you can, to see the upper limit",
         "Collect a million examples, so data is not the bottleneck",
         "Run a small LoRA first, as prompts tell you nothing useful"], 0,
        "Fine-tuning needs a baseline to beat.",
        "Prompting takes hours, not days. If a well-prompted base model already meets the bar, fine-tuning isn't worth it; if not, you now have the baseline.",
        topic="when-to-finetune", level=2),
    out('import torch.nn as nn\nbase = nn.Linear(100, 100)\nfor p in base.parameters():\n    p.requires_grad = False\n'
        'A = nn.Linear(100, 4, bias=False)\nB = nn.Linear(4, 100, bias=False)\n'
        'params = list(base.parameters()) + list(A.parameters()) + list(B.parameters())\n'
        'print(sum(p.numel() for p in params if p.requires_grad), sum(p.numel() for p in params))',
        ["800 10900", "10900 10900", "800 10800", "10100 10900"], 0,
        "The base has 100*100 weights plus 100 biases, all frozen.",
        "Trainable: A 4*100 + B 100*4 = 800. Total: 10,100 frozen + 800 = 10,900. Only parameters with requires_grad=True get updated.",
        topic="full-vs-peft", level=2),
    out('d, k, r = 4096, 4096, 8\nfull = d * k\nlora = r * (d + k)\nprint(full, lora, round(100 * lora / full, 2))',
        ["16777216 65536 0.39", "16777216 268435456 1600.0", "16777216 32768 0.2", "8192 65536 800.0"], 0,
        "A is r x k, B is d x r.",
        "LoRA trains r*(d+k) = 8*8192 = 65,536 params instead of 16.8M: 0.39% of one matrix. (r*d*k would be wrong and larger than the matrix itself.)",
        topic="lora", level=2,
        diagram="""
 W (4096 x 4096)  frozen   = 16,777,216 params
 B (4096 x 8) @ A (8 x 4096)
   = 32,768 + 32,768       =     65,536 params (train)
"""),
    out('r, alpha = 8, 16\nscale = alpha / r\nprint(scale)',
        ["2.0", "0.5", "128", "16"], 0,
        "The update is multiplied by alpha / r.",
        "LoRA scales B @ A by alpha / r. With alpha = 16 and r = 8, the update is doubled. Keep the scale when you merge, or the merged model won't match.",
        question="LoRA multiplies the adapter update by a scale. What does this print?",
        topic="lora", level=2),
    out('prompt_ids = [101, 7592, 2088, 102]\nanswer_ids = [2023, 2003, 1037, 3231, 102]\n'
        'input_ids = prompt_ids + answer_ids\nlabels = [-100] * len(prompt_ids) + answer_ids\n'
        'print(len(input_ids), sum(l != -100 for l in labels))',
        ["9 5", "9 9", "5 5", "9 4"], 0,
        "-100 marks tokens the loss ignores.",
        "The model sees all 9 tokens, but only the 5 answer tokens are scored. Masking the prompt teaches it to answer, not to parrot prompts.",
        topic="sft-data", level=2),
    out('def render(messages):\n    s = ""\n    for m in messages:\n'
        '        s += f"<|{m[\'role\']}|>\\n{m[\'content\']}<|end|>\\n"\n    return s + "<|assistant|>\\n"\n'
        'msgs = [{"role": "system", "content": "Be terse."}, {"role": "user", "content": "2+2?"}]\n'
        'text = render(msgs)\nprint(text.count("<|end|>"), text.splitlines()[-1])',
        ["2 <|assistant|>", "3 <|assistant|>", "2 2+2?<|end|>", "2 <|end|>"], 0,
        "The template ends by opening the assistant turn.",
        "A chat template turns messages into one string with special role tokens, ending with an open assistant turn for the model to complete. Train and serve with the same template.",
        topic="sft-data", level=2),
    mcq("You have 50,000 auto-scraped Q&A pairs (many duplicates, some wrong) or 2,000 carefully reviewed ones. Which is the better starting point?",
        ["The 2,000 reviewed ones, since quality matters more than count",
         "The 50,000 scraped ones, since errors cancel out in large sets",
         "Both sets mixed as they are, since duplicates do no harm",
         "Neither one, since fine-tuning needs a million examples"], 0,
        "The model learns every mistake you show it.",
        "Fine-tuning copies the data's patterns, including errors. A small clean, diverse set usually beats a large noisy one; clean the big set before using it.",
        topic="data-quality", level=2),
    mcq("Continued pre-training (CPT) vs SFT: what's the difference?",
        ["CPT trains on raw domain text; SFT trains on prompts with answers",
         "CPT trains on prompts with answers; SFT trains on raw domain text",
         "CPT trains on ranked pairs of answers; SFT trains on single answers",
         "CPT trains only the tokenizer; SFT trains only the model's weights"], 0,
        "Reading a textbook vs practising exam answers.",
        "CPT adapts the model to a domain's language and knowledge; SFT teaches it how to respond. CPT usually comes before SFT, and costs much more data and compute.",
        topic="cpt", level=2),
    mcq("RLHF vs DPO, in one line each?",
        ["RLHF trains a reward model and then uses RL; DPO trains on the pairs directly",
         "DPO trains a reward model and then uses RL; RLHF trains on the pairs directly",
         "RLHF works without any human data; DPO needs people to rank all the answers",
         "RLHF changes only the prompt; DPO changes the weights of the model itself"], 0,
        "Which one skips a whole model?",
        "DPO turns preference learning into a simple loss on pairs against a frozen reference model, which is simpler and more stable than the reward-model + RL loop.",
        topic="preference", level=2),
    out('per_device, accum, gpus = 4, 8, 2\nprint(per_device * accum * gpus)',
        ["64", "32", "14", "16"], 0,
        "Each optimizer step sums gradients from all of these.",
        "Effective batch = 4 per GPU * 8 accumulation steps * 2 GPUs = 64 examples per optimizer step.",
        question="Per-device batch 4, gradient accumulation 8, 2 GPUs. What effective batch size does this print?",
        topic="hyperparams", level=2),
    out('import math\nexamples, effective_batch, epochs = 10_000, 64, 3\n'
        'print(math.ceil(examples / effective_batch) * epochs)',
        ["471", "468", "156", "157"], 0,
        "The last partial batch still counts as a step.",
        "ceil(10000 / 64) = 157 steps per epoch, times 3 = 471 optimizer steps. Needed to set warmup and decay schedules.",
        topic="hyperparams", level=2),
    out('before = {"task": 0.62, "general": 0.68}\nafter = {"task": 0.91, "general": 0.55}\n'
        'for k in before:\n    print(k, round(after[k] - before[k], 2))',
        ["task 0.29\ngeneral -0.13", "task 0.29\ngeneral 0.13", "task 0.91\ngeneral 0.55", "general -0.13\ntask 0.29"], 0,
        "after minus before, per benchmark.",
        "The task improved by 29 points but general ability fell 13 points: catastrophic forgetting. That's why you always run a general regression eval.",
        topic="eval-forgetting", level=2),
    out('params = 7e9\nfor name, b in [("fp16", 2), ("int8", 1), ("4-bit", 0.5)]:\n    print(name, params * b / 1e9)',
        ["fp16 14.0\nint8 7.0\n4-bit 3.5", "fp16 7.0\nint8 3.5\n4-bit 1.75", "fp16 14.0\nint8 7.0\n4-bit 7.0", "fp16 28.0\nint8 14.0\n4-bit 7.0"], 0,
        "Halve the bytes, halve the memory.",
        "Weight memory = params * bytes/param: 14 GB, 7 GB, 3.5 GB. Quantisation is the main reason big models fit on small GPUs.",
        topic="memory", level=2),
    mcq("What is knowledge distillation?",
        ["Training a small model to imitate a larger one",
         "Storing a model's weights with fewer bits each",
         "Removing the weights that matter least to a model",
         "Averaging the weights of several trained models"], 0,
        "Teacher and student.",
        "Distillation transfers a big model's behaviour into a small one, cutting serving cost and latency for a specific task. Fewer bits is quantisation, and removing weights is pruning.",
        topic="distill-serve", level=2),
    tf("A LoRA adapter's parameter count for a d x k weight matrix is r * d * k.", False,
       "Count the entries of A (r x k) and B (d x r).",
       "It's r * (d + k): r*k for A plus d*r for B. r*d*k would be larger than the matrix it adapts.",
       topic="lora", level=2),

    # ------------------------------------------------------------------ L3
    mcq("A legal-assistant product needs answers grounded in the latest case documents and in a precise firm-specific citation style. Best design?",
        ["RAG for the case documents, fine-tuning for the style",
         "Fine-tuning for the case documents, RAG for the style",
         "Fine-tuning for both, repeated when a new case comes in",
         "RAG for both, since a retrieved style is always followed"], 0,
        "Knowledge and behaviour are separate problems.",
        "RAG and fine-tuning are complementary: RAG supplies changing facts, fine-tuning makes behaviour consistent. Many production systems use both.",
        topic="when-to-finetune", level=3),
    mcq("When is full fine-tuning (all weights) worth it over LoRA?",
        ["For a large domain shift with plenty of data and compute",
         "For a small formatting task with a few hundred examples",
         "For serving many separate tasks on one shared base model",
         "For a GPU that has too little memory to train an adapter"], 0,
        "When is a low-rank update too small?",
        "LoRA matches full fine-tuning on most instruction/format tasks. Big shifts (new languages, CPT-scale data) can need full-rank capacity and its memory cost.",
        topic="full-vs-peft", level=3),
    out('import torch\ntorch.manual_seed(0)\nW = torch.randn(6, 4)\nA = torch.randn(2, 4) * 0.01\nB = torch.zeros(6, 2)\n'
        'x = torch.randn(3, 4)\nbase = x @ W.T\nlora = x @ W.T + (x @ A.T) @ B.T * (4 / 2)\n'
        'print(torch.allclose(base, lora))',
        ["True", "False", "RuntimeError", "tensor(True)"], 0,
        "What is anything times a zero matrix?",
        "LoRA initialises B to zeros, so B @ A = 0 and the adapted model starts exactly equal to the base. Training then moves B away from zero.",
        topic="lora", level=3),
    out('import torch\ntorch.manual_seed(0)\nW = torch.randn(6, 4); A = torch.randn(2, 4); B = torch.randn(6, 2)\n'
        'scale = 16 / 2\nx = torch.randn(3, 4)\nunmerged = x @ W.T + scale * (x @ A.T) @ B.T\n'
        'W_merged = W + scale * B @ A\nprint(torch.allclose(unmerged, x @ W_merged.T, atol=1e-4), tuple(W_merged.shape))',
        ["True (6, 4)", "False (6, 4)", "True (6, 2)", "True (2, 4)"], 0,
        "Matrix multiplication distributes over addition.",
        "x W^T + s x A^T B^T = x (W + s B A)^T, so merging gives the same output with one matmul and no extra latency. Forgetting `scale` would break the equality.",
        topic="lora", level=3),
    out('import torch\ntorch.manual_seed(0)\nB = torch.randn(64, 4)\nA = torch.randn(4, 64)\n'
        'print(torch.linalg.matrix_rank(B @ A).item())',
        ["4", "64", "8", "1"], 0,
        "The product passes through a 4-dimensional bottleneck.",
        "B @ A is 64x64 but has rank at most r = 4. That's the 'low-rank' in LoRA: the update can only move the weights in r independent directions.",
        topic="lora", level=3),
    out('layers, modules, r, d = 32, 4, 16, 4096   # q, k, v, o projections, all d x d\n'
        'n = layers * modules * r * (d + d)\nprint(n, round(n * 2 / 1e6, 1))',
        ["16777216 33.6", "16777216 16.8", "524288 1.0", "2147483648 4295.0"], 0,
        "Per matrix r*(d+k), then times matrices and layers; bf16 = 2 bytes.",
        "32 layers * 4 projections * 16 * 8192 = 16.8M params, a ~34 MB bf16 adapter, versus ~14 GB for the 7B base. That's why adapters are cheap to store and swap.",
        question="LoRA r=16 on q, k, v, o in all 32 layers of a model with hidden size 4096. Params, and adapter size in MB at bf16?",
        topic="lora", level=3),
    out('base = 7e9 * 0.5                         # 4-bit frozen weights, bytes\n'
        'lora_params = 40e6\nlora = lora_params * (2 + 2 + 4 + 4 + 4)  # bf16 w+grad, fp32 master + Adam m, v\n'
        'print(round(base / 1e9, 1), round(lora / 1e9, 2))',
        ["3.5 0.64", "14.0 0.64", "3.5 0.08", "7.0 0.32"], 0,
        "The adapter pays full training cost, but on very few params.",
        "QLoRA: 3.5 GB of frozen 4-bit weights plus ~0.64 GB of adapter weights/grads/optimizer state, then activations. That's how a 7B fine-tune fits a 16 GB GPU.",
        topic="qlora", level=3),
    mcq("What problem do QLoRA's \"paged optimisers\" solve?",
        ["Short GPU memory spikes that would otherwise crash the run",
         "Slow convergence when the learning rate is set too low",
         "Loss of precision when the base is stored in 4 bits",
         "Slow loading of training data that is read from disk"], 0,
        "Think OS virtual memory.",
        "Paged optimisers use unified memory so optimizer states can spill to CPU when the GPU briefly runs out, avoiding OOM at the cost of some speed.",
        topic="qlora", level=3),
    out('import torch, torch.nn.functional as F\nlogits = torch.tensor([[2.0, 0.0], [0.0, 2.0], [5.0, 0.0]])\n'
        'labels = torch.tensor([0, 1, -100])\nprint(round(F.cross_entropy(logits, labels).item(), 4))',
        ["0.1269", "0.0846", "1.7936", "0.2538"], 0,
        "Ignored positions are left out of the average, not counted as 0.",
        "cross_entropy's default ignore_index is -100: the third row is dropped and the mean is over 2 tokens: log(1 + e^-2) = 0.1269. Dividing by 3 would give 0.0846.",
        topic="sft-data", level=3),
    mcq("You fine-tuned with a plain \"### Instruction / ### Response\" format, but serve through an API that applies the model's official chat template. Outputs become rambling and ignore the format. Why?",
        ["The model learned to answer after markers it no longer sees",
         "The learning rate was too low for it to learn any format",
         "LoRA can change what a model knows but not how it formats",
         "The official template always makes a model's answers longer"], 0,
        "The model learned a pattern of tokens, not an abstract idea.",
        "The exact template (role markers, special tokens, end-of-turn token) is part of what the model learns. Render training data with the same template you serve with.",
        topic="sft-data", level=3),
    mcq("Your eval accuracy jumps from 60% to 95% after fine-tuning. You then find many eval questions also appear (lightly reworded) in the training data. What is this?",
        ["Leakage: the score rewards memorised answers",
         "Forgetting: the model lost its older skills",
         "Underfitting: the model needs more epochs",
         "Real progress: rewording makes them new questions"], 0,
        "Did the model see the answers?",
        "Dedup across splits (including near-duplicates) before training. Leaked evals give inflated numbers that collapse in production.",
        topic="data-quality", level=3),
    mcq("When is continued pre-training (CPT) worth it before SFT?",
        ["The domain's language is far from what the model knows, and raw text is plentiful",
         "The model knows the domain well, but its answers are too long for the users",
         "There are 300 labelled examples, which are too few for supervised fine-tuning",
         "The facts change every week, so the model has to be refreshed all the time"], 0,
        "SFT teaches format; what teaches vocabulary?",
        "CPT needs a lot of unlabelled text and compute; it's justified when the base model genuinely doesn't 'speak' the domain. Otherwise SFT (+RAG) is enough.",
        topic="cpt", level=3),
    tf("At the very start of DPO training (policy identical to the reference model), the DPO loss for every pair is about 0.693 (log 2).", True,
       "Both log-ratios are 0, so the margin is 0; what is -log(sigmoid(0))?",
       "sigmoid(0) = 0.5 and -log(0.5) = log 2 = 0.693. The loss falls below that as the policy prefers chosen over rejected more than the reference does.",
       topic="preference", level=3),
    out('peak, warmup, total = 2e-4, 100, 1000\ndef lr(step):\n    if step < warmup:\n        return peak * step / warmup\n'
        '    return peak * (total - step) / (total - warmup)\nprint([round(lr(s), 6) for s in (0, 50, 100, 1000)])',
        ["[0.0, 0.0001, 0.0002, 0.0]", "[0.0002, 0.0001, 0.0, 0.0]", "[0.0, 0.0002, 0.0002, 0.0002]", "[0.0001, 0.0001, 0.0002, 0.0]"], 0,
        "Ramp up linearly, then decay linearly.",
        "Warmup avoids large early updates on fresh adapters/optimizer state; decay lets training settle. This is the common linear warmup + linear decay schedule.",
        topic="hyperparams", level=3,
        diagram="""
 lr  ^    peak
     |    /\\
     |   /   \\___
     |  /         \\___
     +------------------->  step
      0  100          1000
"""),
    mcq("You reuse a full fine-tuning recipe (lr = 1e-5) for a LoRA run. After 2 epochs the outputs barely changed. Most likely cause?",
        ["The learning rate is too low for an adapter that starts at zero",
         "The rank is too high, so each update is spread over many weights",
         "Two epochs are too many, so the adapter went back to the base",
         "The base weights are frozen, so the outputs can never change much"], 0,
        "Which part of the recipe was tuned for a different method?",
        "LoRA learning rates are typically about 10x higher than for full fine-tuning (around 1e-4 to 2e-4); at 1e-5 the zero-initialised adapters hardly move. The opposite mistake (a LoRA learning rate on full fine-tuning) tends to diverge.",
        topic="hyperparams", level=3),
    mcq("Training loss keeps falling; held-out eval loss bottoms out after epoch 2 and rises during epochs 3-5. What should you do?",
        ["Keep the checkpoint from epoch 2, where eval loss was lowest",
         "Keep the checkpoint from epoch 5, as its training loss is lowest",
         "Train for 10 more epochs, until the eval loss falls again",
         "Raise the learning rate, so that both losses fall together"], 0,
        "Which curve reflects unseen data?",
        "Rising eval loss with falling train loss is overfitting. Save checkpoints, evaluate each, and pick by eval metrics, not training loss. This is early stopping.",
        topic="eval-forgetting", level=3,
        diagram="""
 loss ^ train \\___
      |           \\_______
      | eval  \\__     ___/   <- rising = overfit
      |          \\__/
      +------------------------> epoch
          1    2    3    4    5
"""),
    out('params = 7e9\nweights, grads, master, adam_m, adam_v = 2, 2, 4, 4, 4   # bytes per param\n'
        'print(params * (weights + grads + master + adam_m + adam_v) / 1e9)',
        ["112.0", "14.0", "28.0", "56.0"], 0,
        "Add up the bytes kept per parameter.",
        "Mixed-precision Adam keeps ~16 bytes/param: fp16 weights + grads, fp32 master copy, and two fp32 Adam moments. 7B -> ~112 GB before activations: multi-GPU territory.",
        question="Memory for FULL fine-tuning of a 7B model with mixed-precision Adam, in GB (no activations)?",
        topic="memory", level=3),
    mcq("You have 30 customer-specific LoRA adapters for the same 8B base model. What's the most efficient way to serve them?",
        ["Load the base once, and apply the right adapter for each request",
         "Merge each adapter into its own copy, and run 30 full models",
         "Merge all 30 adapters into the base, and serve that one model",
         "Load the base from disk again each time the customer changes"], 0,
        "Adapters are ~tens of MB; the base is ~16 GB.",
        "Multi-LoRA serving keeps one base in GPU memory and swaps tiny adapters per request. Merging is best when you serve one adapter and want zero extra latency. Merging all 30 into one would mix the customers' behaviours. One batch can even mix requests for different adapters.",
        topic="distill-serve", level=3),
    mcq("Which LoRA target modules are the common default for a decoder LLM, and what does adding the MLP layers do?",
        ["Attention projections; adding the MLP layers costs more but often helps",
         "The embedding layer; adding the MLP layers makes the adapter smaller",
         "The LayerNorm weights; adding the MLP layers has no effect on quality",
         "The output head; adding the MLP layers means the base must be unfrozen"], 0,
        "Where are the big weight matrices?",
        "LoRA attaches to large linear layers: the classic targets are q, k, v and o, and the MLP adds gate, up and down. Targeting all linear layers is a strong default when memory allows; attention-only is cheaper.",
        topic="lora", level=3),

    # ------------------------------------------------------------------ L4
    out('L, r, h, kv = 32, 16, 4096, 1024   # grouped-query attention: k, v project to 1024\n'
        'shapes = {"q": (h, h), "k": (kv, h), "v": (kv, h), "o": (h, h)}\n'
        'per_layer = sum(r * (d_out + d_in) for d_out, d_in in shapes.values())\nprint(per_layer, L * per_layer)',
        ["425984 13631488", "524288 16777216", "425984 16777216", "327680 10485760"], 0,
        "k and v are 1024 x 4096, not 4096 x 4096.",
        "q and o: 16*(4096+4096) = 131,072 each; k and v: 16*(1024+4096) = 81,920 each. 425,984 per layer, 13.6M total. Assuming square k/v overcounts by ~23%.",
        topic="lora", level=4),
    mcq("You double LoRA rank from 16 to 32 but keep alpha = 16. Results get worse at the same learning rate. A likely explanation?",
        ["The scale alpha / r was halved, so each update is smaller",
         "The scale alpha / r was doubled, so the training diverges",
         "A higher rank always overfits, whatever the scale is set to",
         "A rank above 16 is cut to 16, so half of the adapter is lost"], 0,
        "Look at the multiplier, not just the capacity.",
        "The scale went from 16/16 = 1.0 to 16/32 = 0.5. Changing r with a fixed alpha silently changes the size of the update, so re-tune alpha or the learning rate with it. Many recipes set alpha = r or 2r; rsLoRA uses alpha / sqrt(r) to keep scales stable across ranks.",
        topic="lora", level=4),
    out('block = 64\nplain = 32 / block                        # one fp32 scale per 64 weights\n'
        'double = 8 / block + 32 / (block * 256)   # 8-bit scales, re-quantised in groups of 256\n'
        'print(plain, round(double, 3))',
        ["0.5 0.127", "0.5 0.125", "2.0 0.127", "0.125 0.5"], 0,
        "Bits of scale overhead per weight.",
        "Block-wise 4-bit quantisation stores one scale per block: 32/64 = 0.5 extra bits per weight. Double quantisation stores scales in 8-bit (plus a tiny fp32 per 256 blocks): ~0.127 bits, saving ~3 GB on a 65B model.",
        question="Extra bits per weight for quantisation scales, without and with QLoRA's double quantisation?",
        topic="qlora", level=4),
    mcq("After QLoRA training you merge the adapter directly into the 4-bit base and re-save it in 4-bit. Quality drops vs the unmerged adapter. Why, and what's the fix?",
        ["Rounding to 4 bits lost much of the small update; merge in 16-bit, then quantise",
         "The adapter was applied twice in the merge; halve its scale, then merge it again",
         "The adapter only fits the 16-bit base; train it again after the model is merged",
         "The merge unfroze the base weights; freeze them again before saving the model"], 0,
        "How many distinct values can a 4-bit weight hold?",
        "4-bit weights take only 16 levels per block, so a fine-grained update gets lost in rounding. Dequantise the base to 16-bit, merge there, quantise the merged model and evaluate it again. If you serve in 4-bit, keeping the adapter unmerged also avoids the loss.",
        topic="qlora", level=4),
    mcq("With gradient accumulation, each micro-batch's loss is the mean over its non-masked tokens, and you average those means. Micro-batch 1 has 50 answer tokens, micro-batch 2 has 2,000. What's the subtle problem?",
        ["Each token in the short micro-batch counts about 40 times as much",
         "Each token in the long micro-batch counts about 40 times as much",
         "The masked tokens are counted, which pulls both of the means down",
         "There is none, since a mean of means is equal to the overall mean"], 0,
        "Mean of means vs mean of all.",
        "Averaging per-micro-batch means breaks equivalence with a large batch when token counts differ. Sum token losses and divide by total tokens across the accumulated batch.",
        topic="sft-data", level=4),
    out('import math\nbeta = 0.1\npol_c, ref_c = -12.0, -14.0   # log p(chosen) under policy / reference\n'
        'pol_r, ref_r = -15.0, -13.0   # log p(rejected)\n'
        'margin = beta * ((pol_c - ref_c) - (pol_r - ref_r))\nloss = -math.log(1 / (1 + math.exp(-margin)))\n'
        'print(round(margin, 2), round(loss, 3))',
        ["0.4 0.513", "0.0 0.693", "0.4 0.913", "-0.4 0.913"], 0,
        "Chosen went up by 2 vs reference, rejected went down by 2.",
        "margin = 0.1 * (2 - (-2)) = 0.4; loss = -log sigmoid(0.4) = 0.513, below log 2. DPO rewards raising chosen and lowering rejected relative to the reference.",
        topic="preference", level=4),
    mcq("In DPO, what is the job of the frozen reference model and of beta?",
        ["The reference anchors the model; beta sets how strongly it is held there",
         "The reference writes the rejected answers; beta is the learning rate",
         "The reference scores each answer as a reward model; beta is the batch size",
         "The reference is a copy that is averaged in at the end; beta is its weight"], 0,
        "What stops the policy from just inflating chosen log-probs without limit?",
        "DPO's implicit reward is beta * log(policy/reference). Without the reference term the model can degenerate; beta trades preference fit against staying close to the SFT model. A small beta allows more drift from the reference, a large one less.",
        topic="preference", level=4),
    mcq("You fine-tuned a 7B model on 20k medical Q&A. Task accuracy is up, but it now fails simple maths and coding it used to handle. Which mitigation is most effective?",
        ["Mix in some general instruction data, and use gentler updates",
         "Train for more epochs on the medical data, until maths returns",
         "Raise the learning rate, so the model passes the bad region",
         "Raise the LoRA rank, so the adapter has room for the old skills"], 0,
        "Forgetting comes from only ever seeing the new distribution.",
        "Replay of general data, gentler updates (PEFT, lower lr, fewer steps) and checkpoint selection on both task and general evals limit catastrophic forgetting.",
        topic="eval-forgetting", level=4),
    mcq("You did CPT on 2B tokens of legal text, starting from an instruct (chat) model. It now writes fluent legalese but ignores instructions and doesn't stop at turn ends. Why, and the fix?",
        ["Raw text overwrote the chat behaviour; run SFT after the CPT",
         "Raw text changed the tokenizer; restore the original vocabulary",
         "The learning rate was too low; repeat the CPT with a higher one",
         "2B tokens is too few; chat behaviour returns with more legal text"], 0,
        "CPT data has no instructions or turn markers.",
        "Continued pre-training teaches the domain distribution, not chat behaviour. The usual pipeline is base -> CPT -> SFT (-> preference tuning). Merging the result with the instruct weights is another repair people use.",
        topic="cpt", level=4),
    mcq("Your SFT data was written by 5 annotators; one of them (30% of rows) writes curt, sometimes wrong answers. Fine-tuned outputs are randomly curt. What's the senior move?",
        ["Check quality per annotator, then relabel or drop the bad rows",
         "Train for more epochs, so that the good 70% of the rows wins",
         "Raise the LoRA rank, so the model can hold all five styles",
         "Leave the data alone, since a model averages out label noise"], 0,
        "The model imitates every target you give it.",
        "SFT learns the mixture of styles it sees. Label noise isn't averaged away; it becomes behaviour. Audit by source and fix the data, not the hyperparameters. A short style guide keeps new rows consistent.",
        topic="data-quality", level=4),
    mcq("Why does a 7B LoRA fine-tune with sequence length 4,096 run out of memory on a 24 GB GPU even though weights (14 GB bf16) plus adapter states (~1 GB) seem to fit?",
        ["Activations kept for the backward pass grow with sequence length",
         "LoRA keeps a second full copy of the base weights for the update",
         "The frozen weights still get gradients, which double their size",
         "bf16 weights are expanded to 32 bits as soon as training starts"], 0,
        "Weights aren't the only thing kept during training.",
        "Weight + optimizer estimates are a lower bound. Activations grow with batch size, sequence length, layers and hidden size, and (plus temporary buffers) they often dominate at long sequence lengths; checkpointing trades extra compute for memory. A smaller micro-batch with accumulation, or shorter sequences, also helps.",
        topic="memory", level=4),
    mcq("In distillation with soft targets, why soften the teacher's probabilities with a temperature T > 1?",
        ["It shows which wrong answers the teacher finds almost right",
         "It makes the teacher's top answer correct more often",
         "It makes the teacher faster, since fewer tokens are scored",
         "It turns the teacher's output into a clean one-hot label"], 0,
        "What does the student miss if it sees only the teacher's top answer?",
        "Softened distributions carry the similarity structure between classes or tokens (\"dark knowledge\"), a richer signal than the one-hot top answer. The soft loss is usually multiplied by T^2 to keep its gradients comparable. For LLMs, sequence-level distillation (training on teacher-generated outputs) is the common practical variant.",
        topic="distill-serve", level=4),
    mcq("For a latency-critical single-tenant endpoint, should you merge the LoRA adapter or serve it unmerged?",
        ["Merge it: the extra work in each layer disappears",
         "Keep it unmerged: a merge wipes out the base's skills",
         "Keep it unmerged: a merged model needs twice the memory",
         "Either one: the adapter's work is free on a modern GPU"], 0,
        "Extra matmuls per layer vs flexibility.",
        "Merged weights cost exactly the base model's latency. Unmerged adapters add small per-layer matmuls but allow hot-swapping and multi-tenant batching. A merged model has the same size and shape as the base.",
        topic="distill-serve", level=4),

    # ================================================================ round 2
    # ------------------------------------------------------------------ L1
    tf("Fine-tuning is a good way to give a model today's stock prices.", False,
       "How often do stock prices change, and how often would you retrain?",
       "Prices change every second; a fine-tune is frozen the moment training ends. Live data comes from a tool call or RAG at request time. Fine-tuning is for stable behaviour (format, tone, task skill), not for fresh facts.",
       topic="when-to-finetune", level=1,
       analogy="You don't recompile your app every time a database row changes; you query the database."),
    tf("A LoRA adapter file is usually far smaller than the full model it adapts.", True,
       "It only stores the small A and B matrices.",
       "A 7B model is ~14 GB in bf16; a typical LoRA adapter is tens of MB. That's why teams keep one base model and many small adapters, one per task or customer.",
       topic="full-vs-peft", level=1),
    fill("QLoRA stores the frozen base weights in a 4-bit data type called ____ (4-bit NormalFloat).", "NF4",
         "N for Normal, F for Float, then the bit count.",
         "NF4 places its 16 levels where normally distributed weights actually fall, so it loses less accuracy than plain 4-bit integers.",
         topic="qlora", level=1),
    fill("PyTorch's CrossEntropyLoss skips any label equal to its default ignore_index, which is ____.", "-100",
         "A negative number no real token id can have.",
         "Set prompt and padding positions to -100 and the loss ignores them. That's how SFT trains only on the answer tokens.",
         topic="sft-data", level=1),
    tf("If the same example sits in both the training set and the eval set, the eval score is still a fair measure of the model.", False,
       "Can you test someone with the exact question they practised?",
       "The model may just recall the answer, so the score is inflated. Remove duplicates across splits before you train. In production the score drops and nobody knows why.",
       topic="data-quality", level=1,
       analogy="A unit test that checks the fixture it was copied from always passes."),
    fill("Adding up the gradients of several small batches before one optimizer step is called gradient ____.", "accumulation",
         "It lets a small GPU act like it has a big batch.",
         "With accumulation 8 and batch 4, the optimizer steps once per 32 examples. You save memory, but you don't save time.",
         topic="hyperparams", level=1),
    mcq("In PyTorch, what does `p.requires_grad = False` do to a parameter?",
        ["Freezes it, so the optimizer never changes it",
         "Removes it, so the forward pass skips it",
         "Sets it to zero, so it adds nothing to the output",
         "Hides it, so it is left out of the saved model"], 0,
        "'grad' = gradient.",
        "Frozen parameters still take part in the forward pass. They just get no gradient and no update. PEFT methods freeze the base this way and train only the new parameters.",
        topic="lora-pytorch", level=1,
        analogy="Like marking a config file read-only: the app still reads it, but nothing can write to it."),
    mcq("What is the EOS (end-of-sequence) token for?",
        ["It marks where a text ends, so the model learns to stop",
         "It marks where a prompt starts, so the model can find it",
         "It separates the words, so the model can count them",
         "It replaces rare words, so the vocabulary stays small"], 0,
        "E-O-S.",
        "Generation stops when the model emits EOS (or an end-of-turn token). If training answers lack it, the fine-tuned model doesn't know when to stop and rambles.",
        topic="special-tokens", level=1),
    fill("A 1B-parameter model in fp32 (4 bytes per parameter) needs about ____ GB just for its weights.", "4",
         "1e9 parameters x 4 bytes.",
         "1e9 * 4 bytes = 4 GB. In bf16 it would be 2 GB and in 4-bit 0.5 GB. Training needs several times more than the weights alone.",
         topic="memory", level=1),
    mcq("Why do most LLM fine-tunes train in bf16 (16-bit) instead of fp32?",
        ["It halves the memory per value, and GPUs run it faster",
         "It is more precise, so the loss reaches a lower value",
         "It makes backpropagation possible, which fp32 does not",
         "It removes the optimizer states, so only weights remain"], 0,
        "How many bytes does each value take?",
        "16-bit uses 2 bytes instead of 4 and runs on the GPU's fast tensor cores. Mixed precision keeps a few sensitive things (like optimizer states) in fp32 for stability.",
        topic="train-efficiency", level=1),
    fill("In a DPO preference pair, the better answer is called 'chosen' and the worse one is called ____.", "rejected",
         "The opposite of chosen.",
         "Each row is (prompt, chosen, rejected). DPO raises the chosen answer's probability relative to the rejected one.",
         topic="preference", level=1),

    # ------------------------------------------------------------------ L2
    out('import torch, torch.nn as nn\ntorch.manual_seed(0)\nclass LoRALinear(nn.Module):\n'
        '    def __init__(self, base, r=4, alpha=8):\n        super().__init__()\n'
        '        self.base, self.scale = base.requires_grad_(False), alpha / r\n'
        '        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.01)\n'
        '        self.B = nn.Parameter(torch.zeros(base.out_features, r))\n'
        '    def forward(self, x):\n        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scale\n'
        'layer, x = LoRALinear(nn.Linear(64, 32)), torch.randn(2, 64)\n'
        'print(sum(p.numel() for p in layer.parameters() if p.requires_grad), torch.equal(layer(x), layer.base(x)))',
        ["384 True", "384 False", "2464 True", "2080 True"], 0,
        "A is 4 x 64, B is 32 x 4. What is anything times a zero matrix?",
        "Trainable = 4*64 + 32*4 = 384 (the 2,080 base weights and biases are frozen). B starts at zero, so the layer's output is exactly the base output at step 0. 2,464 would wrongly count the frozen base.",
        topic="lora-pytorch", level=2,
        diagram="""
 x --> base W (frozen) ----------------+--> y
  |                                    |
  +--> A (4x64) --> B (32x4) --> *2 ---+
       random       zeros       alpha/r
"""),
    out('import torch.nn as nn\nm = nn.Sequential(nn.Linear(4, 4), nn.ReLU(), nn.Linear(4, 2))\n'
        'm.requires_grad_(False)\nm[2].bias.requires_grad_(True)\n'
        'print([n for n, p in m.named_parameters() if p.requires_grad])',
        ["['2.bias']", "['bias']", "['1.bias']", "[]"], 0,
        "Sequential names parameters by index; ReLU has none.",
        "named_parameters gives 'index.name'. Only the last Linear's bias is trainable. Printing trainable names is the first sanity check of any PEFT setup, before you burn GPU hours.",
        topic="lora-pytorch", level=2),
    tf("Calling `model.train()` turns gradients back on for parameters you froze with `requires_grad_(False)`.", False,
       "train() vs requires_grad: two different switches.",
       "train() / eval() only switch layer behaviour like dropout. Freezing is per parameter and stays until you change requires_grad. Mixing these two up is a classic bug.",
       topic="lora-pytorch", level=2),
    mcq("Why must every SFT answer end with the EOS (or end-of-turn) token?",
        ["Without it the model never learns to stop after the answer",
         "Without it the tokenizer cannot encode the answer at all",
         "Without it the model cannot tell where the prompt begins",
         "Without it the loss is computed on the prompt as well"], 0,
        "What signal ends generation?",
        "Stopping is learned behaviour too. If EOS is missing from the targets (or masked out), outputs run on until max_tokens, often inventing another 'User:' turn.",
        topic="special-tokens", level=2),
    tf("After adding new special tokens to the tokenizer, you must resize the model's token embedding matrix (and the output head) to the new vocabulary size.", True,
       "The new token ids are larger than the old vocabulary.",
       "The new ids index rows that don't exist yet, so the embedding lookup fails with an index error until you resize. The new rows also start untrained.",
       topic="special-tokens", level=2),
    mcq("What does gradient checkpointing trade?",
        ["More compute for less activation memory",
         "More memory for less compute in each step",
         "Lower accuracy for a faster backward pass",
         "More disk space for less optimizer memory"], 0,
        "It's not about saving model files.",
        "It saves only some activations and recomputes the rest during the backward pass. That usually costs about 20-30% more time per step but can cut activation memory several-fold, and it's often what makes long sequences fit. Don't confuse it with saving checkpoints to disk.",
        topic="train-efficiency", level=2,
        analogy="Like caching only every 10th page and recomputing the rest on demand: less RAM, more CPU."),
    tf("Gradient accumulation makes training finish faster.", False,
       "It still processes every micro-batch one after another.",
       "Accumulation copies a big batch's update using less memory; the number of forward/backward passes stays the same. It usually runs a bit slower than a real big batch.",
       topic="train-efficiency", level=2),
    out('for b in (7, 13, 70):\n    print(b, b * 0.5, b * 2)',
        ["7 3.5 14\n13 6.5 26\n70 35.0 140", "7 3.5 14.0\n13 6.5 26.0\n70 35.0 140.0", "7 14 3.5\n13 26 6.5\n70 140 35.0", "7 1.75 14\n13 3.25 26\n70 17.5 140"], 0,
        "int * 0.5 is a float; int * 2 stays an int.",
        "Billions of params x 0.5 bytes (4-bit) vs x 2 bytes (bf16): a 70B base takes 35 GB in 4-bit vs 140 GB in bf16. That's why QLoRA can fine-tune 70B on a single 48-80 GB GPU.",
        question="Weight size in GB at 4-bit vs bf16 for 7B, 13B and 70B models. What does this print?",
        topic="qlora", level=2),
    mcq("For a typical SFT run on a few thousand examples, how many epochs is a sensible default?",
        ["About 1 to 3, checked against the eval loss",
         "About 50 to 100, until the training loss is near zero",
         "Exactly 1, since a second pass always overfits",
         "As many as fit in the time and GPU budget you have"], 0,
        "Watch what eval loss does after the first few passes.",
        "Instruction tuning learns format fast. Past ~3 epochs, eval loss usually rises and outputs start copying training answers word for word. Choose the epoch count from the eval curve.",
        topic="hyperparams", level=2),
    fill("In LoRA, the hyperparameter that sets the update's scale, used as alpha / r, is called ____.", "alpha",
         "A Greek letter, often set to r or 2r.",
         "The adapter output is multiplied by alpha / r. Keep this scale when you merge, and remember it changes if you change r but keep alpha fixed.",
         topic="lora", level=2),
    tf("Once fine-tuning has baked in the format, you can often drop a long few-shot prompt, which cuts per-request token cost and latency.", True,
       "What were the few-shot examples doing?",
       "The examples showed the model a behaviour that the weights now hold. At millions of calls, 1,500 fewer prompt tokens per call is real money, and it's a common business case for fine-tuning.",
       topic="when-to-finetune", level=2),
    tf("Hashing each example's exact text finds all duplicates in a scraped dataset.", False,
       "'Reset my password' vs 'reset my password please'.",
       "Exact hashes miss near-duplicates (case, spaces, small rewordings, templated text). Normalise first, then use fuzzy methods like MinHash on n-grams to catch near-copies.",
       topic="data-quality", level=2),
    mcq("In RLHF, what does the reward model output for a (prompt, response) pair?",
        ["One number that says how good the response is",
         "A better version of the response, ready to train on",
         "A probability for each token in the vocabulary",
         "A short text that explains what is wrong with it"], 0,
        "What does RL need from it to know which way to improve?",
        "The reward model is usually the LLM with its vocabulary head replaced by a scalar head. It's trained on preference pairs so that chosen scores above rejected; then RL maximises that score.",
        topic="preference", level=2),
    tf("A lower eval loss always means better accuracy on your task metric.", False,
       "Loss scores every token's probability; your metric may only check the final label.",
       "Loss and task metrics often move together but can disagree, e.g. a model becomes overconfident on a few wrong tokens. Choose checkpoints by the metric you ship on, and use loss as the early-warning signal.",
       topic="eval-forgetting", level=2),
    fill("Folding the LoRA update into the base weights (W + alpha/r * B @ A) so inference needs no extra matmuls is called ____ the adapter.", "merging",
         "Like git: bring the branch into main.",
         "After merging you ship one ordinary set of weights with base-model latency. You lose the ability to hot-swap that adapter.",
         topic="distill-serve", level=2,
         analogy="Merging a feature branch into main: no more separate diff to apply."),
    tf("Continued pre-training needs labelled instruction/response pairs.", False,
       "What's the training objective of pre-training?",
       "CPT is plain next-token prediction on raw domain text (manuals, papers, code). No labels needed, but you need a lot of it, typically millions to billions of tokens.",
       topic="cpt", level=2),
    mcq("You want to LoRA-fine-tune a 7B model in bf16 with short sequences. Roughly what does the memory budget look like?",
        ["About 14 GB of weights, under 1 GB for the adapter, plus activations",
         "About 28 GB of weights, as LoRA keeps a second copy, plus activations",
         "About 112 GB in total, as each of the weights has gradients and states",
         "About 3.5 GB in total, as LoRA stores the base weights in 4 bits"], 0,
        "Frozen weights cost only their own bytes.",
        "The base needs no gradients or optimizer state, so only the tiny adapter pays the ~16 bytes/param. Activations come on top, and at long sequence lengths they decide whether it fits. A 24 GB GPU usually works.",
        topic="memory", level=2,
        diagram="""
 7B LoRA, bf16         GB
 frozen weights     ~14.0   ################
 adapter + Adam      ~0.5   #
 activations        2-8+    ####...  (grows with seq len)
"""),

    # ------------------------------------------------------------------ L3
    out('import torch\ntorch.manual_seed(0)\ninput_ids = torch.tensor([[11, 12, 13, 21, 22, 2]])  # 3 prompt, 2 answer, EOS\n'
        'labels = input_ids.clone()\nlabels[:, :3] = -100\nlogits = torch.randn(1, 6, 50)\n'
        'shift_logits, shift_labels = logits[:, :-1], labels[:, 1:]\n'
        'print(tuple(shift_logits.shape), (shift_labels != -100).sum().item())',
        ["(1, 5, 50) 3", "(1, 6, 50) 3", "(1, 5, 50) 2", "(1, 5, 50) 5"], 0,
        "Position i predicts token i+1, so drop one from each end.",
        "Causal LMs score logits[t] against token t+1. After the shift there are 5 predictions; the 3 unmasked targets are the 2 answer tokens and the EOS. Scoring EOS is what teaches the model to stop.",
        topic="sft-data", level=3,
        diagram="""
 tokens : P1  P2  P3  A1  A2  EOS
 logits : t0  t1  t2  t3  t4  (t5 unused)
 target : P2  P3  A1  A2  EOS
 scored :  -   -   Y   Y   Y    -> 3 tokens
"""),
    mcq("You set pad_token = eos_token (the base model had no pad token), then mask labels with `labels[input_ids == pad_id] = -100`. After training the model never stops generating. Why?",
        ["The real EOS shares the padding's id, so it was masked as well",
         "The pad token must have the id 0, so the mask did nothing here",
         "The value -100 makes the model avoid a token, so it avoids EOS",
         "The EOS is added only at generation time, so it is never learned"], 0,
        "Which tokens share pad_id?",
        "Mask padding by the attention mask or by position (everything after the real length), not by token id. Or add a dedicated pad token. Check that each example's final EOS label is not -100. A label of -100 means 'ignore this position in the loss', not 'avoid this token'.",
        topic="special-tokens", level=3),
    out('hidden = 4096\nfor vocab in (32_000, 128_256):\n    print(vocab, round(2 * vocab * hidden / 1e9, 2))   # input embeddings + untied output head',
        ["32000 0.26\n128256 1.05", "32000 0.13\n128256 0.53", "32000 0.26\n128256 0.53", "32000 262.14\n128256 1050.67"], 0,
        "Two matrices of vocab x hidden.",
        "Embedding + LM head = 2 * V * h params: 0.26B for 32k, 1.05B for 128k vocab. If you must train them (new tokens), the 'small' adapter turns into gigabytes of weights and optimizer state.",
        question="Billions of parameters in the input embeddings plus an untied output head, for two vocabulary sizes?",
        topic="special-tokens", level=3),
    mcq("What is sequence packing in SFT, and why use it?",
        ["Joining short examples into full sequences, to waste less on padding",
         "Cutting long examples into short ones, so that no text is truncated",
         "Sorting examples by length, so that each batch needs little padding",
         "Compressing examples on disk, so that they load faster in training"], 0,
        "Think about a batch of 100-token examples padded to 2,048.",
        "With mixed lengths, most of a padded batch is padding. Packing fills each sequence with real tokens and can speed SFT up several times, as long as examples can't attend to each other. Sorting by length is a different trick, called length grouping.",
        topic="train-efficiency", level=3,
        analogy="Like packing several small parcels into one truck instead of sending a half-empty truck for each."),
    out('lengths = [100, 2000, 150, 120]\npadded = len(lengths) * max(lengths)\nprint(padded, round(100 * sum(lengths) / padded, 1))',
        ["8000 29.6", "8000 70.4", "2370 100.0", "8000 25.0"], 0,
        "Every row is padded up to the longest one.",
        "4 rows x 2,000 = 8,000 token slots but only 2,370 real tokens: 29.6% useful, ~70% of compute wasted. Fix: group by length, pack, or cap max length. One long outlier ruins the whole batch.",
        question="A batch padded to its longest example: total token slots and % that are real tokens?",
        topic="train-efficiency", level=3),
    mcq("Why is bf16 usually preferred to fp16 for LLM training?",
        ["It has a much wider range, so values rarely overflow or underflow",
         "It has more precision, so small differences are kept more exactly",
         "It takes less memory, so a larger batch fits on the same GPU",
         "It is computed exactly like fp32, so the results are identical"], 0,
        "Range vs precision: 8 exponent bits vs 5.",
        "Both take 16 bits. bf16 keeps fp32's exponent range and gives up mantissa bits (precision) for it. fp16 is more precise but tops out at 65,504, so activations or losses can become inf and training needs dynamic loss scaling. That's why some runs blow up with NaN loss in fp16 but not in bf16.",
        topic="train-efficiency", level=3),
    out('import torch\nx = torch.tensor(70000.0)\nprint(x.half().item(), x.bfloat16().item())',
        ["inf 70144.0", "70000.0 70000.0", "inf inf", "70000.0 70144.0"], 0,
        "fp16's largest finite value is 65,504.",
        "70,000 overflows fp16 to inf. bf16 can hold it but rounds to 70,144 (only 8 bits of mantissa). One inf in an activation turns the loss into NaN, which is a classic fp16 training failure.",
        topic="train-efficiency", level=3),
    tf("With LoRA, the frozen base weights need no gradient or optimizer-state memory, but activations through the base layers must still be stored for backprop.", True,
       "The gradient for A and B flows back through the frozen layers.",
       "Backprop still has to pass through every frozen layer to reach adapters in earlier layers, so activations are kept. That's why LoRA saves weight/optimizer memory but not activation memory, and why gradient checkpointing still matters.",
       topic="memory", level=3),
    out('params = 7e9\nw, g, master, m, v = 2, 2, 4, 1, 1   # 8-bit Adam moments\nprint(params * (w + g + master + m + v) / 1e9)',
        ["70.0", "112.0", "56.0", "28.0"], 0,
        "Only the two Adam moments shrink to 1 byte each.",
        "8-bit Adam stores m and v in 1 byte each: 2+2+4+1+1 = 10 bytes/param = 70 GB vs 112 GB. Helpful, but full fine-tuning a 7B still needs multiple GPUs or sharding.",
        question="Full fine-tuning of 7B with an 8-bit Adam optimizer (fp32 master copy kept): GB before activations?",
        topic="memory", level=3),
    out('layers, kv_heads, head_dim, seq, nbytes = 32, 8, 128, 4096, 2\nper_seq = 2 * layers * kv_heads * head_dim * seq * nbytes   # K and V\nprint(per_seq / 2**30)',
        ["0.5", "2.0", "0.25", "1.0"], 0,
        "2 (K and V) x layers x kv heads x head dim x tokens x bytes.",
        "0.5 GiB of KV cache per 4k-token sequence with 8 KV heads (grouped-query attention). With 32 full heads it would be 2 GiB. When you size the GPU to serve your fine-tune, KV cache x batch often beats the weights.",
        question="KV cache for ONE 4,096-token sequence in bf16, in GiB?",
        topic="memory", level=3),
    mcq("You move a run from 1 GPU to 4 GPUs and keep the same per-device batch and accumulation steps. What changes?",
        ["The effective batch is 4x larger, with 4x fewer steps per epoch",
         "The effective batch is the same, and each step is 4x faster",
         "The effective batch is 4x smaller, with 4x more steps per epoch",
         "The updates are identical, and only the memory per GPU changes"], 0,
        "Effective batch = per-device x accumulation x GPUs.",
        "Same data, bigger optimizer steps, fewer of them. A 500-step warmup that fit in a 1-GPU run can now take up a large share of the run. To keep the recipe, divide accumulation by 4 instead. The learning rate may need re-tuning too.",
        topic="hyperparams", level=3),
    out('import math\nexamples, per_device, accum, epochs, warmup = 12_800, 4, 4, 2, 500\nfor gpus in (1, 8):\n'
        '    steps = math.ceil(examples / (per_device * accum * gpus)) * epochs\n'
        '    print(gpus, steps, min(1.0, steps / warmup))',
        ["1 1600 1.0\n8 200 0.4", "1 1600 1.0\n8 1600 1.0", "1 800 1.0\n8 100 0.2", "1 1600 3.2\n8 200 0.4"], 0,
        "The last column is the fraction of peak lr reached by the end of training.",
        "On 8 GPUs there are only 200 steps, so a 500-step linear warmup ends at 40% of peak lr and never decays. Use a warmup ratio (e.g. 3-5% of total steps) instead of a fixed step count.",
        topic="hyperparams", level=3),
    out('import math\npeak, total = 2e-4, 1000\nlr = lambda s: peak * 0.5 * (1 + math.cos(math.pi * s / total))\n'
        'print([round(lr(s), 6) for s in (0, 500, 1000)])',
        ["[0.0002, 0.0001, 0.0]", "[0.0002, 0.0, 0.0002]", "[0.0, 0.0001, 0.0002]", "[0.0002, 0.000141, 0.0]"], 0,
        "cos(0) = 1, cos(pi/2) = 0, cos(pi) = -1.",
        "Cosine decay falls slowly at the start, fastest in the middle (exactly half of peak at the midpoint) and flattens near zero. With warmup it's the most common LLM fine-tuning schedule.",
        topic="hyperparams", level=3,
        diagram="""
 lr ^ ___
    |    ``--.
    |         `.        cosine: half of peak at midpoint
    |           `--.___
    +--------------------> step
    0        500     1000
"""),
    mcq("Checkpoint 3 has the lowest eval loss, but checkpoint 5 scores best on your task's exact-match eval. Which do you ship?",
        ["Checkpoint 5, if it also holds up on general benchmarks",
         "Checkpoint 3, since eval loss is what users notice",
         "Checkpoint 4, since it is a compromise between the two",
         "Neither, since the two measures should always agree"], 0,
        "What does the product actually need?",
        "Loss rewards calibrated token probabilities; exact match rewards the right final answer. They can diverge, especially as the model grows more confident. Decide on the shipped metric plus a regression suite.",
        topic="eval-forgetting", level=3),
    tf("You can compare two fine-tunes by eval loss even if they use different base models with different tokenizers.", False,
       "Loss is per token; are the tokens the same?",
       "Per-token loss depends on how text is split: a tokenizer with longer tokens has fewer, harder predictions. Compare across tokenizers with task metrics or bits-per-byte/character, not raw token loss.",
       topic="eval-forgetting", level=3),
    out('import torch, torch.nn.functional as F\nr_chosen = torch.tensor([2.0, 0.5])\nr_rejected = torch.tensor([0.5, 2.0])\n'
        'loss = -F.logsigmoid(r_chosen - r_rejected)\nprint([round(v, 4) for v in loss.tolist()])',
        ["[0.2014, 1.7014]", "[1.7014, 0.2014]", "[0.2014, 0.2014]", "[1.5, -1.5]"], 0,
        "-log sigmoid(margin): small when chosen scores higher.",
        "A reward model is trained with this pairwise (Bradley-Terry) loss. Pair 1 is ranked correctly (loss 0.20); pair 2 is ranked backwards, costing 1.70. Only the score difference matters, not the absolute scale.",
        question="Reward-model pairwise loss for two preference pairs. What does this print?",
        topic="preference", level=3),
    mcq("After RLHF, answers got longer and wordier but not more helpful. A likely cause?",
        ["The reward model favours long answers, and the policy exploits it",
         "The KL penalty was too strong, and the policy could not improve",
         "The policy was trained on too few prompts, and it forgot to stop",
         "The SFT model was too good, and there was nothing left to learn"], 0,
        "The policy maximises the reward model, not true quality.",
        "This is reward hacking: raters tended to like longer answers, the reward model learned that, and any flaw in it gets optimised hard. Fixes: length-controlled evals, reward penalties for length, a KL penalty to the reference, and better-balanced preference data.",
        topic="preference", level=3,
        analogy="Like rewarding developers by lines of code: you get more lines, not better software."),
    mcq("Why is DPO usually run on top of an SFT model, with that SFT model as the reference?",
        ["Then the chosen answers are already plausible to the model",
         "Then no preference data is needed, only the SFT examples",
         "Then the reference can write the rejected answers by itself",
         "Then beta can be zero, since the model has nothing to drift from"], 0,
        "What does DPO measure each log-prob relative to?",
        "DPO's loss is relative to the reference's log-probs. Starting from a base model that can't follow instructions makes chosen answers very unlikely and training unstable. The standard pipeline is SFT -> DPO. The reference then holds the model near that good starting behaviour.",
        topic="preference", level=3),
    out('import torch, torch.nn.functional as F\npol_c, ref_c = torch.tensor(-11.0), torch.tensor(-12.0)\n'
        'pol_r, ref_r = torch.tensor(-13.0), torch.tensor(-12.0)\nfor beta in (0.1, 0.5):\n'
        '    margin = beta * ((pol_c - ref_c) - (pol_r - ref_r))\n    print(beta, round(-F.logsigmoid(margin).item(), 3))',
        ["0.1 0.598\n0.5 0.313", "0.1 0.313\n0.5 0.598", "0.1 0.693\n0.5 0.693", "0.1 0.513\n0.5 0.127"], 0,
        "Log-ratio gap = 1 - (-1) = 2; multiply by beta.",
        "Same log-probs, but a larger beta makes the margin 1.0 instead of 0.2, so the loss is already lower. Beta sets how strongly each nat of drift from the reference counts. Tune it per dataset, don't copy it blindly.",
        topic="preference", level=3),
    mcq("What makes NF4 better than plain 4-bit integers for LLM weights?",
        ["Its levels follow a bell curve, as the weights roughly do",
         "Its levels are evenly spaced, so that no weight is favoured",
         "It keeps a fifth bit for the sign, so the range is doubled",
         "It needs no scale per block, so that more memory is saved"], 0,
        "Think of a histogram of the weights.",
        "Pretrained weights cluster near zero. NF4 puts its 16 levels at quantiles of a normal distribution, so each level is used about equally, while evenly spaced int4 levels waste resolution on rare large values. After per-block scaling it loses less quality at the same 4 bits.",
        topic="qlora", level=3,
        diagram="""
 weights:        .:|||||:.        (bell curve)
 int4 levels: |  |  |  |  |  |  |  (evenly spaced)
 NF4 levels:    | | ||||| | |      (dense near 0)
"""),
    tf("In QLoRA, the forward and backward matmuls run in 4-bit arithmetic.", False,
       "4-bit is the storage format. What is the compute dtype?",
       "Each 4-bit block is dequantised to bf16 on the fly and the matmul runs in bf16. So QLoRA saves memory but is usually slower per step than bf16 LoRA, because of the extra dequantisation work.",
       topic="qlora", level=3),
    out('import torch.nn as nn\nmodel = nn.Sequential(nn.Embedding(1000, 64), nn.Linear(64, 64), nn.Linear(64, 1000))\n'
        'for p in model.parameters():\n    p.requires_grad = False\nfor p in model[2].parameters():\n    p.requires_grad = True\n'
        'train = sum(p.numel() for p in model.parameters() if p.requires_grad)\ntotal = sum(p.numel() for p in model.parameters())\n'
        'print(train, total, round(100 * train / total, 1))',
        ["65000 133160 48.8", "64000 133160 48.1", "65000 69160 94.0", "4160 133160 3.1"], 0,
        "The last layer is 64 x 1000 weights plus 1000 biases.",
        "Training just the output head is still 49% of this toy model: a vocab-sized head is huge. 'Freeze everything but the top' is a cheap baseline, but it's not automatically parameter-efficient; LoRA on inner layers usually trains far less.",
        topic="full-vs-peft", level=3),
    out('requests = 1_000_000\nlong_prompt, short_prompt, out_tok = 2_000, 200, 150\nprice_base, price_tuned = 0.5, 1.0   # $ per 1M tokens\n'
        'cost = lambda p, price: requests * (p + out_tok) * price / 1e6\nprint(cost(long_prompt, price_base), cost(short_prompt, price_tuned))',
        ["1075.0 350.0", "1000.0 200.0", "1075.0 175.0", "2150.0 350.0"], 0,
        "Tokens per request x requests x price per token.",
        "Even at twice the per-token price, the fine-tuned model with a short prompt costs $350 vs $1,075 per million calls. Add training cost and re-training upkeep to find the break-even volume. That's the business-case maths interviewers want.",
        question="Monthly cost: base model with a 2,000-token few-shot prompt vs a fine-tuned model with a 200-token prompt?",
        topic="when-to-finetune", level=3),

    # ------------------------------------------------------------------ L4 (round 2)
    out('import torch\ntorch.manual_seed(0)\nW = torch.randn(8, 16)                        # frozen base\n'
        'A = (torch.randn(4, 16) * 0.01).requires_grad_()\nB = torch.zeros(8, 4, requires_grad=True)\n'
        'x, y = torch.randn(5, 16), torch.randn(5, 8)\npred = x @ W.T + x @ A.T @ B.T\n'
        '((pred - y) ** 2).mean().backward()\nprint(A.grad.abs().sum().item() == 0, B.grad.abs().sum().item() == 0)',
        ["True False", "False True", "False False", "True True"], 0,
        "dL/dA is multiplied by B; dL/dB is multiplied by A x.",
        "At step 0, A's gradient is exactly zero because it flows through B = 0, while B gets a real gradient from A x. After one step B is non-zero and A starts learning. If A were zero too, both gradients would stay zero forever.",
        topic="lora-pytorch", level=4),
    mcq("A teammate 'simplifies' your LoRA layer by initialising BOTH A and B to zeros. What happens in training?",
        ["Nothing is learned: each matrix's gradient is zero while the other is zero",
         "It learns more slowly at first, then it catches up with the usual start",
         "It diverges within a few steps, because the scale alpha / r is undefined",
         "It learns as usual, because this is how LoRA layers normally start out"], 0,
        "Write out both gradients.",
        "One of the two must start non-zero, or no gradient can flow. LoRA uses random A and zero B: the output is unchanged at start, but B can still learn. It's the same reason you never zero-init all layers of an MLP.",
        topic="lora-pytorch", level=4),
    out('import torch, torch.nn.functional as F\ntorch.manual_seed(0)\nlogits = torch.randn(4, 10)\n'
        'labels = torch.full((4,), -100)   # whole answer truncated away\nprint(F.cross_entropy(logits, labels).item())',
        ["nan", "0.0", "2.3026", "RuntimeError"], 0,
        "The mean over zero tokens is 0 / 0.",
        "If max_length truncation cuts off the entire answer, every label is -100 and the mean loss is NaN, which can poison the whole run. Filter out examples whose prompt fills the context, or truncate the prompt side first.",
        topic="sft-data", level=4),
    mcq("You add 5 new special tokens, resize the embeddings, then train LoRA only on q, k, v, o. The model never uses the new tokens properly. Why, and what's the fix?",
        ["Their embedding rows are random and frozen; train those rows too",
         "Their ids are above the old vocabulary; map them to old ids",
         "The rank is too low for 5 extra tokens; raise it by at least 5",
         "The tokens are masked by attention; add them to the mask by hand"], 0,
        "Which matrices hold the new tokens' vectors?",
        "LoRA on q, k, v and o never touches embed_tokens or lm_head, and attention adapters can't fix an input vector that's noise or an output row that's never learned. Train those two matrices as well, or at least start the new rows at the mean of the existing ones. Training the embeddings costs GBs (vocab x hidden x 2), so first ask whether existing tokens in a template would do.",
        topic="special-tokens", level=4),
    mcq("You pack many SFT examples into each 4k sequence with a plain causal mask. Quality drops vs unpacked training. The most likely cause?",
        ["Tokens can attend to earlier, unrelated examples in the pack",
         "Tokens at the end of each pack are cut off and never trained on",
         "Packing leaves out the EOS tokens, so all examples run together",
         "Packing raises the learning rate, since each batch has more text"], 0,
        "What can token 3,000 see under a plain causal mask?",
        "This is cross-contamination. Without document boundaries, example 7 is conditioned on examples 1-6, which teaches spurious context-dependence. Use a per-example attention mask and reset the position ids: packing then keeps its speedup without the leakage.",
        topic="train-efficiency", level=4,
        diagram="""
 pack: [ex1 ....][ex2 ......][ex3 ...]
 plain causal:   ex3 attends to ex1, ex2   (leak)
 varlen mask:    ex3 attends to ex3 only   (ok)
"""),
    out('import math\nL = 64\nk = int(math.sqrt(L))\nstore_all = L\ncheckpointed = L // k + k   # saved boundaries + one segment live\nprint(store_all, checkpointed)',
        ["64 16", "64 8", "64 32", "8 16"], 0,
        "Save every 8th layer's input, recompute one 8-layer segment at a time.",
        "Saving checkpoints every sqrt(L) layers keeps about 2*sqrt(L) layers of activations instead of L: 16 vs 64, at the cost of about one extra forward pass. Per-layer checkpointing (HF default) saves even more memory but recomputes everything.",
        question="Layers' worth of activations held in memory: store everything vs sqrt(L) checkpointing for a 64-layer model?",
        topic="train-efficiency", level=4),
    out('P, N = 7e9, 8                # params, GPUs\nw, g, opt = 2, 2, 12          # bytes/param: bf16 weights, grads, fp32 master+m+v\n'
        'z1 = w + g + opt / N\nz2 = w + (g + opt) / N\nz3 = (w + g + opt) / N\n'
        'print([round(P * b / 1e9, 2) for b in (z1, z2, z3)])',
        ["[38.5, 26.25, 14.0]", "[14.0, 14.0, 14.0]", "[112.0, 56.0, 14.0]", "[38.5, 38.5, 14.0]"], 0,
        "Stage 1 shards optimizer state, stage 2 adds grads, stage 3 adds weights.",
        "Per-GPU memory for ZeRO-1/2/3 (or FSDP full sharding) on 8 GPUs: 38.5, 26.25, 14 GB, plus activations. Stage 3 divides all 16 bytes/param, but costs extra communication to gather weights each layer.",
        question="Per-GPU GB for full fine-tuning a 7B model across 8 GPUs with ZeRO stages 1, 2 and 3?",
        topic="memory", level=4,
        diagram="""
            weights  grads  optimizer   per GPU
 ZeRO-1     full     full   1/N         38.5 GB
 ZeRO-2     full     1/N    1/N         26.25 GB
 ZeRO-3     1/N      1/N    1/N         14.0 GB
"""),
    out('import torch\nw = torch.tensor([1.0, 1.0, 1.0], dtype=torch.bfloat16)\ndelta = torch.tensor([0.001, 0.003, 0.005])   # merged LoRA update\n'
        'print((w + delta.bfloat16()).tolist())',
        ["[1.0, 1.0, 1.0078125]", "[1.001, 1.003, 1.005]", "[1.0, 1.0, 1.0]", "[1.0078125, 1.0078125, 1.0078125]"], 0,
        "bf16 has 8 bits of mantissa: near 1.0 the spacing is 2^-7 = 0.0078.",
        "Updates smaller than half the spacing vanish and the others snap to a full step. An unmerged adapter computes x@BA separately, so its small effect survives in the activations. Merged bf16 weights can therefore differ from unmerged serving: re-run evals after merging.",
        topic="lora", level=4),
    mcq("Research comparing LoRA with full fine-tuning on large code/maths training runs found a consistent pattern. Which?",
        ["LoRA learned less of the new domain but also forgot less",
         "LoRA learned more of the new domain and also forgot less",
         "LoRA learned as much of the new domain but forgot more",
         "LoRA learned less of the new domain and also forgot more"], 0,
        "Low-rank update = smaller move away from the base.",
        "At CPT-like data scale the target update has high rank, which low-rank adapters can't fully capture. That same limit acts as a regulariser against forgetting. Pick LoRA for behaviour/format work; consider full fine-tuning for big domain shifts.",
        topic="lora", level=4),
    out('import torch, torch.nn.functional as F\nbeta = 0.1\nref_c, ref_r = torch.tensor(-12.0), torch.tensor(-12.0)\n'
        'pol_c, pol_r = torch.tensor(-13.0), torch.tensor(-16.0)   # both got LESS likely\n'
        'margin = beta * ((pol_c - ref_c) - (pol_r - ref_r))\n'
        'print(round(margin.item(), 2), round(-F.logsigmoid(margin).item(), 3), (pol_c < ref_c).item())',
        ["0.3 0.554 True", "-0.1 0.744 True", "0.3 0.693 False", "0.5 0.474 True"], 0,
        "DPO looks only at the gap between the two log-ratios.",
        "Chosen dropped by 1 nat and rejected by 4, so the margin is positive and the loss falls below log 2, even though the chosen answer got LESS likely. Falling chosen log-probs are a known DPO failure; watch them and add an SFT/NLL term on chosen when they collapse.",
        topic="preference", level=4),
    mcq("In PPO-based RLHF, why is a KL penalty to the reference (SFT) model added to the reward?",
        ["It stops the policy drifting into odd text that fools the reward model",
         "It stops the reward model from changing while the policy is trained",
         "It makes the policy explore more, so it finds higher rewards sooner",
         "It makes the reward the same for all prompts, so training is stable"], 0,
        "The reward model is only accurate near the data it was trained on.",
        "Far from the SFT distribution, reward scores stop meaning anything and the policy finds exploits. The KL coefficient plays the same role as DPO's beta: how far from the reference you allow the model to move.",
        topic="preference", level=4),
    mcq("Your DPO data's chosen/rejected answers were all generated by a different, older model. Gains on your policy are small. A principled explanation?",
        ["The pairs show another model's mistakes, not those of your model",
         "The pairs are too few, since DPO needs at least a million of them",
         "The older model should have been the reference during training",
         "The chosen answers should have been written by people instead"], 0,
        "Would your model ever write those answers?",
        "DPO on such data is off-policy: it pushes probabilities on text your model rarely produces. Preference signals help most where your policy actually puts probability mass, so sample responses from your own model, label them, and repeat (iterative DPO).",
        topic="preference", level=4),
    mcq("You use an LLM judge to compare base vs fine-tuned answers, always showing the fine-tune's answer second. The fine-tune wins 70%. What should worry you?",
        ["Judges often favour one position, so run each pair in both orders",
         "Judges cannot compare two answers, so score each one on its own",
         "Judges always prefer the base model, so the true rate is higher",
         "Judges need a temperature above 0, so sample each verdict once"], 0,
        "Would the result survive swapping the order?",
        "LLM judges have position, length and self-preference biases. Swap order, control for length, and measure agreement with a small human-labelled set before trusting the win rate.",
        topic="eval-forgetting", level=4),
    tf("Eval loss can rise slightly while the task metric keeps improving, so 'stop at the eval-loss minimum' is not always the best checkpoint rule.", True,
       "The model can get more confident and wrong on a few tokens, yet right on the final answer.",
       "As the model sharpens, a few overconfident misses inflate the mean loss while accuracy still climbs. Use loss to detect overfitting trends, but pick the checkpoint with task + general evals.",
       topic="eval-forgetting", level=4),
    mcq("Training loss drops in a sharp staircase at the start of each epoch (epoch 2, 3...), while eval loss creeps up. What does that show?",
        ["The model is memorising the examples it has already seen",
         "The learning rate restarts at the beginning of each epoch",
         "The gradients are accumulated over the end of each epoch",
         "The model is generalising better with each pass over the data"], 0,
        "What's different about the start of epoch 2?",
        "A step at each epoch boundary means 'I've seen this exact text before', which is memorisation, not generalisation. It's a common sign that a multi-epoch LLM fine-tune is overfitting. Cut the epochs, add data or remove duplicates. A restarted learning rate would not explain the rising eval loss.",
        topic="hyperparams", level=4,
        diagram="""
 train loss
  |``--__
  |      |__          <- drop at epoch 2
  |         ``--|__   <- drop at epoch 3
  +-----------------------> step
     ep1    ep2   ep3
"""),
    mcq("You split train/eval at random by row, then dedup within each split. Eval still looks inflated. Why?",
        ["Near-copies from one source sit on both sides of the split",
         "A random split always gives the eval set the easier rows",
         "The dedup removed the hard rows from the training set only",
         "The eval set is too large, which pushes its score upwards"], 0,
        "Dedup inside a split doesn't look across splits.",
        "Rows from one source share facts and phrasing. Group-aware splitting (like GroupKFold) and cross-split near-dup checks are needed to get honest numbers.",
        topic="data-quality", level=4),
    mcq("A team fine-tunes on Q&A about niche facts the base model mostly didn't know, hoping to reduce hallucinations. Hallucinations rise on other questions. Why?",
        ["It learned to answer confidently even when it does not know",
         "It lost its older facts to make room for the new ones",
         "It saw too few examples to store each new fact correctly",
         "It was trained at a low temperature, so it stopped guessing"], 0,
        "What behaviour does the model really learn from these targets?",
        "SFT teaches style more than facts. Examples of 'confidently answer what you don't know' generalise into making things up. That's the deep reason behind 'RAG for knowledge, fine-tuning for behaviour'.",
        topic="when-to-finetune", level=4),
]
