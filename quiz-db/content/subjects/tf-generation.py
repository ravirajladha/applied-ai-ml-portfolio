from helpers import mcq, tf, out, fill, lesson

SUBJECT = "tf-generation"

TOPICS = [
    ("autoregressive", "Next-token prediction and the loop"),
    ("decoding", "Greedy and beam search"),
    ("sampling", "Temperature, top-k, top-p, penalties"),
    ("stopping-context", "Stop sequences, max tokens, context window"),
    ("tokens-cost", "Tokens and cost"),
    ("training-pipeline", "Pre-training, SFT, RLHF/DPO; base vs chat"),
    ("hallucination", "Hallucinations"),
    ("perplexity", "Perplexity"),
    ("latency", "Latency: TTFT, tokens/sec, prefill vs decode"),
    ("inference-opt", "Speculative decoding and quantisation"),
    ("determinism", "Determinism and seeds"),
    ("sampler-code", "Building a sampler in code"),
    ("structured-output", "Constrained decoding and structured output"),
]

LESSONS = {
    "autoregressive": lesson(
        "An LLM writes its reply one small piece at a time. Seeing that loop clearly explains "
        "streaming, per-token cost and why long answers take longer.",
        ["A token is a word or part of a word. At each step the model outputs one raw score, called "
         "a logit, for every token in its vocabulary.",
         "Softmax turns those logits into probabilities for the next token, and one token is picked "
         "from them.",
         "The picked token is appended to the input and the model runs again. Feeding its own output "
         "back in like this is what \"autoregressive\" means.",
         "The loop ends when the model produces a special end-of-sequence token (EOS) or reaches a "
         "length limit.",
         "In training the true text is known, so the input is the text shifted by one position and "
         "every next token is predicted in one parallel pass (teacher forcing)."],
        example="""
scores = {"I": {"like": 2.0, "chai": 0.5},
          "like": {"chai": 3.0, "<eos>": 1.0},
          "chai": {"<eos>": 2.5, "like": 0.1}}
text = ["I"]
while True:
    nxt = scores[text[-1]]        # scores for next token
    tok = max(nxt, key=nxt.get)   # pick the top one
    if tok == "<eos>":
        break
    text.append(tok)              # feed it back in
print(text)                       # ['I', 'like', 'chai']
""",
        trap="Generation is not parallel like training. The next input does not exist until it has "
             "been generated, so a 500-token reply needs 500 model steps, one after another."),
    "decoding": lesson(
        "Decoding is the rule that turns next-token probabilities into actual text. Greedy and beam "
        "search are the two common rules that use no randomness.",
        ["Greedy decoding takes the single most likely token at every step, which is `argmax` over "
         "the scores. It is fast and gives the same output every time.",
         "The probability of a whole sequence is the product of its step probabilities, so a less "
         "likely first token can still lead to a more likely full sequence.",
         "Greedy never looks ahead: it is the best choice at each step, but it can miss the most "
         "probable complete sequence.",
         "Beam search keeps the best few partial sequences at every step (the beam width) and "
         "extends each of them. A beam width of 1 is exactly greedy.",
         "Beam search suits tasks with one right output, such as translation. For open-ended chat it "
         "gives bland, repetitive text, so chat models sample instead."],
        example="""
first = {"A": 0.6, "B": 0.4}
then = {"A": {"x": 0.5, "y": 0.5},
        "B": {"x": 0.9, "y": 0.1}}
# greedy: take A (0.6), then x (0.5)
print(round(first["A"] * then["A"]["x"], 2))   # 0.3
# start with the less likely B, then x
print(round(first["B"] * then["B"]["x"], 2))   # 0.36
""",
        trap="Greedy does not give the best overall sentence. A wider beam is not always better "
             "either: very wide beams often return short or degenerate outputs."),
    "sampling": lesson(
        "Temperature, top-k and top-p are the dials on every LLM API. Knowing what each one does to "
        "the probabilities lets you set them on purpose instead of by guessing.",
        ["Sampling means drawing the next token at random according to its probability, so likely "
         "tokens come up often and unlikely ones only sometimes.",
         "Temperature `T` divides the logits before softmax. `T` below 1 sharpens the distribution "
         "(more focused); `T` above 1 flattens it (more varied, and more mistakes).",
         "Top-k keeps only the `k` most likely tokens. Top-p (nucleus) keeps the smallest set whose "
         "probabilities add up to at least `p`. Both then rescale the survivors to sum to 1.",
         "Top-k keeps a fixed count, while top-p keeps few tokens when the model is sure and many "
         "when it is unsure. `top_p = 1.0` filters nothing.",
         "Repetition, frequency and presence penalties lower the logits of tokens that have already "
         "appeared, so the model repeats itself less."],
        example="""
import numpy as np
logits = np.array([2.0, 1.0, 0.0])
for T in (0.5, 1.0, 2.0):
    p = np.exp(logits / T)
    p = p / p.sum()
    print(T, np.round(p, 2).tolist())
# 0.5 [0.87, 0.12, 0.02]
# 1.0 [0.67, 0.24, 0.09]
# 2.0 [0.51, 0.31, 0.19]
""",
        trap="Temperature never changes which token is most likely, only the gaps between tokens. A "
             "higher value does not make the model smarter or more accurate; it just picks unlikely "
             "tokens more often."),
    "stopping-context": lesson(
        "A reply has to end somewhere, and a model can only read a limited amount of text. These "
        "limits explain cut-off answers and chatbots that forget the start of a long chat.",
        ["Generation stops for one of three reasons: the model emits its end token, a stop sequence "
         "you supplied appears, or the output limit is reached.",
         "`max_tokens` caps how many tokens the reply may have. It does not count the prompt, and a "
         "reply that hits it is cut off, even mid-sentence.",
         "The response's `finish_reason` says which one happened: `stop` for a natural end or a stop "
         "sequence, `length` for a reply cut by a limit. Check it before you parse the output.",
         "The context window is the most tokens the model can handle at once, and the prompt plus "
         "the reply must both fit inside it.",
         "A stop sequence is a string that ends generation when it shows up. Most APIs return the "
         "text before it, without the stop string itself."],
        example="""
window = 8000         # context window, in tokens
prompt = 7500         # system text + history + question
max_tokens = 1000     # reply size we asked for
room = window - prompt
print(room)                    # 500
print(min(max_tokens, room))   # 500, not 1000
""",
        trap="The model does not remember what fell out of the context window. Whatever the app "
             "trimmed to make a long chat fit is invisible to the model, as if it was never said."),
    "tokens-cost": lesson(
        "LLM APIs charge by the token, not by the word or the request. A little arithmetic tells you "
        "what a feature will cost before you ship it.",
        ["A token is a chunk of text, often a word or part of a word. English averages about 4 "
         "characters, or roughly 0.75 words, per token.",
         "Input (prompt) tokens and output (completion) tokens are counted and priced separately, "
         "and output usually costs several times more per token.",
         "Cost of a call = prompt tokens x input price + completion tokens x output price, with "
         "prices quoted per million tokens.",
         "Chat APIs keep no memory between calls, so the app re-sends the whole conversation every "
         "turn and the input tokens billed grow with each turn.",
         "Code, numbers and languages the tokenizer saw less of in training, such as many Indian "
         "languages, often take more tokens for the same meaning."],
        example="""
price_in, price_out = 2.0, 8.0    # $ per 1M tokens
prompt, reply = 3000, 500         # tokens in one call
cost_in = prompt * price_in / 1e6
cost_out = reply * price_out / 1e6
print(round(cost_in, 4))          # 0.006
print(round(cost_out, 4))         # 0.004
# 1,000 such calls:
print(round(1000 * (cost_in + cost_out), 2))   # 10.0
""",
        trap="Tokens are not words. A long or rare word can be several tokens, so 750 English words "
             "come to about 1,000 tokens, and a word limit is not a token limit."),
    "training-pipeline": lesson(
        "A chat assistant is built in stages, and each stage adds something different. Knowing them "
        "explains why a base model ignores instructions and where a model's knowledge comes from.",
        ["Pre-training teaches the model to predict the next token on huge amounts of text. The "
         "result is a base model, which simply continues whatever text it is given.",
         "Supervised fine-tuning (SFT, also called instruction tuning) trains it further on example "
         "prompts paired with good responses, so it learns to answer instead of continue.",
         "Preference tuning comes last: people compare responses, and a method called RLHF or DPO "
         "pushes the model toward the kind of answer people prefer.",
         "RLHF first trains a separate reward model on those human rankings and then optimises the "
         "LLM against it. DPO trains directly on preferred and rejected pairs, with no reward model.",
         "A chat model expects its messages wrapped in the exact role markers it was tuned on, "
         "called its chat template."],
        example="""
raw text        -> pre-training -> base model
prompt + answer -> SFT          -> instruct model
A-vs-B choices  -> RLHF or DPO  -> chat assistant

Prompt: "What is the capital of India?"
base model may add: " What is the capital of Nepal?"
chat model answers: "New Delhi."
""",
        lang="text",
        trap="RLHF does not teach the model new facts. Knowledge comes almost entirely from "
             "pre-training; the later stages shape behaviour such as format, tone and helpfulness."),
    "hallucination": lesson(
        "LLMs sometimes state false things in fluent, confident prose. Knowing why it happens tells "
        "you which fixes work and which do not.",
        ["A hallucination is output that reads well but is false or unsupported, such as an invented "
         "citation, date or function name.",
         "It happens because the model is trained to produce likely-sounding text, and nothing in "
         "the generation loop checks a statement against the facts.",
         "Rare, exact details such as ID numbers, URLs and quotes are the riskiest: the model knows "
         "what they look like and fills in a plausible pattern.",
         "The most direct fix is retrieval-augmented generation (RAG): fetch the relevant documents, "
         "put them in the prompt, and tell the model to answer only from them or say it does not know.",
         "Asking for citations and checking each claim against the supplied text makes the remaining "
         "errors easy to catch."],
        example="""
Q: "What is the refund window in our policy?"

No context:  "30 days."  (a likely guess, may be wrong)

With RAG:    the prompt includes the policy text
             "...refunds within 7 days of delivery..."
             answer: "Within 7 days of delivery."
""",
        lang="text",
        trap="Low temperature does not cure hallucinations. If the model's most likely answer is "
             "wrong, temperature 0 just gives that same wrong answer every time."),
    "perplexity": lesson(
        "Perplexity is the standard score for how well a language model predicts real text. It is a "
        "single number, and lower is better.",
        ["For each token of a test text, look at the probability the model gave to the token that "
         "really came next. High probabilities mean the model was not surprised.",
         "Perplexity = exp(average negative log-likelihood): take `-log(p)` for each true token, "
         "average them, and apply `exp`.",
         "That average is the usual cross-entropy training loss of a language model, so perplexity "
         "is simply `exp(loss)`.",
         "Read it as a number of choices: perplexity 10 means the model is as unsure as if it picked "
         "evenly among 10 tokens at every step.",
         "A model that guesses evenly over a vocabulary of V tokens has perplexity exactly V, and a "
         "perfect predictor would have perplexity 1."],
        example="""
import numpy as np
# probability the model gave each true next token
p = np.array([0.5, 0.5, 0.125, 0.125])
nll = -np.log(p)                  # surprise per token
print(round(float(nll.mean()), 3))           # 1.386
print(round(float(np.exp(nll.mean())), 3))   # 4.0
# like being torn between 4 equal options
""",
        trap="Perplexity only compares models that use the same tokenizer and the same test text. It "
             "also measures fit to text, not helpfulness, so it cannot rank chat assistants."),
    "latency": lesson(
        "How fast an LLM feels depends on two numbers: how long until the first word shows, and how "
        "quickly the rest arrives. Each has a different cause and a different fix.",
        ["Time to first token (TTFT) is the wait before the first piece of the reply appears. It "
         "covers queueing and reading the whole prompt, a phase called prefill.",
         "After that the model emits tokens one at a time, the decode phase, at a speed measured in "
         "tokens per second.",
         "Total time is roughly TTFT + output tokens / tokens per second. A longer prompt raises "
         "TTFT; a longer reply raises the total.",
         "Streaming sends each token to the user as it is produced. The total time stays about the "
         "same, but the wait the user feels drops to the TTFT.",
         "Prefill handles all prompt tokens in one parallel pass and is limited by compute. Decode "
         "does one token per pass and is limited by how fast the weights can be read from memory."],
        example="""
ttft = 0.5        # seconds before the first token
speed = 40        # tokens per second after that
for out_tokens in (100, 400):
    print(out_tokens, ttft + out_tokens / speed)
# 100 3.0
# 400 10.5
# same TTFT both times; only the total grew
""",
        trap="Asking for a longer answer does not delay the first token. TTFT depends mostly on "
             "prompt length and queueing; output length adds decode steps after the first token."),
    "inference-opt": lesson(
        "Two tricks make a large model cheaper to run: store its weights in fewer bits, and let a "
        "small model draft tokens for the big one to check.",
        ["Quantisation stores each weight in fewer bits, for example 8 or 4 instead of 16. Weight "
         "memory is parameters x bits / 8 bytes, so going from 16 to 4 bits cuts it about 4x.",
         "Fewer bits means a small rounding error in every weight, so quality drops a little. Tasks "
         "that need long exact reasoning, such as maths and code, suffer more than casual chat.",
         "Quantisation often speeds up generation too, because each decode step has fewer bytes to "
         "read from memory.",
         "In speculative decoding a small draft model proposes several tokens and the large model "
         "checks them all in one pass, keeping those it accepts and correcting the first it rejects.",
         "The draft model must use the same tokenizer as the large one, and the speed-up depends on "
         "how often its tokens are accepted."],
        example="""
params = 8e9               # a model with 8 billion weights
for bits in (16, 8, 4):
    gb = params * bits / 8 / 1e9
    print(bits, "bits:", gb, "GB")
# 16 bits: 16.0 GB
# 8 bits: 8.0 GB
# 4 bits: 4.0 GB
""",
        trap="Speculative decoding does not trade quality for speed. With the standard accept-or-reject "
             "rule the output follows exactly the large model's distribution. Quantisation is the "
             "one that costs some quality."),
    "determinism": lesson(
        "Ask an LLM the same thing twice and you may get two different answers. Knowing where the "
        "randomness comes from tells you how much of it you can remove.",
        ["With a temperature above 0, each token is drawn at random from the probabilities, so two "
         "runs can pick different tokens and the replies drift apart from there.",
         "Temperature 0 means greedy decoding: always take the top token. Libraries handle it as a "
         "special case with `argmax`, because dividing the logits by 0 is not possible.",
         "A seed fixes the random number generator, so sampling with the same seed on the same "
         "software and hardware draws the same tokens again.",
         "Even at temperature 0 a hosted model can vary: floating-point sums depend on the order of "
         "addition, and that order can change with how requests are batched on the server.",
         "A tiny numerical difference can flip the winner between two nearly tied tokens, and every "
         "later token then follows the new path."],
        example="""
import torch
probs = torch.tensor([0.5, 0.3, 0.2])
def draw(seed):
    torch.manual_seed(seed)
    return torch.multinomial(probs, 8, True).tolist()
print(draw(0) == draw(0))     # True: same seed
print(draw(0) == draw(1))     # False: different seed
# the order of adding floats changes the result:
print((0.1 + 0.2) + 0.3 == 0.1 + (0.2 + 0.3))   # False
""",
        trap="Temperature 0 does not guarantee identical output every time. It removes the sampling "
             "randomness, but tiny numerical differences on shared GPUs can still change a "
             "near-tied token."),
    "sampler-code": lesson(
        "A sampler is the few lines of code between the model's logits and the chosen token. Writing "
        "one yourself takes the mystery out of temperature, top-k and top-p.",
        ["Softmax keeps the order of the scores, so `argmax` of the logits and `argmax` of the "
         "probabilities pick the same token. Greedy decoding can skip softmax.",
         "To sample, turn the logits into probabilities and draw an index: "
         "`torch.multinomial(probs, num_samples=1)` in PyTorch, or `rng.choice(n, p=probs)` in NumPy.",
         "After top-k or top-p removes tokens, the survivors must be rescaled to sum to 1. The clean "
         "way is to set the removed logits to `-inf` and apply softmax afterwards.",
         "The common order is penalties, then temperature, then top-k, then top-p, then softmax and "
         "sample. A different order gives different results for the same settings.",
         "Temperature 0 cannot be computed as `logits / 0`, which gives `inf` or `nan` in NumPy and "
         "PyTorch. Code checks for it first and uses `argmax`."],
        example="""
import torch
torch.manual_seed(0)
logits = torch.tensor([1.0, 3.0, 2.0, 0.0])
T, k = 0.5, 2
x = logits / T                        # temperature
kth = torch.topk(x, k).values[-1]
x[x < kth] = float("-inf")            # top-k filter
p = torch.softmax(x, dim=-1)          # sums to 1 again
print([round(v, 3) for v in p.tolist()])
# [0.0, 0.881, 0.119, 0.0]
print(torch.multinomial(p, 1).item() in (1, 2))  # True
""",
        trap="Zeroing filtered probabilities without rescaling is a bug. NumPy's `rng.choice` raises "
             "`ValueError` because they no longer sum to 1, while `torch.multinomial` accepts them "
             "silently, so the mistake hides."),
    "structured-output": lesson(
        "Programs need replies they can parse, such as JSON with fixed fields. You can force the "
        "shape of a model's output, but there are limits on what forcing can promise.",
        ["Treat model output like untrusted user input: use the API's structured-output feature if "
         "it has one, and still validate the parsed result in code.",
         "A basic JSON mode promises only valid JSON syntax. It does not promise your field names, "
         "the right types or sensible values.",
         "A logit bias adds a number to chosen tokens' logits before softmax. A large negative bias "
         "such as -100 effectively bans a token.",
         "Constrained decoding goes further: at every step, tokens that would break the grammar or "
         "schema get a logit of `-inf`, so the model can only choose among valid ones.",
         "A reply cut off by `max_tokens` can still be incomplete JSON, so check the finish reason "
         "and keep a retry path."],
        example="""
import numpy as np
vocab = ["maybe", "yes", "no", "sure"]
logits = np.array([3.0, 2.0, 2.5, 1.0])
ok = np.array([t in ("yes", "no") for t in vocab])
masked = np.where(ok, logits, -np.inf)
print(vocab[int(np.argmax(logits))])   # maybe
print(vocab[int(np.argmax(masked))])   # no
p = np.exp(masked) / np.exp(masked).sum()
print(np.round(p, 3).tolist())
# [0.0, 0.378, 0.622, 0.0]
""",
        trap="A schema constrains the form, not the truth. Output can match the schema perfectly and "
             "still hold a wrong value, such as an age of 250 or an invented name."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ autoregressive
    mcq("'Autoregressive' generation means the model:",
        ["Produces one token at a time, feeding each back in as input",
         "Produces all the tokens at once, then sorts them into order",
         "Produces a full draft, then rewrites it until it stops changing",
         "Produces the last token first, then works back to the start"], 0,
        "'Auto' = self, 'regressive' = depends on previous values.",
        "Each new token is appended to the input and the model runs again, so the output is built left to right.",
        diagram="""
 [The cat]        -> model -> "sat"
 [The cat sat]    -> model -> "on"
 [The cat sat on] -> model -> "the"   ... until <end>
""",
        topic="autoregressive", level=1),
    mcq("For each step, the model's raw output is:",
        ["One score (logit) for every token in its vocabulary",
         "One score (logit) for every token in the prompt so far",
         "One token id, already chosen as the best continuation",
         "One probability that the text so far is finished"], 0,
        "It must rank every possible next token.",
        "Logits (raw, unnormalised scores) cover the whole vocabulary, e.g. ~50k-200k numbers. Softmax turns them into probabilities.",
        topic="autoregressive", level=1),
    out("next_tok = {'<s>': 'the', 'the': 'cat', 'cat': 'sat', 'sat': '</s>'}\ntok, words = '<s>', []\nwhile True:\n    tok = next_tok[tok]\n    if tok == '</s>':\n        break\n    words.append(tok)\nprint(' '.join(words))",
        ["the cat sat", "<s> the cat sat </s>", "the cat sat </s>", "the"], 0,
        "The loop stops as soon as the end token is produced.",
        "A toy 'model' that maps the last token to the next one. Real LLMs look at the whole context, but the loop shape is the same: predict, check for stop, append.",
        analogy="A while-loop calling next_token(context) until it returns the sentinel.",
        topic="autoregressive", level=1),
    out("tokens = [5, 8, 2, 9]\ninputs, targets = tokens[:-1], tokens[1:]\nprint(inputs, targets)",
        ["[5, 8, 2] [8, 2, 9]", "[5, 8, 2, 9] [8, 2, 9]", "[8, 2, 9] [5, 8, 2]", "[5, 8] [2, 9]"], 0,
        "Each position predicts the NEXT token.",
        "In training, the input is shifted by one against the target, and all 3 predictions are made in one parallel pass (teacher forcing).",
        topic="autoregressive", level=2),
    tf("During training, a GPT-style model predicts every next token of a sequence in one parallel pass, but at generation time it must produce tokens one by one.", True,
       "In training you already know the true text.",
       "Teacher forcing feeds the real previous tokens with a causal mask, so all positions train at once. At inference the next input doesn't exist until it's generated.",
       topic="autoregressive", level=2),
    mcq("Without a KV cache, generating token number t requires:",
        ["Running the model over all the previous tokens again",
         "Running the model over the newest token on its own",
         "Running the model over the prompt, but not the reply",
         "Running the model once for every word in the vocabulary"], 0,
        "What is recomputed each step?",
        "Without caching, every step re-encodes the whole prefix, so generating n tokens means processing roughly n^2 / 2 token positions instead of n. The KV cache keeps past keys and values so each step processes only the new token.",
        topic="autoregressive", level=3),
    mcq("'Exposure bias' in autoregressive models refers to:",
        ["Training on true previous tokens, but generating from its own, so errors compound",
         "Training on some topics far more often than others, so rare topics get weak answers",
         "Training on the test questions by accident, so the benchmark scores look too high",
         "Training on short texts, but generating long ones, so the positions are unfamiliar"], 0,
        "Teacher forcing vs free-running.",
        "Training never shows the model its own mistakes as context; at inference one bad token shifts the context and later tokens follow it.",
        topic="autoregressive", level=4),

    # ------------------------------------------------------------------ decoding
    out("import numpy as np\nvocab = ['cat', 'mat', 'hat', 'bat']\nlogits = np.array([1.2, 3.4, 0.5, 3.1])\nprint(vocab[int(np.argmax(logits))])",
        ["mat", "cat", "bat", "hat"], 0,
        "Greedy = pick the highest score.",
        "argmax returns index 1 (logit 3.4), which is 'mat'. Greedy decoding does exactly this every step.",
        topic="decoding", level=1),
    mcq("Greedy decoding means:",
        ["Always choosing the most likely next token",
         "Drawing the next token at random by its probability",
         "Choosing the most likely complete sentence",
         "Drawing at random from the 10 most likely tokens"], 0,
        "Grab the biggest piece every time.",
        "Greedy takes argmax at each step: fast and deterministic, but it can get stuck in repetitive or suboptimal text.",
        topic="decoding", level=1),
    out("p1 = {'A': 0.6, 'B': 0.4}\np2 = {'A': {'x': 0.3, 'y': 0.3, 'z': 0.4}, 'B': {'x': 0.9, 'y': 0.05, 'z': 0.05}}\ng1 = max(p1, key=p1.get)\ng2 = max(p2[g1], key=p2[g1].get)\nbest = max(((a, b) for a in p1 for b in p2[a]), key=lambda s: p1[s[0]] * p2[s[0]][s[1]])\nprint(g1 + g2, round(p1[g1] * p2[g1][g2], 2), ''.join(best), round(p1[best[0]] * p2[best[0]][best[1]], 2))",
        ["Az 0.24 Bx 0.36", "Bx 0.36 Bx 0.36", "Az 0.24 Az 0.24", "Ax 0.18 Bx 0.36"], 0,
        "Greedy commits to 'A' at step 1.",
        "Greedy picks A (0.6) then z: 0.24 total. The best 2-token sequence is B then x: 0.36. Greedy is locally optimal, not globally.",
        topic="decoding", level=2),
    tf("Greedy decoding always finds the most probable complete sequence.", False,
       "A low first step can lead to a much better second step.",
       "Greedy maximises each step separately. A sequence starting with a less likely token can have a higher total probability.",
       topic="decoding", level=2),
    mcq("Beam search with beam width 3 works by:",
        ["Keeping the 3 best partial sequences at each step and extending each one",
         "Sampling 3 complete sequences at random and returning the best of them",
         "Keeping the 3 most likely tokens at each step and drawing one at random",
         "Generating 3 tokens in each forward pass and checking them all at the end"], 0,
        "A breadth-limited search.",
        "At each step it expands every kept sequence by every token, scores by total log-probability, and keeps the top 3. Width 1 = greedy.",
        diagram="""
 step1: A(.5)  B(.3)  C(.2)     keep the top 3
 step2: Ax  Ay   Bx  By   Cx  Cy    P(first)*P(next|first)
        .30 .20  .27 .03  .12 .08   -> keep Ax, Bx, Ay
""",
        topic="decoding", level=3),
    mcq("Beam search scores by sum of log-probabilities. Without length normalisation, it tends to prefer:",
        ["Shorter outputs, because every extra token lowers the total score",
         "Longer outputs, because every extra token raises the total score",
         "Outputs with rare words, because their log-probabilities are larger",
         "Outputs that repeat the prompt, because copied tokens cost nothing"], 0,
        "log(p) < 0 for every token.",
        "Each token makes the total score more negative, so ending early looks better. Dividing by length (or length^α) counteracts this.",
        topic="decoding", level=3),
    mcq("Why do chat LLMs use sampling (temperature/top-p) rather than beam search for open-ended replies?",
        ["Beam search favours generic text and often falls into repetition",
         "Beam search picks unlikely tokens, so open-ended replies lose the topic",
         "Beam search needs a reference answer to score its candidate replies",
         "Beam search can't stop at an end token, so its replies run too long"], 0,
        "'The Curious Case of Neural Text Degeneration.'",
        "Maximising probability gives bland, repetitive text for open-ended tasks; human writing is less predictable. Beam search still suits tasks with one right output, like translation or short structured answers.",
        topic="decoding", level=4),

    # ------------------------------------------------------------------ sampling
    out("import numpy as np\nlogits = np.array([2.0, 1.0, 0.1])\np = np.exp(logits) / np.exp(logits).sum()\nprint(np.round(p, 2), round(float(p.sum()), 2))",
        ["[0.66 0.24 0.1 ] 1.0", "[2.  1.  0.1] 3.1", "[0.33 0.33 0.33] 1.0", "[0.5 0.3 0.2] 1.0"], 0,
        "Softmax: exp, then divide by the total.",
        "Softmax turns logits into probabilities summing to 1, keeping the order: the biggest logit gets the biggest probability.",
        topic="sampling", level=1),
    mcq("You want an LLM to extract invoice numbers from emails, as consistently as possible. Which temperature is the sensible choice?",
        ["0, or very close to it",
         "1.0, the usual default",
         "1.5, to consider more options",
         "Any value: it has no effect here"], 0,
        "Extraction has one right answer.",
        "Low temperature makes the model pick its most likely tokens, giving consistent, focused output. Higher values help for brainstorming, not extraction.",
        topic="sampling", level=1),
    tf("Raising the temperature makes the model more knowledgeable and accurate.", False,
       "Temperature only reshapes the probabilities.",
       "Higher temperature flattens the distribution so unlikely tokens are picked more often. That adds variety, and also more mistakes; it adds no knowledge.",
       topic="sampling", level=1),
    out("import numpy as np\nlogits = np.array([2.0, 1.0, 0.0])\nfor T in (0.5, 1.0, 2.0):\n    p = np.exp(logits / T) / np.exp(logits / T).sum()\n    print(T, round(float(p.max()), 3))",
        ["0.5 0.867\n1.0 0.665\n2.0 0.506", "0.5 0.506\n1.0 0.665\n2.0 0.867", "0.5 0.665\n1.0 0.665\n2.0 0.665", "0.5 1.0\n1.0 0.665\n2.0 0.333"], 0,
        "Dividing by T < 1 widens the gaps between logits.",
        "Low T sharpens (top token 0.867), high T flattens (0.506). Temperature is applied as softmax(logits / T).",
        topic="sampling", level=2),
    out("import torch\nlogits = torch.tensor([3.0, 1.0, 2.0, 0.5])\nvals, idx = torch.topk(logits, k=2)\nfiltered = torch.full_like(logits, float('-inf'))\nfiltered[idx] = vals\nprint([round(x, 3) for x in filtered.softmax(-1).tolist()])",
        ["[0.731, 0.0, 0.269, 0.0]", "[0.731, 0.269, 0.0, 0.0]", "[0.5, 0.0, 0.5, 0.0]", "[0.61, 0.083, 0.224, 0.083]"], 0,
        "Only tokens 0 and 2 survive; then renormalise.",
        "Top-k=2 keeps logits 3.0 and 2.0 and sets the rest to -inf. softmax([3, 2]) = [0.731, 0.269]; the others get 0.",
        topic="sampling", level=2),
    out("import numpy as np\nprobs = np.array([0.5, 0.2, 0.15, 0.1, 0.05])   # already sorted\ncum = np.cumsum(probs)\nkeep = (cum - probs) < 0.8\nprint(int(keep.sum()))",
        ["3", "2", "4", "5"], 0,
        "Keep adding tokens until the running total reaches 0.8.",
        "0.5 -> 0.7 -> 0.85. The smallest set reaching p = 0.8 is the top 3 tokens; top-p then samples among those after renormalising.",
        topic="sampling", level=2),
    mcq("Top-k vs top-p (nucleus) sampling: what's the key difference?",
        ["Top-k keeps a fixed number of tokens; top-p keeps a varying number",
         "Top-p keeps a fixed number of tokens; top-k keeps a varying number",
         "Top-k filters before the softmax; top-p changes the temperature instead",
         "Top-k removes the most likely tokens; top-p removes the least likely ones"], 0,
        "What happens when the model is very sure vs very unsure?",
        "Top-p keeps the smallest set of tokens whose probabilities add up to at least p. If one token has 95% probability, top-p=0.9 keeps just 1 token while top-k=40 still keeps 40. When the model is unsure, top-p keeps many. It adapts to the distribution.",
        topic="sampling", level=2),
    fill("Setting top_p = ____ keeps the whole distribution, i.e. applies no nucleus filtering.", "1.0",
         "The cumulative probability of all tokens.",
         "All probabilities sum to 1, so top_p = 1.0 keeps every token.",
         topic="sampling", level=2),
    out("import numpy as np\nlogits = np.array([0.3, 2.5, 2.4, -1.0])\nfor T in (0.2, 1.0, 5.0):\n    print(int(np.argmax(logits / T)), end=' ')",
        ["1 1 1 ", "1 2 0 ", "2 1 1 ", "1 1 0 "], 0,
        "Dividing every logit by the same positive number.",
        "Temperature rescales logits by a positive constant, which never changes their order. The most likely token is the same at every T; only how peaked the distribution is changes.",
        topic="sampling", level=3),
    out("logits = {'the': 2.0, 'error': -1.0, 'fix': 0.5}\nseen = {'the', 'error'}\npenalty = 2.0\nbuggy = {t: (l / penalty if t in seen else l) for t, l in logits.items()}\ncorrect = {t: ((l / penalty if l > 0 else l * penalty) if t in seen else l) for t, l in logits.items()}\nprint(buggy['error'], correct['error'])",
        ["-0.5 -2.0", "-2.0 -0.5", "-0.5 -0.5", "-2.0 -2.0"], 0,
        "Dividing a negative number by 2 moves it toward zero.",
        "Dividing -1.0 by 2 gives -0.5, which RAISES the probability of a repeated token. A correct (CTRL-style) repetition penalty divides positive logits and multiplies negative ones.",
        topic="sampling", level=3),
    mcq("Many LLM APIs have frequency_penalty and presence_penalty. How do they differ?",
        ["Frequency grows with each repeat; presence is one flat penalty",
         "Presence grows with each repeat; frequency is one flat penalty",
         "Frequency applies to whole phrases; presence applies to single tokens",
         "Frequency lowers the temperature; presence lowers the top-p value"], 0,
        "Count vs yes/no.",
        "frequency_penalty scales with how many times the token appeared; presence_penalty is a flat penalty for having appeared, nudging the model toward new topics.",
        topic="sampling", level=3),
    mcq("You set temperature = 1.3 and top_p = 0.9 for a creative app and get occasional gibberish. What's the most likely cause?",
        ["High temperature flattens the distribution, so the nucleus lets in junk",
         "High temperature sharpens the distribution, so the nucleus holds one token",
         "The top_p value is too low, so the best tokens are cut out of the nucleus",
         "The two settings cancel out, so tokens are drawn from the whole vocabulary"], 0,
        "Temperature is usually applied before top-p.",
        "Samplers typically apply temperature, then top-k/top-p. Flattening first spreads mass to the tail, so 90% of it now covers far more low-quality tokens. Lower T (or top_p) fixes it.",
        topic="sampling", level=4),
    out("import numpy as np\nprobs = np.array([0.6, 0.2, 0.1, 0.06, 0.04])\nmin_p = 0.15\nkeep = probs >= min_p * probs.max()\nprint(keep.astype(int).tolist(), round(float(probs[keep].sum()), 2))",
        ["[1, 1, 1, 0, 0] 0.9", "[1, 1, 0, 0, 0] 0.8", "[1, 0, 0, 0, 0] 0.6", "[1, 1, 1, 1, 1] 1.0"], 0,
        "The threshold is 0.15 x 0.6 = 0.09.",
        "min-p keeps tokens at least min_p times as likely as the top token: here 0.6, 0.2 and 0.1. It scales with the model's confidence, like top-p, but is robust at high temperatures.",
        topic="sampling", level=4),

    # ------------------------------------------------------------------ stopping-context
    mcq("What does the max_tokens (max output tokens) setting do?",
        ["Caps how many tokens the reply may contain",
         "Caps how many tokens the prompt may contain",
         "Sets how many tokens the reply must reach",
         "Sets how many tokens are in the vocabulary"], 0,
        "It's a loop guard.",
        "Generation stops once max_tokens have been produced, even mid-sentence. The API then reports a 'length' finish reason.",
        topic="stopping-context", level=1),
    tf("If a conversation grows longer than the context window, the model still remembers the parts that no longer fit.", False,
       "The model only sees what's in its input.",
       "The model has no memory outside the window. Apps must truncate, summarise or retrieve older content; whatever is dropped is simply invisible.",
       analogy="A fixed-size ring buffer: once something is overwritten, it's gone.",
       topic="stopping-context", level=1),
    out("text = 'Answer: 42\\n\\nQuestion: what is 6 x 9?'\nstop = '\\n\\n'\nprint(repr(text.split(stop)[0]))",
        ["'Answer: 42'", "'Answer: 42\\n\\n'", "'Answer: 42\\n\\nQuestion: what is 6 x 9?'", "'Question: what is 6 x 9?'"], 0,
        "Cut at the first stop sequence.",
        "A stop sequence ends generation and, in most APIs, the stop text itself is not included in the returned output. Here the model would have rambled into a new question.",
        topic="stopping-context", level=2),
    out("context_window = 8192\nprompt_tokens = 7900\nrequested_max = 1000\nprint(min(requested_max, context_window - prompt_tokens))",
        ["292", "1000", "8192", "7900"], 0,
        "Prompt + completion share one window.",
        "Only 8192 - 7900 = 292 tokens are left for the reply. Some APIs reject the request; others cut the reply short. Long prompts silently shrink your output budget.",
        topic="stopping-context", level=2),
    mcq("An API response returns finish_reason = 'length'. What happened?",
        ["The reply hit a token limit and was cut off",
         "The model ended the reply with its end token",
         "The reply contained one of the stop sequences",
         "The prompt was too short to give a full reply"], 0,
        "Natural end is 'stop'.",
        "'stop' = end token or stop sequence; 'length' = truncated by a limit. Check it in code: a 'length' JSON output is probably incomplete and won't parse.",
        topic="stopping-context", level=2),
    tf("In chat-completion APIs, max_tokens counts both the prompt and the reply.", False,
       "Which side of the conversation does it limit?",
       "max_tokens caps the completion only. The prompt still consumes the context window, so prompt + max_tokens must fit within it.",
       topic="stopping-context", level=3),
    out("history = list(range(10))            # token ids, oldest first\nwindow = 6\nsystem = [100]\nkept = system + history[-(window - len(system)):]\nprint(kept)",
        ["[100, 5, 6, 7, 8, 9]", "[100, 0, 1, 2, 3, 4]", "[100, 4, 5, 6, 7, 8, 9]", "[5, 6, 7, 8, 9, 100]"], 0,
        "Keep the system prompt, then the most recent turns that fit.",
        "A common truncation strategy: pin the system prompt and keep the newest tokens. 6 - 1 = 5 slots for history: tokens 5..9.",
        topic="stopping-context", level=3),
    mcq("'Lost in the middle' research found that long-context models:",
        ["Use facts at the start and end best, and often miss those in the middle",
         "Use facts in the middle best, and often miss those at the start and end",
         "Use facts at the start only, and ignore everything after the first page",
         "Use facts at any position equally well, but answer more slowly when it is long"], 0,
        "A U-shaped accuracy curve.",
        "Accuracy on retrieval-style questions dropped when the relevant passage was in the middle of a long prompt. Put key instructions and the best RAG chunks near the start or end.",
        topic="stopping-context", level=4),

    # ------------------------------------------------------------------ tokens-cost
    mcq("When an LLM API bills you per token, a token is:",
        ["A chunk of text, often a word or part of one",
         "A whole word, with punctuation not counted",
         "A single character, with spaces also counted",
         "A single request, however long the text is"], 0,
        "'unbelievable' might be 'un' + 'believ' + 'able'.",
        "Tokenizers split text into sub-word pieces. In English, 1 token is roughly 4 characters or 0.75 words.",
        topic="tokens-cost", level=1),
    fill("Roughly, 1,000 tokens of English text is about ____ words.", "750",
         "About three quarters of a word per token.",
         "A common rule of thumb is ~0.75 words per token, so 1,000 tokens ≈ 750 words. Code, numbers and many non-English languages use more tokens.",
         topic="tokens-cost", level=1),
    tf("Prompt (input) tokens and completion (output) tokens are usually priced the same.", False,
       "Check any provider's pricing page.",
       "Output tokens are typically several times more expensive than input tokens because they are generated one by one (decode), while input is processed in parallel (prefill).",
       topic="tokens-cost", level=2),
    out("price_in, price_out = 3.00, 15.00        # $ per 1M tokens\nprompt, completion = 1200, 400\ncost = prompt * price_in / 1e6 + completion * price_out / 1e6\nprint(round(cost, 4))",
        ["0.0096", "0.0072", "0.0288", "9.6"], 0,
        "Price each side separately.",
        "1200 x $3/M = $0.0036 and 400 x $15/M = $0.006, total $0.0096. The 400 output tokens cost more than the 1200 input tokens.",
        topic="tokens-cost", level=2),
    out("calls_per_day = 50_000\nprompt, completion = 2000, 300\nprice_in, price_out = 0.15, 0.60        # $ per 1M tokens\ndaily = calls_per_day * (prompt * price_in + completion * price_out) / 1e6\nprint(round(daily, 2), round(daily * 30))",
        ["24.0 720", "2.4 72", "240.0 7200", "15.0 450"], 0,
        "Per call: 2000 x 0.15 + 300 x 0.60 millionths of a dollar.",
        "Per call = (300 + 180) / 1e6 = $0.00048; x 50k = $24/day ≈ $720/month. Here the long prompt dominates, so shrinking it (or prompt caching) saves the most.",
        topic="tokens-cost", level=3),
    mcq("Why can the same sentence cost more tokens in Hindi or Japanese than in English on many models?",
        ["The tokenizer saw less of those scripts, so it splits them into more pieces",
         "The tokenizer translates them into English first and counts both versions",
         "The tokenizer gives every script the same count, but the price per token differs",
         "The tokenizer drops unknown characters and sends the sentence several times"], 0,
        "BPE merges frequent patterns from its training data.",
        "Byte-pair encoding learns merges from its training corpus. Under-represented languages get fewer merges, so each word uses more tokens: more cost and less effective context.",
        topic="tokens-cost", level=3),
    mcq("Prompt caching (offered by several LLM providers) reduces cost and latency by:",
        ["Reusing the computed KV cache for a repeated prompt prefix",
         "Reusing the final answer for any prompt with a similar meaning",
         "Reusing the tokenized text, so that only the GPU work is repeated",
         "Reusing the previous reply's tokens as a draft for the next one"], 0,
        "What part of the work is identical across requests that share a prefix?",
        "If many calls start with the same long prefix, the provider can store its prefill result and skip recomputing it. Keep the static part first and the varying part last to benefit.",
        topic="tokens-cost", level=4),

    # ------------------------------------------------------------------ training-pipeline
    mcq("You give a BASE model (only pre-trained) the prompt 'What is the capital of France?'. A likely output is:",
        ["More text of the same kind, such as 'What is the capital of Germany?'",
         "A helpful chat reply, such as 'It is Paris! What else can I do for you?'",
         "A refusal, such as 'I have not been trained to answer questions.'",
         "A clarifying question, such as 'Do you mean the current capital?'"], 0,
        "A base model is pure autocomplete.",
        "Base models continue text in the style of their training data; a list of quiz questions is a plausible continuation. Instruction tuning teaches the 'answer the user' behaviour. It may also write 'Paris' somewhere, but as more text, not as a reply to you.",
        topic="training-pipeline", level=1),
    mcq("Put the usual LLM training stages in order:",
        ["Pre-training -> supervised fine-tuning -> preference tuning",
         "Supervised fine-tuning -> pre-training -> preference tuning",
         "Preference tuning -> pre-training -> supervised fine-tuning",
         "Pre-training -> preference tuning -> supervised fine-tuning"], 0,
        "Learn language first, then manners.",
        "Pre-training on huge text gives knowledge and language; supervised fine-tuning (SFT) on instruction/answer pairs teaches following instructions; preference tuning (RLHF or DPO) moves it toward answers people prefer.",
        diagram="""
 raw web text  ->  [pre-train]  -> base model
 Q/A examples  ->  [SFT]        -> instruct model
 A vs B prefs  ->  [RLHF / DPO] -> chat assistant
""",
        topic="training-pipeline", level=1),
    mcq("What data does supervised fine-tuning (SFT / instruction tuning) use?",
        ["Example prompts paired with high-quality responses",
         "Raw web pages with the page layout removed",
         "Pairs of responses with the better one marked",
         "Prompts paired with a numeric score, but no response"], 0,
        "Show the model the answer you want.",
        "SFT trains next-token prediction on demonstration conversations, usually tens of thousands to millions of curated examples.",
        topic="training-pipeline", level=2),
    mcq("In RLHF, the reward model is trained on:",
        ["Human judgements of which response is better",
         "Human-written answers, one for each prompt",
         "Web text with some of the words masked out",
         "The language model's own loss on each reply"], 0,
        "What can a person judge quickly, without writing an answer?",
        "Labellers rank responses; a reward model learns to score them; then the LLM is optimised (e.g. with PPO) to get high reward while staying close to the SFT model.",
        topic="training-pipeline", level=2),
    mcq("How does DPO (Direct Preference Optimization) differ from classic RLHF with PPO?",
        ["DPO trains directly on preference pairs, with no separate reward model",
         "DPO trains a larger reward model, with no need for preference pairs",
         "DPO trains on single good answers, with no rejected ones to compare",
         "DPO trains the tokenizer on preferred text, with the weights frozen"], 0,
        "Fewer moving parts.",
        "DPO rewrites the RLHF objective so the policy itself acts as the reward model; it's simpler and more stable to train, which is why many open models use it. There is no RL loop either: the loss is a classification-style one on preferred/rejected pairs.",
        topic="training-pipeline", level=3),
    out("messages = [{'role': 'system', 'content': 'Be brief.'}, {'role': 'user', 'content': 'Hi'}]\nprompt = ''.join(f\"<|{m['role']}|>{m['content']}<|end|>\" for m in messages) + '<|assistant|>'\nprint(prompt)",
        ["<|system|>Be brief.<|end|><|user|>Hi<|end|><|assistant|>", "Be brief. Hi", "<|assistant|><|system|>Be brief.<|end|><|user|>Hi<|end|>", "system: Be brief. user: Hi"], 0,
        "Chat messages are flattened into one string with special tokens.",
        "A chat template turns the message list into one token sequence the model was fine-tuned on, ending with the assistant tag so the model writes the reply. Wrong templates noticeably hurt instruct models.",
        topic="training-pipeline", level=3),
    tf("RLHF is the main stage where an LLM learns new factual knowledge.", False,
       "Where does most of the training compute and data go?",
       "Knowledge comes overwhelmingly from pre-training. SFT and RLHF/DPO mainly shape behaviour: format, helpfulness, tone and refusals.",
       topic="training-pipeline", level=3),
    mcq("'Reward hacking' during RLHF means the model:",
        ["Finds outputs that score high without actually being better",
         "Finds outputs that are better but get a low reward score",
         "Copies the preferred answers from the training set word for word",
         "Changes the reward model's weights while it is being trained"], 0,
        "The reward model is only a proxy for human judgement.",
        "Optimising hard against an imperfect reward model exploits its blind spots: longer, flattering, confident-sounding answers. A KL penalty keeps the policy near the SFT model to limit this.",
        topic="training-pipeline", level=4),
    mcq("Why does the RLHF objective include a KL-divergence penalty against the SFT (reference) model?",
        ["To stop the policy drifting into odd text that games the reward model",
         "To push the policy away from the reference so that it learns new answers",
         "To make the policy copy the reward model's scores as closely as possible",
         "To keep the policy's replies about as long as the reference model's replies"], 0,
        "A leash on the policy.",
        "KL measures how far the new model's token distribution moves from the reference. Penalising it trades a bit of reward for staying in the region where the reward model is reliable.",
        topic="training-pipeline", level=4),

    # ------------------------------------------------------------------ hallucination
    mcq("Why do LLMs hallucinate (state false things confidently)?",
        ["They are trained to produce likely text, not to check facts",
         "They are trained on false text only, as facts are filtered out",
         "They look facts up in a database that is often out of date",
         "They round their weights, which turns true facts into false ones"], 0,
        "Plausible is not the same as true.",
        "The training objective rewards fluent, likely continuations. If the model doesn't know, a confident-sounding guess is often the most 'likely' text.",
        topic="hallucination", level=1),
    tf("Setting temperature to 0 stops an LLM from hallucinating.", False,
       "What does greedy do if the model's top guess is wrong?",
       "Temperature 0 just picks the most likely token. If the model's most likely answer is a made-up citation, it will produce that every time.",
       topic="hallucination", level=2),
    mcq("Which technique most directly reduces hallucinations about your company's internal policies?",
        ["Retrieving the relevant policy text and putting it in the prompt",
         "Raising the temperature so that the model considers more answers",
         "Asking the same question twice and returning the longer answer",
         "Telling the model in the prompt that it is an expert on policies"], 0,
        "Has the model ever seen your company's policies?",
        "This is retrieval-augmented generation (RAG): it grounds the answer in supplied documents. Pair it with 'answer only from the context, else say you don't know' and citations to make errors checkable.",
        topic="hallucination", level=2),
    mcq("A model is asked for a paper's DOI and invents a valid-looking but fake one. Which explanation fits best?",
        ["Rare, exact facts are weakly stored, so it fills in a plausible pattern",
         "Exact facts are stored perfectly, but sampling always scrambles the digits",
         "Long identifiers don't fit in the context, so the model shortens them",
         "The tokenizer removes digits and slashes, so the model never saw a DOI"], 0,
        "It learned what DOIs LOOK like.",
        "Exact identifiers seen rarely in training are hard to recall; the model knows the format and produces a pattern-matching string. Tool calls or retrieval should supply such facts.",
        topic="hallucination", level=3),
    mcq("Research on why models hallucinate argues that common benchmark grading (1 point if right, 0 if wrong or 'I don't know') encourages hallucination because:",
        ["Guessing can earn points while abstaining always scores 0",
         "Abstaining can earn points while guessing always scores 0",
         "Wrong answers lose points, so models avoid hard questions",
         "Long answers earn more points, so models add invented detail"], 0,
        "Think about a multiple-choice exam with no negative marking.",
        "If wrong answers cost nothing extra, guessing beats 'I don't know'. Penalising confident errors more than abstentions (and calibrating) reduces hallucination.",
        topic="hallucination", level=4),

    # ------------------------------------------------------------------ perplexity
    mcq("A lower perplexity on a test text means the language model:",
        ["Gave the actual tokens of the text a higher probability",
         "Gave the actual tokens of the text a lower probability",
         "Spread its probability evenly over the whole vocabulary",
         "Produced a shorter text than the one it was tested on"], 0,
        "Perplexity = 'how many options it felt torn between'.",
        "Lower perplexity means the model was less surprised by the real text. A perplexity of 10 is like choosing uniformly among 10 tokens at every step.",
        topic="perplexity", level=1),
    fill("Perplexity = exp(average negative ____ of the true tokens). (two words, hyphen ok)", "log-likelihood",
         "The training loss of a language model.",
         "Perplexity is exp(cross-entropy loss), i.e. exp of the mean negative log-likelihood per token.",
         topic="perplexity", level=2),
    out("import numpy as np\np_true = np.array([0.5, 0.25, 0.125])   # model's prob for each actual token\nnll = -np.log(p_true).mean()\nprint(round(float(np.exp(nll)), 4))",
        ["4.0", "0.2917", "2.0", "8.0"], 0,
        "The geometric mean of 1/p.",
        "1/p values are 2, 4, 8; their geometric mean is (2·4·8)^(1/3) = 4. So perplexity is 4.0.",
        topic="perplexity", level=2),
    out("import numpy as np\nV = 50\np_true = np.full(1000, 1 / V)      # uniform guess for every token\nprint(round(float(np.exp(-np.log(p_true).mean())), 4))",
        ["50.0", "1.0", "0.02", "3.912"], 0,
        "Uniform over V choices.",
        "A model that guesses uniformly over V tokens has perplexity exactly V. Good LLMs on ordinary text reach single-digit perplexity despite vocabularies of 50k+.",
        topic="perplexity", level=3),
    tf("Model A (word-level tokenizer) has perplexity 30 and model B (sub-word tokenizer) has perplexity 12 on the same text, so B is clearly the better language model.", False,
       "Perplexity is per token. Are the tokens the same?",
       "Different tokenizers split the same text into different numbers of tokens, so per-token perplexities aren't comparable. Compare bits per byte/character, or use the same tokenizer.",
       topic="perplexity", level=3),
    mcq("A chat model after RLHF has HIGHER perplexity on web text than its base model, yet users prefer it. Why is that not a contradiction?",
        ["Perplexity measures fit to raw text, and RLHF moves away from that on purpose",
         "Perplexity measures helpfulness, but only on text that is written as a dialogue",
         "Perplexity measures speed as well as fit, and chat models are slower to run",
         "Perplexity measures vocabulary size, and RLHF adds many new tokens to the model"], 0,
        "What is perplexity actually rewarding?",
        "Lower perplexity = better imitation of internet text. Preference tuning trades some of that for following instructions and being helpful, so perplexity alone can't rank chat assistants.",
        topic="perplexity", level=4),

    # ------------------------------------------------------------------ latency
    mcq("'Time to first token' (TTFT) is:",
        ["How long you wait before the reply starts to appear",
         "How long the whole reply takes from start to finish",
         "How long each token takes once the reply has started",
         "How long the model takes to load when the server starts"], 0,
        "What the user feels as 'is it thinking?'.",
        "TTFT covers queueing plus processing the whole prompt (prefill). Streaming shows tokens as they arrive so the reply feels fast even if the total time is long.",
        topic="latency", level=1),
    out("ttft = 0.4           # seconds\ntokens_per_sec = 50\noutput_tokens = 200\nprint(ttft + output_tokens / tokens_per_sec)",
        ["4.4", "4.0", "0.4", "10.4"], 0,
        "Wait for the first token, then stream the rest.",
        "Total ≈ TTFT + output_tokens / decode speed = 0.4 + 4.0 = 4.4 s. Output length usually dominates total latency.",
        topic="latency", level=2),
    tf("Asking for a much longer answer mostly increases time-to-first-token.", False,
       "Which phase handles the prompt, and which the output?",
       "TTFT depends mainly on prompt length (prefill) and queueing. A longer answer adds decode steps after the first token, increasing total time, not TTFT.",
       topic="latency", level=2),
    mcq("Prefill vs decode: which statement is correct?",
        ["Prefill handles all prompt tokens in parallel; decode makes one per step",
         "Decode handles all prompt tokens in parallel; prefill makes one per step",
         "Prefill handles prompt tokens one by one; decode makes them all in parallel",
         "Prefill is limited by memory bandwidth; decode is limited by raw compute"], 0,
        "How many tokens per forward pass in each phase?",
        "Prefill = big matrix-matrix multiplies over the prompt, keeping the GPU busy (compute-bound). Decode = one token's work per step, but all weights and the KV cache must be read from memory each time (memory-bandwidth bound).",
        diagram="""
 prefill: [p1 p2 p3 ... p2000] -> one pass   (compute)
 decode : t1 -> t2 -> t3 -> ...  one per pass (memory)
""",
        topic="latency", level=3),
    out("weights_gb = 14          # 7B params in fp16\nbandwidth_gb_s = 1000    # GPU memory bandwidth\nprint(round(bandwidth_gb_s / weights_gb, 1), 'tokens/sec upper bound (batch 1)')",
        ["71.4 tokens/sec upper bound (batch 1)", "14.0 tokens/sec upper bound (batch 1)", "1000.0 tokens/sec upper bound (batch 1)", "7.0 tokens/sec upper bound (batch 1)"], 0,
        "Each decode step reads every weight once.",
        "At batch 1, decode speed is capped by how fast all weights can be streamed from memory: 1000 / 14 ≈ 71 tokens/s. This is why quantisation (fewer bytes) speeds up decoding.",
        topic="latency", level=3),
    out("layers, kv_heads, head_dim, bytes_ = 32, 32, 128, 2\nper_token = 2 * layers * kv_heads * head_dim * bytes_\nper_seq_gib = per_token * 4096 / 2**30\nfree_gib = 20\nprint(per_token / 2**20, 'MiB/token', int(free_gib // per_seq_gib), 'sequences')",
        ["0.5 MiB/token 10 sequences", "0.5 MiB/token 20 sequences", "1.0 MiB/token 5 sequences", "0.25 MiB/token 40 sequences"], 0,
        "2 (K and V) x layers x heads x head_dim x 2 bytes.",
        "0.5 MiB per token x 4096 tokens = 2 GiB per full sequence; 20 GiB of free GPU memory holds only 10 concurrent 4k-token sequences. The KV cache, not the weights, often caps concurrency.",
        topic="latency", level=4),
    mcq("Why does batching many users' requests together raise total throughput (tokens/sec across all users) so much during decode?",
        ["One read of the weights per step serves every sequence in the batch",
         "One KV cache is shared by all the sequences, so memory use stays flat",
         "Each sequence needs fewer decode steps when others run beside it",
         "Each sequence uses a different part of the weights, so reads are smaller"], 0,
        "Decode is memory-bound at batch 1.",
        "At batch 1 the GPU mostly waits on memory. With batch 32, the same weight reads serve 32 tokens, so throughput rises almost linearly until compute or KV-cache memory becomes the limit. Continuous batching adds/removes sequences each step.",
        topic="latency", level=4),

    # ------------------------------------------------------------------ inference-opt
    mcq("Quantising a model from 16-bit to 4-bit weights mainly:",
        ["Cuts the memory for weights about 4x, at some cost in quality",
         "Cuts the number of weights about 4x, at some cost in quality",
         "Cuts the length of the context about 4x, at no cost in quality",
         "Cuts the training time about 4x, with the same memory for weights"], 0,
        "Fewer bits per number.",
        "Each weight takes 4 bits instead of 16, so a 7B model shrinks from ~14 GB to ~3.5 GB, letting it fit on smaller GPUs. Quality usually drops slightly; very low bit-widths drop more.",
        topic="inference-opt", level=2),
    out("params = 7e9\nfor bits in (16, 8, 4):\n    print(bits, params * bits / 8 / 1e9, 'GB')",
        ["16 14.0 GB\n8 7.0 GB\n4 3.5 GB", "16 112.0 GB\n8 56.0 GB\n4 28.0 GB", "16 7.0 GB\n8 3.5 GB\n4 1.75 GB", "16 14.0 GB\n8 14.0 GB\n4 14.0 GB"], 0,
        "bits / 8 = bytes per parameter.",
        "fp16 = 2 bytes x 7B = 14 GB; int8 = 7 GB; int4 = 3.5 GB (plus small overhead for scales, and KV cache on top).",
        topic="inference-opt", level=3),
    tf("Quantising weights only saves memory; it can't make token generation faster.", False,
       "What limits decode speed?",
       "Decode is memory-bandwidth bound, so moving 4x fewer bytes per step often speeds generation up, provided the kernels dequantise efficiently.",
       topic="inference-opt", level=3),
    mcq("In speculative decoding, a small draft model proposes several tokens and the large model:",
        ["Checks them all in one forward pass, keeping those before the first rejection",
         "Checks them one at a time, using a separate forward pass for each of the tokens",
         "Checks only the last one, keeping the whole group if that one token is accepted",
         "Averages its probabilities with the draft model's, keeping every proposed token"], 0,
        "If each drafted token needed its own pass of the large model, what would be saved?",
        "The big model scores the draft tokens in parallel (like a mini prefill). Accepted tokens come almost free; on rejection, it samples a corrected token. Speed-up depends on the acceptance rate.",
        topic="inference-opt", level=3),
    tf("With the standard acceptance rule, speculative decoding produces text from exactly the same probability distribution as the large model alone.", True,
       "Is it an approximation or a reorganisation of work?",
       "The accept/reject (rejection-sampling) step guarantees the output distribution matches the target model's. It's a pure latency optimisation, not a quality trade-off.",
       topic="inference-opt", level=4),
    out("alpha, gamma = 0.8, 4      # acceptance rate, drafted tokens per step\nexpected = (1 - alpha ** (gamma + 1)) / (1 - alpha)\nprint(round(expected, 2))",
        ["3.36", "4.0", "5.0", "0.8"], 0,
        "A geometric series: 1 + α + α² + ... + α^γ.",
        "Expected tokens per big-model pass = (1 − α^(γ+1)) / (1 − α) ≈ 3.36 with α = 0.8 and γ = 4. Low acceptance (a poor draft model) quickly kills the gain.",
        topic="inference-opt", level=4),
    mcq("A team quantises their model to int4 and sees fine chat quality but a clear drop on maths and code benchmarks. What's the best explanation?",
        ["Small errors add up over long exact reasoning, which chat tolerates better",
         "Small errors affect digits only, because numbers are stored in the weights",
         "The tokenizer is quantised as well, so long numbers are split differently",
         "The context window shrinks to a quarter, so long problems are cut off"], 0,
        "How many steps in a row must be exactly right in each kind of task?",
        "Casual chat tolerates small logit errors; multi-step maths and code don't. Methods like GPTQ/AWQ, keeping outlier channels in higher precision, or int8 reduce the loss. Always re-run evals on your actual task after quantising.",
        topic="inference-opt", level=4),

    # ------------------------------------------------------------------ determinism
    tf("Sending the same prompt twice to an LLM at temperature 0.8 can give two different replies.", True,
       "Temperature > 0 means sampling.",
       "With sampling, each token is drawn at random from the distribution, so different runs can pick different tokens and diverge.",
       topic="determinism", level=1),
    mcq("Temperature 0 is usually implemented as:",
        ["Greedy decoding: take the top token",
         "Uniform sampling: every token is equal",
         "Beam search with a very large width",
         "Top-p sampling with p set to 1.0"], 0,
        "Dividing by 0 isn't actually computed.",
        "softmax(logits / T) approaches one-hot on the top token as T -> 0, so libraries special-case T = 0 as argmax.",
        topic="determinism", level=2),
    out("import numpy as np\nlogits = np.array([2.0, 5.0, 1.0])\np = np.exp(logits / 0.01 - (logits / 0.01).max())\np /= p.sum()\nprint(np.round(p, 3).tolist())",
        ["[0.0, 1.0, 0.0]", "[0.047, 0.936, 0.017]", "[0.333, 0.333, 0.333]", "[0.25, 0.625, 0.125]"], 0,
        "Very small T = very sharp.",
        "At T = 0.01 the gaps are multiplied by 100, so the top token gets essentially all the probability: sampling becomes greedy.",
        topic="determinism", level=2),
    out("import torch\nprobs = torch.tensor([0.5, 0.3, 0.2])\na = torch.multinomial(probs, 5, replacement=True, generator=torch.Generator().manual_seed(42))\nb = torch.multinomial(probs, 5, replacement=True, generator=torch.Generator().manual_seed(42))\nprint(torch.equal(a, b))",
        ["True", "False", "RuntimeError", "None"], 0,
        "Same seed, same generator, same calls.",
        "Seeding the random generator makes sampling repeatable on the same software and hardware. Hosted APIs offer a 'seed' parameter, but only as best effort.",
        topic="determinism", level=3),
    out("print((0.1 + 0.2) + 0.3 == 0.1 + (0.2 + 0.3))\nprint((0.1 + 0.2) + 0.3, 0.1 + (0.2 + 0.3))",
        ["False\n0.6000000000000001 0.6", "True\n0.6 0.6", "False\n0.6 0.6000000000000001", "True\n0.6000000000000001 0.6000000000000001"], 0,
        "Floating-point addition isn't associative.",
        "Summing in a different order gives slightly different results. GPU kernels may sum in different orders depending on batch size, so logits differ in the last bits between runs.",
        topic="determinism", level=3),
    mcq("You call an API at temperature 0 with the same prompt 100 times and get 3 different answers. The most likely reason is:",
        ["Server batching changes floating-point sums, so near-tied logits can flip",
         "Temperature 0 still samples at random among the 3 most likely tokens",
         "The model learns from each call, so its weights change between requests",
         "The prompt is tokenized at random, so the model sees different inputs"], 0,
        "Temperature 0 removes the sampling. What else can differ between two runs?",
        "Kernel results can depend on batch size/composition (not batch-invariant). A tiny logit difference changes the argmax when two tokens are nearly tied, and every later token follows from that. Mixture-of-experts routing can add more variation.",
        topic="determinism", level=4),
    mcq("For an evaluation suite that must be reproducible, which practice is most reliable?",
        ["Pin the model version, fix the settings, and score several samples",
         "Pin the model version, run each test once, and expect exact repeats",
         "Use the 'latest' alias, fix the seed, and compare with last month's run",
         "Raise the temperature, run each test once, and trust the average score"], 0,
        "Treat LLM output like a flaky test.",
        "Fix temperature 0 and a seed where one is offered, but even then hosted models can vary, and aliases get silently updated. Pin versions, store the outputs, and measure pass rates over several runs instead of relying on bit-exact repeats.",
        analogy="Like flaky integration tests: pin dependencies and report pass rates, don't trust a single green run.",
        topic="determinism", level=4),

    # ================================================================== round 2 additions
    # ------------------------------------------------------------------ sampler-code
    out("import numpy as np\nlogits = np.array([1.5, 4.0, -2.0, 3.9])\np = np.exp(logits) / np.exp(logits).sum()\nprint(int(np.argmax(logits)), int(np.argmax(p)))",
        ["1 1", "1 3", "3 1", "0 0"], 0,
        "Softmax is monotonic: a bigger logit always gives a bigger probability.",
        "Greedy decoding can take the argmax of the raw logits and skip the softmax entirely: the winner is the same token. Real greedy decoders do exactly that to save a little work. The close 3.9 runner-up only matters once you sample.",
        topic="sampler-code", level=1),
    fill("In PyTorch, to draw a token index from a probability vector probs you call torch.____(probs, num_samples=1).", "multinomial",
         "It samples from a categorical distribution.",
         "torch.multinomial(probs, 1) samples an index with probability proportional to probs. The probabilities don't have to sum exactly to 1, but they must be non-negative and finite. NaN from a bad temperature makes it raise an error.",
         topic="sampler-code", level=2),
    tf("Top-k sampling with k = 1 behaves the same as greedy decoding.", True,
       "How many candidates are left to sample from?",
       "With k = 1 only the most likely token survives, and after renormalising it has probability 1, so 'sampling' always picks it. That's a quick way to make a sampler deterministic for a debugging run.",
       topic="sampling", level=1),
    out("import numpy as np\nprobs = np.array([0.5, 0.2, 0.15, 0.1, 0.05])\nk = 2\nkeep = np.argsort(probs)[::-1][:k]\np = np.zeros_like(probs); p[keep] = probs[keep]\nprint(np.round(p / p.sum(), 3).tolist())",
        ["[0.714, 0.286, 0.0, 0.0, 0.0]", "[0.5, 0.2, 0.0, 0.0, 0.0]", "[0.5, 0.5, 0.0, 0.0, 0.0]", "[0.0, 0.0, 0.15, 0.1, 0.05]"], 0,
        "After filtering, the survivors must sum to 1 again.",
        "Top-k keeps 0.5 and 0.2 and renormalises them over their total of 0.7: 0.5/0.7 = 0.714 and 0.2/0.7 = 0.286. The top token's relative lead stays the same, but it now gets 71% instead of 50%. Forgetting to renormalise is a classic bug (see the next trap).",
        topic="sampler-code", level=3),
    out("import numpy as np\nprobs = np.array([0.1, 0.4, 0.2, 0.3])\norder = np.argsort(probs)[::-1]                 # [1, 3, 2, 0]\ncum = np.cumsum(probs[order])                   # [0.4, 0.7, 0.9, 1.0]\nkeep = order[(cum - probs[order]) < 0.7]        # mass BEFORE this token < p\nprint(sorted(keep.tolist()))",
        ["[1, 3]", "[1, 2, 3]", "[1]", "[0, 1, 2, 3]"], 0,
        "A token is kept if the tokens ranked above it have not already reached p.",
        "Sorted probabilities are 0.4 (id 1), 0.3 (id 3), 0.2, 0.1. The mass before id 1 is 0 and before id 3 is 0.4, both under 0.7, so they're kept. The mass before id 2 is 0.7, which isn't below 0.7, so it's dropped. Using cum < p instead (without subtracting) would drop id 3 too. When the boundary is exact like this, off-by-one choices in the code decide whether the boundary token survives.",
        diagram="""
 sorted:   0.4   0.3 | 0.2   0.1
 cum:      0.4   0.7 | 0.9   1.0
           keep  keep| drop  drop   (p = 0.7)
""",
        topic="sampler-code", level=3),
    out("import numpy as np\nlogits = np.array([3.0, 2.0, 1.0, 0.0, -1.0])\nfor T in (0.5, 1.0, 2.0):\n    p = np.exp(logits / T); p /= p.sum()\n    cum = np.cumsum(np.sort(p)[::-1])\n    print(T, int((cum - np.sort(p)[::-1] < 0.9).sum()))",
        ["0.5 2\n1.0 3\n2.0 4", "0.5 3\n1.0 3\n2.0 3", "0.5 4\n1.0 3\n2.0 2", "0.5 1\n1.0 2\n2.0 5"], 0,
        "Temperature is applied before top-p here. A flatter distribution needs more tokens to reach 0.9.",
        "With top_p = 0.9 fixed, the nucleus grows from 2 to 3 to 4 tokens as T rises, because flatter probabilities need more tokens to cover 90%. So temperature and top-p interact: raising T widens the nucleus too. That's why the usual advice is to tune one of them and leave the other at its default.",
        topic="sampler-code", level=3),
    out("import numpy as np\nrng = np.random.default_rng(0)\nprobs = np.array([0.5, 0.3, 0.2])\nprobs[2] = 0.0                          # top-k = 2, but no renormalise\nprint(rng.choice(3, p=probs))",
        ["ValueError", "0", "1", "2"], 0,
        "What does NumPy check about p?",
        "After zeroing a token the probabilities sum to 0.8, and rng.choice raises ValueError: probabilities do not sum to 1. torch.multinomial would quietly accept unnormalised weights, so the same bug can hide in PyTorch code and only fail when you port it. Always renormalise after filtering, or filter logits to -inf and softmax afterwards.",
        topic="sampler-code", level=4),
    out("import numpy as np\nlogits = np.array([2.0, 1.0, 0.0])\nwith np.errstate(all='ignore'):\n    z = logits / 0.0\n    p = np.exp(z - z.max())\nprint(z.tolist(), p.tolist())",
        ["[inf, inf, nan] [nan, nan, nan]", "[inf, inf, -inf] [1.0, 0.0, 0.0]", "[2.0, 1.0, 0.0] [1.0, 0.37, 0.14]", "ZeroDivisionError"], 0,
        "In NumPy floats, x / 0.0 gives inf for x > 0 and nan for 0 / 0.",
        "Dividing by T = 0 gives inf, inf and nan (0/0), and inf − inf is also nan, so everything turns into NaN. That is why 'temperature 0' is never implemented as a real division: samplers check for T == 0 (or a tiny T) and switch to argmax. Plain Python floats would raise ZeroDivisionError, but NumPy arrays don't.",
        analogy="Like a divide-by-zero guard in a pricing function: the special case has to be handled before the formula, not patched afterwards.",
        topic="sampler-code", level=4),
    mcq("A typical LLM sampler applies these steps to each step's logits. Which order is the common one (as in popular open-source generation libraries)?",
        ["Penalties -> temperature -> top-k -> top-p -> sample",
         "Temperature -> top-k -> top-p -> penalties -> sample",
         "Top-p -> top-k -> temperature -> penalties -> sample",
         "Penalties -> temperature -> sample -> top-k -> top-p"], 0,
        "Which steps change the scores, and which ones cut the candidate set?",
        "Penalties adjust the logits first, temperature rescales them, then top-k/top-p filter on the resulting distribution, and finally you sample. Penalties applied after the filters could no longer bring a better token back in, and a filter after sampling does nothing. The order matters: top-p after temperature gives a different nucleus than top-p before it, and some engines do put temperature after the filters. When two servers give different outputs for the 'same' settings, a different order is a common cause.",
        diagram="""
 logits -> penalties -> /T -> top-k -> top-p -> softmax -> sample
""",
        topic="sampler-code", level=3),
    out("import torch\nprobs = torch.tensor([0.5, 0.3, 0.2])\ntorch.manual_seed(42); a = torch.multinomial(probs, 6, replacement=True)\ntorch.manual_seed(42); b = torch.multinomial(probs, 6, replacement=True)\nc = torch.multinomial(probs, 6, replacement=True)\nprint(torch.equal(a, b), torch.equal(a, c))",
        ["True False", "True True", "False False", "False True"], 0,
        "c is drawn without re-seeding: the generator has moved on.",
        "Re-seeding resets the random generator, so a and b match. c continues from where b left off, so it differs. Seeds make sampling repeatable on one machine and one library version. They don't remove variation coming from changes in batching or hardware.",
        topic="determinism", level=3),

    # ------------------------------------------------------------------ structured-output
    mcq("Your backend must parse the model's reply into an object with fields name and age. The most reliable approach is:",
        ["Use the API's JSON-schema feature, and still validate the result",
         "Use the API's JSON-schema feature, and skip validation to save time",
         "Ask for JSON in the prompt, and call json.loads with no error handling",
         "Ask for plain text, and pull the name and age out with a regex"], 0,
        "Treat model output like untrusted user input.",
        "Structured-output modes make the model produce text that fits your schema, and validation (e.g. a Pydantic model) catches anything left over. A prompt alone works most of the time, but 'most of the time' means parse errors in production. Never send raw model text straight into your code paths.",
        analogy="Like validating a request body on an API endpoint even though your own frontend sent it.",
        topic="structured-output", level=1),
    mcq("A provider's basic 'JSON mode' (no schema supplied) guarantees that the reply:",
        ["Is valid JSON, but may lack your fields or types",
         "Is valid JSON, with your fields but not your types",
         "Is valid JSON, even when max_tokens cuts it short",
         "Is valid JSON, with every value checked for truth"], 0,
        "Valid JSON and correct JSON are different things.",
        "Basic JSON mode only constrains the syntax. {\"foo\": 1} is valid JSON but is missing your name field. Schema-constrained modes go further, but even then the values can be wrong, and a reply cut off by max_tokens can be incomplete. Keep schema validation and a retry path.",
        topic="structured-output", level=2),
    out("import numpy as np\nlogits = np.array([2.0, 1.0, 0.5])\nbias = np.array([-100.0, 0.0, 0.0])        # ban token 0\np = np.exp(logits + bias); p /= p.sum()\nprint(np.round(p, 3).tolist())",
        ["[0.0, 0.622, 0.378]", "[0.0, 0.5, 0.5]", "[0.665, 0.245, 0.09]", "[0.0, 1.0, 0.0]"], 0,
        "A logit of -98 is effectively minus infinity.",
        "A logit bias is added before the softmax. -100 makes token 0 practically impossible, and the rest renormalise: e^1/(e^1 + e^0.5) ≈ 0.622. That's how APIs let you ban words or force a choice among labels. It works on token ids, so a word that splits into several tokens needs every piece handled.",
        topic="structured-output", level=2),
    out("import numpy as np\nvocab = ['yes', '7', 'no', '3', '{']\nlogits = np.array([4.0, 1.0, 3.5, 2.0, 0.5])\nallowed = np.array([t.isdigit() for t in vocab])\nmasked = np.where(allowed, logits, -np.inf)\nprint(vocab[int(np.argmax(masked))], vocab[int(np.argmax(logits))])",
        ["3 yes", "7 yes", "yes yes", "3 3"], 0,
        "Only digit tokens survive the mask.",
        "Constrained decoding sets the logits of disallowed tokens to -inf and then picks or samples from what's left. Without the mask the model would say 'yes'. With it, the best digit is '3' (logit 2.0 beats 1.0). Grammar- and schema-constrained generation is this same trick, with the allowed set recomputed at every step.",
        topic="structured-output", level=3),
    mcq("How do grammar- or schema-constrained decoders guarantee output that matches a JSON schema?",
        ["They mask every token that can't legally come next, at each step",
         "They generate freely, then retry until the JSON parses correctly",
         "They fine-tune the model on the schema before the first request",
         "They generate freely, then delete any characters that break the schema"], 0,
        "Think of a state machine walking alongside the generation loop.",
        "The schema is compiled into a grammar or finite-state machine. At each step only tokens that keep the text a valid prefix are allowed, so the output can't break the schema (unless it is cut off by max_tokens). Retry loops work but waste tokens and latency, and deleting characters can silently change the meaning.",
        diagram="""
 state: after '{"age": '
 allowed: digits, '-'      blocked: letters, '}'
 logits[blocked] = -inf -> sample -> advance FSM
""",
        topic="structured-output", level=3),
    tf("Constraining generation to a JSON schema guarantees the field values are correct, not just well-formed.", False,
       "The mask controls the shape of the text, not the truth.",
       "The constraint only rules out invalid tokens. The model still picks among valid ones, so it can fill \"age\": 250 or invent a name. Use schema constraints for syntax and checks (ranges, enums, grounding) for content.",
       topic="structured-output", level=3),
    mcq("Building a token mask for a grammar is harder than it looks mainly because:",
        ["One token can span several grammar symbols, so its whole string must be checked",
         "One grammar symbol always needs several tokens, so masks can't be computed early",
         "The vocabulary has no tokens for quotes or braces, so they have to be added later",
         "The grammar is only known once the reply is finished, so each mask is a guess"], 0,
        "Compare the units the grammar uses with the units the model emits.",
        "A token is allowed only if its entire string keeps the text a valid prefix. With 100k+ tokens, checking them all at every step is slow, so libraries precompute, for each grammar state, which tokens are valid. Token boundaries also create bias: forcing an odd split (e.g. a '\"' token then a separate 'name' token) can push the model off the tokenisations it saw in training. For example, a single token can hold both a closing quote and a closing brace.",
        topic="structured-output", level=4),
    mcq("A schema-constrained extractor returns {\"answer\": ..., \"reasoning\": ...}. Accuracy improves noticeably when you swap the field order to {\"reasoning\": ..., \"answer\": ...}. Why?",
        ["With answer first, the model commits before it writes any reasoning",
         "With answer first, the JSON parser throws the second field away",
         "With reasoning first, the model can revise the answer after writing it",
         "With reasoning first, the reply is shorter, so fewer errors creep in"], 0,
        "The model can only use tokens it has already generated.",
        "Each token is conditioned only on earlier tokens. Put the answer first and it is chosen without the benefit of any reasoning, and the reasoning that follows is a post-hoc story. Field order in a schema is a real prompt-engineering choice, not cosmetic.",
        topic="structured-output", level=4),

    # ------------------------------------------------------------------ decoding / sampling extras
    out("import math\nstep1 = {'A': 0.5, 'B': 0.4, 'C': 0.1}\nstep2 = {'A': {'x': 0.4, 'y': 0.35, 'z': 0.25}, 'B': {'x': 0.9, 'y': 0.05, 'z': 0.05},\n         'C': {'x': 1.0, 'y': 0.0, 'z': 0.0}}\ngreedy = max(step1, key=step1.get); greedy += max(step2[greedy], key=step2[greedy].get)\nbeams = sorted(step1, key=step1.get, reverse=True)[:2]          # width 2\ncands = {b + t: math.log(step1[b]) + math.log(p) for b in beams for t, p in step2[b].items() if p}\nbest = max(cands, key=cands.get)\nprint(greedy, best, round(math.exp(cands[best]), 2))",
        ["Ax Bx 0.36", "Ax Ax 0.2", "Bx Bx 0.36", "Ax Cx 0.1"], 0,
        "Greedy commits to A; the beam also keeps B alive.",
        "Greedy picks A (0.5), then x: 0.5 × 0.4 = 0.20. Beam width 2 keeps A and B, and B then x scores 0.4 × 0.9 = 0.36, a better sequence. Note that C → x (0.1 × 1.0) never gets in, because C was pruned at step 1: beam search is still a heuristic, just a wider one.",
        diagram="""
        A(.5) -> x(.4)  = .20   <- greedy
 start
        B(.4) -> x(.9)  = .36   <- beam wins
        C(.1)  pruned at width 2
""",
        topic="decoding", level=3),
    out("short = [-0.7, -0.7]                 # log-probs of a 2-token answer\nlong_ = [-0.4, -0.4, -0.4, -0.4]      # log-probs of a 4-token answer\nfor alpha in (0.0, 1.0):\n    s = sum(short) / len(short) ** alpha\n    l = sum(long_) / len(long_) ** alpha\n    print(alpha, 'short' if s > l else 'long')",
        ["0.0 short\n1.0 long", "0.0 long\n1.0 short", "0.0 short\n1.0 short", "0.0 long\n1.0 long"], 0,
        "alpha = 0 is the raw sum; alpha = 1 is the mean per token.",
        "Raw sums: −1.4 (short) beats −1.6 (long), because every extra token adds a negative term. Dividing by length^alpha with alpha = 1 compares per-token averages: −0.7 vs −0.4, so the long answer wins. Without length normalisation, beam search favours truncated outputs. alpha is usually tuned between 0.6 and 1.0.",
        topic="decoding", level=3),
    tf("Beam search with beam width 1 is the same as greedy decoding.", True,
       "Keep only the single best partial sequence each step.",
       "With one beam you extend only the best sequence with its best next token, which is exactly greedy. A wider beam is the only thing that lets beam search recover from a locally bad first choice.",
       topic="decoding", level=2),
    mcq("Beam-search summaries keep repeating the same phrase ('the company said the company said…'). Which setting directly blocks this?",
        ["Setting no_repeat_ngram_size to 3",
         "Raising the beam width from 4 to 16",
         "Setting the temperature to 0",
         "Raising max_new_tokens to 500"], 0,
        "Ban the repeat itself.",
        "no_repeat_ngram_size=3 forbids any 3-gram from appearing twice, by setting the logit of any token that would complete an already-seen one to -inf. A wider beam often makes repetition worse, and temperature has no effect on deterministic beam search. The cost is that legitimate repeats (names, 'New York') are blocked too, so keep n around 3 to 4.",
        topic="decoding", level=3),
    mcq("In a hand-written beam search, a hypothesis that emits EOS should be:",
        ["Set aside with its normalised score while other hypotheses keep expanding",
         "Kept in the beam and extended with more tokens until all of them reach EOS",
         "Deleted from the beam, because an early EOS means that the sequence failed",
         "Returned at once as the result, because the first to finish scores the best"], 0,
        "What goes wrong if it keeps growing, or if it ends the whole search?",
        "If finished beams keep extending, you get text after EOS. If you stop at the first EOS, you return the shortest hypothesis, which is often not the best one. Correct implementations keep finished hypotheses aside, refill the beam, and stop once no live beam can beat the best finished score (or at max length).",
        topic="decoding", level=4),
    tf("For machine translation, increasing the beam width from 5 to 100 reliably improves translation quality.", False,
       "Higher model probability is not the same as better text.",
       "Very wide beams find sequences the model scores higher but that are often shorter or degenerate (even empty), so quality drops: the 'beam search curse'. That's why production MT uses small beams (4-5) with length normalisation. It shows the model's probabilities and human quality don't line up at the extremes.",
       topic="decoding", level=4),
    out("import numpy as np\np = np.full(2000, 0.4)            # prob of each token in a 2000-token text\nprint(np.prod(p), round(float(np.log(p).sum()), 1))",
        ["0.0 -1832.6", "1e-796 -1832.6", "0.0 -inf", "8e-797 -795.9"], 0,
        "The smallest positive float64 is about 5e-324.",
        "0.4^2000 ≈ 10^-796, far below float64's smallest value, so the product underflows to 0.0. Every sequence would then score 0 and you couldn't rank them. Summing log-probabilities (−1832.6) keeps full precision, which is why beam search and perplexity always work in log space.",
        topic="decoding", level=4),
    out("import torch\nlogits = torch.tensor([2.0, -1.0, 0.5])      # tokens 0 and 1 already generated\nseen = torch.tensor([0, 1])\npenalty = 1.5\nx = logits[seen]\nlogits[seen] = torch.where(x > 0, x / penalty, x * penalty)\nprint([round(v, 3) for v in logits.tolist()])",
        ["[1.333, -1.5, 0.5]", "[1.333, -0.667, 0.5]", "[3.0, -1.5, 0.5]", "[1.333, -1.0, 0.5]"], 0,
        "Dividing a negative logit would move it toward zero, i.e. make it MORE likely.",
        "A multiplicative repetition penalty divides positive logits and multiplies negative ones, so both move down. 2.0 → 1.333 and −1.0 → −1.5, while the unseen token keeps 0.5. Dividing −1.0 by 1.5 (giving −0.667) is the classic sign bug: it boosts tokens you meant to penalise.",
        topic="sampling", level=3),
    out("logits = {'cat': 2.0, 'dog': 1.8, 'fox': 0.5}\ncounts = {'cat': 3, 'dog': 1}           # times already in the output\nfp, pp = 0.3, 0.5                        # frequency, presence penalty\nadj = {t: l - counts.get(t, 0) * fp - (counts.get(t, 0) > 0) * pp for t, l in logits.items()}\nprint({t: round(v, 2) for t, v in adj.items()}, max(adj, key=adj.get))",
        ["{'cat': 0.6, 'dog': 1.0, 'fox': 0.5} dog", "{'cat': 1.1, 'dog': 1.3, 'fox': 0.5} dog", "{'cat': 0.6, 'dog': 1.0, 'fox': 0.5} cat", "{'cat': 2.0, 'dog': 1.8, 'fox': 0.5} cat"], 0,
        "Frequency scales with the count; presence is a flat one-off charge.",
        "cat: 2.0 − 3·0.3 − 0.5 = 0.6. dog: 1.8 − 0.3 − 0.5 = 1.0. fox is unseen and stays 0.5. The favourite flips from cat to dog. Additive penalties like these (common in LLM APIs) subtract from the logit, so they don't have the sign problem of the multiplicative kind.",
        topic="sampling", level=3),
    mcq("You turn on a strong repetition penalty for a RAG app that answers questions about code. Answers get worse. The most likely reason is:",
        ["The penalty also hits tokens that should repeat, such as variable names",
         "The penalty raises the temperature, so the model samples unlikely tokens",
         "The penalty shortens the context, so the retrieved code is cut off early",
         "The penalty applies only to the prompt, so the reply can repeat itself"], 0,
        "Which tokens appear in both the context and a good answer?",
        "Penalties usually count tokens from the prompt as well as the output. In RAG and code, the correct answer often copies identifiers and phrases from the context, so penalising them pushes the model toward paraphrases and typos ('user_id' → 'userId'). Use mild penalties, or apply them only to generated tokens.",
        topic="sampling", level=4),

    # ------------------------------------------------------------------ loop / perplexity / cost / latency extras
    out("import torch\nimport torch.nn.functional as F\ntokens = torch.tensor([[5, 8, 2, 9]])\nlogits = torch.full((1, 4, 10), -9.0)\nlogits[0, torch.arange(4), tokens[0]] = 9.0       # model 'predicts' the current token\ngood = F.cross_entropy(logits[:, :-1].reshape(-1, 10), tokens[:, 1:].reshape(-1))\nbug = F.cross_entropy(logits.reshape(-1, 10), tokens.reshape(-1))\nprint(round(good.item(), 2), round(bug.item(), 4))",
        ["18.0 0.0", "0.0 18.0", "18.0 18.0", "0.0 0.0"], 0,
        "Position t's logits must be scored against token t+1.",
        "A model that just copies its input is terrible at next-token prediction (loss 18 with the shift), but if you forget to shift the labels it scores a perfect 0. The same thing happens with a missing causal mask: the loss looks amazing and generation is garbage. Libraries shift internally when you pass labels=input_ids, so shifting again yourself is the opposite bug.",
        diagram="""
 inputs:   5   8   2   (9)
 targets:  8   2   9        <- logits[:, :-1] vs tokens[:, 1:]
""",
        topic="autoregressive", level=4),
    out("n = 1000\nno_cache = sum(range(1, n + 1))     # step t re-processes t tokens\nwith_cache = n                       # each step processes 1 new token\nprint(no_cache, no_cache // with_cache)",
        ["500500 500", "1000000 1000", "500500 1000", "1000 1"], 0,
        "1 + 2 + … + n = n(n+1)/2.",
        "Without a cache, step t runs the whole prefix again, so generating n tokens processes about n²/2 token positions. With a KV cache each step processes only the new token, n in total, about 500x less work here. (Each cached step still attends over all t keys, but the expensive projections and FFN run once per token.)",
        topic="autoregressive", level=3),
    fill("Generation usually stops when the model emits the special end-of-sequence token, abbreviated ____.", "EOS",
         "Three capital letters.",
         "EOS (end of sequence), e.g. </s> or <|endoftext|>. Chat models also have end-of-turn tokens. If the tokenizer config has the wrong EOS id, the model rambles on until max_tokens.",
         topic="autoregressive", level=1),
    out("import math\nloss = 2.0                      # mean cross-entropy per token (nats)\nprint(round(math.exp(loss), 2))",
        ["7.39", "4.0", "2.0", "0.14"], 0,
        "Perplexity is exp of the average negative log-likelihood.",
        "The training loss of a language model is the mean NLL per token, so perplexity = e^2.0 ≈ 7.39: the model is about as unsure as picking uniformly from 7.4 tokens. If the loss is in bits (log base 2), use 2^loss instead, and mixing up the two is a common reporting bug.",
        topic="perplexity", level=2),
    out("import numpy as np\nlogp = np.log(np.array([0.25, 0.25, 0.25, 0.25]))   # 4 real tokens\npad = np.zeros(4)                                     # 4 pad tokens, log(1) = 0\nprint(round(float(np.exp(-logp.mean())), 2), round(float(np.exp(-np.concatenate([logp, pad]).mean())), 2))",
        ["4.0 2.0", "4.0 4.0", "2.0 4.0", "4.0 16.0"], 0,
        "The pad entries add zeros to the sum but count in the mean.",
        "On the real tokens perplexity is 4. Including padding positions (scored as log 1 = 0, or simply not masked) halves the average NLL, so 'perplexity' drops to 2. That's a fake improvement that grows with the amount of padding in the batch. Mask pads out of the loss (ignore_index=-100) and average over real tokens only.",
        topic="perplexity", level=4),
    out("turn = 200                      # new tokens added per turn (user + reply)\ntotal, ctx = 0, 0\nfor t in range(1, 6):\n    ctx += turn\n    total += ctx                 # whole history is re-sent as input each turn\nprint(ctx, total)",
        ["1000 3000", "1000 1000", "200 1000", "1000 5000"], 0,
        "Turn 5 sends 1,000 tokens, but turn 1 through 4 also sent their own history.",
        "Chat APIs are stateless, so every call re-sends the whole conversation. Input tokens billed are 200 + 400 + 600 + 800 + 1000 = 3,000, which grows quadratically with the number of turns. This is why long chats get expensive, and why prompt caching, summarising old turns and trimming history matter.",
        analogy="Like a REST API with no session: every request carries the entire cart, so long carts cost more per call.",
        topic="tokens-cost", level=2),
    out("price_in, cached_mult = 3.00, 0.10      # $ per 1M input tokens; cache hits bill at 10%\nprefix, fresh, calls = 9000, 1000, 1000\nno_cache = (prefix + fresh) * calls * price_in / 1e6\nwith_cache = (prefix * cached_mult + fresh) * calls * price_in / 1e6\nprint(round(no_cache, 2), round(with_cache, 2))",
        ["30.0 5.7", "30.0 3.0", "30.0 27.3", "3.0 0.57"], 0,
        "Only the repeated prefix gets the discount.",
        "Without caching: 10,000 × 1,000 × $3/1M = $30. With a 9,000-token shared prefix billed at 10%: (900 + 1,000) × 1,000 × $3/1M = $5.70. Caching works only on an identical PREFIX, so put the stable parts (system prompt, tools, documents) first and the per-request parts last.",
        topic="tokens-cost", level=3),
    mcq("A 'reasoning' model returns a 150-token answer, but the bill shows 2,400 output tokens and the request once failed with finish_reason='length' and an empty answer. What's going on?",
        ["Hidden reasoning tokens are billed as output and use up the token limit",
         "Hidden system prompts are billed as output and use up the token limit",
         "The prompt tokens are billed twice, once as input and once as output",
         "The answer is billed by character, so 150 tokens become about 2,400"], 0,
        "What does this kind of model produce before its answer?",
        "Reasoning models generate long internal chains of thought. They are billed as output (the expensive side) and use up max_tokens, so a tight limit can run out before the visible answer starts. Budget for reasoning tokens, set limits generously or use the API's reasoning-effort control, and watch the usage fields, not just the visible text.",
        topic="tokens-cost", level=4),
    mcq("Turning on streaming in your chat UI mainly:",
        ["Shows tokens as they're made, so the wait feels shorter",
         "Makes each token faster, so the full reply ends sooner",
         "Sends fewer tokens in total, so each reply costs less",
         "Lets the model revise tokens that are already on screen"], 0,
        "What the user sees vs what the GPU does.",
        "With streaming the user sees the first words after the time to first token instead of after the whole reply. The GPU does the same work. It's the same idea as progressive page rendering. You do need to handle partial output, for example a stop sequence or invalid JSON arriving midway.",
        topic="latency", level=2),
    out("weights_gb, bw = 16, 2000              # fp16 8B model, GPU GB/s\nkv_gb_per_seq = 0.5                      # KV cache read per step per sequence\nfor batch in (1, 32):\n    step = (weights_gb + batch * kv_gb_per_seq) / bw   # seconds per decode step\n    print(batch, round(1 / step), round(batch / step))",
        ["1 121 121\n32 62 2000", "1 125 125\n32 125 4000", "1 121 121\n32 4 121", "1 125 125\n32 4 125"], 0,
        "Each step reads the weights once (shared by the batch) plus each sequence's own KV cache.",
        "At batch 1 a step reads 16.5 GB: about 121 tokens/s. At batch 32 it reads 16 + 16 = 32 GB per step, so each user gets about 62 tokens/s, but the GPU produces 2,000 tokens/s in total. Batching shares the weight reads, and KV-cache reads limit how far it scales. That's the throughput-vs-latency dial every serving team tunes.",
        topic="latency", level=4),
    mcq("What is 'continuous batching' (in-flight batching) in LLM serving?",
        ["Requests join and leave the running batch at every decode step",
         "Requests wait until a full batch is ready, then all start together",
         "Requests are split across GPUs, with one layer placed on each",
         "Requests with identical prompts are merged and answered only once"], 0,
        "Static batches wait for their slowest member.",
        "With static batching, a 20-token reply waits for a 2,000-token reply in the same batch, and new users queue up. Continuous batching schedules at the level of each step: slots free up the moment a sequence ends. That's a large throughput gain and the reason modern servers use it. Paired with paged KV memory, it's the core of vLLM-style engines.",
        analogy="Like a ride where a seat opens the moment one rider leaves, instead of waiting for the whole car to empty.",
        topic="latency", level=3),
    out("chunks = ['The answer', ' is 4', '2.\\n', '\\nQ', ': next']\nstop, buf, shown = '\\n\\n', '', ''\nfor c in chunks:\n    buf += c\n    if stop in buf:\n        shown = buf.split(stop)[0]; break\nprint(repr(shown))",
        ["'The answer is 42.'", "'The answer is 42.\\n'", "''", "'The answer is 42.\\n\\nQ'"], 0,
        "The stop string '\\n\\n' is split across two streamed chunks.",
        "The two newlines arrive in different chunks, so checking each chunk alone would miss the stop. Matching on the accumulated text catches it and cuts the output before the stop string. A streaming server must also hold back a partial match (a trailing '\\n') before sending it, or the client sees text that should have been cut.",
        topic="stopping-context", level=3),
    mcq("Your fine-tuned chat model works in the training notebook but gives rambling, odd replies behind your server. The prompt is built by hand as 'User: … Assistant:'. Most likely cause?",
        ["The prompt doesn't match the chat template the model was trained on",
         "The server rounds the weights differently from the training notebook",
         "The model still needs preference tuning before it can hold a dialogue",
         "The server uses a KV cache, which changes what the model can attend to"], 0,
        "What differs between the notebook's input and the server's input?",
        "Chat models are trained with exact role markers and end-of-turn tokens. A hand-rolled format is out of distribution, so the model may not know where its turn ends and keeps going. Build prompts with the tokenizer's apply_chat_template (or the server's chat endpoint), and check that the EOS / end-of-turn token is set as a stop token.",
        topic="training-pipeline", level=3),
    mcq("For a RAG answer, which check most directly detects a hallucinated claim?",
        ["Checking each claim against the retrieved passages",
         "Checking that the answer cites at least one passage",
         "Running the prompt again at temperature 0 to compare",
         "Counting hedging phrases such as 'I think' or 'maybe'"], 0,
        "What makes a claim a hallucination when sources were supplied?",
        "Groundedness checks (an NLI model, an LLM judge, or citation matching) test whether each statement is supported by the context. A citation can point to a passage that doesn't support the claim, and re-running at temperature 0 can give the same confident mistake again. This check is the core metric in RAG evaluation suites.",
        topic="hallucination", level=3),
    mcq("You sample the same factual question 10 times at temperature 1. In 9 samples the model gives the same birth year; in another question, 10 samples give 6 different years. What does this suggest?",
        ["Disagreement across samples is a warning sign: distrust the second answer",
         "Agreement across samples is a warning sign: distrust the first answer",
         "Disagreement only reflects the random seed: trust both answers equally",
         "Agreement proves that a fact is true: publish the first answer unchecked"], 0,
        "When a model actually knows a fact, does it change its mind between samples?",
        "Self-consistency / sampling-based checks (and 'semantic entropy', which groups answers by meaning) use agreement as a confidence estimate: known facts are stable, guesses scatter. It costs N calls, so use it for high-stakes answers, and abstain or retrieve more when agreement is low. Agreement is evidence, not proof: a model can repeat the same wrong fact every time.",
        topic="hallucination", level=4),
    mcq("For speculative decoding, the draft model must:",
        ["Share the target model's vocabulary, so token ids mean the same",
         "Match the target model's size, so both take equally long per token",
         "Use different training data, so its mistakes differ from the target's",
         "Run on a different GPU, so the two models never compete for memory"], 0,
        "What exactly does the draft hand over to the target?",
        "The target scores the drafted token ids in one forward pass, and that only makes sense if both models share a vocabulary. That's why drafts are usually smaller models from the same family, or extra prediction heads on the target itself. A draft with a different tokenizer needs slow re-tokenising and loses most of the gain.",
        topic="inference-opt", level=3),
    tf("Speculative decoding gives its biggest speed-up when the draft model's proposals are usually rejected.", False,
       "What does each rejection cost?",
       "Each rejected token wastes draft work, and you fall back to roughly one target token per verify pass. The speed-up comes from accepting several drafted tokens per pass, so a high acceptance rate (a draft that closely matches the target, on predictable text like code) is what matters.",
       topic="inference-opt", level=3),
    out("import numpy as np\np = np.array([0.6, 0.3, 0.1])     # target (big) model\nq = np.array([0.3, 0.3, 0.4])     # draft model\naccept = np.minimum(1, p / q)     # chance to keep a drafted token\nprint(np.round(accept, 3).tolist(), round(float((q * accept).sum()), 3))",
        ["[1.0, 1.0, 0.25] 0.7", "[2.0, 1.0, 0.25] 1.0", "[1.0, 1.0, 0.25] 0.75", "[0.5, 1.0, 4.0] 0.7"], 0,
        "A token the draft over-proposes (q > p) is accepted only with probability p/q.",
        "A drafted token x is kept with probability min(1, p(x)/q(x)). Token 2 is over-proposed (0.4 vs 0.1), so it is kept only 25% of the time. The overall acceptance rate is Σ q·min(1, p/q) = Σ min(p, q) = 0.3 + 0.3 + 0.1 = 0.7. The closer the draft is to the target, the higher this rate and the bigger the speed-up.",
        topic="inference-opt", level=4),
    out("import numpy as np\np = np.array([0.6, 0.3, 0.1]); q = np.array([0.3, 0.3, 0.4])\nr = np.maximum(p - q, 0)\nprint(np.round(r / r.sum(), 3).tolist())",
        ["[1.0, 0.0, 0.0]", "[0.6, 0.3, 0.1]", "[0.3, 0.3, 0.4]", "[0.5, 0.0, 0.5]"], 0,
        "On rejection, resample from where the target wants MORE mass than the draft gave.",
        "On a rejection, speculative sampling draws from norm(max(0, p − q)). Here only token 0 is under-proposed (0.6 vs 0.3), so the resample is always token 0. This correction is what makes the final output exactly the target distribution. Resampling from p itself (a common simplification) would over-weight tokens the draft already covers.",
        topic="inference-opt", level=4),
    mcq("A team sees a 2.5x speed-up from speculative decoding at batch size 1, but almost none at batch size 64 on the same GPU. Why?",
        ["At large batch the GPU is compute-bound, so checking drafts isn't nearly free",
         "At large batch the GPU is memory-bound, so checking drafts isn't nearly free",
         "At large batch the draft model is skipped, because it handles only one sequence",
         "At large batch the acceptance rate falls to zero, because the prompts differ"], 0,
        "Speculation spends spare compute to save memory-bound steps.",
        "At batch 1, decode is memory-bound: checking 5 tokens costs about the same as generating 1, so accepted drafts are nearly free. At high batch the GPU's FLOPs are already in use, so the extra verification and draft work compete with real tokens. Speculation helps latency-sensitive, low-concurrency serving most, so measure at your production batch size.",
        topic="inference-opt", level=4),
]
