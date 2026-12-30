from textwrap import dedent

from helpers import mcq, tf, out, fill, lesson


def C(s):
    return dedent(s).strip("\n")


SUBJECT = "dl-rnn"

TOPICS = [
    ("sequences", "Sequences and why order matters"),
    ("recurrence", "The recurrence and shared weights"),
    ("shapes", "Shapes in nn.RNN and nn.LSTM"),
    ("bptt", "Backpropagation through time and truncation"),
    ("grad-time", "Vanishing and exploding gradients in time"),
    ("lstm", "The LSTM cell and its gates"),
    ("gru", "The GRU"),
    ("bi-stacked", "Bidirectional and stacked RNNs"),
    ("task-shapes", "Task shapes: many-to-one, many-to-many, encoder-decoder"),
    ("padding", "Padding, packing and masking"),
    ("vs-transformers", "Where RNNs still fit against transformers"),
]

LESSONS = {
    "sequences": lesson(
        "In a sentence, a song or a day of sensor readings, the order of the items is part of the message. "
        "Seeing what an order-blind model throws away tells you when a sequence model is needed.",
        ["A sequence is data whose items come in an order that carries meaning: words, audio samples, daily prices.",
         "A bag of words keeps how often each word appears and drops the order, so two sentences with the same words look identical to it.",
         "Sequences have different lengths, but an ordinary dense network needs an input of one fixed size.",
         "A sequence model reads one item at a time and keeps a running summary, so it handles any length and can use the order.",
         "Text reaches the model as a tensor of shape (batch, time, features): each token id is looked up as a vector of numbers."],
        example="""
"not bad, quite good"      "not good, quite bad"
        |                           |
 bag of words: {not, bad, quite, good} for both
        |                           |
   same input, so the same prediction is forced

 read in order:  not -> bad     vs    not -> good
 the model can now tell praise from complaint
""",
        lang="text",
        trap="Thinking word counts are always enough. They work for topic labels, but any meaning that depends on "
             "who did what, or on what a \"not\" applies to, is lost once the order is gone."),
    "recurrence": lesson(
        "A recurrent neural network (RNN) reads a sequence one step at a time with one small rule. Knowing "
        "that rule lets you compute a hidden state by hand and count the weights.",
        ["The hidden state `h_t` is a vector that summarises everything read up to step `t`.",
         "Each step applies `h_t = tanh(W_x x_t + W_h h_{t-1} + b)`: mix the new input with the old state, then squash into -1 to 1.",
         "The same `W_x`, `W_h` and `b` are used at every step, so the number of weights does not depend on the sequence length.",
         "`nn.RNN(I, H)` has `H*I + H*H + 2H` weights: PyTorch stores two bias vectors of size `H`.",
         "The first step has no earlier state, so `h_0` is a vector of zeros unless you pass one in."],
        example="""
h = 0.0
for x in [2.0, 0.0, 6.0]:
    h = 0.1 * h + x      # same rule, same weight each step
    print(round(h, 2))   # 2.0, then 0.2, then 6.02
""",
        trap="Believing a longer sequence needs a bigger model. The loop runs more times with the same weights: "
             "the time and the stored activations grow, the parameter count does not."),
    "shapes": lesson(
        "Most bugs with PyTorch's recurrent layers are shape bugs that raise no error. Three shapes are worth "
        "knowing by heart: the input, the per-step output and the final hidden state.",
        ["By default the input is (time, batch, features). With `batch_first=True` it is (batch, time, features).",
         "`out` holds the hidden state of the top layer at every time step: (batch, time, H) when `batch_first=True`.",
         "`h_n` holds the final hidden state of every layer: (layers, batch, H). `batch_first` does not change this shape.",
         "`nn.LSTM` returns `out, (h_n, c_n)`: a hidden state and a cell state of the same shape.",
         "For a one-layer, one-direction network, the last time step of `out` equals `h_n[-1]`."],
        example="""
import torch, torch.nn as nn
rnn = nn.RNN(input_size=3, hidden_size=7, batch_first=True)
x = torch.zeros(10, 6, 3)       # 10 sequences, 6 steps
out, h = rnn(x)
print(tuple(out.shape))         # (10, 6, 7)  every step
print(tuple(h.shape))           # (1, 10, 7)  last step only
""",
        trap="Leaving out `batch_first=True` and passing (batch, time, features). Nothing fails when the sizes "
             "fit: the layer treats each time step as a separate sequence and trains on scrambled data."),
    "bptt": lesson(
        "An RNN is trained with the backpropagation you already know, applied to the network drawn out over "
        "time. That picture explains its memory cost and why long sequences are cut into chunks.",
        ["Unrolling draws one copy of the cell per time step. All copies share the same weights.",
         "Backpropagation through time (BPTT) runs the backward pass over the unrolled network, from the last step to the first.",
         "A shared weight is used at every step, so its gradient is the sum of the gradients from all those uses.",
         "The forward pass must store every step's hidden state for the backward pass, so memory grows with the sequence length.",
         "Truncated BPTT processes k steps, updates, then carries the state on with `h = h.detach()`: the value continues, the gradient stops."],
        example="""
 full BPTT over 6 steps: gradient flows 6 -> 1

   x1   x2   x3   x4   x5   x6
   h1 - h2 - h3 - h4 - h5 - h6 -> loss

 truncated, k = 3: the state crosses, the gradient stops

   h1 - h2 - h3 ==detach==> h4 - h5 - h6 -> loss
   (no gradient)            gradient flows 6 -> 4
""",
        lang="text",
        trap="Assuming truncation resets the hidden state. The state's value is carried into the next chunk; "
             "only the gradient is cut, so links longer than k steps can be used but not learned."),
    "grad-time": lesson(
        "Going back through time, the gradient is multiplied by one factor per step. That single fact explains "
        "why a plain RNN forgets, why its loss sometimes turns into NaN, and what each fix can do.",
        ["Each backward step multiplies the gradient by the recurrent weight times the slope of tanh at that step.",
         "Factors below 1 shrink the gradient towards 0 over many steps (vanishing), so early inputs stop affecting the update.",
         "Factors above 1 grow it without limit (exploding), which shows as a loss that jumps or becomes NaN.",
         "The slope of tanh is `1 - tanh(x)**2`: 1 at `x = 0` and close to 0 when the unit is saturated near -1 or 1.",
         "Clipping the gradient norm tames explosions. It cannot revive a vanished gradient; that needs a gated cell."],
        example="""
import math
print(round(0.8 ** 30, 4))     # 0.0012  shrinks
print(round(1.25 ** 30, 1))    # 807.8   grows
slope = 1 - math.tanh(2) ** 2
print(round(slope, 2))         # 0.07    saturated tanh
""",
        trap="Reading a vanished gradient as \"the model stopped learning\". The update is still there, but it "
             "comes almost only from recent steps, so the model learns short-range patterns and ignores old ones."),
    "lstm": lesson(
        "The LSTM (long short-term memory) cell is an RNN cell with a protected memory lane and three "
        "valves. It is the standard answer to a plain RNN's short memory.",
        ["An LSTM carries two vectors between steps: the hidden state `h` and the cell state `c`, its long-term memory.",
         "A gate is a vector of numbers between 0 and 1 (a sigmoid) that multiplies a signal: 0 blocks it, 1 lets it all through.",
         "The forget gate scales the old cell state, the input gate scales what is written, the output gate scales what is shown as `h`.",
         "The cell is updated by addition, `c_t = f * c_prev + i * g`, so going backwards the gradient is multiplied only by `f`.",
         "`nn.LSTM(I, H)` has `4 * (H*I + H*H + 2H)` weights: four blocks (three gates and the candidate), each with two biases."],
        example="""
f, i, o = sigmoid(...)       three gates, each 0 to 1
g       = tanh(...)          candidate, -1 to 1

c_t = f * c_prev + i * g     keep some old, add some new
h_t = o * tanh(c_t)          show part of the memory

 c_prev ---(x f)---(+ i*g)---> c_t     the conveyor belt
""",
        lang="text",
        trap="Mixing up the gates. Forget acts on the OLD cell state, input acts on the NEW candidate, output "
             "acts on what leaves the cell as `h`. A forget gate of 1 means keep everything, not forget everything."),
    "gru": lesson(
        "The GRU (gated recurrent unit) keeps the LSTM's main idea in a smaller cell. Knowing how the two "
        "differ lets you swap one for the other without breaking code.",
        ["A GRU has one state, the hidden state. There is no separate cell state.",
         "It has two gates: the update gate decides how much of the old state to keep, the reset gate how much of it to use for the candidate.",
         "The new state is a blend: `h_t = (1 - z) * n + z * h_prev`, where `z` is the update gate and `n` the candidate (PyTorch's form).",
         "`nn.GRU(I, H)` has three blocks of weights, an LSTM four, so a GRU has three quarters of an LSTM's weights.",
         "On many tasks the two score about the same; the GRU is the lighter first choice, and validation data decides."],
        example="""
import torch.nn as nn

def count(m):
    return sum(p.numel() for p in m.parameters())

print(count(nn.RNN(6, 10)))    # 180
print(count(nn.GRU(6, 10)))    # 540   3 x 180
print(count(nn.LSTM(6, 10)))   # 720   4 x 180
""",
        trap="Replacing `nn.LSTM` with `nn.GRU` and keeping `out, (h, c) = layer(x)`. A GRU returns "
             "`out, h` with `h` a single tensor, so the unpacking fails or silently splits `h` along its first axis."),
    "bi-stacked": lesson(
        "Two switches make a recurrent layer stronger: reading in both directions and stacking layers. Each "
        "changes the shapes you get back, and one of them rules out some tasks.",
        ["A bidirectional layer runs two separate RNNs, one left to right and one right to left, and joins their outputs at each step.",
         "Its output therefore has `2 * H` features per step, and whatever comes next must expect `2 * H`.",
         "A stacked RNN (`num_layers` above 1) feeds the hidden states of one layer, at every step, as the input sequence of the next.",
         "`h_n` has one entry per layer and direction: (layers * directions, batch, H).",
         "The backward direction needs the whole sequence, so a bidirectional model cannot write text left to right or work on a live stream."],
        example="""
import torch, torch.nn as nn
lstm = nn.LSTM(5, 12, num_layers=3, bidirectional=True,
               batch_first=True)
out, (h, c) = lstm(torch.zeros(4, 9, 5))
print(tuple(out.shape))   # (4, 9, 24)  12 forward + 12 back
print(tuple(h.shape))     # (6, 4, 12)  3 layers x 2 ways
""",
        trap="Sizing the next layer with `H` after turning on `bidirectional=True`. The output is `2 * H` wide, "
             "so `nn.Linear(H, ...)` fails with a shape error."),
    "task-shapes": lesson(
        "The same recurrent layer serves very different jobs. What changes is which outputs you keep and what "
        "you feed in, so the first design step is to name the shape of the task.",
        ["Many-to-one: read the whole sequence, keep one summary, predict one label (the sentiment of a review).",
         "Many-to-many, aligned: predict one label per input step (a tag for every word), using the output at every step.",
         "Encoder-decoder: one RNN reads the input into a state, a second RNN writes an output of a different length (translation).",
         "Teacher forcing trains the decoder by feeding it the true previous token at each step, whatever it predicted itself.",
         "At inference the decoder is fed its own previous output, so an early mistake can push it into inputs it never trained on."],
        example="""
many-to-one        many-to-many         encoder-decoder
     y              y1  y2  y3               y1  y2
     |              |   |   |                |   |
 h - h - h          h - h - h        h - h - d - d
 |   |   |          |   |   |        |   |   |   |
 x1  x2  x3         x1  x2  x3       x1  x2 <s>  y1
""",
        lang="text",
        trap="Trusting a low training loss from teacher forcing. That loss is measured with perfect inputs; "
             "generation quality has to be checked with the model feeding on its own outputs."),
    "padding": lesson(
        "A batch is one rectangular tensor, but sentences come in different lengths. Padding makes them fit, "
        "and masking or packing stops the filler from leaking into the result.",
        ["Padding adds a filler token (often id 0) to the end of short sequences until all have the batch's longest length.",
         "A mask is a tensor of the same shape that marks real positions as True and padded ones as False.",
         "Averages, losses and the final state must use real positions only, or the result changes with how much padding there is.",
         "`pack_padded_sequence` gives the RNN the true lengths, so it stops at each sequence's last real token.",
         "Batching sequences of similar length together wastes fewer positions on padding."],
        example="""
import torch
from torch.nn.utils.rnn import pad_sequence
a = torch.tensor([9, 8, 7, 6])
b = torch.tensor([5, 4])
batch = pad_sequence([a, b], batch_first=True)
print(batch.tolist())      # [[9, 8, 7, 6], [5, 4, 0, 0]]
mask = batch != 0
print(mask[1].tolist())    # [True, True, False, False]
""",
        trap="Taking the last time step of a padded batch as the sentence summary. For a short sentence that "
             "is the state after reading several pad tokens, not after its last real word."),
    "vs-transformers": lesson(
        "Transformers took over most language work, but the RNN's design still wins in some places. Knowing "
        "the trade lets you pick one for a reason and explain what attention changed.",
        ["An RNN keeps one fixed-size state, so each new step costs the same time and memory however long the history is.",
         "That suits streaming input, small devices and small datasets, where a compact model with a built-in sense of order does well.",
         "The same fixed-size state is a lossy summary: a long input squeezed into one vector loses detail.",
         "Attention removed that bottleneck by letting the model look back at every earlier position directly.",
         "An RNN's steps must run one after another; a transformer handles all positions of a training sequence in parallel."],
        example="""
                     RNN / LSTM        transformer
 memory per step     fixed state       grows with history
 training            step by step      parallel
 far-back detail     fades             direct look-up
 data needed         less              more
 typical home        streams, devices  large language models
""",
        lang="text",
        trap="Calling RNNs obsolete. For a live stream with a strict latency or memory budget, a small GRU or "
             "LSTM is often the better engineering choice."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ sequences
    mcq("A sequence is data where the order of the items carries meaning. Which of these is sequence data?",
        ["The words of one sentence",
         "The heights of 40 students",
         "The prices of 10 products",
         "The ages of survey takers"], 0,
        "For which one would shuffling the items destroy the message?",
        "Shuffle the words of a sentence and the meaning changes or disappears. Heights, prices and ages in a "
        "table are a set of separate values: any order tells the same story.",
        topic="sequences", level=1),
    out(C("""
        from collections import Counter
        a = "dog bites man"
        b = "man bites dog"
        print(Counter(a.split()) == Counter(b.split()), a == b)
        """),
        ["True False", "False False", "True True", "False True"], 0,
        "A Counter stores how many times each word appears and nothing else.",
        "Both sentences contain dog, bites and man once each, so their word counts are equal (True) although the "
        "sentences differ (False). A model that sees only the counts cannot tell who bit whom.",
        diagram=C("""
            "dog bites man" --+
                              +--> {bites: 1, dog: 1, man: 1}
            "man bites dog" --+
            """),
        topic="sequences", level=1),
    tf("A bag-of-words representation records how many times each word appears in a text, but not the order "
       "the words came in.", True,
       "Picture tipping the words of a sentence into a bag and shaking it.",
       "A bag of words is a table of counts. It is enough to guess the topic of a text, but it cannot tell "
       "\"the film was good, not bad\" from \"the film was bad, not good\".",
       analogy="A shopping bill lists what you bought and how many, not the order you picked things off the shelf.",
       topic="sequences", level=1),
    out(C("""
        def read(xs):
            h = 0
            for x in xs:
                h = 0.5 * h + x      # halve the old summary, add the new item
            return h

        print(read([1, 2, 3]), read([3, 2, 1]), sum([1, 2, 3]) == sum([3, 2, 1]))
        """),
        ["4.25 2.75 True", "4.25 4.25 True", "6 6 True", "4.25 2.75 False"], 0,
        "Follow h for each list. An early item gets halved more often than a late one.",
        "[1, 2, 3]: h goes 1, 2.5, 4.25. [3, 2, 1]: h goes 3, 3.5, 2.75. The sums are equal, yet a summary "
        "that is updated step by step ends differently for the two orders. That is how a recurrent model can "
        "use order.",
        analogy="A bank balance with a fee each month: money put in early has been charged more often than money put in last.",
        topic="sequences", level=2),
    mcq("Each word of a sentence is turned into a vector of numbers. Why is a plain dense network (MLP) still a "
        "poor fit for sentences?",
        ["Its input size is fixed, but sentences differ in length",
         "It has no activation that can combine two word vectors",
         "It reads only numbers, and word vectors are not numbers",
         "Its layers lose the order of the vectors they are given"], 0,
        "What happens when one sentence has 5 words and the next has 50?",
        "A dense layer expects exactly as many inputs as it has weight columns. Sentences vary in length, and "
        "even with padding each position would get its own weights, so what is learned about a word at "
        "position 2 would not carry over to position 7.",
        topic="sequences", level=2),
    out(C("""
        import torch, torch.nn as nn
        emb = nn.Embedding(100, 8)                  # 100 words, 8 numbers each
        ids = torch.zeros(4, 6, dtype=torch.long)   # 4 sentences of 6 word ids
        print(tuple(emb(ids).shape))
        """),
        ["(4, 6, 8)", "(4, 6, 100)", "(4, 8)", "(24, 8)"], 0,
        "Every single id is replaced by its own row of the table.",
        "Each of the 4 x 6 ids is looked up as a vector of 8 numbers, so the result is (4, 6, 8): "
        "(batch, time, features). This is the tensor a recurrent layer reads.",
        diagram=C("""
            ids  (4, 6)          one integer per word
                  |  look up each id in a 100 x 8 table
                  v
            vecs (4, 6, 8)       (batch, time, features)
            """),
        topic="sequences", level=2),
    mcq("'The keys that I left on the kitchen table ___ missing.' Choosing 'are' rather than 'is' depends on "
        "'keys', eight words back. What must a model have to get this right?",
        ["A state that carries 'keys' across the gap",
         "A window over the three most recent words only",
         "A count of how often each word has appeared",
         "A bigger vocabulary with more plural nouns in it"], 0,
        "The nearest noun is 'table', which is singular.",
        "The verb must agree with a word far to the left, past a closer and misleading noun. A short window "
        "sees only 'kitchen table', and word counts do not say which noun is the subject. The model needs a "
        "memory that holds the subject until the verb arrives.",
        diagram=C("""
            The keys that I left on the kitchen table ___ missing
                ^                                      ^
                +------------- eight words ------------+
            """),
        topic="sequences", level=3),

    # ------------------------------------------------------------------ recurrence
    mcq("In a recurrent neural network (RNN), the hidden state h_t is the network's running summary at step t. "
        "What is it computed from?",
        ["The current input x_t and the previous state h_{t-1}",
         "The current input x_t alone, with no memory of the past",
         "Every earlier input, read again from the start each step",
         "The current input x_t and the next input x_{t+1}"], 0,
        "A running summary has to be updated with something new. What does each step start from?",
        "h_t = tanh(W_x x_t + W_h h_{t-1} + b). The past reaches step t only through h_{t-1}; earlier inputs "
        "are never read again.",
        diagram=C("""
            h1 ----> h2 ----> h3
            ^        ^        ^
            |        |        |
            x1       x2       x3
            """),
        topic="recurrence", level=1),
    out(C("""
        h = 0
        for x in [1, 0, 1]:
            h = 2 * h + x      # old state times 2, plus the new input
        print(h)
        """),
        ["5", "2", "4", "3"], 0,
        "Start at 0 and apply the rule once per item.",
        "h goes 0 -> 1 -> 2 -> 5. The same rule is applied at every step, and the final number depends on the "
        "whole sequence in order (this rule happens to read 101 as a binary number).",
        topic="recurrence", level=1),
    fill("The vector that an RNN passes from one time step to the next, its memory of what it has read so far, "
         "is called the ____ state.",
         "hidden",
         "It is not an input and not an output: it stays inside the network.",
         "The hidden state h_t is the summary the network carries forward. It is the only route by which "
         "earlier inputs can influence later steps.",
         topic="recurrence", level=1),
    tf("An RNN applies the same weights at step 1 and at step 50 of a sequence.", True,
       "Is there one cell that is reused, or one cell per position?",
       "There is one set of weights (W_x, W_h and the bias) and it is applied again at every step. That is "
       "what 'recurrent' means, and it is why the model's size does not depend on the sequence length.",
       analogy="One clerk stamping every form in a queue with the same stamp, however long the queue is.",
       topic="recurrence", level=1),
    fill("One RNN unit computes h_t = tanh(w_h * h_{t-1} + w_x * x_t + b). With w_h = 0.5, w_x = 2, b = -1, "
         "h_{t-1} = 2 and x_t = 1, the number that goes into tanh is ____.",
         "2",
         "Three terms are added: the state term, the input term and the bias.",
         "0.5 * 2 + 2 * 1 + (-1) = 1 + 2 - 1 = 2. Leaving out the bias would give 3, and forgetting the old "
         "state would give 1. The new state is then tanh(2), about 0.96.",
         topic="recurrence", level=2),
    out(C("""
        import torch.nn as nn
        rnn = nn.RNN(input_size=3, hidden_size=4)
        print(sum(p.numel() for p in rnn.parameters()))
        """),
        ["36", "32", "28", "12"], 0,
        "One matrix reads the input, one reads the old state, and PyTorch keeps two bias vectors.",
        "W_x is 4 x 3 = 12, W_h is 4 x 4 = 16, and PyTorch stores two bias vectors of 4 each: 12 + 16 + 8 = 36. "
        "32 assumes a single bias and 28 assumes none. The sequence length appears nowhere in the count.",
        topic="recurrence", level=2),
    tf("Because an RNN reuses the same weights at every step, reading 1,000 tokens takes about the same time as "
       "reading 10 tokens.", False,
       "Weights are reused. Is the work reused too?",
       "The number of weights stays the same, but the cell still runs once per token, one step after another. "
       "1,000 tokens cost about 100 times the work of 10.",
       topic="recurrence", level=2),
    mcq("An RNN uses one set of weights for every position in a sequence. Besides a smaller model, what does "
        "this sharing buy?",
        ["A pattern learned at one position works at all of them",
         "Every time step can be computed in parallel on a GPU",
         "The gradient keeps its size across very long sequences",
         "Each position can specialise in its own kind of word"], 0,
        "Think of 'not' followed by an adjective at the start of a review and at the end of one.",
        "With shared weights the model does not have to relearn 'not good' separately for position 3 and "
        "position 30, and it can run on lengths it never saw in training. Sharing does not make the steps "
        "parallel and does not protect the gradient.",
        analogy="A function called inside a loop: written once, it handles every item, wherever the item sits in the list.",
        topic="recurrence", level=3),
    out(C("""
        def run(xs, h=0.0):
            for x in xs:
                h = 0.5 * h + x
            return h

        a = run([4, 0])
        b = run([0, 0], h=a)     # state kept from a different sequence
        print(a, b, run([0, 0]))
        """),
        ["2.0 0.5 0.0", "2.0 0.0 0.0", "4.0 1.0 0.0", "2.0 0.5 0.5"], 0,
        "The second call does not start from zero.",
        "a = 0.5 * 4 + 0 = 2.0. Starting from that state, [0, 0] gives 1.0 and then 0.5, although the same "
        "input from a clean start gives 0.0. Left-over state from an unrelated sequence changes the result, "
        "so the hidden state is reset between independent sequences.",
        question="Two unrelated sequences are processed one after the other. What does this print?",
        topic="recurrence", level=3),
    mcq("A next-word model has a vocabulary of 10,000 words, an embedding of size 100, one nn.RNN layer with "
        "hidden size 200, and a Linear layer from the hidden state to the vocabulary. Where do most of its "
        "weights sit?",
        ["In the embedding table and the output layer",
         "In the recurrent layer, as it runs at every step",
         "Spread about equally over the three parts",
         "In the recurrent layer's 200 x 200 state matrix"], 0,
        "Work out the three counts: V x E, then H x E + H x H + 2H, then H x V + V.",
        "Embedding: 10,000 x 100 = 1,000,000. RNN: 200 x 100 + 200 x 200 + 400 = 60,400. Output layer: "
        "200 x 10,000 + 10,000 = 2,010,000. The recurrent layer holds about 2% of the weights; the two layers "
        "tied to the vocabulary hold the rest.",
        topic="recurrence", level=3),
    mcq("This model runs without an error but barely learns. What is wrong?",
        ["A new cell with fresh random weights is made at every step",
         "The hidden state has to start from random values, not zeros",
         "nn.RNNCell cannot be called inside a Python loop over time",
         "The loop should go over the batch axis, not the time axis"], 0,
        "Which weights does the optimizer know about, and which ones are used in forward?",
        "The cell is created inside forward, so each step uses new random weights that are thrown away "
        "afterwards. They are never registered as parameters of the model, so the optimizer cannot train "
        "them, and nothing is shared across steps. Create the cell once in __init__.",
        code=C("""
            import torch, torch.nn as nn
            class Net(nn.Module):
                def __init__(self):
                    super().__init__()
                    self.fc = nn.Linear(8, 2)
                def forward(self, x):                  # x: (batch, time, 4)
                    h = torch.zeros(x.shape[0], 8)
                    for t in range(x.shape[1]):
                        cell = nn.RNNCell(4, 8)
                        h = cell(x[:, t], h)
                    return self.fc(h)
            """),
        topic="recurrence", level=4),

    # ------------------------------------------------------------------ shapes
    out(C("""
        import torch, torch.nn as nn
        rnn = nn.RNN(input_size=4, hidden_size=6, batch_first=True)
        x = torch.zeros(2, 5, 4)      # 2 sequences, 5 steps, 4 numbers per step
        out, h = rnn(x)
        print(tuple(out.shape))
        """),
        ["(2, 5, 6)", "(2, 5, 4)", "(5, 2, 6)", "(2, 6)"], 0,
        "out has one vector per sequence and per time step. How long is that vector?",
        "out keeps the hidden state at every step: 2 sequences x 5 steps, each a vector of hidden_size = 6. "
        "The 4 input numbers per step are gone; the batch and time axes stay where they were.",
        topic="shapes", level=1),
    mcq("A batch holds 8 sentences of 20 tokens each, and every token is a vector of 50 numbers. Which input "
        "shape does nn.RNN expect when it is built with batch_first=True?",
        ["(8, 20, 50)", "(20, 8, 50)", "(8, 50, 20)", "(50, 20, 8)"], 0,
        "The name of the option says which axis comes first. Features always come last.",
        "batch_first=True means (batch, time, features) = (8, 20, 50). Without it, PyTorch's recurrent "
        "layers expect (time, batch, features) = (20, 8, 50).",
        topic="shapes", level=1),
    out(C("""
        import torch, torch.nn as nn
        rnn = nn.RNN(input_size=3, hidden_size=8, batch_first=True)
        out, h = rnn(torch.zeros(4, 7, 3))
        print(tuple(out.shape), tuple(h.shape))
        """),
        ["(4, 7, 8) (1, 4, 8)", "(4, 7, 8) (4, 1, 8)", "(4, 7, 8) (4, 8)", "(4, 7, 8) (4, 7, 8)"], 0,
        "h is the state after the last step only. Does batch_first say anything about h?",
        "out is every step: (4, 7, 8). h is the final state, shaped (layers, batch, hidden) = (1, 4, 8). "
        "batch_first=True does not move the batch axis of h, which is the usual surprise.",
        analogy="A full CCTV recording and its last frame: out is the recording, h is the final frame.",
        diagram=C("""
            step:     1    2   ...   7
            out:     [h1] [h2] ... [h7]    (4, 7, 8)  all steps
                                    |
            h:                    [h7]     (1, 4, 8)  last step
            """),
        topic="shapes", level=2),
    out(C("""
        import torch, torch.nn as nn
        rnn = nn.RNN(input_size=4, hidden_size=8)   # batch_first not set
        x = torch.zeros(3, 7, 4)                    # meant: 3 sequences, 7 steps
        out, h = rnn(x)
        print(tuple(h.shape))
        """),
        ["(1, 7, 8)", "(1, 3, 8)", "(3, 7, 8)", "(7, 3, 8)"], 0,
        "With the default setting, which axis of x does the layer read as time?",
        "By default the layout is (time, batch, features), so the layer sees 7 sequences of 3 steps and "
        "returns a final state for 7 sequences: (1, 7, 8). No error is raised, because 4 features still "
        "match. The data is simply read the wrong way round.",
        topic="shapes", level=2),
    tf("The `out` tensor returned by nn.LSTM holds the cell state at every time step.", False,
       "An LSTM has two states. Which one does it show to the next layer?",
       "out holds the hidden state h of the top layer at every step. The cell state c is the LSTM's internal "
       "memory: only its final value is returned, inside the tuple (h_n, c_n).",
       topic="shapes", level=2),
    out(C("""
        import torch, torch.nn as nn
        torch.manual_seed(0)
        rnn = nn.RNN(4, 6, num_layers=2, batch_first=True)
        out, h = rnn(torch.randn(3, 5, 4))
        last = out[:, -1]                  # last time step of out
        print(torch.allclose(last, h[-1]), tuple(h.shape))
        """),
        ["True (2, 3, 6)", "False (2, 3, 6)", "True (1, 3, 6)", "True (3, 2, 6)"], 0,
        "h has one final state per layer, bottom layer first. Which layer does out come from?",
        "out holds the states of the top layer only, so its last time step is the top layer's final state "
        "h[-1]: True, whatever the weights are. h keeps the final state of both layers, bottom first, as "
        "(layers, batch, hidden) = (2, 3, 6); the first layer's states are not in out at all.",
        diagram=C("""
            layer 2:   g1 -> g2 -> g3 -> g4 -> g5     out = g1 ... g5
            layer 1:   a1 -> a2 -> a3 -> a4 -> a5
                       x1    x2    x3    x4    x5
            h = [a5, g5]: the last step of every layer
            """),
        topic="shapes", level=3),
    out(C("""
        import torch, torch.nn as nn
        gru = nn.GRU(4, 6, batch_first=True)
        x = torch.zeros(2, 5, 4)
        h0 = torch.zeros(2, 1, 6)      # (batch, layers, hidden)
        out, h = gru(x, h0)
        print(tuple(out.shape))
        """),
        ["RuntimeError", "(2, 5, 6)", "(1, 5, 6)", "(2, 1, 6)"], 0,
        "Which layout does a hidden state always use, whatever batch_first says?",
        "An initial state must be (layers, batch, hidden) = (1, 2, 6). batch_first=True changes only the "
        "input and out, so a state shaped (2, 1, 6) is rejected with a RuntimeError about the expected "
        "hidden size.",
        question="A starting hidden state is passed in. What does this print?",
        topic="shapes", level=3),
    mcq("A 3-class classifier of video clips trains without any error, yet its accuracy stays at chance. "
        "What is wrong in this code?",
        ["out[-1] is the last clip of the batch, not the last frame",
         "fc needs 128 inputs, because a GRU keeps two states",
         "h should go to fc, as out holds only the first frame",
         "batch_first=True returns out as (time, batch, 64)"], 0,
        "out is (batch, time, hidden). Which axis does a single index pick from?",
        "out[-1] indexes the first axis, the batch: it returns all 32 frames of the last clip, shape (32, 64). "
        "Because the batch size equals the number of frames, the logits have the expected shape (32, 3) and "
        "nothing fails. The last time step of every clip is out[:, -1].",
        code=C("""
            import torch, torch.nn as nn
            rnn = nn.GRU(16, 64, batch_first=True)
            fc = nn.Linear(64, 3)
            x = torch.zeros(32, 32, 16)     # 32 clips, 32 frames each
            out, h = rnn(x)
            logits = fc(out[-1])            # shape (32, 3)
            """),
        topic="shapes", level=4),

    # ------------------------------------------------------------------ bptt
    mcq("Backpropagation through time (BPTT) is how an RNN is trained. What is it?",
        ["Ordinary backpropagation on the network unrolled over time",
         "A separate optimizer that replaces gradient descent for text",
         "Backpropagation that runs forward from step 1 to the last step",
         "Training of each time step alone, with no gradient between steps"], 0,
        "Draw one copy of the cell per time step and you get an ordinary, very deep network.",
        "Unrolled over its time steps, an RNN is a deep feed-forward network whose layers share weights. BPTT "
        "is the usual backward pass over that network, from the last step back to the first.",
        diagram=C("""
            forward  ->   h1 --> h2 --> h3 --> loss
                          ^      ^      ^
                          x1     x2     x3
            backward <-   h1 <-- h2 <-- h3 <-- loss
            """),
        topic="bptt", level=1),
    tf("To train an RNN on a 30-step sequence, the forward pass keeps the hidden states of all 30 steps so that "
       "the backward pass can use them.", True,
       "What does the backward pass need at each step it walks back through?",
       "The gradient at each step depends on the activations computed there, so they are all stored until "
       "backward has run. This is why the memory used in training grows with the sequence length.",
       topic="bptt", level=1),
    out(C("""
        import torch
        w = torch.tensor(0.5, requires_grad=True)
        h = torch.tensor(1.0)
        for t in range(3):
            h = w * h          # the same weight is used at every step
        h.backward()
        print(w.grad.item())
        """),
        ["0.75", "0.25", "0.125", "1.5"], 0,
        "After the loop h equals w * w * w. Differentiate that.",
        "h = w^3, so the gradient is 3 * w^2 = 3 * 0.25 = 0.75. Each of the three uses of w contributes 0.25, "
        "and backpropagation through time adds them up. 0.25 counts only one use; 0.125 is the value of h.",
        topic="bptt", level=2),
    out(C("""
        import torch
        w = torch.tensor(0.5, requires_grad=True)
        h = torch.tensor(1.0)
        for t in range(4):
            if t == 2:
                h = h.detach()      # truncation point
            h = w * h
        h.backward()
        print(w.grad.item())
        """),
        ["0.25", "0.5", "0.125", "0.0625"], 0,
        "After detach, the old h is just a number. How many uses of w can the gradient still see?",
        "At the cut h is 0.25, now a plain constant. The last two steps give h = 0.25 * w * w, so the gradient "
        "is 0.25 * 2w = 0.25. Without the detach it would be 4 * w^3 = 0.5: the two earlier uses of w no "
        "longer receive any gradient. The value of h (0.0625) is the same either way.",
        diagram=C("""
            w*h -> w*h ==detach==> w*h -> w*h -> backward
            (no gradient here)     (gradient reaches these two)
            """),
        topic="bptt", level=3),
    mcq("A language model is trained with truncated BPTT, 35 steps per chunk. What does the truncation cost?",
        ["No gradient links an output to inputs over 35 steps back",
         "The hidden state is set back to zero every 35 steps",
         "Sequences longer than 35 steps can no longer be read",
         "The weights are no longer shared from chunk to chunk"], 0,
        "Something still crosses the chunk boundary and something does not.",
        "The state's value is carried into the next chunk, so old information can still be used. But the "
        "gradient stops at the boundary: the model gets no training signal telling it to store something "
        "for a use more than 35 steps later.",
        analogy="You carry your summary of earlier chapters into the next one, but when you revise you re-read "
                "only the current chapter.",
        topic="bptt", level=3),
    tf("With the same weights, truncated BPTT computes different outputs for a sequence in the forward pass "
       "than full BPTT does.", False,
       "Which pass does truncation shorten?",
       "Truncation only limits how far the backward pass goes. The forward pass, carrying the state from "
       "chunk to chunk, computes exactly the same outputs. What differs is the gradient, and so the "
       "weights after the update.",
       topic="bptt", level=3),
    mcq("A training loop keeps the hidden state from one batch to the next: `out, h = rnn(x, h)`, then "
        "`loss.backward()` and `opt.step()`. The second batch fails with \"Trying to backward through the "
        "graph a second time\". What is the proper fix?",
        ["Call h = h.detach() before the next batch",
         "Pass retain_graph=True to every backward() call",
         "Call opt.zero_grad() before each forward pass",
         "Wrap the whole forward pass in torch.no_grad()"], 0,
        "h still remembers how it was computed. Where does that history lead?",
        "h is connected to the first batch's graph, which backward() has already freed, so the second "
        "backward tries to walk through it again. detach() keeps the value and cuts the history: that is "
        "truncated BPTT. retain_graph=True is no cure: every batch would then backpropagate through all "
        "earlier ones, so time and memory keep growing, and the weight updates in between usually raise a "
        "second error.",
        topic="bptt", level=4),

    # ------------------------------------------------------------------ grad-time
    out(C("""
        print(0.5 ** 10, 2 ** 10)
        """),
        ["0.0009765625 1024", "0.05 20", "0.05 1024", "0.0009765625 20"], 0,
        "** is a power: the number multiplied by itself 10 times.",
        "Halving ten times leaves less than a thousandth; doubling ten times gives 1024. Going back through "
        "10 time steps multiplies the gradient by one factor per step, so a factor a little below 1 makes "
        "it vanish and a factor a little above 1 makes it explode.",
        diagram=C("""
            step 1 <-(x f)- step 2 <-(x f)- ... <-(x f)- step 11
                      ten backward steps = ten factors f
            f = 0.5: shrinks          f = 2: grows
            """),
        topic="grad-time", level=1),
    mcq("In a plain RNN the gradient that reaches the early steps of a long sequence is often close to zero. "
        "What does that do to learning?",
        ["Links between far-apart words go unlearned",
         "The model stops updating all of its weights",
         "The loss turns into NaN after a few batches",
         "The first words get updates that are too large"], 0,
        "Which words' influence on the loss can the model no longer measure?",
        "With almost no gradient from a late output back to an early input, the weights are never adjusted "
        "to use that early input. Nearby words still give a healthy gradient, so the model keeps learning "
        "short-range patterns. NaN is the sign of the opposite problem, exploding gradients.",
        analogy="Feedback passed down a long chain of managers: by the time it reaches the person who did the "
                "early work, almost nothing of it is left.",
        topic="grad-time", level=1),
    out(C("""
        import math

        def slope(x):                      # derivative of tanh at x
            return 1 - math.tanh(x) ** 2

        print(round(slope(0), 2), round(slope(3), 2))
        """),
        ["1.0 0.01", "0.0 1.0", "1.0 1.0", "0.5 0.01"], 0,
        "tanh(0) is 0, and tanh(3) is already very close to 1.",
        "At 0 the slope is 1 - 0 = 1.0. At 3, tanh is about 0.995, so the slope is about 0.01. A unit pushed "
        "close to -1 or 1 is saturated: it passes back about a hundredth of the gradient, and this factor "
        "is applied again at every time step.",
        diagram=C("""
             1 |            ________   flat: slope near 0
               |          /
             0 |---------/---------    steep: slope 1 at x = 0
               |        /
            -1 |_______/               flat: slope near 0
            """),
        topic="grad-time", level=2),
    mcq("An RNN trains well on sequences of 20 tokens. On sequences of 400 tokens its loss suddenly becomes NaN. "
        "Why does the length matter?",
        ["More steps put more factors above 1 into one product",
         "Longer sequences add more weights that need updating",
         "The learning rate is multiplied by the sequence length",
         "Padding tokens add very large values to the loss"], 0,
        "The backward pass multiplies one factor for every step it goes back.",
        "If the per-step factor is a little above 1, 20 steps give a moderate product while 400 steps give an "
        "enormous one: 1.1^20 is about 7, 1.1^400 is about 10^16. The update then throws the weights far "
        "away and the loss overflows. Clipping the gradient norm is the usual guard.",
        topic="grad-time", level=2),
    out(C("""
        def scale(g, max_norm=5.0):
            norm = sum(x * x for x in g) ** 0.5
            return min(1.0, max_norm / norm)

        print(scale([3.0, 4.0]), scale([30.0, 40.0]))
        """),
        ["1.0 0.1", "0.1 1.0", "1.0 10.0", "0.6 0.1"], 0,
        "The norms are 5 and 50. What does min(1.0, ...) do to the first one?",
        "Norm clipping multiplies the whole gradient by min(1, max_norm / norm). A gradient of norm 5 is "
        "within the limit and is left alone (1.0); one of norm 50 is scaled by 0.1. Clipping never enlarges "
        "a gradient, which is why it does nothing for vanishing gradients.",
        analogy="A speed governor on a bus: it does nothing below the limit and only holds the bus back above it.",
        question="Each call returns the factor that norm clipping multiplies a gradient by. What does this print?",
        topic="grad-time", level=3),
    tf("When gradients vanish over time in an RNN, the weight update is still non-zero: it comes almost entirely "
       "from recent time steps.", True,
       "The total gradient is a sum of contributions, one per distance back in time.",
       "The gradient of a shared weight adds up terms from short and long paths. The long-path terms shrink "
       "towards zero, the short-path terms do not. So training carries on and the loss may fall, but only "
       "short-range patterns are being learned.",
       topic="grad-time", level=3),
    mcq("Replacing tanh with ReLU in a plain RNN removes saturation, because ReLU's slope is 1 for positive "
        "inputs. What new risk does it bring?",
        ["Activations have no upper limit and can grow at every step",
         "ReLU cannot be used with weights that are shared over time",
         "A slope of 1 makes the gradient vanish faster than with tanh",
         "ReLU needs twice as many weights for the same hidden size"], 0,
        "tanh keeps the state between -1 and 1. What keeps a ReLU state small?",
        "tanh bounds the hidden state. With ReLU nothing does, and the same weight matrix is applied at every "
        "step, so the state and the gradient can both blow up. ReLU RNNs need careful initialisation (such "
        "as an identity recurrent matrix) and clipping, which is one reason gated cells became the standard "
        "fix instead.",
        topic="grad-time", level=3),
    out(C("""
        import math
        w, h, g = 3.0, 0.5, 1.0
        for t in range(5):
            h = math.tanh(w * h)
            g *= w * (1 - h * h)     # weight times the slope of tanh
        print(round(h, 1), g < 0.001)
        """),
        ["1.0 True", "1.0 False", "0.5 True", "0.5 False"], 0,
        "A weight of 3 drives h towards 1. What is the slope of tanh there?",
        "The large weight pushes h to about 0.995, where the slope 1 - h^2 is about 0.01. Each step's factor "
        "is then 3 * 0.01 = 0.03, and five of them leave less than a millionth. A weight above 1 does not "
        "guarantee an explosion: saturation can make the gradient vanish instead.",
        question="The recurrent weight is 3, well above 1, and g tracks the gradient through 5 steps. What does this print?",
        topic="grad-time", level=4),
    mcq("For h_t = tanh(W h_{t-1} + U x_t), each backward step multiplies the gradient by W transposed and by "
        "the tanh slopes, which are at most 1. If the largest singular value of W is 0.9, what follows?",
        ["Gradients must shrink over long spans, at least as fast as 0.9^k",
         "Gradients must explode, because tanh amplifies them at each step",
         "Gradients keep their size, because the slope of tanh is at most 1",
         "Nothing follows, since only the learning rate affects this"], 0,
        "The largest singular value is the most a matrix can stretch any vector.",
        "No vector can be stretched by more than 0.9 by W, and the tanh slopes can only shrink it further, "
        "so after k steps the gradient is at most 0.9^k of its size: vanishing is guaranteed. The reverse "
        "does not hold: a largest singular value above 1 allows an explosion but does not force one, "
        "because saturation may still shrink the product.",
        topic="grad-time", level=4),

    # ------------------------------------------------------------------ lstm
    mcq("An LSTM (long short-term memory) cell is an RNN cell built to remember for longer. What does it carry "
        "from step to step that a plain RNN does not?",
        ["A cell state beside the hidden state",
         "A stored copy of every earlier input",
         "A second set of weights for each step",
         "A separate learning rate for each step"], 0,
        "It has two vectors travelling along the sequence instead of one.",
        "An LSTM carries the hidden state h and a cell state c. The cell state is its long-term memory: it is "
        "changed only by gentle, gated operations, so information can ride along it for many steps.",
        topic="lstm", level=1),
    fill("The LSTM gate that decides how much of the old cell state is kept at each step is called the ____ gate.",
         "forget",
         "It is named after what happens when it closes.",
         "The forget gate multiplies the old cell state: 1 keeps it all, 0 wipes it. The input gate controls "
         "what is written and the output gate what is shown.",
         analogy="A whiteboard: before writing something new you decide how much of the old writing to wipe off.",
         topic="lstm", level=1),
    out(C("""
        c = 3.0
        for step in range(100):
            f, i, g = 1.0, 0.0, 0.7    # forget gate, input gate, candidate
            c = f * c + i * g          # the LSTM's cell update
        print(c)
        """),
        ["3.0", "0.0", "73.0", "0.7"], 0,
        "Put the three numbers into the update line and see what changes.",
        "Each step computes 1.0 * c + 0.0 * 0.7 = c, so after 100 steps the cell still holds 3.0. With the "
        "forget gate open and the input gate closed, the cell state rides along untouched. A plain RNN "
        "rewrites its whole state at every step and has no such option.",
        diagram=C("""
            c ----(x f)-----(+)-----> c     the conveyor belt
                             ^
                           i * g            what gets written
            f = 1, i = 0: the belt carries c along unchanged
            """),
        topic="lstm", level=1),
    out(C("""
        f, i = 0.5, 1.0          # forget gate, input gate
        c_prev, g = 4.0, 0.2     # old cell state, candidate value
        c = f * c_prev + i * g
        print(c)
        """),
        ["2.2", "4.2", "2.1", "0.2"], 0,
        "The forget gate scales the old cell state; the input gate scales the candidate.",
        "Half of the old memory is kept (0.5 * 4.0 = 2.0) and the whole candidate is written (1.0 * 0.2): "
        "2.2. 4.2 ignores the forget gate; 2.1 wrongly applies the forget gate to the candidate as well.",
        topic="lstm", level=2),
    out(C("""
        import torch.nn as nn
        lstm = nn.LSTM(input_size=10, hidden_size=20)
        print(sum(p.numel() for p in lstm.parameters()))
        """),
        ["2560", "2480", "640", "1920"], 0,
        "Start from the count of a plain RNN with these sizes. How many such blocks does an LSTM need?",
        "One block is 200 + 400 + 40 = 640 (PyTorch keeps two bias vectors). The LSTM has four blocks: "
        "forget gate, input gate, output gate and the candidate, so 4 * 640 = 2560. 2480 assumes one bias "
        "per block and 1920 counts only the three gates.",
        topic="lstm", level=2),
    mcq("An LSTM has stored a fact in its cell state, but the fact should not influence the outputs until "
        "later in the sequence. Which gate holds it back?",
        ["The output gate", "The forget gate", "The input gate", "The update gate"], 0,
        "Which gate sits between the cell state and the hidden state that the rest of the network sees?",
        "h_t = o_t * tanh(c_t): the output gate decides how much of the cell state is shown as the hidden "
        "state. Closing it hides the memory without erasing it. The forget gate would erase it, the input "
        "gate controls writing, and an update gate belongs to the GRU.",
        diagram=C("""
            c(t-1) --(x f)--(+)-----+-----> c(t)
                             ^      |
                           i * g   tanh
                                    |
                                  (x ?) --> h(t)
            """),
        topic="lstm", level=2),
    out(C("""
        import torch
        c = torch.tensor(2.0, requires_grad=True)
        s = c
        for f in [1.0, 0.5, 1.0, 0.5]:    # forget gate at each step
            s = f * s + 0.1               # keep part of the cell, add something
        s.backward()
        print(c.grad.item())
        """),
        ["0.25", "1.0", "3.0", "0.5"], 0,
        "Adding 0.1 does not change the slope. What does each step multiply the old cell state by?",
        "Each step multiplies the incoming cell state by its forget gate and adds a term that does not "
        "depend on c. The gradient of the final cell with respect to the first is therefore the product of "
        "the forget gates: 1.0 * 0.5 * 1.0 * 0.5 = 0.25. With all gates at 1 it would be exactly 1.",
        diagram=C("""
            c --(x 1.0)--> --(x 0.5)--> --(x 1.0)--> --(x 0.5)--> s
                 + 0.1        + 0.1        + 0.1        + 0.1
            """),
        topic="lstm", level=3),
    mcq("The LSTM updates its cell state by addition: c_t = f_t * c_{t-1} + i_t * g_t. Why does this help "
        "gradients survive many steps?",
        ["Going back along c, each step multiplies only by the forget gate",
         "Sigmoid gates have steeper slopes than tanh, so gradients grow",
         "The cell state is left out of the backward pass altogether",
         "Four blocks of weights average away the noise in the gradient"], 0,
        "Compare the per-step factor of a plain RNN (weight times the slope of tanh) with the one here.",
        "In a plain RNN every backward step multiplies by the recurrent weights and a tanh slope. Along the "
        "LSTM's cell state the factor is just f_t, a number the network can learn to hold near 1, so the "
        "gradient can pass through many steps almost unchanged. It is the same idea as a skip connection.",
        analogy="An express lane beside a road full of toll booths: traffic on it keeps moving unless a gate is deliberately closed.",
        topic="lstm", level=3),
    tf("An LSTM makes gradient clipping unnecessary, because its gates stop gradients from exploding.", False,
       "Which of the two gradient problems was the cell state designed for?",
       "The additive cell path fights vanishing gradients. The paths through the gates and the weight "
       "matrices can still multiply to very large values, so LSTM training loops normally keep norm clipping.",
       topic="lstm", level=3),
    mcq("Many LSTM set-ups start the forget gate's bias at 1 or higher instead of 0. What is the reason?",
        ["The cell starts out keeping its memory, so gradients flow early on",
         "A positive bias makes the forget gate erase old memory faster",
         "It stops the cell state from growing beyond the range of tanh",
         "It makes the forget gate's weights train with a larger step"], 0,
        "sigmoid(0) is 0.5 and sigmoid(1) is about 0.73. Multiply each by itself 20 times.",
        "With a bias of 0 the forget gate starts near 0.5, so memory and gradient are halved at every step: "
        "0.5^20 is about a millionth. Starting the gate more open lets information and gradient travel "
        "from the first batches, and training can still learn to close it. PyTorch's default "
        "initialisation does not do this; it has to be set by hand.",
        topic="lstm", level=4),
    mcq("An LSTM fails to connect events 500 steps apart. Logging shows that its forget gates average 0.97. "
        "Why is the failure not surprising?",
        ["0.97 multiplied 500 times is almost zero, so the path leaks",
         "A forget gate of 0.97 erases 97% of the cell at every step",
         "Gates close to 1 are saturated, so the input gate stays shut",
         "The output gate, not the forget gate, carries the gradient"], 0,
        "The forget gate is the per-step factor along the cell state.",
        "0.97^500 is about 2e-7, so both the stored value and the gradient along the cell path have faded to "
        "nothing after 500 steps. An LSTM lengthens memory from tens of steps to hundreds; it does not make "
        "it unlimited. A gate of 0.97 keeps 97% per step, it does not erase 97%.",
        topic="lstm", level=4),

    # ------------------------------------------------------------------ gru
    mcq("A GRU (gated recurrent unit) is a lighter relative of the LSTM. How is it built?",
        ["Two gates and one state, with no separate cell state",
         "Four gates and two states, one more gate than an LSTM",
         "No gates at all, only a much larger hidden state",
         "Three gates and two states, the LSTM under a new name"], 0,
        "Lighter means fewer parts than the LSTM's three gates and two states.",
        "A GRU has an update gate and a reset gate, and carries only a hidden state. The LSTM has three "
        "gates and carries a hidden state and a cell state.",
        topic="gru", level=1),
    fill("A GRU has two gates: the reset gate and the ____ gate, which decides how much of the old state is kept.",
         "update",
         "It controls how far the state is changed at this step.",
         "The update gate blends the old state with the new candidate. The reset gate decides how much of "
         "the old state is used when the candidate is computed.",
         topic="gru", level=1),
    tf("The GRU was designed for a different problem from the LSTM: it makes each step cheaper to run, but it "
       "does nothing about gradients that vanish over long sequences.", False,
       "Why would a cell need a gate that can keep the old state as it is?",
       "Both cells were built for the same problem, the plain RNN's short memory. The GRU's update gate "
       "can carry the old state forward unchanged, which gives information and gradient a path across "
       "many steps, as the LSTM's cell state does. Being lighter is a bonus.",
       topic="gru", level=1),
    out(C("""
        import torch, torch.nn as nn
        x = torch.zeros(2, 5, 4)
        gru = nn.GRU(4, 6, batch_first=True)
        lstm = nn.LSTM(4, 6, batch_first=True)
        print(type(gru(x)[1]).__name__, type(lstm(x)[1]).__name__)
        """),
        ["Tensor tuple", "tuple tuple", "Tensor Tensor", "tuple Tensor"], 0,
        "Both return (out, state). How many states does each kind of cell have?",
        "A GRU has one state, so the second item it returns is a single tensor h. An LSTM has two, returned "
        "as the tuple (h, c). Code written as `out, (h, c) = layer(x)` therefore breaks when the LSTM is "
        "swapped for a GRU.",
        topic="gru", level=2),
    out(C("""
        import torch.nn as nn

        def n(m):
            return sum(p.numel() for p in m.parameters())

        rnn, gru, lstm = nn.RNN(5, 8), nn.GRU(5, 8), nn.LSTM(5, 8)
        print(n(gru) // n(rnn), n(lstm) // n(rnn))
        """),
        ["3 4", "2 3", "2 4", "4 3"], 0,
        "Count the blocks of weights each cell needs: its gates plus one candidate.",
        "A plain RNN has one block of weights. A GRU has three (update gate, reset gate, candidate) and an "
        "LSTM four (three gates and the candidate), so they have 3 and 4 times the weights. '2 3' counts the "
        "gates and forgets the candidate.",
        topic="gru", level=2),
    out(C("""
        z = 0.75                    # update gate
        h_prev, n = 0.5, -0.5       # old state, candidate state
        h = (1 - z) * n + z * h_prev
        print(h)
        """),
        ["0.25", "-0.25", "0.0", "0.375"], 0,
        "In this form the gate z is the share given to the OLD state.",
        "0.25 * (-0.5) + 0.75 * 0.5 = -0.125 + 0.375 = 0.25. The new state is a weighted average of the "
        "candidate and the old state, so it always lies between them. -0.25 swaps the two weights.",
        question="This is the GRU's state update as PyTorch writes it. What does it print?",
        diagram=C("""
            h_prev --(x z)--------+
                                  (+)--> h
            n -------(x (1 - z))--+
            """),
        topic="gru", level=2),
    mcq("PyTorch's GRU computes h_t = (1 - z) * n + z * h_{t-1}, where z is the update gate and n the candidate. "
        "What happens while z stays close to 1?",
        ["The old state is copied forward almost unchanged",
         "The old state is replaced by the new candidate",
         "The state is reset to zero at each of those steps",
         "The state doubles, because the two terms are added"], 0,
        "Put z = 1 into the formula.",
        "With z = 1 the formula gives h_t = h_{t-1}: the state is copied. This is the GRU's version of the "
        "LSTM's conveyor belt, and it lets information and gradient cross many steps. Some texts define the "
        "gate the other way round, so always check which term z multiplies.",
        topic="gru", level=3),
    mcq("On 20,000 training sentences a GRU and an LSTM of the same hidden size reach the same validation "
        "accuracy. The model has to run on a phone. Which is the sensible one to ship?",
        ["The GRU: a quarter fewer weights for the same accuracy",
         "The LSTM: its extra gate always generalises better",
         "The LSTM: a cell state makes each step cheaper to run",
         "Either one: both have the same number of weights"], 0,
        "Compare three blocks of weights with four.",
        "A GRU has 3/4 of the LSTM's weights and one state instead of two, so it is smaller and a little "
        "faster. When validation scores are equal, the cheaper model wins. Neither cell is better on every "
        "task, which is why the comparison is made on held-out data.",
        topic="gru", level=3),
    mcq("A task needs counting: the model must check that a long run of opening brackets is matched by the "
        "same number of closing ones. Which fact favours an LSTM over a GRU here?",
        ["Its cell state is not squashed, so it can keep adding",
         "Its three gates can each store one digit of the count",
         "Its hidden state has a wider range than a GRU's state",
         "Its forget gate resets the count at every new bracket"], 0,
        "Compare c_t = f * c_{t-1} + i * g with the GRU's weighted average of two values between -1 and 1.",
        "With f = 1 and i = 1 the LSTM's cell adds the candidate at every step, and the cell state has no "
        "upper limit, so it can act as a counter. A GRU's state is a blend of numbers between -1 and 1 and "
        "stays in that range, which makes exact counting over long runs much harder. The hidden states of "
        "both cells lie between -1 and 1.",
        topic="gru", level=4),

    # ------------------------------------------------------------------ bi-stacked
    mcq("What does a bidirectional RNN do with a sequence?",
        ["Runs one RNN forwards and one backwards, then joins their outputs",
         "Reads the sequence forwards twice to double-check its state",
         "Sends each output back in as the input of the previous step",
         "Trains on the sequence and also on a shuffled copy of it"], 0,
        "'Bi' means two. Two of what, for a sequence that has a left end and a right end?",
        "Two separate RNNs with their own weights read the sequence, one left to right and one right to left. "
        "At every position their two hidden states are concatenated, so each output knows about the words "
        "before it and the words after it.",
        analogy="Filling a blank in a sentence: you read the words before the blank and the words after it.",
        diagram=C("""
            forward :   f1 --> f2 --> f3
                        x1     x2     x3
            backward:   b1 <-- b2 <-- b3

            output at step 2 = [f2, b2]
            """),
        topic="bi-stacked", level=1),
    mcq("In a stacked RNN with two layers, what does the second layer read as its input sequence?",
        ["The first layer's hidden state at every time step",
         "The first layer's final hidden state and nothing else",
         "The same raw inputs x_1 to x_T that the first layer read",
         "The first layer's weights, one matrix per time step"], 0,
        "The second layer is also an RNN, so it needs one input vector per time step.",
        "Layer 1 turns the inputs into a sequence of hidden states, and that whole sequence is the input of "
        "layer 2. Stacking lets later layers build on features found by earlier ones, as in any deep network.",
        diagram=C("""
            layer 2:   g1 --> g2 --> g3
                       ^      ^      ^
            layer 1:   h1 --> h2 --> h3
                       ^      ^      ^
                       x1     x2     x3
            """),
        topic="bi-stacked", level=1),
    out(C("""
        import torch, torch.nn as nn
        gru = nn.GRU(4, 8, num_layers=2, bidirectional=True, batch_first=True)
        out, h = gru(torch.zeros(2, 5, 4))
        print(tuple(out.shape), tuple(h.shape))
        """),
        ["(2, 5, 16) (4, 2, 8)", "(2, 5, 8) (4, 2, 8)", "(2, 5, 16) (2, 2, 16)", "(2, 5, 32) (4, 2, 8)"], 0,
        "Two things can double here: the width of out and the number of entries in h. Which applies where?",
        "out is (batch, time, 2 * hidden) = (2, 5, 16): two directions of the top layer, side by side. h is "
        "(layers * directions, batch, hidden) = (4, 2, 8): the directions are separate entries along the "
        "first axis, not joined along the last.",
        diagram=C("""
            layer 2:   forward -> h[2]     backward -> h[3]
            layer 1:   forward -> h[0]     backward -> h[1]
            out = layer 2 only, both directions side by side
            """),
        topic="bi-stacked", level=2),
    out(C("""
        import torch, torch.nn as nn
        rnn = nn.LSTM(4, 8, bidirectional=True, batch_first=True)
        fc = nn.Linear(8, 2)
        out, _ = rnn(torch.zeros(3, 5, 4))
        print(tuple(fc(out[:, -1]).shape))
        """),
        ["RuntimeError", "(3, 2)", "(3, 5, 2)", "(3, 16)"], 0,
        "How many features does each time step of out have here?",
        "The bidirectional output has 2 * 8 = 16 features per step, but fc was built for 8, so the matrix "
        "multiply fails with a RuntimeError about shapes. The classifier must be nn.Linear(16, 2).",
        topic="bi-stacked", level=2),
    mcq("A bidirectional LSTM tags every word of a finished sentence well. Why can it not be used to write a "
        "sentence one word at a time, left to right?",
        ["Its backward half needs words that are not written yet",
         "Its output is twice as wide as a vocabulary layer allows",
         "Its two directions can never share one output layer",
         "Its forward half forgets the words it has produced"], 0,
        "Where does the right-to-left pass start?",
        "The backward RNN starts at the end of the sequence and reads towards the front. While a sentence "
        "is being written the end does not exist yet, so only a left-to-right model can generate. "
        "Bidirectional models are for inputs that are complete before any output is needed.",
        analogy="You can proofread a letter backwards once it is written, but you cannot write it backwards "
                "from an ending you have not thought of yet.",
        topic="bi-stacked", level=2),
    out(C("""
        import torch.nn as nn
        rnn = nn.RNN(input_size=3, hidden_size=4, num_layers=2)
        print(sum(p.numel() for p in rnn.parameters()))
        """),
        ["76", "72", "40", "36"], 0,
        "Layer 1 reads 3 numbers per step. What does layer 2 read?",
        "Layer 1: 4*3 + 4*4 + 8 = 36. Layer 2 reads layer 1's hidden states, 4 numbers per step: 4*4 + 4*4 + "
        "8 = 40. Total 76. Doubling layer 1 (72) forgets that the second layer's input size is the hidden "
        "size, not the original input size.",
        topic="bi-stacked", level=3),
    fill("In nn.LSTM(10, 32, num_layers=2, bidirectional=True), each direction of layer 2 reads input vectors of "
         "size ____.",
         "64",
         "Layer 2 reads whatever layer 1 outputs at each step.",
         "Layer 1 outputs its forward and backward hidden states joined together, 2 * 32 = 64 numbers per "
         "step, and that is the input of both directions of layer 2. The original input size of 10 matters "
         "only to layer 1.",
         topic="bi-stacked", level=3),
    out(C("""
        import torch, torch.nn as nn
        rnn = nn.RNN(1, 1, nonlinearity="relu", bias=False,
                     bidirectional=True, batch_first=True)
        for p in rnn.parameters():
            nn.init.ones_(p)                 # new state = old state + input
        out, h = rnn(torch.ones(1, 5, 1))    # five tokens, each the number 1
        print(out[0, -1].tolist(), out[0, 0].tolist())
        """),
        ["[5.0, 1.0] [1.0, 5.0]", "[5.0, 5.0] [1.0, 1.0]", "[1.0, 5.0] [5.0, 1.0]", "[5.0, 5.0] [5.0, 5.0]"], 0,
        "The backward direction starts at the last position. Where does it finish?",
        "Each output is [forward state, backward state]. The forward RNN has read all five tokens at the "
        "last position (5.0); the backward RNN starts there and has read only one (1.0). At position 0 it is "
        "the other way round. So out[:, -1] holds the forward direction's final state but an almost empty "
        "backward one: for a summary of both directions, join h[0] and h[1] instead.",
        question="With these weights each direction's state simply counts the tokens it has read so far. "
                 "What does this print?",
        diagram=C("""
            position:    0     1    ...    4
            forward :   f0 -> f1 -> ... -> f4   <- final (h[0])
            backward:   b0 <- b1 <- ... <- b4
                        ^
                        final (h[1])
            """),
        topic="bi-stacked", level=4),
    mcq("A next-word model is built on a bidirectional LSTM: at every position it predicts the following token "
        "from that position's output. The training loss falls to almost zero, yet the text it generates is "
        "nonsense. Why?",
        ["The backward pass has already read the token to be predicted",
         "Bidirectional layers have too few weights to model language",
         "The forward pass overwrites the state the backward pass built",
         "Teacher forcing cannot be combined with a second direction"], 0,
        "Which tokens has the right-to-left RNN seen by the time it reaches position t?",
        "At position t the backward state has read every token from the end down to t, including token "
        "t + 1, the very target. The model learns to copy the answer, so the loss is tiny. At generation time "
        "there are no future tokens to copy from. A loss that is too good to be true usually means a leak.",
        topic="bi-stacked", level=4),

    # ------------------------------------------------------------------ task-shapes
    mcq("A model reads a whole product review and outputs one label: positive or negative. Which task shape "
        "is this?",
        ["Many-to-one", "One-to-many", "Many-to-many", "One-to-one"], 0,
        "Count the items going in and the items coming out.",
        "Many words go in and one label comes out: many-to-one. The model reads the full sequence and "
        "predicts from a single summary of it.",
        analogy="A film critic watches the whole film and then gives it one star rating.",
        diagram=C("""
                           label
                             ^
            h1 --> h2 --> h3 --> h4
            ^      ^      ^      ^
            the    food   was    great
            """),
        topic="task-shapes", level=1),
    tf("Image captioning, where one image goes in and a sentence comes out, is a one-to-many task.", True,
       "One input item; how many output items?",
       "A single input (the image, turned into a vector) starts the RNN, which then produces a sequence of "
       "words: one-to-many.",
       diagram=C("""
           a      dog    runs
           ^      ^      ^
           h1 --> h2 --> h3
           ^
           image
           """),
       topic="task-shapes", level=1),
    out(C("""
        import torch, torch.nn as nn
        rnn = nn.GRU(4, 8, batch_first=True)
        fc = nn.Linear(8, 2)
        out, h = rnn(torch.zeros(3, 5, 4))
        print(tuple(fc(out[:, -1]).shape), tuple(fc(out).shape))
        """),
        ["(3, 2) (3, 5, 2)", "(3, 2) (3, 2)", "(5, 2) (3, 5, 2)", "(3, 2) (15, 2)"], 0,
        "A Linear layer changes only the last axis. Which axes are left in front of it in each case?",
        "The last step of each sequence gives (3, 8) and then (3, 2): one prediction per sequence, "
        "many-to-one. Applying the same layer to all of out gives (3, 5, 2): one prediction per time step, "
        "many-to-many. The recurrent layer is the same; only what is kept differs.",
        topic="task-shapes", level=2),
    out(C("""
        tokens = [5, 6, 7, 8]      # one sentence as word ids
        x = tokens[:-1]            # what the model reads
        y = tokens[1:]             # what it must predict
        print(x, y)
        """),
        ["[5, 6, 7] [6, 7, 8]", "[5, 6, 7, 8] [5, 6, 7, 8]", "[6, 7, 8] [5, 6, 7]", "[5, 6, 7] [8]"], 0,
        "At each position the target is the word that comes next.",
        "A next-word model reads 5 and must predict 6, reads 6 and must predict 7, and so on. The targets "
        "are the inputs shifted one place to the left, so one sentence gives a training signal at every "
        "position: a many-to-many task.",
        diagram=C("""
            target:    6    7    8
                       ^    ^    ^
            state:    h1 > h2 > h3
                       ^    ^    ^
            input:     5    6    7
            """),
        topic="task-shapes", level=2),
    mcq("Why does translation use an encoder-decoder, and not a tagger that emits one output word for each "
        "input word?",
        ["Source and target differ in length and order",
         "A tagger can only output numbers between 0 and 1",
         "An encoder-decoder needs no paired training data",
         "One RNN cannot hold weights for two languages"], 0,
        "'I am going home' is 'main ghar ja raha hoon' in Hindi. Count the words and find where 'home' went.",
        "A tagger ties output i to input i. A translation may be shorter or longer than its source and may "
        "reorder the words, so the model first reads the whole source (encoder) and then writes the target "
        "at its own pace until it emits an end token (decoder).",
        diagram=C("""
            encoder (reads)              decoder (writes)
            h1 -> h2 -> h3 -> h4 -> h5 ==> d1 -> d2 -> d3 -> d4
            main  ghar  ja   raha  hoon    I     am  going  home
            """),
        topic="task-shapes", level=2),
    mcq("A decoder RNN is trained with teacher forcing. What is fed in as its input at step t?",
        ["The true token for step t-1, taken from the training data",
         "Its own prediction for step t-1, even when that was wrong",
         "The true token for step t, the very one it has to predict",
         "A random token from the vocabulary, to make it more robust"], 0,
        "The 'teacher' is the correct answer from the dataset.",
        "With teacher forcing the decoder always continues from the correct history, whatever it predicted "
        "itself. That keeps training stable and fast. Feeding the token for step t itself would leak the "
        "answer.",
        analogy="A driving-school car with dual controls: the trainer corrects the steering at every moment, so "
                "the learner never has to recover from their own drift.",
        topic="task-shapes", level=2),
    tf("At inference time, a decoder that was trained with teacher forcing is still fed the true previous token "
       "at every step.", False,
       "When the model translates a new sentence, who knows the true translation?",
       "At inference there is no reference output, so the decoder is fed its own previous prediction. "
       "Training and inference therefore differ in what the decoder sees.",
       topic="task-shapes", level=2),
    out(C("""
        truth = [1, 2, 3, 4, 5]

        def model(prev):               # says prev + 1, but slips after a 2
            return prev + 2 if prev == 2 else prev + 1

        forced = [model(p) for p in truth[:-1]]    # fed the true previous value
        free = [truth[0]]
        for _ in range(4):
            free.append(model(free[-1]))           # fed its own previous output
        bad = lambda seq: sum(a != b for a, b in zip(seq, truth[1:]))
        print(bad(forced), bad(free[1:]))
        """),
        ["1 3", "1 1", "3 3", "0 3"], 0,
        "Write out both lists. In the second one, what is the model fed right after its slip?",
        "Fed the truth, the model outputs [2, 4, 4, 5]: one slip, then it is put back on track. Fed its own "
        "outputs it produces [2, 4, 5, 6]: after the slip every later value is off, three errors. A decoder "
        "trained only on perfect histories meets its own mistakes for the first time at inference; this "
        "gap is called exposure bias.",
        question="The same model predicts a sequence with and without being fed the true previous value. "
                 "What does this print (errors with, errors without)?",
        topic="task-shapes", level=3),
    mcq("A sentiment model classifies 600-word reviews from an LSTM's final hidden state and misses opinions "
        "stated in the opening sentences. Averaging the outputs of all time steps (padding excluded) helps. Why?",
        ["Early words reach the classifier without surviving 600 updates",
         "Averaging adds weights, so the model can fit more patterns",
         "The final hidden state leaves out the last words of a review",
         "An average removes the need to pad the reviews in a batch"], 0,
        "How many state updates lie between word 5 and the final hidden state?",
        "The final state is the end of a long chain, and what was read early has been overwritten many times. "
        "A mean over all steps gives the output at step 5 a direct, short path to the classifier and to the "
        "gradient. Pooling adds no weights; the price is that the pooled vector says less about word order.",
        topic="task-shapes", level=4),

    # ------------------------------------------------------------------ padding
    fill("Three sentences have 4, 9 and 6 tokens. To fit into one batch tensor they are padded, after which "
         "each sentence has ____ tokens.",
         "9",
         "A tensor is a rectangle: every row has the same length, and no real word is thrown away.",
         "Short sentences are filled up with a pad token until all match the longest one, 9. Cutting to the "
         "shortest (4) would throw real words away.",
         topic="padding", level=1),
    out(C("""
        import torch
        from torch.nn.utils.rnn import pad_sequence
        seqs = [torch.tensor([1, 2, 3]), torch.tensor([7]), torch.tensor([4, 5])]
        p = pad_sequence(seqs, batch_first=True)     # pads with 0
        print(tuple(p.shape), p[1].tolist())
        """),
        ["(3, 3) [7, 0, 0]", "(3, 3) [0, 0, 7]", "(3, 1) [7]", "(3, 2) [7, 0]"], 0,
        "How long is the longest sequence, and on which side is the filler added?",
        "The longest sequence has 3 items, so the batch is 3 x 3. The one-item sequence becomes [7, 0, 0]: "
        "the zeros are added after the real data.",
        topic="padding", level=1),
    out(C("""
        import torch
        batch = torch.tensor([[1, 2, 3],
                              [7, 0, 0],
                              [4, 5, 0]])     # 0 is the pad id
        mask = batch != 0
        print(mask.sum(dim=1).tolist())
        """),
        ["[3, 1, 2]", "[0, 2, 1]", "[3, 2, 1]", "[3, 3, 3]"], 0,
        "The mask is True at real tokens. dim=1 adds along each row.",
        "The mask marks real positions as True (counted as 1). Summing each row gives the true length of "
        "each sequence: 3, 1 and 2. [0, 2, 1] counts the pads instead, and [3, 2, 1] sums down the columns.",
        topic="padding", level=2),
    out(C("""
        import torch
        h = torch.tensor([2.0, 4.0, 0.0, 0.0])      # outputs at 4 steps, last 2 are padding
        mask = torch.tensor([1.0, 1.0, 0.0, 0.0])
        plain = h.mean()
        masked = (h * mask).sum() / mask.sum()
        print(plain.item(), masked.item())
        """),
        ["1.5 3.0", "3.0 3.0", "1.5 1.5", "3.0 1.5"], 0,
        "One average divides by 4, the other by the number of real steps.",
        "The plain mean divides 6 by all 4 positions: 1.5. The masked mean divides by the 2 real positions: "
        "3.0. Without the mask, the same sentence would get a different average depending on how much "
        "padding its batch happened to need.",
        diagram=C("""
            h:      2.0    4.0    0.0    0.0
            mask:    1      1      0      0
                    real steps    padding
            """),
        topic="padding", level=2),
    mcq("pack_padded_sequence is given a padded batch together with the true length of each sequence. What does "
        "the RNN then do differently?",
        ["It stops each sequence at its last real token",
         "It deletes the short sequences from the batch",
         "It pads every sequence to the dataset's longest",
         "It gives the pad token a trainable embedding"], 0,
        "The lengths tell the layer where the real data ends in each row.",
        "A packed batch contains only the real tokens, so the RNN never runs on a pad. The final hidden "
        "state of each sequence is the state after its own last real token, and no time is spent on "
        "filler.",
        topic="padding", level=2),
    out(C("""
        import torch
        from torch.nn.utils.rnn import pack_padded_sequence
        batch = torch.tensor([[1, 2, 3],
                              [4, 5, 0],
                              [6, 0, 0]])
        packed = pack_padded_sequence(batch, [3, 2, 1], batch_first=True)
        print(packed.data.tolist(), packed.batch_sizes.tolist())
        """),
        ["[1, 4, 6, 2, 5, 3] [3, 2, 1]", "[1, 2, 3, 4, 5, 6] [3, 2, 1]",
         "[1, 4, 6, 2, 5, 0, 3, 0, 0] [3, 3, 3]", "[1, 2, 3, 4, 5, 6] [1, 2, 3]"], 0,
        "The RNN works one time step at a time, across the whole batch. How many rows are still alive at each step?",
        "Packing stores the data step by step: at step 0 all three sequences are alive (1, 4, 6), at step 1 "
        "two are (2, 5), at step 2 only one (3). The pads are gone, and batch_sizes [3, 2, 1] tells the RNN "
        "how many sequences to process at each step.",
        diagram=C("""
            step:     0   1   2
            row 0:    1   2   3
            row 1:    4   5   .
            row 2:    6   .   .
            alive:    3   2   1     <- batch_sizes
            """),
        topic="padding", level=3),
    mcq("A padded batch goes through a bidirectional LSTM without packing. For a short sentence padded at the "
        "end, what does the backward direction read first?",
        ["The pad tokens, before it gets to real words",
         "The first real word, because pads are skipped",
         "The last real word, where the sentence ends",
         "Nothing: short rows are left out of that pass"], 0,
        "The backward pass starts at the last position of the tensor, not at the last real word.",
        "The layer knows nothing about lengths unless it is told. The backward RNN starts at the final "
        "column, which for a short row is padding, so its state is already disturbed when it reaches the "
        "real words. Packing makes it start at each row's last real token.",
        topic="padding", level=3),
    out(C("""
        import torch, torch.nn as nn
        from torch.nn.utils.rnn import pack_padded_sequence as pack
        rnn = nn.RNN(1, 1, nonlinearity="relu", bias=False, batch_first=True)
        for p in rnn.parameters():
            nn.init.constant_(p, 2.0)       # new state = 2 * old state + 2 * input
        x = torch.tensor([[[1.0], [1.0], [0.0], [0.0]]])    # 2 real steps, then 2 pads
        _, h_plain = rnn(x)
        _, h_packed = rnn(pack(x, [2], batch_first=True))
        print(h_plain.item(), h_packed.item())
        """),
        ["24.0 6.0", "6.0 6.0", "24.0 24.0", "6.0 24.0"], 0,
        "Follow the state step by step. Where does each run stop reading the row?",
        "The two real steps take the state to 2 and then 6. With packing the layer stops there: 6.0. Without "
        "it the layer runs on over the two pad positions, and although the pads are zeros the state is still "
        "updated, to 12 and then 24. Taking the final state of an unpacked, padded batch gives a short "
        "sequence a summary that depends on how much padding it got.",
        question="One sequence with 2 real steps is padded to 4. What does this print "
                 "(final state without packing, with packing)?",
        topic="padding", level=4),
    mcq("In eval mode, a sentence gets one prediction when it is scored alone and a different one when it is "
        "scored in a batch with longer sentences. The model classifies from out[:, -1] of an LSTM over the "
        "padded batch. What is the cause?",
        ["Pad steps change its final state; pack or mask the batch",
         "A batch shares one hidden state across all of its rows",
         "Longer rows leak their tokens into the shorter rows",
         "A word's embedding depends on the size of the batch"], 0,
        "What is different about the sentence's own row in the two cases?",
        "Alone, the sentence has no padding and out[:, -1] is the state after its last word. In the batch its "
        "row ends in pads, and the LSTM keeps updating the state on them. Rows of a batch never interact "
        "in an RNN; the padding is the only thing that changed. Pack the batch, or pick each row's output at "
        "its true last position.",
        topic="padding", level=4),

    # ------------------------------------------------------------------ vs-transformers
    mcq("A heart-rate sensor sends one reading per second, without end, to a tiny device. What makes an RNN a "
        "natural fit?",
        ["It keeps one small state and updates it per reading",
         "It takes in all readings at once, so it needs no state",
         "It stores every past reading and re-reads them each second",
         "It needs no training when its input is a live stream"], 0,
        "What does the device have to remember between two readings?",
        "An RNN handles a new reading with one cheap step and keeps only its fixed-size hidden state. The "
        "past readings can be thrown away, so memory and time per step stay constant however long the "
        "stream runs.",
        analogy="A cricket scoreboard: it is updated after every ball and nobody replays the whole match to know the score.",
        topic="vs-transformers", level=1),
    tf("For large language tasks such as chat assistants and machine translation, transformers have replaced "
       "RNNs as the standard architecture.", True,
       "Which family do today's large language models belong to?",
       "Transformers train in parallel over all positions and can look at any earlier token directly, so "
       "they scale better to huge datasets. RNNs remain in use where streaming, small models or small "
       "datasets matter more.",
       topic="vs-transformers", level=1),
    out(C("""
        import torch, torch.nn as nn
        enc = nn.GRU(4, 8, batch_first=True)
        _, short = enc(torch.zeros(1, 3, 4))        # a 3-token input
        _, long = enc(torch.zeros(1, 300, 4))       # a 300-token input
        print(tuple(short.shape), tuple(long.shape))
        """),
        ["(1, 1, 8) (1, 1, 8)", "(1, 3, 8) (1, 300, 8)", "(1, 1, 8) (1, 1, 800)", "(3, 1, 8) (300, 1, 8)"], 0,
        "The second value returned is the final state. Does its size depend on how much was read?",
        "The final state is (layers, batch, hidden) = (1, 1, 8) for both inputs. An encoder that hands only "
        "this vector to a decoder gives it 8 numbers for 3 tokens and the same 8 numbers for 300. That "
        "fixed-size summary is the bottleneck that attention removed, by letting the decoder look at the "
        "encoder's output at every step.",
        diagram=C("""
            x1 .. x300 -> [encoder] -> one vector -> [decoder] -> y1 ..
            """),
        topic="vs-transformers", level=2),
    out(C("""
        import torch, torch.nn as nn
        torch.manual_seed(0)
        gru = nn.GRU(2, 3, batch_first=True)
        x = torch.randn(1, 6, 2)
        _, h_all = gru(x)                  # the whole sequence in one call
        h = None
        for t in range(6):                 # one step per call, state carried
            _, h = gru(x[:, t:t+1], h)
        print(torch.allclose(h, h_all), tuple(h.shape))
        """),
        ["True (1, 1, 3)", "False (1, 1, 3)", "True (1, 6, 3)", "False (6, 1, 3)"], 0,
        "What does a step need from the past, apart from the hidden state?",
        "Feeding the sequence one step at a time and passing the state along gives the same final state as "
        "one call on the whole sequence, and the state keeps its shape (1, 1, 3). A deployed RNN can "
        "therefore process a live stream as it arrives, storing only h between readings.",
        topic="vs-transformers", level=3),
    mcq("A team has 3,000 labelled sensor sequences and must run the model on a microcontroller. Why is a "
        "small GRU a sensible first choice over a transformer?",
        ["Few weights and a built-in sense of order suit small data",
         "A GRU handles all time steps in parallel, so it is faster",
         "A transformer cannot take sensor readings as its input",
         "A GRU needs no validation set when the dataset is small"], 0,
        "Think about what each model must learn from the data, and what each must keep in memory.",
        "A recurrent cell reads in order by construction and has few weights, so it can learn from a few "
        "thousand examples and fits in little memory. A transformer has to learn about order from the data "
        "and usually needs more examples and more memory to do well. With plenty of data and compute the "
        "balance reverses.",
        topic="vs-transformers", level=3),
    mcq("Attention lets a decoder look back at every encoder state instead of one final vector. Added to an RNN "
        "encoder-decoder, it removed the single-vector bottleneck. Which limit of the RNN was still there?",
        ["The encoder and decoder still ran one step after another",
         "The decoder still saw only the encoder's final state",
         "The model still could not take inputs of varying length",
         "The weights were still different at every time step"], 0,
        "Attention changed what the decoder can look at. Did it change how the states are computed?",
        "The hidden states were still produced by recurrence: step t needs step t-1, so training could not "
        "be run in parallel along the sequence. The transformer went further and dropped the recurrence, "
        "keeping only attention.",
        topic="vs-transformers", level=3),
    mcq("A live captioning system must show each word within 200 ms of it being spoken. Offline, a "
        "bidirectional LSTM gives the best accuracy. Why is a one-direction LSTM shipped instead?",
        ["A backward pass cannot start until the speaker has finished",
         "Two directions double the weights beyond what a server holds",
         "A backward pass forgets the beginning of long utterances",
         "One direction always gives higher accuracy on live audio"], 0,
        "Where in the audio does the right-to-left RNN begin?",
        "The backward RNN reads from the end of the utterance, so its output for the first word exists only "
        "after the last word has been spoken: far more than 200 ms. A one-direction model can answer after "
        "each frame. Systems that want some future context use a small fixed look-ahead and accept that much "
        "delay, trading accuracy against latency.",
        topic="vs-transformers", level=4),
]
