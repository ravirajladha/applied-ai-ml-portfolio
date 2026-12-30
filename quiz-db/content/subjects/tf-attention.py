from helpers import mcq, tf, out, fill, lesson

SUBJECT = "tf-attention"

TOPICS = [
    ("why-attention", "Why RNNs struggled, the attention idea"),
    ("qkv", "Query, Key, Value"),
    ("sdpa", "Scaled dot-product attention"),
    ("shapes-masks", "Shapes and causal masking"),
    ("self-cross", "Self vs cross attention"),
    ("multi-head", "Multi-head attention"),
    ("positions", "Positional encodings"),
    ("block", "The transformer block"),
    ("architectures", "Encoder-only, decoder-only, encoder-decoder"),
    ("params-cost", "Parameter counting and O(n^2) cost"),
    ("efficiency", "KV cache, FlashAttention, MQA/GQA"),
    ("long-context", "Long context: windows, sinks, RoPE scaling"),
    ("attn-code", "Writing and debugging attention code"),
]

LESSONS = {
    "why-attention": lesson(
        "Attention replaced the older way of reading text one word at a time. Knowing what was "
        "wrong with that older way explains why every modern language model is built on attention.",
        ["An RNN (recurrent neural network) reads a sentence one token at a time and keeps a single "
         "running memory vector, so facts from early tokens fade after many update steps.",
         "Early translation models squeezed the whole source sentence into one fixed-size vector "
         "before decoding; long sentences did not fit, and this is called the bottleneck.",
         "Attention lets a token look directly at every other token and take a weighted mix of "
         "them, so any two tokens are one step apart however long the text is.",
         "An RNN's step 5 needs the result of step 4, so it cannot be parallelised; attention "
         "handles all tokens of a training sentence at once with matrix multiplies, which suits GPUs.",
         "The price: an RNN carries a fixed-size state while generating, but a transformer must "
         "keep something for every past token, so its memory grows with the length of the text."],
        example="""
Distance between token 1 and token 500

RNN:        t1 -> t2 -> t3 -> ... -> t500
            about 500 steps, memory fades on the way

Attention:  t500 scores t1 directly
            1 step, for any pair of tokens
""",
        lang="text",
        trap="Attention is not free. Every token scores every other token, so the work grows with "
             "the square of the length, while an RNN's work grows in a straight line."),
    "qkv": lesson(
        "Attention works like a search: each token asks a question and every token offers an "
        "answer. Query, key and value are the three roles in that search.",
        ["The query is what a token is looking for, the key is the label a token shows so others "
         "can match against it, and the value is the content it hands over when matched.",
         "A query is compared with every key to get one score per key; the output is a weighted "
         "mix of the value vectors, so keys only decide the weights and values supply the content.",
         "In self-attention Q, K and V all come from the same token vectors `X`, through three "
         "different learned weight matrices: `Q = X @ W_q`, `K = X @ W_k`, `V = X @ W_v`.",
         "The matrices are learned in training and then fixed, but the attention weights are "
         "computed fresh for each input, so the mixing changes with every sentence.",
         "Keys and values are separate because what makes a token relevant (say, being a noun) "
         "can differ from the information it should pass on (its meaning)."],
        example="""
import numpy as np
rng = np.random.default_rng(0)
X = rng.standard_normal((3, 8))   # 3 tokens, d_model = 8
W_q, W_k, W_v = (rng.standard_normal((8, 2))
                 for _ in range(3))
Q, K, V = X @ W_q, X @ W_k, X @ W_v
print(Q.shape, K.shape, V.shape)  # (3, 2) (3, 2) (3, 2)
print((Q @ K.T).shape)            # (3, 3) score per pair
""",
        trap="The attention weights are not learned parameters. Only `W_q`, `W_k`, `W_v` (and the "
             "output matrix) are trained; the weights are recomputed from Q and K for every input."),
    "sdpa": lesson(
        "One short formula is the heart of every transformer: `softmax(Q K^T / sqrt(d_k)) V`. "
        "Being able to work it by hand on tiny numbers makes the rest of the subject easy.",
        ["Step 1: the score of a query against a key is their dot product, so `Q @ K.T` gives one "
         "row of scores per query and one column per key.",
         "Step 2: divide every score by `sqrt(d_k)`, where `d_k` is the length of a query or key "
         "vector.",
         "Step 3: softmax over the keys (the last axis) turns each row of scores into positive "
         "weights that sum to 1; the key with the largest score gets the largest weight.",
         "Step 4: multiply the weights by V, so each output is a weighted average of the value "
         "vectors.",
         "Why scale: dot products of longer vectors spread more widely (variance about `d_k`). "
         "Large scores make softmax nearly one-hot, and then gradients are close to zero."],
        example="""
import numpy as np
q = np.array([2.0, 0.0])                # one query, d_k = 2
K = np.array([[2.0, 0.0], [0.0, 2.0]])  # two keys
V = np.array([100.0, 200.0])            # one value per key
s = K @ q / np.sqrt(2)                  # scaled scores
w = np.exp(s) / np.exp(s).sum()         # softmax
print(np.round(s, 3).tolist())          # [2.828, 0.0]
print(np.round(w, 3).tolist())          # [0.944, 0.056]
print(round(float(w @ V), 1))           # 105.6
""",
        trap="The divisor is `sqrt(d_k)`, not `d_k`. Dividing by `d_k` shrinks the scores far too "
             "much, so the weights come out almost equal and attention cannot focus on anything."),
    "shapes-masks": lesson(
        "Most attention bugs are shape or mask bugs. Two things to get right: the size of the "
        "weight matrix, and how a model is stopped from peeking at tokens it has not written yet.",
        ["The weight matrix has one row per query and one column per key, so self-attention on "
         "`T` tokens gives a `T x T` matrix per head; `d_model` does not appear in its shape.",
         "With a batch, scores have shape `(batch, T, T)` and the output has one vector per "
         "query: `(batch, T, d_v)`.",
         "A causal mask lets each token attend only to itself and earlier tokens; models that "
         "generate left to right need it in training so they cannot read the answer.",
         "`torch.triu(torch.ones(T, T), diagonal=1)` marks the future positions; `diagonal=1` "
         "starts above the main diagonal, so a token can still see itself.",
         "Blocked scores are set to `-inf` before softmax; `exp(-inf)` is 0, so those keys get "
         "weight 0 and the rest of the row still sums to 1."],
        example="""
import torch
T = 4
scores = torch.zeros(T, T)        # all scores equal
future = torch.triu(torch.ones(T, T), diagonal=1).bool()
print(future.int()[1].tolist())   # [0, 0, 1, 1] 1 = hidden
w = scores.masked_fill(future, float("-inf"))
w = w.softmax(dim=-1)
print(w[0].tolist())              # [1.0, 0.0, 0.0, 0.0]
print(w[1].tolist())              # [0.5, 0.5, 0.0, 0.0]
print(w[3].tolist())              # [0.25, 0.25, 0.25, 0.25]
""",
        trap="Zeroing weights after softmax is not masking: the hidden key has already taken its "
             "share, so the row no longer sums to 1. Put `-inf` on the scores before softmax."),
    "self-cross": lesson(
        "The same attention formula is used in two ways. The only difference is where the "
        "queries, keys and values come from.",
        ["In self-attention Q, K and V all come from one sequence, so each token gathers "
         "information from the other tokens of the same sequence.",
         "In cross-attention the queries come from one sequence and the keys and values from "
         "another, so one sequence reads from the other.",
         "In an encoder-decoder model (for example translation) the decoder supplies the queries "
         "and the encoder output supplies the keys and values: the word being written asks which "
         "source words matter now.",
         "Cross-attention weights have shape (number of queries, number of keys), for example "
         "target length by source length, so the matrix need not be square.",
         "The causal mask belongs to the decoder's self-attention; the source is fully known "
         "before decoding starts, so cross-attention hides only padding."],
        example="""
import torch
torch.manual_seed(0)
dec = torch.randn(1, 3, 16)    # 3 target tokens: queries
enc = torch.randn(1, 7, 16)    # 7 source tokens: K and V
s = dec @ enc.transpose(-2, -1) / 16 ** 0.5
w = s.softmax(dim=-1)
print(w.shape)                 # torch.Size([1, 3, 7])
print((w @ enc).shape)         # torch.Size([1, 3, 16])
""",
        trap="Swapping the roles. In cross-attention Q comes from the decoder; K and V come from "
             "the encoder. The output has one vector per decoder token, not per source token."),
    "multi-head": lesson(
        "A single attention pattern can follow only one kind of relationship at a time. "
        "Transformers run several small attentions side by side, called heads.",
        ["Each head has its own query, key and value projections and its own softmax, so one "
         "head can link a pronoun to its noun while another watches the previous token.",
         "The heads share the model width: `head_dim = d_model / n_heads`, for example 768 / 12 "
         "= 64, so `d_model` must be divisible by `n_heads`.",
         "In code the vectors are reshaped from `(B, T, d_model)` to `(B, n_heads, T, head_dim)` "
         "so that every head runs its own `T x T` attention in parallel.",
         "The head outputs are concatenated back to `d_model` and multiplied by an output matrix "
         "`W_O`, which mixes information across heads.",
         "Inside a head the scores are divided by `sqrt(head_dim)`, because the vectors that get "
         "dotted together have length `head_dim`, not `d_model`."],
        example="""
import torch
import torch.nn as nn
B, T, d, h = 1, 5, 12, 3
x = torch.zeros(B, T, d)
heads = x.view(B, T, h, d // h).transpose(1, 2)
print(heads.shape)        # torch.Size([1, 3, 5, 4])
for n in (1, 3):
    m = nn.MultiheadAttention(d, n)
    print(n, sum(p.numel() for p in m.parameters()))
# 1 624
# 3 624
""",
        trap="More heads does not mean more parameters. Heads split `d_model` between them, so "
             "the four matrices stay `d_model x d_model` (about `4 * d_model**2`) for any head count."),
    "positions": lesson(
        "Attention by itself treats a sentence as a bag of tokens. Positional encodings are how "
        "a transformer learns that 'dog bites man' and 'man bites dog' are different.",
        ["Attention scores depend only on the token vectors, not on where the tokens sit, so "
         "without position information shuffling the input simply shuffles the output the same way.",
         "The fix is to give every position its own vector and add it to the token embedding; "
         "adding (not joining end to end) keeps the size at `d_model`.",
         "The original transformer used fixed sine and cosine waves of different frequencies "
         "(sinusoidal encodings); BERT and GPT-2 instead learn a table with one row per position.",
         "A learned table has no row for positions beyond its size, so such a model cannot read "
         "text longer than the table.",
         "RoPE (rotary position embedding), used in Llama-class models, adds nothing at the "
         "input: it rotates Q and K inside every layer so scores depend on how far apart two "
         "tokens are."],
        example="""
import torch
import torch.nn as nn
torch.manual_seed(0)
tok, pos = nn.Embedding(100, 8), nn.Embedding(16, 8)
ids = torch.tensor([5, 9, 5])   # same token at 0 and 2
e = tok(ids)
x = e + pos(torch.arange(3))    # add, same size
print(x.shape)                  # torch.Size([3, 8])
print(torch.equal(e[0], e[2]))  # True  (no order yet)
print(torch.equal(x[0], x[2]))  # False (position added)
""",
        trap="Positional encodings are added to the embeddings in the original transformer, not "
             "concatenated. The vector keeps its `d_model` size; it does not become twice as long."),
    "block": lesson(
        "A transformer is one block repeated many times. Learn the four parts of a block and you "
        "can read the architecture diagram of almost any language model.",
        ["A block has two sublayers: attention, which moves information between tokens, and a "
         "feed-forward network (FFN), which works on each token separately.",
         "The classic FFN widens each vector to `4 * d_model`, applies a non-linearity such as "
         "ReLU or GELU, and projects back to `d_model`.",
         "Each sublayer sits inside a residual (skip) connection: its output is added to its "
         "input, `x + f(x)`, which gives gradients a direct path through a deep stack.",
         "LayerNorm rescales each token's own feature vector to mean 0 and standard deviation 1; "
         "unlike BatchNorm it uses no statistics from the rest of the batch.",
         "Pre-norm, `x + f(LayerNorm(x))`, keeps the skip path untouched and trains deep stacks "
         "more stably than the original post-norm, `LayerNorm(x + f(x))`."],
        example="""
import torch
import torch.nn as nn
d = 16
ln1, ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
attn = nn.MultiheadAttention(d, 4, batch_first=True)
ffn = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(),
                    nn.Linear(4 * d, d))
x = torch.ones(2, 5, d)
h = ln1(x)
x = x + attn(h, h, h)[0]    # attention + residual
x = x + ffn(ln2(x))         # FFN + residual
print(x.shape)              # torch.Size([2, 5, 16])
""",
        trap="The FFN does not mix tokens. It is applied to every position on its own; only the "
             "attention sublayer lets one token read from another."),
    "architectures": lesson(
        "Transformers come in three layouts. Picking the right one for a task starts with knowing "
        "what each can see and what it was trained to predict.",
        ["Encoder-only models such as BERT let every token see both its left and its right "
         "context; they are trained to fill in masked words (masked language modelling).",
         "That two-sided view makes encoders strong at understanding tasks: classifying a "
         "sentence, tagging names, producing embeddings for search.",
         "Decoder-only models such as GPT use a causal mask and are trained to predict the next "
         "token, which makes them natural text generators.",
         "Encoder-decoder models such as T5 read the whole input with an encoder, then a decoder "
         "writes the output while cross-attending to it; this suits translation and summarising.",
         "Decoder-only became the standard for general LLMs because one simple objective works "
         "on any raw text and any task can be phrased as 'continue this text'."],
        example="""
Layout           Example  Sees          Trained to
encoder-only     BERT     both sides    fill masked words
decoder-only     GPT      the past      predict next token
encoder-decoder  T5       input: both   rebuild removed
                          output: past  spans of text
""",
        lang="text",
        trap="BERT is not a drop-in text generator. It was trained to fill blanks using both "
             "sides, with no causal mask, so it has no natural left-to-right writing loop like GPT."),
    "params-cost": lesson(
        "Two quick estimates answer most sizing questions: how many weights a block holds, and "
        "how the work grows when the text gets longer.",
        ["Attention has four `d x d` matrices (query, key, value, output), about `4 * d**2` "
         "weights, where `d` is `d_model`.",
         "The FFN has a `d x 4d` and a `4d x d` matrix, about `8 * d**2` weights, so a block is "
         "about `12 * d**2` and two thirds of it is the FFN.",
         "Every token scores every token, so the score matrix has `n * n` entries: doubling the "
         "sequence length makes it four times bigger.",
         "The projections and the FFN do a fixed amount of work per token, so their cost grows "
         "in a straight line with `n`; only the attention scores and mixing grow with `n**2`.",
         "At short contexts the FFN and projections are most of the compute; attention's `n**2` "
         "term takes over only at very long contexts."],
        example="""
d = 512
attn = 4 * d * d
ffn = 2 * d * (4 * d)
print(attn, ffn)             # 1048576 2097152
print(attn + ffn)            # 3145728  (= 12 * d * d)
for n in (1000, 2000):       # tokens
    print(n, n * n)          # score entries per head
# 1000 1000000
# 2000 4000000
""",
        trap="Most of a block's weights are not in attention. The FFN holds about twice as many "
             "as the attention sublayer, even though attention gets all the fame."),
    "efficiency": lesson(
        "Generating text one token at a time would be very slow if the model redid all its work "
        "at every step. These tricks make serving large models affordable.",
        ["During generation the keys and values of past tokens never change, so the KV cache "
         "stores them for every layer and a new token computes only its own Q, K and V.",
         "Past queries are not cached: each step uses only the newest token's query, and the "
         "outputs of earlier tokens are already final.",
         "Cache size for one sequence = 2 (K and V) x layers x KV heads x head_dim x tokens x "
         "bytes per number, so it grows with every token generated.",
         "Grouped-query attention (GQA) lets several query heads share one K/V head, and "
         "multi-query attention (MQA) shares a single one; both shrink the cache, not the "
         "score computation.",
         "FlashAttention computes exactly the same attention in small tiles so the full "
         "`n x n` score matrix is never written to GPU memory."],
        example="""
layers, head_dim, seq, nbytes = 12, 64, 1024, 2  # 16-bit
for kv_heads in (12, 4):     # all heads vs GQA
    size = 2 * layers * kv_heads * head_dim * seq * nbytes
    print(kv_heads, size / 2**20, "MiB")
# 12 36.0 MiB
# 4 12.0 MiB
""",
        trap="FlashAttention is not an approximation. It gives the same result as ordinary "
             "attention (apart from tiny rounding); it is faster because it moves less memory."),
    "long-context": lesson(
        "Every model has a limit on how much text it can look at in one go. That limit decides "
        "how long a chat, a document or a set of retrieved passages can be.",
        ["The context window is the largest number of tokens the model can attend to in one "
         "pass; the prompt and the generated reply share it.",
         "Text outside the window is invisible to attention, which is why chat apps trim or "
         "summarise old turns.",
         "Each token adds one key and one value per layer to the KV cache, so cache memory grows "
         "in a straight line with the number of tokens (the score matrix grows with the square).",
         "Sliding-window attention keeps only the last `W` tokens per layer in a rolling buffer, "
         "so the cache stops growing once the text is longer than `W`.",
         "Position schemes set a limit too: a RoPE model shown longer text than it was trained "
         "on meets rotation angles it never saw, so it needs RoPE scaling and usually fine-tuning."],
        example="""
layers, kv_heads, hd, nbytes = 24, 4, 64, 2
per_tok = 2 * layers * kv_heads * hd * nbytes
print(per_tok // 1024, "KiB per token")   # 24 KiB per token
W = 2048                                  # sliding window
for seq in (2048, 4096, 8192):
    full = per_tok * seq / 2**20
    win = per_tok * min(seq, W) / 2**20
    print(seq, full, win)                 # MiB
# 2048 48.0 48.0
# 4096 96.0 48.0
# 8192 192.0 48.0
""",
        trap="When trimming a long chat from the cache, dropping the very first tokens hurts most. "
             "Models park spare attention on them (attention sinks), so keep a few plus the recent window."),
    "attn-code": lesson(
        "Attention code often runs without errors and is still wrong. A few PyTorch conventions "
        "cover most of the silent bugs.",
        ["`F.scaled_dot_product_attention` attends over the last two axes, so multi-head tensors "
         "must be laid out as `(batch, heads, seq, head_dim)`: `.view(B, T, h, hd)` then "
         "`.transpose(1, 2)`.",
         "`is_causal=True` makes that function build the causal mask itself; do not pass "
         "`attn_mask` together with it.",
         "In hand-written attention, hide positions with `scores.masked_fill(mask, "
         "float('-inf'))` before the softmax, and take the softmax over `dim=-1` so each query "
         "row sums to 1.",
         "Mask meanings are opposite: in `F.scaled_dot_product_attention` a boolean `True` "
         "means 'may attend', but in `nn.MultiheadAttention` masks `True` means 'blocked'.",
         "`nn.MultiheadAttention` expects `(seq, batch, embed)` unless you pass "
         "`batch_first=True`; forget it and attention quietly mixes different sentences."],
        example="""
import torch
import torch.nn.functional as F
torch.manual_seed(0)
B, T, h, hd = 2, 5, 4, 8
x = torch.randn(B, T, h * hd)
q = x.view(B, T, h, hd).transpose(1, 2)  # (B, h, T, hd)
sdpa = F.scaled_dot_product_attention
y = sdpa(q, q, q, is_causal=True)
print(y.shape)                 # torch.Size([2, 4, 5, 8])
allow = torch.tril(torch.ones(T, T)).bool()  # True = attend
y2 = sdpa(q, q, q, attn_mask=allow)
print(torch.allclose(y, y2, atol=1e-6))      # True
""",
        trap="`softmax(dim=0)` on the scores does not crash. It makes each key's column sum to 1 "
             "instead of each query's row, so the model trains on wrong weights. Use `dim=-1`."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ why-attention
    mcq("An RNN (recurrent neural network: a model that reads a sentence one token at a time, carrying a running 'memory' vector) has trouble with long sentences mainly because:",
        ["Details from early tokens fade over many update steps",
         "Details from late tokens arrive before the early ones",
         "It needs a separate weight matrix for every position",
         "It has to read the whole sentence again at each step"], 0,
        "Think of a message passed along a long line of people.",
        "Each step overwrites part of the memory vector, so early details get diluted. Attention lets a token look directly at any earlier token instead.",
        analogy="Like the 'telephone' game: the further back the message started, the more garbled it gets.",
        topic="why-attention", level=1),
    tf("A transformer can process all tokens of a training sentence in parallel, while an RNN must process them one after another.", True,
       "Does step 5 of an RNN need the result of step 4?",
       "An RNN's state at step t depends on step t-1, so it's sequential. Attention computes all token interactions with matrix multiplies at once, which suits GPUs.",
       topic="why-attention", level=1),
    mcq("In the original seq2seq translation models (encoder RNN -> one vector -> decoder RNN), what was the 'bottleneck' problem that attention was invented to fix?",
        ["The whole source sentence had to fit in one fixed-size vector",
         "The whole vocabulary had to fit in one small softmax layer",
         "The decoder had to wait for a new encoder pass at every word",
         "The decoder had to produce as many words as the encoder read"], 0,
        "What did the encoder hand over to the decoder?",
        "Bahdanau attention let the decoder look back at every encoder state instead of one summary vector, so long sentences stopped degrading.",
        topic="why-attention", level=2),
    mcq("Between token 1 and token 500, how many steps does information travel in an RNN vs in self-attention?",
        ["RNN: about 500 steps; attention: 1 step",
         "RNN: 1 step; attention: about 500 steps",
         "RNN: about 500 steps; attention: about 250",
         "RNN: about 9 steps; attention: 1 step"], 0,
        "Count the hops between the two tokens in each design.",
        "Path length is O(n) in an RNN and O(1) in self-attention, which is why long-range dependencies are easier to learn with attention.",
        topic="why-attention", level=3),
    mcq("At generation time, what does an RNN have that a transformer does not?",
        ["A state of fixed size, however long the text gets",
         "A cache that grows by one entry with every token",
         "A direct link from each token to all earlier ones",
         "A view of the tokens that are still to be written"], 0,
        "What grows with sequence length in a transformer at inference?",
        "An RNN carries a constant-size hidden state; a transformer keeps a KV cache that grows with every token. This is why state-space / linear-attention models are researched as alternatives.",
        topic="why-attention", level=4),

    # ------------------------------------------------------------------ qkv
    mcq("In attention, the Query of a token is best described as:",
        ["What this token is looking for",
         "The token's final output",
         "The position number of the token",
         "The loss value for the token"], 0,
        "Q, K, V: question, label, content.",
        "Query = what I'm searching for; Key = what I contain (a label to match against); Value = what I hand over if matched.",
        topic="qkv", level=1),
    fill("In attention, each token's ____ vector is what gets mixed together and passed on as the output (one word).", "value",
         "Keys are only for matching.",
         "Scores come from Q·K; the output is the weighted sum of the Value vectors.",
         topic="qkv", level=1),
    mcq("Where do Q, K and V come from in self-attention?",
        ["Three learned matrices applied to the same input vectors",
         "Three separate sentences passed through one shared matrix",
         "Three fixed random matrices that are not trained at all",
         "Three slices of the input vector, used without any matrix"], 0,
        "How can one token vector play three different roles?",
        "The same token vectors X are projected three ways. W_Q, W_K and W_V are learned during training.",
        diagram="""
  X (seq x d_model)
   |-- x W_Q --> Q
   |-- x W_K --> K
   +-- x W_V --> V
""",
        topic="qkv", level=2),
    out("import numpy as np\nX = np.ones((5, 16))           # 5 tokens, d_model = 16\nW_q = np.ones((16, 4))         # project to d_k = 4\nQ = X @ W_q\nprint(Q.shape)",
        ["(5, 4)", "(16, 4)", "(5, 16)", "(4, 5)"], 0,
        "(5 x 16) @ (16 x 4).",
        "Each of the 5 tokens gets its own 4-dim query: shape (seq, d_k) = (5, 4).",
        topic="qkv", level=1),
    mcq("Why does attention use separate Key and Value projections instead of matching and returning the same vector?",
        ["What makes a token match can differ from what it should pass on",
         "What the softmax needs is two inputs with different shapes",
         "What a token passes on must be hidden from the other tokens",
         "What the query matches must be longer than what is returned"], 0,
        "A library card's index terms vs the book's contents.",
        "Decoupling lets the model match on one feature (e.g. 'is a noun') while transferring another (e.g. its meaning).",
        analogy="A key-value store: you search on the key, but what you get back is the value.",
        topic="qkv", level=3),
    mcq("Which classic method is attention mathematically closest to?",
        ["Kernel smoothing: averaging values, weighted by similarity",
         "K-means clustering: assigning each point to one nearest centre",
         "Principal component analysis: finding directions of most variance",
         "Linear regression: fitting one weight to each input feature"], 0,
        "What kind of sum is softmax(scores) times V?",
        "Attention is a soft dictionary lookup: softmax(q·k) acts as a learned similarity kernel, the weights sum to 1, and the output is a weighted average of the values. This is the form of the Nadaraya-Watson kernel smoother.",
        topic="qkv", level=4),

    # ------------------------------------------------------------------ sdpa
    fill("Scaled dot-product attention: softmax(Q Kᵀ / ____) V", "sqrt(d_k)",
         "It's the square root of something.",
         "Scores are divided by √d_k, the square root of the key/query dimension.",
         topic="sdpa", level=1),
    out("import numpy as np\nscores = np.array([2.0, 1.0, 0.0])\nw = np.exp(scores) / np.exp(scores).sum()\nprint(round(float(w.sum()), 4))",
        ["1.0", "3.0", "0.3333", "2.0"], 0,
        "What is softmax designed to produce?",
        "Softmax turns any scores into positive weights that sum to 1, so the output is a weighted average.",
        topic="sdpa", level=1),
    mcq("After softmax, the biggest attention weight goes to the key that:",
        ["Has the largest dot product with the query",
         "Stands closest to the query in the sentence",
         "Comes with the largest value vector",
         "Belongs to the rarest word in the sentence"], 0,
        "Softmax keeps the order of the scores.",
        "Softmax is monotonic: the highest score q·k becomes the highest weight.",
        topic="sdpa", level=1),
    out("import numpy as np\nd_k = 64\nraw_score = 24.0\nprint(raw_score / np.sqrt(d_k))",
        ["3.0", "0.375", "24.0", "192.0"], 0,
        "√64 = 8.",
        "24 / √64 = 24 / 8 = 3.0.",
        topic="sdpa", level=1),
    out("import numpy as np\nQ = np.array([[1.0, 0.0]])\nK = np.array([[1.0, 0.0], [0.0, 1.0]])\nV = np.array([[10.0], [20.0]])\ns = Q @ K.T / np.sqrt(2)\nw = np.exp(s) / np.exp(s).sum(axis=-1, keepdims=True)\nprint(np.round(w, 3), np.round(w @ V, 2))",
        ["[[0.67 0.33]] [[13.3]]", "[[0.5 0.5]] [[15.]]", "[[1. 0.]] [[10.]]", "[[0.73 0.27]] [[12.69]]"], 0,
        "Scores are [1, 0] / √2 ≈ [0.707, 0].",
        "softmax([0.707, 0]) ≈ [0.67, 0.33], so the output is 0.67·10 + 0.33·20 ≈ 13.3. Without the √2 scaling you'd get [0.73, 0.27].",
        topic="sdpa", level=2),
    tf("In attention, softmax is applied across the keys (last axis of the score matrix), so each query's row of weights sums to 1.", True,
       "Each query needs a distribution over what it looks at.",
       "Row i holds query i's weights over all keys; softmax(dim=-1) normalises each row.",
       topic="sdpa", level=2),
    out("import numpy as np\ns = np.array([[2.0, 0.0], [0.0, 2.0], [1.0, 1.0]])   # 3 queries x 2 keys\nw = np.exp(s) / np.exp(s).sum(axis=0, keepdims=True)  # bug?\nprint(np.round(w.sum(axis=1), 2))",
        ["[0.76 0.76 0.49]", "[1. 1. 1.]", "[1. 1.]", "[3. 3. 3.]"], 0,
        "axis=0 normalises columns, not rows.",
        "Normalising over axis=0 makes each KEY's column sum to 1, so query rows no longer sum to 1. Attention needs softmax over the last axis (keys).",
        topic="sdpa", level=3),
    out("import numpy as np\nrng = np.random.default_rng(0)\nfor d in (4, 64, 1024):\n    q = rng.standard_normal((20000, d))\n    k = rng.standard_normal((20000, d))\n    print(d, round(float((q * k).sum(axis=1).var())))",
        ["4 4\n64 64\n1024 1023", "4 1\n64 1\n1024 1", "4 2\n64 8\n1024 32", "4 16\n64 4096\n1024 1048576"], 0,
        "Each dot product sums d independent terms of variance 1.",
        "Var(q·k) ≈ d_k. Dividing by √d_k brings the variance back to ~1, so softmax doesn't saturate as d_k grows.",
        topic="sdpa", level=3),
    mcq("A colleague 'simplifies' attention to softmax(QKᵀ / d_k) V. What's the effect for d_k = 64?",
        ["Attention becomes too flat, close to a plain average",
         "Attention becomes too sharp, close to a one-hot choice",
         "Attention stays the same, as softmax ignores the scale",
         "Attention weights in each row no longer sum to one"], 0,
        "Compare dividing the scores by 64 with dividing them by 8.",
        "Std of q·k is √d_k = 8 for unit-variance vectors. Dividing by 64 leaves std 1/8, so the scores are 8x smaller than intended: softmax sees near-equal scores and can't focus. The model may partly learn around it, but it's not the standard formula.",
        topic="sdpa", level=3),
    out("import numpy as np\ndef softmax(x):\n    e = np.exp(x - x.max())\n    return e / e.sum()\nraw = np.array([16.0, 8.0, 0.0])          # unscaled, d_k = 16\nprint(np.round(softmax(raw), 4).tolist())\nprint(np.round(softmax(raw / 4), 4).tolist())",
        ["[0.9997, 0.0003, 0.0]\n[0.8668, 0.1173, 0.0159]",
         "[0.6667, 0.3333, 0.0]\n[0.6667, 0.3333, 0.0]",
         "[0.8668, 0.1173, 0.0159]\n[0.9997, 0.0003, 0.0]",
         "[1.0, 0.0, 0.0]\n[0.3333, 0.3333, 0.3333]"], 0,
        "Bigger gaps between scores = more peaked softmax.",
        "Unscaled scores give a near one-hot softmax, where gradients for the other keys are almost zero. Scaling by √16 = 4 keeps a softer, trainable distribution.",
        topic="sdpa", level=4),
    mcq("Why is a near one-hot (saturated) softmax bad during training?",
        ["Its gradient is close to zero, so Q and K barely learn",
         "Its gradient grows very large, so Q and K overshoot",
         "Its weights stop summing to one, so the output blows up",
         "Its output ignores V, so the value matrix can't be trained"], 0,
        "Softmax Jacobian: p_i (δ_ij − p_j).",
        "If one p ≈ 1 and the rest ≈ 0, every term p_i(δ_ij − p_j) is ≈ 0: vanishing gradients through attention.",
        topic="sdpa", level=4),
    tf("Implementations subtract the row maximum from the scores before exp() in softmax; this changes the resulting attention weights.", False,
       "softmax(x) vs softmax(x − c).",
       "Softmax is shift-invariant, so subtracting the max gives identical weights while preventing exp() overflow.",
       topic="sdpa", level=3),

    # ------------------------------------------------------------------ shapes-masks
    mcq("For self-attention on a sentence of 10 tokens with d_model = 512, the attention weight matrix (one head) has shape:",
        ["10 x 10", "512 x 512", "10 x 512", "512 x 10"], 0,
        "What does one row of this matrix stand for, and one column?",
        "Weights are (n_queries x n_keys) = 10 x 10. d_model affects Q/K/V, not the weight matrix size.",
        diagram="""
           keys ->  The cat sat
 queries  The     [ .7  .2  .1 ]
    |     cat     [ .3  .6  .1 ]
    v     sat     [ .1  .5  .4 ]   each row sums to 1
""",
        topic="shapes-masks", level=1),
    tf("A causal mask stops each token from attending to tokens that come after it.", True,
       "'Causal' = only the past can affect the present.",
       "Decoder-only models generate left to right, so during training token t may only see tokens 0..t.",
       topic="shapes-masks", level=1),
    out("import torch\nmask = torch.triu(torch.ones(3, 3), diagonal=1).bool()\nprint(mask.int().tolist())",
        ["[[0, 1, 1], [0, 0, 1], [0, 0, 0]]", "[[1, 1, 1], [0, 1, 1], [0, 0, 1]]",
         "[[0, 0, 0], [1, 0, 0], [1, 1, 0]]", "[[1, 0, 0], [1, 1, 0], [1, 1, 1]]"], 0,
        "diagonal=1 starts one above the main diagonal.",
        "True (1) marks future positions to block. The diagonal stays 0, so each token can still see itself.",
        topic="shapes-masks", level=2),
    out("import numpy as np\nm = np.triu(np.ones((3, 3)), k=0)\nprint(m.astype(int).tolist())",
        ["[[1, 1, 1], [0, 1, 1], [0, 0, 1]]", "[[0, 1, 1], [0, 0, 1], [0, 0, 0]]",
         "[[1, 0, 0], [1, 1, 0], [1, 1, 1]]", "[[1, 1, 1], [1, 1, 1], [1, 1, 1]]"], 0,
        "k=0 includes the main diagonal.",
        "If this were used as the 'blocked' mask, every token would be blocked from seeing ITSELF, and the first token would see nothing at all (a NaN row). Use k=1 for the blocked positions.",
        topic="shapes-masks", level=2),
    out("import torch\nB, T, d = 2, 6, 32\nq = torch.zeros(B, T, d); k = torch.zeros(B, T, d)\nscores = q @ k.transpose(-2, -1)\nprint(scores.shape)",
        ["torch.Size([2, 6, 6])", "torch.Size([2, 32, 32])", "torch.Size([2, 6, 32])", "torch.Size([6, 6])"], 0,
        "(T x d) @ (d x T), batched.",
        "Batched matmul of (2, 6, 32) and (2, 32, 6) gives (2, 6, 6): one T x T score matrix per batch item.",
        topic="shapes-masks", level=2),
    out("import torch\nscores = torch.tensor([[1.0, 2.0, 3.0]] * 3)\nmask = torch.triu(torch.ones(3, 3), diagonal=1).bool()\nw = scores.masked_fill(mask, float('-inf')).softmax(dim=-1)\nprint(w[0].tolist(), round(w[1, 1].item(), 3))",
        ["[1.0, 0.0, 0.0] 0.731", "[0.09, 0.245, 0.665] 0.731", "[1.0, 0.0, 0.0] 0.5", "[0.333, 0.333, 0.333] 0.5"], 0,
        "Row 0 can only see key 0; row 1 sees keys 0 and 1.",
        "exp(-inf) = 0, so row 0 is [1, 0, 0]. Row 1 is softmax([1, 2]) = [0.269, 0.731].",
        topic="shapes-masks", level=2),
    out("import torch\nscores = torch.tensor([[1.0, 2.0, 3.0]])\nkeep = torch.tensor([[1.0, 1.0, 0.0]])        # hide key 2\nw = scores.softmax(dim=-1) * keep              # mask AFTER softmax\nprint(round(w.sum().item(), 3))",
        ["0.335", "1.0", "0.0", "0.665"], 0,
        "Zeroing a weight after softmax doesn't redistribute it.",
        "The hidden key took 0.665 of the mass, so the row now sums to 0.335. Mask scores with -inf BEFORE softmax so the remaining weights renormalise to 1.",
        topic="shapes-masks", level=3),
    out("import torch\nscores = torch.zeros(1, 3)\nall_masked = torch.ones(1, 3, dtype=torch.bool)\nw = scores.masked_fill(all_masked, float('-inf')).softmax(dim=-1)\nprint(w.tolist())",
        ["[[nan, nan, nan]]", "[[0.0, 0.0, 0.0]]", "[[0.3333333432674408, 0.3333333432674408, 0.3333333432674408]]", "RuntimeError"], 0,
        "softmax of all -inf is 0 / 0.",
        "A fully masked row has no valid key, giving NaN that then spreads through the network. This happens with left-padding plus a causal mask, or a pad token masking a whole row; implementations guard against it.",
        topic="shapes-masks", level=4),
    mcq("In a batch where short prompts are left-padded with [PAD] tokens, which masking does a decoder need?",
        ["Causal and padding masks, as they hide different keys",
         "A padding mask only, as decoders may look ahead",
         "A causal mask only, as it hides the pads as well",
         "No mask at all, as [PAD] vectors are all zero"], 0,
        "Which keys should a token not read, and why?",
        "The causal mask hides the future; the padding mask hides the [PAD] keys. With left padding the pads come before the real tokens, so a causal mask alone would let every real token attend to them. A position is blocked if either mask says so, before softmax. (With right padding, the causal mask alone already keeps real tokens from seeing the pads after them.)",
        topic="shapes-masks", level=3),

    # ------------------------------------------------------------------ self-cross
    mcq("In self-attention, the queries, keys and values all come from:",
        ["The same sequence",
         "Two paired sequences",
         "The next sequence",
         "The first token only"], 0,
        "What does the word 'self' rule out?",
        "Self-attention lets every token in one sequence gather information from the other tokens of that same sequence.",
        topic="self-cross", level=1),
    mcq("In an encoder-decoder translation model, cross-attention in the decoder takes:",
        ["Queries from the decoder; keys and values from the encoder",
         "Queries from the encoder; keys and values from the decoder",
         "Queries and keys from the decoder; values from the encoder",
         "Queries and values from the encoder; keys from the decoder"], 0,
        "Which side is searching, and which side is being searched?",
        "The decoder token being generated asks 'which source words matter now?'; the encoder's outputs supply the keys to match and the values to read.",
        diagram="""
 encoder out (source) ----> K, V
                              \\
 decoder state (target) -> Q -> cross-attn -> next layer
""",
        topic="self-cross", level=2),
    out("import torch\nq = torch.zeros(1, 4, 64)      # 4 target tokens\nk = torch.zeros(1, 9, 64)      # 9 source tokens\nprint((q @ k.transpose(-2, -1)).shape)",
        ["torch.Size([1, 4, 9])", "torch.Size([1, 9, 4])", "torch.Size([1, 4, 4])", "torch.Size([1, 64, 64])"], 0,
        "Rows = queries, columns = keys.",
        "Cross-attention weights are (n_target x n_source) = 4 x 9; the matrix need not be square.",
        topic="self-cross", level=3),
    tf("A causal mask is needed in decoder cross-attention to stop target tokens from seeing future SOURCE tokens.", False,
       "Is the source sentence being generated?",
       "The whole source is known up front, so cross-attention to the encoder is unmasked (except padding). Causal masking applies to the decoder's self-attention.",
       topic="self-cross", level=3),
    mcq("Which of these models uses cross-attention in its architecture?",
        ["Whisper, which turns speech into text",
         "GPT-2, which continues a piece of text",
         "BERT, which fills in the masked words",
         "Llama 3 (text-only), which runs chats"], 0,
        "Look for two different inputs: one encoded, one generated.",
        "Whisper encodes audio and its text decoder cross-attends to the audio features. GPT-2, BERT and Llama are single-stack models using only self-attention.",
        topic="self-cross", level=4),

    # ------------------------------------------------------------------ multi-head
    mcq("Why use multiple attention heads instead of one?",
        ["Each head can learn to focus on a different relationship",
         "Each head can read a different sentence from the batch",
         "Each head can correct the errors of the one before it",
         "Each head can skip the softmax that a single head needs"], 0,
        "The heads run in parallel, each with its own projections.",
        "Heads run in parallel on smaller subspaces, so one can track 'which noun does this pronoun mean' while another follows syntax or the previous token.",
        analogy="Like code review by several reviewers each checking a different thing: security, style, performance.",
        topic="multi-head", level=1),
    fill("With d_model = 512 and 8 heads, each head's dimension is ____.", "64",
         "Split d_model evenly.",
         "head_dim = d_model / n_heads = 512 / 8 = 64.",
         topic="multi-head", level=1),
    mcq("After all heads compute their outputs, multi-head attention:",
        ["Joins them end to end and multiplies by a matrix W_O",
         "Averages them and passes the mean on without a matrix",
         "Picks the head with the highest score and drops the rest",
         "Sends each one to a separate feed-forward network"], 0,
        "The result must have d_model dimensions again.",
        "Concatenation restores d_model dims; W_O (d_model x d_model) mixes information across heads.",
        topic="multi-head", level=2),
    out("import torch\nB, T, d_model, h = 2, 10, 512, 8\nx = torch.zeros(B, T, d_model)\nheads = x.view(B, T, h, d_model // h).transpose(1, 2)\nprint(heads.shape)",
        ["torch.Size([2, 8, 10, 64])", "torch.Size([2, 10, 8, 64])", "torch.Size([2, 8, 64, 10])", "torch.Size([8, 2, 10, 64])"], 0,
        "view splits the last dim; transpose swaps dims 1 and 2.",
        "(B, T, d) -> (B, T, h, d/h) -> transpose -> (B, h, T, d/h) so each head does its own T x T attention.",
        topic="multi-head", level=2),
    out("import torch\nB, h, T, hd = 2, 8, 10, 64\nheads = torch.zeros(B, h, T, hd)\nmerged = heads.transpose(1, 2).reshape(B, T, h * hd)\nprint(merged.shape)",
        ["torch.Size([2, 10, 512])", "torch.Size([2, 8, 640])", "torch.Size([2, 512, 10])", "torch.Size([16, 10, 64])"], 0,
        "Undo the split.",
        "Transpose back to (B, T, h, hd) and flatten the last two dims: (2, 10, 512). Then W_O is applied.",
        topic="multi-head", level=3),
    out("import torch.nn as nn\nfor h in (1, 8):\n    m = nn.MultiheadAttention(embed_dim=512, num_heads=h)\n    print(h, sum(p.numel() for p in m.parameters()))",
        ["1 1050624\n8 1050624", "1 1050624\n8 8404992", "1 262144\n8 2097152", "1 1048576\n8 1048576"], 0,
        "Heads split d_model; they don't add width.",
        "W_Q, W_K, W_V, W_O are each 512x512 plus biases: 4·512² + 4·512 = 1,050,624 regardless of head count.",
        topic="multi-head", level=3),
    out("import torch.nn as nn\ntry:\n    nn.MultiheadAttention(embed_dim=500, num_heads=8)\n    print('ok')\nexcept Exception as e:\n    print(type(e).__name__)",
        ["AssertionError", "ok", "ValueError", "RuntimeError"], 0,
        "500 / 8 = 62.5.",
        "embed_dim must be divisible by num_heads; PyTorch checks this with an assert and raises AssertionError.",
        topic="multi-head", level=3),
    mcq("Research on pruning attention heads found that:",
        ["Many heads can go with little loss, but a few matter a lot",
         "Removing any one head breaks the model, as each is unique",
         "All heads learn the same pattern, so any one is enough",
         "Heads in the first layer matter, but the later ones don't"], 0,
        "How much overlap would you expect between the heads' jobs?",
        "Heads are partly redundant; specialised heads (e.g. induction or positional heads) carry much of the load. This redundancy is also why GQA/MQA lose little quality.",
        topic="multi-head", level=4),
    tf("Multi-head attention with 8 heads of size 64 can represent exactly the same functions as single-head attention with d_k = 512.", False,
       "Where does each softmax happen?",
       "Each head has its own softmax over its own 64-dim subspace, giving 8 separate attention patterns. One 512-dim head produces a single pattern per query, so the two are not equivalent even with equal parameters.",
       topic="multi-head", level=4),

    # ------------------------------------------------------------------ positions
    mcq("Why does a transformer need positional encodings?",
        ["Attention by itself ignores the order of the words",
         "Attention by itself can't tell how many words there are",
         "Attention by itself can only compare neighbouring words",
         "Attention by itself gives every word the same weight"], 0,
        "Attention is a weighted sum over a set.",
        "Without position information, attention treats the input as a bag of tokens: 'dog bites man' would look like 'man bites dog'. Positional encodings inject order.",
        topic="positions", level=1),
    tf("In the original 'Attention Is All You Need' transformer, positional encodings are added to the token embeddings.", True,
       "Same size vectors, element-wise.",
       "PE has the same dimension as the embedding and is added, not concatenated, so d_model stays unchanged.",
       topic="positions", level=2),
    out("import numpy as np\nd = 4\npos = 0\npe = [np.sin(pos / 10000 ** (i / d)) if i % 2 == 0 else np.cos(pos / 10000 ** ((i - 1) / d)) for i in range(d)]\nprint([float(v) for v in pe])",
        ["[0.0, 1.0, 0.0, 1.0]", "[0.0, 0.0, 0.0, 0.0]", "[1.0, 0.0, 1.0, 0.0]", "[1.0, 1.0, 1.0, 1.0]"], 0,
        "sin(0) and cos(0).",
        "At position 0 every angle is 0: even dims are sin(0) = 0, odd dims cos(0) = 1.",
        topic="positions", level=2),
    out("import torch.nn as nn\npos_emb = nn.Embedding(num_embeddings=1024, embedding_dim=768)\nprint(pos_emb.weight.shape)",
        ["torch.Size([1024, 768])", "torch.Size([768, 1024])", "torch.Size([1024])", "torch.Size([768])"], 0,
        "One learned vector per position.",
        "Learned positional embeddings (GPT-2 style) are a table of max_positions x d_model; they can't represent positions past 1024.",
        topic="positions", level=2),
    out("import torch\ntorch.manual_seed(0)\nx = torch.randn(4, 8)\ndef attn(x):\n    w = (x @ x.T / 8 ** 0.5).softmax(-1)\n    return w @ x\nperm = torch.tensor([2, 0, 3, 1])\nprint(torch.allclose(attn(x)[perm], attn(x[perm]), atol=1e-6))",
        ["True", "False", "RuntimeError", "None"], 0,
        "Shuffle in, shuffle out?",
        "Without positions, self-attention is permutation-equivariant: permuting the tokens just permutes the outputs. The model cannot tell order apart.",
        topic="positions", level=3),
    mcq("A model trained with learned absolute positional embeddings for 2,048 positions is fed 4,096 tokens. What happens?",
        ["Positions past 2,047 have no trained vector, so it fails or degrades",
         "Positions past 2,047 continue the learned pattern, so it works well",
         "Positions past 2,047 switch to sinusoids, so quality drops slightly",
         "Positions past 2,047 reuse the last vector, as the training did"], 0,
        "It's a lookup table.",
        "A learned table has no row for unseen positions. Sinusoidal and especially relative schemes (RoPE, ALiBi) extend better, often with extra tricks.",
        topic="positions", level=3),
    mcq("RoPE (rotary position embedding), used in Llama-class models, works by:",
        ["Rotating Q and K by angles that depend on their positions",
         "Rotating V by an angle that depends on the sequence length",
         "Adding a learned position vector to each token embedding",
         "Subtracting a distance penalty from each attention score"], 0,
        "Which vectors decide the score, and which one carries the content?",
        "rotate(q, m)·rotate(k, n) depends only on m − n, so relative position is built into attention scores, and V is untouched.",
        topic="positions", level=4),
    out("import numpy as np\ndef rot(v, theta):\n    c, s = np.cos(theta), np.sin(theta)\n    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])\nq, k = np.array([1.0, 2.0]), np.array([0.5, -1.0])\na = rot(q, 3 * 0.1) @ rot(k, 1 * 0.1)    # positions 3 and 1\nb = rot(q, 7 * 0.1) @ rot(k, 5 * 0.1)    # positions 7 and 5\nprint(round(float(a), 6) == round(float(b), 6))",
        ["True", "False", "ValueError", "None"], 0,
        "Both pairs are 2 positions apart.",
        "That's the RoPE property: rotating q by m·θ and k by n·θ gives a score that depends only on m − n.",
        topic="positions", level=4),

    # ------------------------------------------------------------------ block
    mcq("A standard transformer block contains, in some order:",
        ["Self-attention, a feed-forward network, residuals and layer norm",
         "Self-attention, a convolution, max-pooling and batch norm",
         "A recurrent cell, a feed-forward network, gates and dropout",
         "A tokenizer, an embedding table, a softmax and a loss function"], 0,
        "One part mixes the tokens; another works on each token alone.",
        "Attention mixes information across tokens; the FFN processes each token on its own. Residuals and LayerNorm keep deep stacks trainable.",
        diagram="""
  x --> LN --> Attention --(+)--> LN --> FFN --(+)--> out
  |____________________^   |__________________^
        residual               residual          (pre-norm)
""",
        topic="block", level=1),
    mcq("A residual (skip) connection in a transformer block means:",
        ["The sublayer's output is added to its input",
         "The sublayer's output replaces its input",
         "The sublayer's output is multiplied by its input",
         "The sublayer's input is passed to the next block only"], 0,
        "Like a bypass road around the sublayer.",
        "x + f(x) gives gradients a direct path through the stack, so 100-layer models still train.",
        analogy="Like a git diff: each block proposes a change that is added on top of what's already there.",
        topic="block", level=2),
    fill("The feed-forward sublayer usually expands d_model by a factor of ____ before projecting back.", "4",
         "768 -> 3072 -> 768 in GPT-2.",
         "The classic FFN is d_model -> 4·d_model -> d_model with a non-linearity (ReLU/GELU) in between.",
         topic="block", level=2),
    tf("The feed-forward network in a transformer block mixes information between different tokens.", False,
       "Which sublayer looks across positions?",
       "The FFN is applied to each token independently (position-wise). Only attention moves information between tokens.",
       topic="block", level=2),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nx = torch.randn(2, 5, 16) * 10 + 3\ny = nn.LayerNorm(16)(x)\nprint(round(abs(y[0, 0].mean().item()), 4), round(y[0, 0].std(unbiased=False).item(), 2))",
        ["0.0 1.0", "3.0 10.0", "0.0 10.0", "3.0 1.0"], 0,
        "LayerNorm normalises each token's feature vector.",
        "For each token, LayerNorm subtracts the mean and divides by the std over its 16 features (then applies learnable scale=1, shift=0 at init).",
        topic="block", level=3),
    mcq("Why do transformers use LayerNorm rather than BatchNorm?",
        ["It works per token, so batch size and padding don't affect it",
         "It works per batch, so its statistics are less noisy in training",
         "It has no learned parameters, so it can't overfit to the padding",
         "It keeps gradients exact, while BatchNorm isn't differentiable"], 0,
        "Which numbers does each of the two average over?",
        "LayerNorm normalises each token over its own features. BatchNorm's statistics across the batch are noisy with small batches and padded sequences, and differ between training and inference.",
        topic="block", level=3),
    mcq("Pre-norm (x + f(LN(x))) vs post-norm (LN(x + f(x))): why did most modern LLMs switch to pre-norm?",
        ["It leaves a clean skip path, so deep models train more stably",
         "It has fewer parameters, so deep models need less GPU memory",
         "It normalises the output twice, so no final norm is needed",
         "It drops the skip path, so gradients flow through every norm"], 0,
        "In each formula, what does x pass through on its way to the output?",
        "In post-norm, every residual passes through a LayerNorm, which can make gradients explode or vanish in deep stacks. Pre-norm keeps the identity path untouched (it needs a final LN at the end). That stability also means less need for a long learning-rate warm-up.",
        topic="block", level=4),
    mcq("In the 'residual stream' view of a transformer, each block:",
        ["Reads a shared vector per token and adds its update to it",
         "Reads a shared vector per token and overwrites it completely",
         "Reads only the raw embeddings and stores its result apart",
         "Reads only the last token's vector and passes it to the next"], 0,
        "What does a skip connection do with the old vector?",
        "The residual stream is like a shared bus: attention and FFN layers each add their contribution, which is why later layers can use features from much earlier ones.",
        topic="block", level=4),

    # ------------------------------------------------------------------ architectures
    mcq("GPT-style models are:",
        ["Decoder-only, trained to predict the next token",
         "Encoder-only, trained to fill in masked tokens",
         "Encoder-decoder, trained to restore missing spans",
         "Recurrent, trained to predict the next sentence"], 0,
        "G = Generative.",
        "GPT stacks decoder blocks with a causal mask and learns next-token prediction, which makes it a natural text generator.",
        topic="architectures", level=1),
    mcq("After fine-tuning, which of these tasks is BERT best suited to?",
        ["Classifying sentences or tagging their tokens",
         "Writing a long story, one token at a time",
         "Turning recorded speech into written text",
         "Holding a chat with long, open-ended replies"], 0,
        "BERT reads the whole sentence in both directions.",
        "Encoder-only, bidirectional models produce rich token/sentence representations: great for classification, NER and embeddings, not for open-ended generation.",
        topic="architectures", level=1),
    mcq("Match the pre-training objective: BERT, GPT, T5.",
        ["Masked language modelling; next-token prediction; span corruption",
         "Next-token prediction; masked language modelling; span corruption",
         "Span corruption; next-token prediction; masked language modelling",
         "Masked language modelling; span corruption; next-token prediction"], 0,
        "Which model reads both sides, and which one has both an encoder and a decoder?",
        "BERT predicts [MASK]ed tokens using both sides; GPT predicts the next token; T5 is text-to-text: its encoder reads text with spans removed and its decoder generates the missing spans.",
        topic="architectures", level=2),
    tf("Because BERT is a transformer, you can use it as a drop-in replacement for GPT to generate long fluent text.", False,
       "What was BERT trained to do?",
       "BERT was trained to fill masked tokens using both left and right context, with no causal mask, so it has no natural left-to-right generation loop.",
       topic="architectures", level=2),
    mcq("You need to translate long documents and have a fixed input -> output structure. Which architecture is the classic fit?",
        ["An encoder-decoder, such as T5",
         "An encoder on its own, such as BERT",
         "An image encoder, such as ViT",
         "A word-vector model, such as word2vec"], 0,
        "There are two jobs here. What does each one need to see?",
        "The encoder builds a bidirectional representation of the source; the decoder generates the target while cross-attending to it. (Large decoder-only LLMs also translate well, but enc-dec is the textbook fit.)",
        topic="architectures", level=3),
    mcq("Why did decoder-only models become the standard for general-purpose LLMs?",
        ["One next-token objective scales well and covers many tasks",
         "One bidirectional pass reads the whole input in every task",
         "One small labelled dataset is enough to train them fully",
         "One fixed-size state keeps the memory constant on long texts"], 0,
        "What data does this kind of training need, and how much of it exists?",
        "Next-token prediction uses every token of raw text as a training signal and needs no task-specific labels. Any task can be phrased as text continuation, so the same model serves chat, code and reasoning through prompting. KV caching also fits generation naturally.",
        topic="architectures", level=4),

    # ------------------------------------------------------------------ params-cost
    tf("If you double the length of the input sequence, the size of each attention score matrix grows about 4 times.", True,
       "n x n.",
       "The score matrix is n x n, so 2n gives (2n)² = 4n².",
       topic="params-cost", level=1),
    mcq("Roughly how many parameters does one transformer block have, with d = d_model and FFN size 4d (ignoring biases and LayerNorm)?",
        ["12·d²",
         "4·d²",
         "8·d²",
         "48·d²"], 0,
        "Add up the attention matrices and the two FFN matrices.",
        "Attention = 4d², FFN = 8d², total ≈ 12d². For d = 768 that's about 7.1M per block.",
        topic="params-cost", level=2),
    out("d = 768\nattn = 4 * d * d\nffn = 2 * d * (4 * d)\nprint(attn, ffn, round(ffn / (attn + ffn), 2))",
        ["2359296 4718592 0.67", "2359296 2359296 0.5", "589824 4718592 0.89", "4718592 2359296 0.33"], 0,
        "FFN has two d x 4d matrices.",
        "The FFN holds about 2/3 of a block's weights; attention only 1/3. Most parameters are in the FFN, not attention.",
        topic="params-cost", level=2),
    out("import torch.nn as nn\nlayer = nn.TransformerEncoderLayer(d_model=64, nhead=4, dim_feedforward=256)\nprint(sum(p.numel() for p in layer.parameters()))",
        ["49984", "49152", "16640", "33024"], 0,
        "Attention 4·64² + 4·64, FFN 64·256 + 256 + 256·64 + 64, two LayerNorms of 2·64.",
        "16,640 (attention) + 33,088 (FFN) + 256 (2 LayerNorms) = 49,984. 12·d² = 49,152 is the bias-free estimate.",
        topic="params-cost", level=3),
    out("n_layers, d, vocab, ctx = 12, 768, 50257, 1024\nblocks = n_layers * 12 * d * d\nembeds = vocab * d + ctx * d\nprint(round((blocks + embeds) / 1e6))",
        ["124", "85", "39", "163"], 0,
        "Blocks plus token and position embeddings.",
        "12 blocks ≈ 85M + embeddings ≈ 39M ≈ 124M: GPT-2 small. Embedding tables are a big share for small models.",
        topic="params-cost", level=3),
    mcq("For a model with d_model = 4096 processing a sequence of n tokens, which part's cost grows quadratically in n?",
        ["The QKᵀ scores and their product with V",
         "The feed-forward network's two matrices",
         "The Q, K and V projections of the input",
         "The layer norms and residual additions"], 0,
        "Which step pairs every token with every other token?",
        "Projections and the FFN are O(n·d²): linear in n. Score computation and weighting are O(n²·d). At short contexts the FFN dominates; at very long contexts attention does.",
        topic="params-cost", level=3),
    out("n = 32768\nbytes_fp16 = 2\nprint(n * n * bytes_fp16 / 2**30, 'GiB per head per layer')",
        ["2.0 GiB per head per layer", "0.0625 GiB per head per layer", "64.0 GiB per head per layer", "1.0 GiB per head per layer"], 0,
        "32768² = 2³⁰.",
        "Materialising a 32k x 32k fp16 score matrix is 2 GiB for ONE head in ONE layer. That's why long-context models use FlashAttention, which never stores it.",
        topic="params-cost", level=4),
    mcq("A rule of thumb for transformer training compute is FLOPs ≈ 6·N·D. What are N and D?",
        ["N = number of parameters, D = number of training tokens",
         "N = number of layers, D = width of the token vectors",
         "N = number of attention heads, D = size of each head",
         "N = number of training steps, D = number of GPUs used"], 0,
        "The 6 is 2 for the forward pass plus 4 for the backward pass.",
        "Each token costs ~2N FLOPs forward and ~4N backward. A 7B model on 2T tokens ≈ 6·7e9·2e12 ≈ 8.4e22 FLOPs (attention's n² term is extra and small at moderate context).",
        topic="params-cost", level=4),

    # ------------------------------------------------------------------ efficiency
    mcq("What does the KV cache store during text generation?",
        ["The keys and values of all the earlier tokens",
         "The queries of all the earlier tokens",
         "The attention weights of all the earlier tokens",
         "The final answers given to earlier prompts"], 0,
        "What does a new token need from old tokens?",
        "A new token's query must attend to all past keys and values, which never change. Caching them, for every layer, avoids recomputing the whole prefix each step.",
        analogy="Memoisation: compute each past token's K and V once, then look them up.",
        topic="efficiency", level=2),
    tf("The KV cache also stores past tokens' query vectors, because each new step recomputes attention for all earlier tokens.", False,
       "Whose query is needed at step t?",
       "Only the newest token's query is used at each step; past tokens' outputs are already final. So only K and V are cached.",
       topic="efficiency", level=3),
    out("layers, kv_heads, head_dim, seq, bytes_ = 32, 32, 128, 4096, 2\nkv = 2 * layers * kv_heads * head_dim * seq * bytes_\nprint(kv / 2**30, 'GiB')",
        ["2.0 GiB", "1.0 GiB", "0.5 GiB", "4.0 GiB"], 0,
        "The leading 2 is for K and V.",
        "2 x 32 x 32 x 128 x 4096 x 2 bytes = 2 GiB for ONE 4k-token sequence of a Llama-2-7B-like model in fp16. Batch 16 = 32 GiB, more than the weights.",
        topic="efficiency", level=3),
    out("layers, head_dim, seq, bytes_ = 32, 128, 4096, 2\nfor kv_heads in (32, 8, 1):   # MHA, GQA, MQA\n    print(kv_heads, 2 * layers * kv_heads * head_dim * seq * bytes_ / 2**20, 'MiB')",
        ["32 2048.0 MiB\n8 512.0 MiB\n1 64.0 MiB", "32 2048.0 MiB\n8 2048.0 MiB\n1 2048.0 MiB",
         "32 64.0 MiB\n8 512.0 MiB\n1 2048.0 MiB", "32 2048.0 MiB\n8 256.0 MiB\n1 8.0 MiB"], 0,
        "The cache scales linearly with the number of K/V heads.",
        "GQA with 8 KV heads cuts the cache 4x; MQA (1 KV head) cuts it 32x. Query heads stay at 32.",
        topic="efficiency", level=4),
    out("import torch\nB, q_heads, kv_heads, T, hd = 1, 8, 2, 5, 64\nk = torch.zeros(B, kv_heads, T, hd)\nk_full = k.repeat_interleave(q_heads // kv_heads, dim=1)\nprint(k.shape, k_full.shape)",
        ["torch.Size([1, 2, 5, 64]) torch.Size([1, 8, 5, 64])", "torch.Size([1, 2, 5, 64]) torch.Size([1, 2, 20, 64])",
         "torch.Size([1, 8, 5, 64]) torch.Size([1, 2, 5, 64])", "torch.Size([1, 2, 5, 64]) torch.Size([4, 2, 5, 64])"], 0,
        "Each KV head serves q_heads / kv_heads query heads.",
        "In GQA only 2 KV heads are stored; they are expanded (shared) to match the 8 query heads at compute time.",
        topic="efficiency", level=4),
    mcq("What is the main benefit of grouped-query attention (GQA) over standard multi-head attention?",
        ["A much smaller KV cache, with little loss of quality",
         "A much cheaper score matrix, with n² reduced to n",
         "A larger set of K and V weights, with better quality",
         "A separate cache per query head, with faster lookups"], 0,
        "Decoding is memory-bandwidth bound.",
        "GQA shares K/V heads among groups of query heads. Attention FLOPs barely change, but the cache shrinks by q_heads/kv_heads, allowing bigger batches and longer contexts.",
        topic="efficiency", level=4),
    tf("FlashAttention approximates attention to save memory, so its outputs differ noticeably from standard attention.", False,
       "Is it a different formula or a different schedule?",
       "FlashAttention is exact: it computes the same softmax(QKᵀ/√d)V in tiles kept in fast on-chip SRAM, using an online softmax, so the n x n matrix never hits GPU main memory. Only tiny float rounding differences occur.",
       topic="efficiency", level=4),
    mcq("FlashAttention's speedup mainly comes from:",
        ["Moving less data in and out of the GPU's main memory",
         "Computing the scores for only half of the token pairs",
         "Storing the attention scores with a single bit each",
         "Replacing the softmax with a cheaper approximation"], 0,
        "The result is still exact attention, so what is left to save?",
        "Standard attention writes the n x n scores and weights to the GPU's high-bandwidth memory (HBM) and reads them back. FlashAttention fuses matmul, softmax and weighting per tile, cutting this traffic and bringing the extra memory down to O(n). The result is still exact attention.",
        topic="efficiency", level=4),
    out("import torch\nimport torch.nn.functional as F\ntorch.manual_seed(0)\nq, k, v = (torch.randn(1, 2, 4, 8) for _ in range(3))\nmanual = ((q @ k.transpose(-2, -1)) / 8 ** 0.5).masked_fill(\n    torch.triu(torch.ones(4, 4, dtype=torch.bool), 1), float('-inf')).softmax(-1) @ v\nfused = F.scaled_dot_product_attention(q, k, v, is_causal=True)\nprint(fused.shape, torch.allclose(manual, fused, atol=1e-5))",
        ["torch.Size([1, 2, 4, 8]) True", "torch.Size([1, 2, 4, 4]) True", "torch.Size([1, 2, 4, 8]) False", "torch.Size([2, 4, 8]) True"], 0,
        "The fused kernel computes the same formula.",
        "F.scaled_dot_product_attention (which can dispatch to FlashAttention-style kernels) matches the manual masked softmax(QKᵀ/√d)V; output keeps (B, heads, T, head_dim).",
        topic="efficiency", level=3),
    mcq("Sliding-window attention (as in Mistral 7B) limits each token to the last W tokens per layer. How can information still travel further than W?",
        ["Through depth: L layers can reach about L·W tokens back",
         "Through the cache: each layer stores the full history",
         "Through positions: the encodings carry the older content",
         "It can't: a token older than W is lost at every depth"], 0,
        "What has the token W steps back already seen?",
        "Layer 2 sees tokens that themselves saw W back, so reach grows with depth, while per-layer cost and cache stay O(W).",
        topic="efficiency", level=4),

    # ================================================================== round 2 additions
    # ------------------------------------------------------------------ long-context
    mcq("A model card says the model has a context window of 8,192 tokens. That means:",
        ["The prompt and the reply can total about 8,192 tokens",
         "The reply can have 8,192 tokens, whatever the prompt's size",
         "The vocabulary has 8,192 tokens to choose the next one from",
         "The vector for each token has 8,192 numbers inside it"], 0,
        "Think about what the attention layers handle in one go.",
        "The context window is the longest sequence the attention layers handle in one go, and the input and output share it. It is not the vocabulary, the head count or d_model. In a product, your prompt, retrieved documents and reply all have to fit in this budget.",
        analogy="Like a request-body size limit on an API: everything you send plus the reply has to fit under the cap.",
        topic="long-context", level=1),
    fill("The maximum number of tokens a transformer can attend to in one pass is called its context ____.", "window",
         "It is the 'view' the model has over the text.",
         "The context window (or context length). Attention cannot see anything outside it, which is why chat apps trim or summarise old turns.",
         topic="long-context", level=1),
    tf("For a fixed model, doubling the number of tokens in the context roughly doubles the KV-cache memory for that sequence.", True,
       "Each token adds one K and one V vector per layer.",
       "KV-cache size is linear in sequence length: 2 × layers × kv_heads × head_dim × bytes per token. The attention score matrix grows quadratically, but the cache grows linearly. That linear growth still limits how many long chats one GPU can hold.",
       topic="long-context", level=2),
    out("W, layers, kv_heads, hd, b = 4096, 32, 8, 128, 2\nper_tok = 2 * layers * kv_heads * hd * b\nfor seq in (4096, 32768):\n    print(seq, per_tok * min(seq, W) / 2**20, 'MiB')",
        ["4096 512.0 MiB\n32768 512.0 MiB", "4096 512.0 MiB\n32768 4096.0 MiB", "4096 128.0 MiB\n32768 1024.0 MiB", "4096 512.0 MiB\n32768 64.0 MiB"], 0,
        "With a sliding window of W tokens, how many past tokens does each layer keep?",
        "Each token costs 2·32·8·128·2 = 131,072 bytes (128 KiB). With sliding-window attention the cache is a rolling buffer of the last W tokens, so it stops growing at W: 4096 × 128 KiB = 512 MiB at any length. The tempting 4096 MiB is the full-attention answer, where the cache keeps every token.",
        diagram="""
 rolling KV buffer, W = 4
 step 5: [t2 t3 t4 t5]      t1 evicted
 step 6: [t3 t4 t5 t6]      t2 evicted
 memory stays O(W), not O(seq)
""",
        topic="long-context", level=3),
    mcq("Teams running long chats with a sliding KV cache found that evicting the very FIRST few tokens makes quality collapse, even when those tokens are just '<s> The'. The usual explanation is:",
        ["Heads park spare attention on the first tokens, so every row is distorted",
         "Heads look up the system prompt there, so the main instructions are lost",
         "Position 0 is needed by the encoding, so all the later angles are wrong",
         "The cache is stored in reverse, so the newest tokens are deleted instead"], 0,
        "What does a softmax row do when no key is relevant?",
        "Softmax makes each row's weights sum to 1, so a head must hand out its full weight even when no key is relevant. Trained models park it on the first tokens, which every later token can see: 'attention sinks'. If you keep a few sink tokens plus a recent window, quality stays stable. The system prompt answer is tempting, but the effect appears even when those tokens carry no meaning.",
        topic="long-context", level=4),
    mcq("A RoPE model trained on 4,096 tokens must handle 16,384. 'Position interpolation' does this by:",
        ["Scaling positions down by 4, so the angles stay in the trained range",
         "Adding new learned vectors for the positions from 4,096 to 16,384",
         "Removing the position information from all tokens past 4,096",
         "Splitting the input into four chunks that can't attend to each other"], 0,
        "RoPE has no table of positions to extend. What does 'interpolation' suggest?",
        "Past the trained length, RoPE produces rotation angles the model never saw, especially in the slow, low-frequency dimensions, and quality drops. Dividing positions by the scale factor (16,384 / 4,096 = 4) keeps every angle inside the trained range; a short fine-tune then adapts the model to the finer spacing. NTK-aware and YaRN-style methods refine this by scaling different frequencies by different amounts. Chunking with no cross-chunk attention would lose long-range links altogether.",
        topic="long-context", level=4),
    tf("Because RoPE scores depend only on the relative offset between tokens, a RoPE model works just as well at 4x its training length without any change.", False,
       "Relative does not mean 'offsets of any size were seen in training'.",
       "The score depends on m − n, but offsets larger than any seen in training give rotation angles the model never learned to read, so perplexity jumps past the trained length. That's why long-context releases use RoPE scaling (interpolation, NTK, YaRN) plus long-context fine-tuning.",
       topic="long-context", level=4),

    # ------------------------------------------------------------------ attn-code
    mcq("F.scaled_dot_product_attention in PyTorch expects multi-head queries laid out as:",
        ["(batch, heads, seq_len, head_dim)", "(batch, seq_len, heads, head_dim)", "(seq_len, batch, d_model)", "(heads, batch, head_dim, seq_len)"], 0,
        "It applies attention over the last two axes.",
        "SDPA treats every leading axis as a batch dimension and attends over the last two: (…, L, E). So after projecting you call .view(B, T, h, hd).transpose(1, 2) to get (B, h, T, hd). If you forget the transpose, it attends over heads instead of tokens: the shapes still work, but the model learns garbage.",
        topic="attn-code", level=2),
    fill("In PyTorch, to set masked attention scores to -inf you call scores.____(mask, float('-inf')).", "masked_fill",
         "It fills positions where a boolean mask is True.",
         "scores.masked_fill(mask, float('-inf')) replaces scores wherever mask is True, before the softmax. Doing it after the softmax (or multiplying by 0) means the rows no longer sum to 1.",
         topic="attn-code", level=2),
    fill("To make F.scaled_dot_product_attention apply a standard causal mask without building one, pass is_causal=____.", "True",
         "It's a boolean flag.",
         "is_causal=True builds the lower-triangular mask inside the kernel, which also lets fused kernels skip the masked tiles entirely. Do not pass attn_mask at the same time.",
         topic="attn-code", level=2),
    out("import torch\ns = torch.tensor([[2.0, 0.0], [0.0, 1.0], [1.0, 1.0]])  # 3 queries x 2 keys\nw = s.softmax(dim=0)          # bug: should be dim=-1\nprint([round(x, 2) for x in w.sum(dim=0).tolist()],\n      [round(x, 2) for x in w.sum(dim=1).tolist()])",
        ["[1.0, 1.0] [0.82, 0.51, 0.67]", "[0.82, 0.51, 0.67] [1.0, 1.0]", "[1.0, 1.0] [1.0, 1.0, 1.0]", "[1.5, 1.5] [1.0, 1.0, 1.0]"], 0,
        "dim=0 normalises down the columns (across queries).",
        "With dim=0 each KEY column sums to 1, so the queries no longer get a probability distribution over keys: the query rows sum to 0.82, 0.51 and 0.67. Nothing crashes, which is why this bug gets past code review. Add a unit test that weights.sum(-1) is all ones.",
        diagram="""
            key0  key1
 query0  [  w     w  ]  <- must sum to 1 (dim=-1)
 query1  [  w     w  ]
 query2  [  w     w  ]
            ^ dim=0 sums these columns instead
""",
        topic="attn-code", level=3),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nmha = nn.MultiheadAttention(8, 2, batch_first=True)\nx = torch.randn(1, 3, 8)\npad = torch.tensor([[False, False, True]])   # 3rd token is [PAD]\n_, w = mha(x, x, x, key_padding_mask=pad)\nprint(w.shape, [round(v, 3) for v in w[0, :, 2].tolist()])",
        ["torch.Size([1, 3, 3]) [0.0, 0.0, 0.0]", "torch.Size([1, 2, 3, 3]) [0.0, 0.0, 0.0]", "torch.Size([1, 3, 3]) [0.333, 0.333, 0.333]", "torch.Size([1, 3, 3]) [0.0, 0.0, 1.0]"], 0,
        "In nn.MultiheadAttention, True in key_padding_mask means 'ignore this key'.",
        "key_padding_mask has shape (batch, keys) and True marks pad keys, so every query gives column 2 a weight of 0. By default the weights come back averaged over heads, with shape (B, L, S). A padding mask hides pad KEYS. The pad query rows still produce some output, and you leave them out of the loss.",
        topic="attn-code", level=3),
    out("import torch\nimport torch.nn.functional as F\ntorch.manual_seed(0)\nq, k, v = (torch.randn(1, 1, 4, 8) for _ in range(3))\nfuture = torch.triu(torch.ones(4, 4, dtype=torch.bool), diagonal=1)  # True = future\nref = F.scaled_dot_product_attention(q, k, v, is_causal=True)\na = F.scaled_dot_product_attention(q, k, v, attn_mask=future)\nb = F.scaled_dot_product_attention(q, k, v, attn_mask=~future)\nprint(torch.allclose(a, ref), torch.allclose(b, ref))",
        ["False True", "True False", "True True", "False False"], 0,
        "For SDPA's boolean attn_mask, what does True mean?",
        "In F.scaled_dot_product_attention a boolean mask means True = 'may attend'. In nn.MultiheadAttention (attn_mask and key_padding_mask), True means 'blocked'. So passing the 'future' mask to SDPA lets each token see ONLY the future. These opposite conventions are a classic bug when porting code between the two APIs.",
        analogy="Like an allow-list vs a deny-list in a firewall config: same boolean column, opposite meaning. Mix them up and you open exactly the ports you meant to close.",
        topic="attn-code", level=3),
    out("import torch\nprint(torch.tensor([-1e9]).half().tolist(), torch.finfo(torch.float16).min)",
        ["[-inf] -65504.0", "[-1000000000.0] -65504.0", "[-65504.0] -65504.0", "[-inf] -inf"], 0,
        "What is the largest finite magnitude float16 can hold?",
        "float16 tops out at ±65,504, so the -1e9 'big negative' that many code samples use for masking becomes -inf in half precision. If every key in a row is masked, the softmax over all -inf gives NaN. Libraries use torch.finfo(dtype).min (or a real -inf with a guard) and often compute the softmax in float32.",
        topic="attn-code", level=3),
    mcq("You train a small GPT from scratch. After 200 steps the training loss is near 0.0 and generations are nonsense. The most likely bug is:",
        ["The causal mask is wrong, so each position can see its own target",
         "The learning rate is too low, so the weights have hardly moved",
         "The scores are divided by √d_k, so the attention is too sharp",
         "The model has too few heads, so it can't learn the word order"], 0,
        "When is a very low training loss bad news?",
        "Without a causal mask, position t can attend to position t+1, which is its own target, so the model learns to copy and the loss collapses. At generation time the future doesn't exist, so the output is garbage. It's the language-model version of target leakage. Always test that changing token t+1 does not change the logits at position t.",
        analogy="Like a test that passes because it reads the expected value from the fixture it is checking: green in CI, broken in prod.",
        topic="attn-code", level=3),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nmha = nn.MultiheadAttention(8, 2)          # batch_first defaults to False\nx = torch.randn(4, 5, 8)                    # meant as (batch=4, seq=5, d=8)\ny1, _ = mha(x, x, x)\nx2 = x.clone(); x2[1] += 1.0                 # change only 'sentence' 1\ny2, _ = mha(x2, x2, x2)\nprint(y1.shape, torch.allclose(y1[0], y2[0]))",
        ["torch.Size([4, 5, 8]) False", "torch.Size([4, 5, 8]) True", "torch.Size([5, 4, 8]) True", "RuntimeError"], 0,
        "Without batch_first=True, which axis does the module treat as the sequence?",
        "nn.MultiheadAttention expects (seq, batch, embed) by default. It reads your (4, 5, 8) tensor as 5 sequences of 4 positions each, so attention mixes across your 'sentences': editing sentence 1 changes sentence 0's output. The shapes match, so nothing crashes. Fix it with batch_first=True, and add a test that batch items are independent.",
        diagram="""
 you meant:   x[b, t, d]   b = sentence
 module read: x[t, b, d]   t = sentence  (!)
 attention mixes along t -> across sentences
""",
        topic="attn-code", level=4),

    # ------------------------------------------------------------------ more on core topics
    out("import numpy as np\nq = np.array([1.0, 2.0])\nK = np.array([[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]])  # three identical keys\nV = np.array([[0.0], [3.0], [6.0]])\ns = K @ q / np.sqrt(2)\nw = np.exp(s) / np.exp(s).sum()\nprint(np.round(w, 3).tolist(), round(float(w @ V[:, 0]), 3))",
        ["[0.333, 0.333, 0.333] 3.0", "[1.0, 0.0, 0.0] 0.0", "[0.0, 0.0, 1.0] 6.0", "[0.333, 0.333, 0.333] 9.0"], 0,
        "If every key gives the same score, how should the weight be split?",
        "Identical keys give identical scores, so softmax splits the weight evenly and the output is the plain average of the values: (0 + 3 + 6) / 3 = 3. When there is no signal, attention falls back to mean pooling.",
        topic="qkv", level=2),
    mcq("A dense (linear) layer multiplies inputs by a fixed weight matrix. How are attention weights different?",
        ["They are computed from each input, so they change with the sentence",
         "They are learned in training, so they stay fixed for every sentence",
         "They are drawn at random, so they differ on each run of a sentence",
         "They are equal for all tokens, so each sentence gets a plain average"], 0,
        "Which numbers in attention are parameters, and which are activations?",
        "W_Q, W_K, W_V and W_O are learned parameters, but the attention weights softmax(QKᵀ/√d) are activations computed for each input. This data-dependent mixing is what makes attention powerful. It is also why attention's cost depends on sequence length.",
        topic="qkv", level=2),
    mcq("A Vision Transformer (ViT) applies a standard transformer encoder to images by:",
        ["Cutting the image into patches and treating each patch as a token",
         "Reading the image pixel by pixel and treating each one as a token",
         "Running a deep convolution and treating each filter as a token",
         "Writing a caption for the image and treating each word as a token"], 0,
        "Attention cost grows with the square of the number of tokens.",
        "ViT turns each 16×16 patch into one 'token' (196 in all for a 224×224 image), adds position embeddings, then runs ordinary self-attention. With one token per pixel there would be 50,176 tokens, and the n² cost would be about 2.5 billion scores per head.",
        topic="architectures", level=2),
    tf("In multi-head attention, each head has its own query, key and value projections (in practice, slices of the big W_Q, W_K, W_V matrices).", True,
       "Each head looks for its own kind of pattern.",
       "Each head gets its own d_model × head_dim projections. They are usually stored as one d_model × d_model matrix and split by reshaping. That's how different heads can learn different ideas of what is 'relevant'.",
       topic="multi-head", level=1),
    out("import torch\nimport torch.nn as nn\nmha = nn.MultiheadAttention(16, 4, batch_first=True)\nx = torch.zeros(2, 7, 16)\ny, w = mha(x, x, x)\n_, w_all = mha(x, x, x, average_attn_weights=False)\nprint(tuple(y.shape), tuple(w.shape), tuple(w_all.shape))",
        ["(2, 7, 16) (2, 7, 7) (2, 4, 7, 7)", "(2, 7, 16) (2, 4, 7, 7) (2, 4, 7, 7)", "(2, 7, 4) (2, 7, 7) (2, 4, 7, 7)", "(2, 7, 16) (2, 7, 16) (2, 4, 7, 16)"], 0,
        "By default the returned weights are averaged over heads.",
        "The output keeps the shape (B, T, d_model). The weights come back as (B, L, S), averaged over heads, unless you pass average_attn_weights=False to get (B, heads, L, S). If you plot 'the attention map' from the default output, you are looking at a blend of all heads, not any single head.",
        topic="multi-head", level=3),
    mcq("In multi-head attention with d_model = 1024 and 16 heads, the scores are scaled by:",
        ["1/√64, using the per-head dimension", "1/√1024, using d_model", "1/16, using the number of heads", "1/√16, using the number of heads"], 0,
        "Which vectors are actually dotted together inside one head?",
        "Each head takes dot products of 64-dim query and key vectors, so each score has a variance of about 64 and the right scale is 1/√64 = 1/8. Using √d_model shrinks the scores 4x too much, which flattens attention. F.scaled_dot_product_attention defaults to 1/√(last dim of q), which is head_dim if your tensors are laid out correctly.",
        topic="multi-head", level=3),
    out("import torch\nimport torch.nn.functional as F\ntorch.manual_seed(0)\nq, k, v = (torch.randn(1, 1, 3, 16) for _ in range(3))\nmanual = (q @ k.transpose(-2, -1) * 0.25).softmax(-1) @ v\nprint(torch.allclose(F.scaled_dot_product_attention(q, k, v), manual, atol=1e-6),\n      torch.allclose(F.scaled_dot_product_attention(q, k, v, scale=1.0), manual, atol=1e-6))",
        ["True False", "False True", "True True", "False False"], 0,
        "What is 1/√16?",
        "SDPA's default scale is 1/√E with E = q.size(-1) = 16, i.e. 0.25, so it matches the manual version. scale=1.0 turns scaling off and gives sharper weights. The scale argument is there for models that fold the scale into their weights or use a custom one.",
        topic="sdpa", level=3),
    tf("Multiplying every attention score in a row by 2 leaves the softmax weights unchanged, just like adding a constant does.", False,
       "Adding shifts the scores; multiplying stretches the gaps.",
       "softmax(s + c) = softmax(s), but softmax(2s) is sharper: for scores [1, 2, 3] the top weight goes from 0.665 to 0.867. Scaling the scores acts like a temperature (×2 is T = 0.5), which is exactly why the 1/√d_k factor matters.",
       topic="sdpa", level=3),
    out("import torch\nB, T = 2, 4\nlengths = torch.tensor([4, 2])\npad = torch.arange(T)[None, :] >= lengths[:, None]          # (B, T)  True = pad key\ncausal = torch.triu(torch.ones(T, T, dtype=torch.bool), 1)  # (T, T)  True = future\nmask = causal[None, None] | pad[:, None, None, :]\nprint(mask.shape, mask[1, 0, 3].int().tolist())",
        ["torch.Size([2, 1, 4, 4]) [0, 0, 1, 1]", "torch.Size([2, 4, 4]) [0, 0, 1, 1]", "torch.Size([2, 1, 4, 4]) [0, 0, 0, 0]", "torch.Size([2, 1, 4, 4]) [1, 1, 0, 0]"], 0,
        "Sentence 1 has length 2; row 3 is its last query. Which keys are blocked?",
        "Broadcasting (1,1,T,T) | (B,1,1,T) gives (B,1,T,T): one mask per sentence, shared by all heads. In sentence 1, query 3 has no future tokens to hide, but keys 2 and 3 are padding, so the row is [0, 0, 1, 1] (1 = blocked). Put the pad mask on the wrong axis (the query axis) and it silently hides the wrong things.",
        diagram="""
 causal (1,1,T,T)   pad (B,1,1,T)
        \\              /
         OR (broadcast)
              |
        mask (B,1,T,T)   heads share it
""",
        topic="shapes-masks", level=3),
    mcq("You batch three prompts of different lengths for generation with a decoder-only model. Why do most libraries pad on the LEFT for this?",
        ["So every prompt's last real token is at the end, where generation starts",
         "So every prompt's first token is at position 0, as it was in training",
         "So the causal mask hides the pads, which it can't do on the right",
         "So the pads take up less memory, as those on the left aren't stored"], 0,
        "From which position does the model read the next token's logits?",
        "Generation reads the logits at the last position and appends the new token there. With right padding, short prompts would end in [PAD] and the new token would come after the pads. Left padding, plus an attention mask and position ids that skip the pads, lines up every prompt's real ending on the right. Training usually pads on the right, which is why the switch catches people out.",
        diagram="""
 right pad:  [The cat PAD PAD] -> next after PAD  (bad)
 left pad:   [PAD PAD The cat] -> next after 'cat'
""",
        topic="shapes-masks", level=4),
    out("import torch\nimport torch.nn.functional as F\ntorch.manual_seed(0)\nk, v = torch.randn(1, 1, 5, 8), torch.randn(1, 1, 5, 8)\nq = torch.randn(1, 1, 1, 8)                 # one new token, 5 cached keys\nout = F.scaled_dot_product_attention(q, k, v, is_causal=True)\nprint(torch.allclose(out, v[..., :1, :]))",
        ["True", "False", "RuntimeError", "nan"], 0,
        "is_causal builds a mask of shape (L, S) = (1, 5). Which corner is it aligned to?",
        "PyTorch's is_causal mask is aligned to the top-left corner: tril(ones(L, S)). With L = 1, the single query may only see key 0, so the output is just v[0]. During KV-cached decoding the new token should see ALL cached keys, so pass is_causal=False for a one-token query (or a bottom-right aligned mask for chunks). This bug gives generations that read fluently but ignore the context.",
        diagram="""
 tril(1 x 5), top-left:   [1 0 0 0 0]   sees only k0
 what decode needs:       [1 1 1 1 1]   sees k0..k4
""",
        topic="shapes-masks", level=4),
    out("import torch\nimport torch.nn.functional as F\nq = k = v = torch.ones(1, 1, 2, 4)\nm = torch.tensor([[True, True], [False, False]])   # row 1 may attend to nothing\nprint(F.scaled_dot_product_attention(q, k, v, attn_mask=m)[0, 0, :, 0].tolist())",
        ["[1.0, 0.0]", "[1.0, nan]", "[1.0, 1.0]", "RuntimeError"], 0,
        "A hand-written softmax over all -inf gives NaN; PyTorch's SDPA handles this case differently.",
        "Row 0 sees two identical values, so its output is 1.0. Row 1 is fully masked. Recent PyTorch SDPA (this run uses 2.6) returns zeros for fully masked rows instead of NaN, while a manual masked_fill(-inf).softmax still gives NaN. Don't rely on either behaviour: make sure no real query row is fully masked (e.g. let pad queries see themselves) and leave pad rows out of the loss.",
        topic="shapes-masks", level=4),
    mcq("You use RoPE in a decoder. Which tensors get rotated?",
        ["Queries and keys, but not values",
         "Values, but not queries or keys",
         "Queries, keys and values alike",
         "Token embeddings, before attention"], 0,
        "What should position affect: the matching, the content, or both?",
        "RoPE rotates q and k by angles proportional to their positions, so q·k depends on the relative offset. V is the content that gets mixed, and it doesn't need position. Cached keys are stored already rotated, so a decode step only has to rotate the new token's q and k.",
        topic="positions", level=3),
    tf("RoPE works by adding a position vector to each token embedding before the first layer, like sinusoidal encodings.", False,
       "Where in the network does RoPE act, and is it addition?",
       "RoPE multiplies (rotates) the query and key vectors inside every attention layer, and nothing is added at the input. That's why RoPE models have no position-embedding table, and why every layer gets the position signal directly.",
       topic="positions", level=3),
    mcq("Many modern LLMs replace LayerNorm with RMSNorm. What does RMSNorm drop?",
        ["Subtracting the mean; it only divides by the RMS and rescales",
         "Dividing by the spread; it only subtracts the mean and rescales",
         "Working per token; it takes its statistics over the batch instead",
         "The learned scale; it only subtracts the mean and divides"], 0,
        "RMS = sqrt(mean(x²)).",
        "RMSNorm computes x / sqrt(mean(x²) + eps) * g, with a learned scale g. Dropping the mean and the bias saves one reduction and works about as well in practice for less compute. It still works per token like LayerNorm and uses no batch statistics.",
        topic="block", level=3),
    out("d = 4096\nclassic = 2 * d * (4 * d)                 # up + down, hidden 4d\nhidden = int(8 * d / 3)                   # SwiGLU uses 3 matrices\nswiglu = 3 * d * hidden\nprint(classic, swiglu, round(swiglu / classic, 3))",
        ["134217728 134209536 1.0", "134217728 201326592 1.5", "134217728 134209536 0.667", "67108864 134209536 2.0"], 0,
        "Three matrices with hidden 8d/3 vs two matrices with hidden 4d.",
        "A SwiGLU FFN uses three matrices: gate, up and down. To keep the parameter count of a classic 4d FFN, the hidden size shrinks to about 8d/3: 3 · d · 8d/3 = 8d², the same as 2 · d · 4d. That's why gated-FFN models list odd intermediate sizes such as 11,008 (8d/3 rounded up) for d = 4096.",
        topic="block", level=4),
    mcq("In an encoder-decoder model generating a 200-token translation of a 500-token source, the cross-attention keys and values:",
        ["Are computed once from the encoder and reused at every step",
         "Are computed again from the encoder at every decoding step",
         "Grow by one token per step, as the self-attention cache does",
         "Come from the tokens that the decoder has already written"], 0,
        "Does the source change while you translate?",
        "The source doesn't change, so its K and V (one set per decoder layer) are projected once and cached for the whole request. Only the decoder's self-attention cache grows each step. Serving stacks for translation and speech models precompute these to save work.",
        topic="self-cross", level=3),
    out("import torch\nimport torch.nn.functional as F\ntorch.manual_seed(0)\nq, k, v = (torch.randn(1, 1, 6, 8) for _ in range(3))\nfull = F.scaled_dot_product_attention(q, k, v, is_causal=True)\nstep = F.scaled_dot_product_attention(q[..., -1:, :], k, v)   # last token vs cached K, V\nprint(step.shape, torch.allclose(full[..., -1:, :], step, atol=1e-6))",
        ["torch.Size([1, 1, 1, 8]) True", "torch.Size([1, 1, 6, 8]) True", "torch.Size([1, 1, 1, 8]) False", "torch.Size([1, 1, 1, 6]) True"], 0,
        "The last token is allowed to see every earlier token anyway.",
        "The last row of causal attention is the new query scored against all keys, which is exactly what one KV-cached decode step computes. That's why caching is exact, not an approximation: the cache only saves recomputing K and V for the prefix. Note there is no is_causal here (see the top-left alignment trap).",
        topic="efficiency", level=3),
    mcq("Why is a single decode step (one new token, batch size 1) usually limited by memory bandwidth rather than by FLOPs?",
        ["Every weight is read from memory but used for only one multiply-add",
         "Every weight is used many times, but the softmax has to wait for it",
         "Every token is sent to the CPU, which has to decode it into text",
         "Every row is padded to a full matrix, which fills up the memory"], 0,
        "Arithmetic intensity = FLOPs per byte loaded.",
        "With one query row, each matmul becomes a matrix-vector product: every weight and every cached K/V value loaded is used about once, so the GPU sits waiting on memory (HBM). Batching many sequences reuses each weight load across rows, so throughput rises with batch size until compute or KV memory runs out. Prefill, with thousands of rows, is compute-bound instead.",
        topic="efficiency", level=3),
    out("import torch\nk = torch.arange(2).float().view(1, 2, 1, 1).expand(1, 2, 3, 4)  # 2 KV heads\nk8 = k.repeat_interleave(4, dim=1)                              # 8 query heads\nprint(k8.shape[1], k8[0, :, 0, 0].int().tolist())",
        ["8 [0, 0, 0, 0, 1, 1, 1, 1]", "8 [0, 1, 0, 1, 0, 1, 0, 1]", "2 [0, 1]", "8 [0, 0, 1, 1, 0, 0, 1, 1]"], 0,
        "repeat_interleave repeats each element before moving to the next.",
        "In GQA, query heads 0-3 share KV head 0 and heads 4-7 share KV head 1, which is what repeat_interleave gives. Using .repeat (tiling) would give [0, 1, 0, 1, …] and pair heads with the wrong KV head. There is no error, just a broken model once you load pretrained weights. Fused kernels avoid making the copy at all.",
        diagram="""
 q heads:  0 1 2 3 | 4 5 6 7
            \\ | | /   \\ | | /
 kv heads:    0         1
""",
        topic="efficiency", level=3),
    fill("FlashAttention's online softmax processes keys tile by tile, keeping a running maximum and a running ____ of exponentials so it never stores the full score row.", "sum",
         "The softmax denominator.",
         "It keeps m (the running max) and l (the running sum of exp(s − m)). When a new tile raises the max, the old sum and the output accumulator are rescaled by exp(m_old − m_new). The result is exact.",
         topic="efficiency", level=3),
    mcq("Serving engines like vLLM use 'PagedAttention' for the KV cache. What problem does it solve?",
        ["Memory wasted by reserving a maximum-length buffer per request",
         "Compute wasted by scoring every token against all the others",
         "Accuracy lost by storing keys and values in fewer bits",
         "Time lost by sending each request to a different GPU"], 0,
        "Think OS virtual memory and pages.",
        "Reserving one contiguous max_len buffer for every request up front leaves most of that memory unused (fragmentation). Paged KV storage allocates fixed-size blocks on demand and maps each sequence's logical tokens to physical blocks through a block table, like OS paging. Far more sequences fit, and requests with a shared prefix can point to the same blocks. The attention maths doesn't change.",
        analogy="Like the OS handing a process 4 KB pages on demand instead of reserving its maximum possible heap up front.",
        topic="efficiency", level=3),
    out("import numpy as np\ns = np.array([1.0, 3.0, 2.0, 5.0]); v = np.array([10.0, 20.0, 30.0, 40.0])\nref = (np.exp(s - s.max()) / np.exp(s - s.max()).sum()) @ v\nm, l, acc = -np.inf, 0.0, 0.0\nfor blk in (slice(0, 2), slice(2, 4)):          # two tiles of keys\n    m_new = max(m, s[blk].max())\n    scale = np.exp(m - m_new)                      # rescale old running sums\n    p = np.exp(s[blk] - m_new)\n    l, acc, m = l * scale + p.sum(), acc * scale + p @ v[blk], m_new\nprint(round(acc / l, 4), round(float(ref), 4))",
        ["36.8806 36.8806", "36.8806 25.0", "25.0 36.8806", "nan 36.8806"], 0,
        "The rescale by exp(m_old − m_new) fixes up the earlier tile.",
        "This is the FlashAttention trick in miniature. Process the keys in tiles, keep a running max m, a running sum l and a running weighted sum acc, and rescale them whenever the max changes. The tiled result equals full softmax attention exactly, but only one tile of scores is ever in memory. (On the first tile exp(-inf) = 0, so the empty starting state drops out.)",
        topic="efficiency", level=4),
    out("layers, kv_heads, head_dim, bytes_ = 80, 8, 128, 2\nper_token = 2 * layers * kv_heads * head_dim * bytes_\nprint(per_token // 1024, 'KiB/token', per_token * 131072 / 2**30, 'GiB @128k')",
        ["320 KiB/token 40.0 GiB @128k", "160 KiB/token 20.0 GiB @128k", "2560 KiB/token 320.0 GiB @128k", "320 KiB/token 4.0 GiB @128k"], 0,
        "Don't forget the 2 (K and V) and 2 bytes for fp16.",
        "2 · 80 · 8 · 128 · 2 = 327,680 bytes = 320 KiB per token for a 70B-class GQA model. One 128k-token conversation needs 40 GiB of KV cache, about a third of the fp16 weights. With full MHA (64 KV heads) it would be 8x more, which is why long-context models all use GQA.",
        topic="efficiency", level=4),
    out("gpu, weights = 80, 16               # GiB\nper_token_kib = 128                  # KV cache per token\nctx = 8192\nper_seq_gib = per_token_kib * ctx / 2**20\nprint(per_seq_gib, int((gpu - weights) // per_seq_gib))",
        ["1.0 64", "1.0 80", "0.125 512", "8.0 8"], 0,
        "KiB × tokens → GiB is a divide by 2^20.",
        "128 KiB × 8192 = 1 GiB per full-length sequence. That leaves 80 − 16 = 64 GiB, so at most 64 concurrent 8k sequences fit, and fewer in practice (activations, fragmentation, CUDA context). This is how you size a serving fleet: KV memory, not FLOPs, limits concurrency.",
        analogy="Like sizing a DB connection pool by RAM per connection: the box has CPU to spare, but memory decides how many sessions fit.",
        topic="efficiency", level=4),
    tf("Grouped-query attention with 32 query heads and 8 KV heads cuts the attention-score FLOPs by about 4x compared with 32 KV heads.", False,
       "How many QKᵀ products are still computed?",
       "All 32 query heads still score against every key, so the QKᵀ and weights·V FLOPs don't change. GQA cuts the KV projection parameters by 4x and, more importantly, the KV cache and memory traffic, and that is what speeds up memory-bound decoding. Interviewers like this distinction.",
       topic="efficiency", level=4),
    mcq("A model with MQA (one KV head) is served with tensor parallelism across 8 GPUs, splitting heads across GPUs. What happens to the KV head?",
        ["Each GPU keeps a full copy, which undoes part of the memory saving",
         "Each GPU keeps one eighth of it, which preserves the memory saving",
         "One GPU keeps it, and the other seven skip the attention layers",
         "One GPU keeps it for each layer, and the layers take turns"], 0,
        "Heads are the unit you shard by.",
        "Tensor-parallel attention gives each GPU a subset of the heads. With only 1 KV head, every GPU needs it, so the cache is copied 8 times. GQA shards cleanly when kv_heads equals the TP degree (or a multiple of it). That is one practical reason GQA beat MQA for big models, besides MQA's small quality loss.",
        topic="efficiency", level=4),
    out("d = 4096\nproj_ffn = 24 * d * d          # per token per layer: QKVO (8d^2) + FFN (16d^2) FLOPs\nfor n in (2048, 24576, 131072):\n    attn = 4 * n * d           # QK^T scores + weights @ V for one token over n keys\n    print(n, round(attn / proj_ffn, 2))",
        ["2048 0.08\n24576 1.0\n131072 5.33", "2048 0.5\n24576 6.0\n131072 32.0", "2048 0.08\n24576 0.08\n131072 0.08", "2048 1.0\n24576 12.0\n131072 64.0"], 0,
        "Ratio = 4nd / 24d² = n / 6d.",
        "Per token and per layer, the matmuls cost about 24d² FLOPs whatever the sequence length, while attention over n keys costs 4nd. They break even at n = 6d (24,576 for d = 4096). At typical chat lengths the projections and FFN dominate, but at 128k context attention costs 5x more than they do. So the 6·N·D rule underestimates long-context training and prefill.",
        topic="params-cost", level=4),
    mcq("Linear-attention and state-space style models (recurrent 'RNN-like' layers) offer O(n) cost and a fixed-size state at generation time. What is the usual trade-off versus softmax attention?",
        ["Exact recall of details from far back in the text is weaker",
         "Generation gets slower with each token, as the state grows",
         "Training has to run on one token at a time, so GPUs sit idle",
         "The order of the input tokens is lost unless it is added back"], 0,
        "What does softmax attention keep that these models throw away?",
        "Softmax attention keeps every past K and V, so it can look up any earlier token, at a memory cost that grows with every token. Fixed-state models are cheap and use constant memory, but they compress the past and lose detail, which shows up on retrieval and copying tasks, such as repeating a phone number from far back. Hybrids add a few attention layers to a recurrent stack to get both.",
        topic="why-attention", level=4),
]
