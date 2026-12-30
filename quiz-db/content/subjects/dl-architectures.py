from helpers import mcq, tf, out, fill, lesson

SUBJECT = "dl-architectures"

TOPICS = [
    ("depth-width", "Depth vs width"),
    ("residual", "The degradation problem and residual connections"),
    ("skip-paths", "Skip connections, gradient flow and shape matching"),
    ("norm-placement", "Where normalisation sits in a block"),
    ("bottleneck", "Bottlenecks and parameter efficiency"),
    ("inductive-bias", "Inductive bias across network families"),
    ("embeddings", "Embeddings for categorical and ID inputs"),
    ("heads", "Output heads and multi-task design"),
    ("cost-arith", "Capacity, compute and memory arithmetic"),
    ("reading-debug", "Reading and debugging an architecture"),
]

LESSONS = {
    "depth-width": lesson(
        "Depth is how many layers a network has; width is how many units each layer has. Both add capacity, "
        "but they cost and behave differently, and you should be able to price each before training.",
        ["Depth lets a network build features in steps: later layers combine what earlier layers found, so one useful part can be reused many times.",
         "Width gives each layer more features to work with at once; a layer that is too narrow loses information that later layers cannot get back.",
         "Two hidden layers of width `w` are joined by `w * w` weights, so doubling the width multiplies those weights by about 4.",
         "Adding one more hidden layer of width `w` adds about `w * w` weights, so doubling the depth only about doubles the count.",
         "Very deep plain stacks are harder to train than shallow ones, which is why depth is usually paired with skip connections and normalisation."],
        example="""
def weights(sizes):          # biases left out
    pairs = zip(sizes, sizes[1:])
    return sum(a * b for a, b in pairs)

print(weights([8, 30, 30, 2]))          # 1200
print(weights([8, 60, 60, 2]))          # 4200  2x as wide
print(weights([8, 30, 30, 30, 30, 2]))  # 3000  2x as deep
""",
        trap="Expecting twice the width to cost twice as much. The weights between two hidden layers grow with "
             "the square of the width, so memory and compute for those layers go up about four times."),
    "residual": lesson(
        "Stacking more plain layers can make a network worse even on its training data. A residual connection "
        "fixes this with one addition, and it is a main reason networks with hundreds of layers can be trained.",
        ["The degradation problem: past some depth, a plain network's training error goes up. That is an optimisation failure, not overfitting, because overfitting would lower training error.",
         "A deeper network could always match a shallower one if its extra layers copied their input, but plain layers find that exact copy hard to learn.",
         "A residual block outputs `y = x + F(x)`: the input `x` travels on a shortcut and the layers only compute `F(x)`, the change to make.",
         "When `F(x)` is zero the block returns `x` unchanged (this is called the identity mapping), so doing nothing is the easy default and each block only has to learn a useful correction.",
         "Starting each block's last layer at zero makes the whole stack begin as a copy of its input, a common trick for very deep models."],
        example="""
plain block          residual block

   x                    x ------------+
   |                    |             |
 layers               layers F        | shortcut
   |                    |             |
   y = F(x)            (+) <----------+
                        |
                        y = x + F(x)

x = [2, 5], F(x) = [0.1, -0.3]  ->  y = [2.1, 4.7]
""",
        lang="text",
        trap="Reading a deeper plain network's worse result as overfitting and adding regularisation. Check the "
             "training error first: if it is also higher, the problem is optimisation, and skip connections are the fix."),
    "skip-paths": lesson(
        "A skip connection is a second road for both the signal and the gradient. Knowing how the gradient uses "
        "it, and what to do when the two roads carry different shapes, lets you wire one without bugs.",
        ["For `y = x + F(x)` the slope of `y` with respect to `x` is `1 + F'(x)`: the 1 comes from the shortcut and passes the gradient back unchanged.",
         "Without the shortcut, the gradient is a product of one factor per layer and can shrink towards zero; with it, a direct path always remains.",
         "Addition needs both sides to have the same shape. If a block changes the feature count, a projection (a linear layer or 1x1 convolution) on the shortcut makes them match.",
         "A concatenation skip joins `x` and `F(x)` side by side instead of adding them, so the feature count grows and the next layer chooses how to mix them.",
         "U-Net concatenates early, detailed feature maps into its decoder; DenseNet concatenates every earlier output into each layer."],
        example="""
import torch
x = torch.tensor(3.0, requires_grad=True)
y = x + 0.25 * x         # shortcut + a weak branch
y.backward()
print(x.grad.item())     # 1.25  = 1 (shortcut) + 0.25

a, b = torch.zeros(2, 6), torch.zeros(2, 4)
print(torch.cat([a, b], dim=1).shape[1])   # 10
""",
        trap="Trusting that a wrong skip will raise an error. If one side has size 1 in some dimension, "
             "broadcasting stretches it silently and the block trains with a skip that is not an identity. "
             "Check the output shape."),
    "norm-placement": lesson(
        "A residual block also holds a normalisation layer, and where it sits changes how well a deep stack "
        "trains. Two layouts are in common use, and you should recognise each from one line of code.",
        ["Post-norm normalises after the addition: `y = norm(x + F(x))`. Everything on the main path is rescaled at every block.",
         "Pre-norm normalises only the branch input: `y = x + F(norm(x))`. The shortcut carries `x` forward untouched.",
         "Because the pre-norm shortcut is a clean identity, signal and gradient cross many blocks unchanged, which makes very deep stacks train more easily.",
         "A pre-norm stack never normalises its main path, so one final normalisation is placed after the last block, before the output head.",
         "A linear or convolution layer placed directly before BatchNorm needs no bias: the norm subtracts the batch mean, which removes any constant added."],
        example="""
post-norm                 pre-norm

x ---+------+             x ---+----------+
     |      |                  |          |
     F      |                 norm        |
     |      |                  |          |
    (+) <---+                  F          |
     |                         |          |
    norm                      (+) <-------+
     |                         |
     y                         y
""",
        lang="text",
        trap="Normalising the shortcut as well, as in `norm(x) + F(norm(x))`. That removes the clean identity "
             "path, which was the reason for choosing pre-norm; only the branch input should be normalised."),
    "bottleneck": lesson(
        "A bottleneck is a narrow layer placed between wide ones. It lets a network keep wide features while "
        "paying for far fewer weights, and the saving is easy to work out by hand.",
        ["Joining two layers of width `d` directly costs `d * d` weights. Going through a narrow layer of width `r` costs `d * r + r * d = 2 * d * r`.",
         "The squeeze saves weights whenever `r` is less than half of `d`, and the saving grows as `r` shrinks.",
         "In convolutional blocks the costly 3x3 layer is run on the squeezed channels, with cheap 1x1 layers to squeeze before it and expand after it.",
         "The price is capacity: everything that crosses the bottleneck must fit in `r` numbers, so too small an `r` makes the model underfit.",
         "Some blocks do the opposite (expand, then squeeze back) so the non-linearity works in a wide space; a transformer's feed-forward part is one example."],
        example="""
direct:      400 -> 400
             400 * 400         = 160,000 weights
bottleneck:  400 -> 50 -> 400
             squeeze 400 * 50  =  20,000
             expand   50 * 400 =  20,000
             total             =  40,000  (4 times fewer)
break-even:  r = d / 2 = 200
""",
        lang="text",
        trap="Squeezing as hard as possible because the parameter count looks better. A bottleneck of width `r` "
             "can pass only `r` independent numbers, so past some point the training loss stops improving."),
    "inductive-bias": lesson(
        "Each network family builds in assumptions about its data before training starts. These assumptions, "
        "the inductive bias, decide which family suits images, sequences, tables or graphs.",
        ["An MLP assumes nothing about how inputs relate: every input connects to every unit, so reordering the input columns the same way for all rows does not change what it can learn.",
         "A CNN assumes nearby values belong together (locality) and that a pattern means the same wherever it appears, so one small filter is reused at every position.",
         "An RNN assumes order matters and reads one step at a time with a memory, which favours recent steps over distant ones.",
         "A transformer assumes little: any position can attend to any other. With fewer built-in assumptions it usually needs more data to do well when it is trained from scratch.",
         "A graph network assumes the data is nodes joined by edges and that the numbering of the nodes carries no meaning."],
        example="""
data                       first family to try
table of unrelated columns MLP (or trees)
images, spectrograms       CNN
short ordered sequences    RNN or 1-D CNN
long text, lots of data    transformer
molecules, road networks   graph network

right bias = less data needed; wrong bias = a handicap
""",
        lang="text",
        trap="Thinking the family with the fewest assumptions is the safest pick. Fewer assumptions means the "
             "model must learn that structure from data, so on a small dataset a well-matched bias usually wins."),
    "embeddings": lesson(
        "A city name or a user ID is a label, not a quantity. An embedding turns each label into a short "
        "vector of learned numbers that the rest of the network can use.",
        ["An embedding layer is a lookup table with one row per category; `nn.Embedding(n, d)` stores `n * d` trainable numbers.",
         "The input is an integer index from 0 to `n - 1`, and the output is that row. An index outside the table raises an error.",
         "It does the same job as a one-hot vector followed by a linear layer, without ever building the long one-hot vector.",
         "The dimension `d` is a design choice: a few numbers for a handful of categories, tens to hundreds for millions of IDs. It grows far more slowly than the category count.",
         "Categories never seen in training need a plan: a reserved 'unknown' row that rare training categories are mapped to, or hashing IDs into a fixed number of rows."],
        example="""
import torch, torch.nn as nn
emb = nn.Embedding(7, 2)        # 7 weekdays, 2 numbers each
print(emb.weight.numel())       # 14
days = torch.tensor([0, 6, 6])
print(tuple(emb(days).shape))   # (3, 2)
""",
        trap="Feeding an ID to the network as a plain number. The network then treats ID 2000 as twice ID 1000 "
             "and as close to ID 2001, relations that mean nothing for labels."),
    "heads": lesson(
        "One network can answer several questions about the same input. The shared part is the trunk and each "
        "answer gets its own small head, which saves compute and lets related tasks help each other.",
        ["The trunk turns the input into features once; each head is a small layer or two that maps those features to one task's output.",
         "Each head is matched to its task: one linear unit and a regression loss for a number, `k` logits and cross-entropy for one of `k` classes.",
         "The training loss is a weighted sum of the task losses, such as `w1 * loss1 + w2 * loss2`.",
         "Losses on different scales need weights: unweighted, the task with the largest loss values supplies nearly all of the trunk's gradient.",
         "Sharing helps when tasks need similar features. When they pull the trunk in different directions, sharing fewer layers is the usual fix."],
        example="""
loss_price = 250.0   squared rupees: large numbers
loss_type  = 0.7     cross-entropy: small numbers

unweighted: 250.0 + 0.7
            price is 99.7% of the total
weighted:   0.004 * 250.0 + 0.7 = 1.0 + 0.7
            both tasks now count
""",
        lang="text",
        trap="Adding raw task losses together. A squared error in the hundreds next to a cross-entropy below 1 "
             "means the trunk is trained almost only for the regression task, and the classifier head quietly stays weak."),
    "cost-arith": lesson(
        "Before training you can estimate whether a design fits your memory and time budget with a few "
        "multiplications. The estimate also shows where the cost really is, which is often not the parameters.",
        ["Weight memory is parameters times bytes per number: 4 bytes for float32, so one million parameters take about 4 MB.",
         "An activation is a layer's output. Its memory is batch size times the output size per example times the bytes per number.",
         "Training keeps every layer's activations for the backward pass, so activation memory grows with depth and batch size and often exceeds weight memory.",
         "Compute is counted in FLOPs (floating-point operations). A linear layer does about `inputs * outputs` multiply-adds per example.",
         "A layer that reuses its weights at many positions, such as a convolution, has few parameters but a large compute and activation cost."],
        example="""
params = 2_000_000
print(params * 4 / 1e6, "MB of weights")
# 8.0 MB of weights

batch, units, layers = 100, 5000, 10
acts = batch * units * layers
print(acts * 4 / 1e6, "MB of activations")
# 20.0 MB of activations
""",
        trap="Judging a model's memory need by its parameter count alone. A small convolutional model on large "
             "images can run out of memory in training because its feature maps, not its weights, fill the GPU."),
    "reading-debug": lesson(
        "Most architecture bugs are shape bugs or wiring bugs, and both can be found in minutes with two habits: "
        "push one batch through and print shapes, then check that the model can memorise one batch.",
        ["Pass a dummy batch through the model layer by layer and print each output shape; the first shape that differs from your plan marks the faulty layer.",
         "A shape error from a linear layer names both sides: 'a x b and c x d' means the input has `b` features but the layer was built for `c`.",
         "No error does not mean correct: broadcasting or a wrong reshape can silently change the batch dimension, so compare the output's batch size with the input's.",
         "`print(model)` lists layers in the order they were defined. It does not show how `forward` connects them, so skips and unused layers are invisible there.",
         "Overfit one small batch: a correctly wired model with enough capacity drives its loss close to zero. If it cannot, look for a bug before training on all the data."],
        example="""
RuntimeError: mat1 and mat2 shapes cannot be
multiplied (7x20 and 50x10)

 7x20 : the input -> 7 rows, 20 features
50x10 : the layer -> built for 50 features, gives 10

fix: build the layer as nn.Linear(20, 10), or find
     why the input has 20 features and not 50
""",
        lang="text",
        trap="Launching a long training run on a model that has never been tested on one batch. A wiring bug "
             "then looks like 'needs more epochs'. Ten minutes of overfitting one batch separates bugs from tuning problems."),
}

QUESTIONS = [
    # ---------------- depth-width ----------------
    mcq("In a multi-layer perceptron (MLP, a stack of fully connected layers), what do 'depth' and 'width' mean?",
        ["Depth: number of layers. Width: units in a layer",
         "Depth: units in a layer. Width: number of layers",
         "Depth: number of inputs. Width: number of outputs",
         "Depth: training epochs. Width: the batch size"], 0,
        "Picture the network drawn left to right: one of the two words measures how long the drawing is.",
        "Depth counts the layers the signal passes through; width counts the units (neurons) inside one layer. "
        "Epochs and batch size are training settings, not part of the architecture.",
        topic="depth-width", level=1,
        diagram="""
input    hidden   hidden   output
  o        o        o
  o        o        o        o
  o        o        o
           o        o

 <------- depth: layers ------->
 width: units stacked in one column
"""),
    out("width = 10\ndepth = 3          # hidden layers, all the same width\n"
        "links = (depth - 1) * width * width   # hidden-to-hidden weights\nprint(links)",
        ["200", "300", "100", "60"], 0,
        "Three hidden layers have two gaps between them. How many weights fill one gap?",
        "Each pair of neighbouring hidden layers is joined by 10 x 10 = 100 weights, and 3 layers have 2 such "
        "gaps: 200. Using 3 gaps gives 300; 100 counts one gap only; 60 is 2 x 3 x 10, which uses the width once.",
        topic="depth-width", level=1),
    tf("A deeper network can build features in steps: a later layer combines the simpler features that earlier "
       "layers have already found.", True,
       "Think of edges, then shapes made of edges, then objects made of shapes.",
       "True. Each layer works on the previous layer's output, so depth lets simple features be combined into "
       "more complex ones and reused, which a single very wide layer cannot do as cheaply.",
       topic="depth-width", level=1,
       analogy="Like functions in a codebase: small helpers are written once and larger functions call them, "
               "instead of one giant function that repeats everything."),
    out("import torch.nn as nn\n"
        "def count(m): return sum(p.numel() for p in m.parameters())\n"
        "wide = nn.Sequential(nn.Linear(10, 100), nn.ReLU(), nn.Linear(100, 1))\n"
        "deep = nn.Sequential(nn.Linear(10, 20), nn.ReLU(),\n"
        "                     nn.Linear(20, 20), nn.ReLU(),\n"
        "                     nn.Linear(20, 20), nn.ReLU(), nn.Linear(20, 1))\n"
        "print(count(wide), count(deep))",
        ["1201 1081", "1100 1020", "1201 661", "111 71"], 0,
        "Price each Linear as inputs x outputs + outputs, then add them up for each model.",
        "wide: (10*100 + 100) + (100*1 + 1) = 1201. deep: 220 + 420 + 420 + 21 = 1081. Three hidden layers "
        "of 20 cost slightly less than one of 100. '1100 1020' forgets the biases; '1201 661' counts only one "
        "20-to-20 layer; '111 71' adds unit counts.",
        topic="depth-width", level=2,
        diagram="""
 wide:  10 -> [100] -> 1
 deep:  10 -> [20] -> [20] -> [20] -> 1
"""),
    fill("Two hidden layers of width w are joined by w x w weights. If you make both layers 3 times as wide, the "
         "number of weights between them is multiplied by ____ (a number).", "9",
         "Write the new count as (3w) x (3w).",
         "(3w) x (3w) = 9 x w x w. Width is paid for twice, once on each side of the weight matrix, so the cost "
         "of hidden-to-hidden layers grows with the square of the width: 2 times as wide costs 4 times, 3 times "
         "as wide costs 9 times.",
         topic="depth-width", level=2),
    mcq("An MLP has several hidden layers of width 500. You insert one more hidden layer of width 500 between two "
        "of them. About how many weights does that add (ignore biases)?",
        ["250,000", "500,000", "1,000,000", "1,000"], 0,
        "The new layer brings one extra weight matrix. What are its two sides?",
        "One extra 500-to-500 matrix: 500 x 500 = 250,000 weights. 500,000 counts the matrix twice, 1,000 adds "
        "the two sides where it should multiply them, and 1,000,000 squares that sum.",
        topic="depth-width", level=2),
    out("def mlp(width, depth, d_in=32, d_out=1):\n"
        "    sizes = [d_in] + [width] * depth + [d_out]\n"
        "    return sum(a * b + b for a, b in zip(sizes, sizes[1:]))\n\n"
        "print(mlp(64, 2), mlp(64, 4), mlp(128, 2))",
        ["6337 14657 20865", "6337 12674 12674", "6337 14657 25348", "6208 14400 20608"], 0,
        "Depth 4 adds two 64-to-64 layers. Width 128 changes every layer that touches a hidden layer.",
        "Base: 2112 + 4160 + 65 = 6337. Doubling depth adds two 64x64 layers (4160 each): 14657. Doubling width "
        "gives 4224 + 16512 + 129 = 20865. Width costs more because the hidden-to-hidden part grows 4 times, but "
        "the input and output layers only double, so it is not a clean 4x overall.",
        topic="depth-width", level=3),
    mcq("A task is naturally hierarchical: small parts combine into larger parts (strokes into letters, letters "
        "into words). Why does adding depth usually serve it better than adding the same number of parameters as width?",
        ["Later layers can reuse features built by earlier layers",
         "Deeper networks always have a lower training error",
         "A wide layer cannot represent non-linear functions",
         "Each extra layer adds parameters more cheaply than width"], 0,
        "What can layer 3 use that a single wide layer has to build from the raw input every time?",
        "Depth composes: a feature computed once is reused by everything above it, so a deep network can describe "
        "a hierarchy with far fewer units than one wide layer that must build each combination from scratch. "
        "Deeper plain networks can train worse, and one wide layer with an activation is already non-linear.",
        topic="depth-width", level=3),
    mcq("Two MLPs have the same number of hidden-to-hidden weights. A has 5 hidden layers of width 1024; B has "
        "17 hidden layers of width 512. Both run on a GPU. Which statement about B is correct?",
        ["It keeps more activations per example and runs more steps in sequence",
         "It keeps fewer activations per example and runs in fewer steps",
         "It needs the same activation memory, since the weight count is equal",
         "It is easier to train without skip connections, as each layer is small"], 0,
        "Work out the hidden values each example produces, layers x width, for A and for B.",
        "A has 4 gaps between its hidden layers: 4 x 1024^2 = 4,194,304 weights, and 5 x 1024 = 5,120 hidden "
        "values per example. B has 16 gaps: 16 x 512^2 is the same 4,194,304 weights, but 17 x 512 = 8,704 values "
        "per example, and its 17 layers must run one after another, which a GPU cannot parallelise. Equal "
        "parameters do not mean equal memory or latency, and 17 plain layers are harder to train.",
        topic="depth-width", level=4,
        diagram="""
 A:  in -> [1024] [1024] [1024] [1024] [1024] -> out
           5 wide layers

 B:  in -> [512] [512] [512] ... [512] -> out
           17 narrow layers
"""),
    # ---------------- residual ----------------
    mcq("A residual block computes y = x + F(x), where x is the block's input and F is its layers. What do the "
        "layers F have to learn?",
        ["Only the change to add to x",
         "The whole output from scratch",
         "A copy of x to pass along",
         "The label for the input x"], 0,
        "The input already reaches the output through the '+'. What is left for the layers to supply?",
        "x arrives at the output by the shortcut, so F only supplies the difference between the wanted output "
        "and x. That difference is the 'residual' the block is named after.",
        topic="residual", level=1,
        analogy="Like editing a draft: you start from the existing text and only write the changes, instead of "
                "retyping the whole document.",
        diagram="""
 x ----+-------------+
       |             |  shortcut
    layers F         |
       |             |
      (+) <----------+
       |
   y = x + F(x)
"""),
    out("import torch\n"
        "x = torch.tensor([1.0, 2.0, 3.0])     # input to the block\n"
        "f = torch.tensor([0.5, 0.0, -1.0])    # what the block's layers computed\n"
        "y = x + f\n"
        "print(y.tolist())",
        ["[1.5, 2.0, 2.0]", "[0.5, 0.0, -1.0]", "[0.5, 0.0, -3.0]", "[1.5, 2.0, 4.0]"], 0,
        "The block's output is the input plus what the layers produced, element by element.",
        "1 + 0.5, 2 + 0 and 3 - 1 give [1.5, 2.0, 2.0]. Where the layers output 0 (the middle value), the input "
        "passes through unchanged. Printing only f forgets the shortcut; [0.5, 0.0, -3.0] multiplies.",
        topic="residual", level=1),
    mcq("A 56-layer plain network (no skip connections) ends with a higher TRAINING error than a 20-layer one "
        "of the same design. What does the training error tell you?",
        ["It is not overfitting: the deeper one is harder to optimise",
         "It is overfitting: the deeper one has far too many parameters",
         "It is underfitting: the deeper one has too little capacity",
         "It is a data problem: the deeper one needs more examples"], 0,
        "Overfitting means doing well on training data and badly on new data. Which error is high here?",
        "An overfitted model has LOW training error. Here the deeper model is worse on the data it trained on, "
        "although it has more capacity, so the optimiser is failing to find a good solution. This is the "
        "degradation problem that residual connections were designed to remove.",
        topic="residual", level=2,
        diagram="""
 training error
   |\\
   | \\_____________   56 layers, plain
   |  \\
   |   \\___________   20 layers, plain
   +--------------------> training steps
"""),
    tf("In principle, a deeper network can always do at least as well on the training data as a shallower one: "
       "its extra layers could simply pass their input through unchanged.", True,
       "Imagine taking the trained shallow network and adding layers that do nothing.",
       "True. Copy the shallow network's weights and make the extra layers identity mappings: the deeper model "
       "then gives the same outputs. So when a deeper plain network trains worse, the solution exists but the "
       "optimiser does not find it.",
       topic="residual", level=2,
       analogy="Like adding team members who are told to pass every file on untouched: on paper the bigger "
               "team can always match the smaller one."),
    fill("A layer that returns its input unchanged computes the ____ mapping. A residual block becomes one when "
         "its layers F output zero.", "identity",
         "It is the same word as the matrix that leaves a vector unchanged.",
         "The identity mapping returns x for input x. In y = x + F(x), F(x) = 0 gives y = x, so a residual "
         "block reaches the identity just by pushing its weights towards zero.",
         topic="residual", level=2),
    out("import torch\n"
        "x = torch.tensor([-1.0, 2.0])\n"
        "f = torch.zeros(2)            # the block's layers output 0\n"
        "a = torch.relu(x + f)         # ReLU after the addition\n"
        "b = x + torch.relu(f)         # ReLU inside the branch only\n"
        "print(a.tolist(), b.tolist())",
        ["[0.0, 2.0] [-1.0, 2.0]", "[-1.0, 2.0] [-1.0, 2.0]", "[0.0, 2.0] [0.0, 2.0]", "[-1.0, 2.0] [0.0, 2.0]"], 0,
        "Follow the -1 along each version. Does anything on its way to the output clip negatives?",
        "With ReLU after the addition, the -1 on the shortcut is clipped to 0, so the block is not an exact "
        "identity even when F is zero. With ReLU kept inside the branch, the shortcut is untouched and y = x. "
        "This is why later designs moved the activation off the main path.",
        topic="residual", level=3),
    mcq("Why is 'do nothing' easier to learn for a residual block than for a plain block of the same layers?",
        ["Its weights only need to go to zero",
         "Its weights are all frozen at start",
         "It has fewer weights left to train",
         "Its activations are always linear"], 0,
        "What must F output for y = x + F(x) to equal x, and what weights give that?",
        "For a residual block, F = 0 is the identity, and weights near zero give it (weight decay even pushes that "
        "way). A plain block must make its weight matrices and non-linearities reproduce x exactly, a very "
        "specific setting. The two blocks have the same layers and the same number of weights.",
        topic="residual", level=3),
    out("import torch, torch.nn as nn\n"
        "torch.manual_seed(0)\n"
        "class Block(nn.Module):\n"
        "    def __init__(self):\n"
        "        super().__init__()\n"
        "        self.a, self.b = nn.Linear(8, 8), nn.Linear(8, 8)\n"
        "        nn.init.zeros_(self.b.weight); nn.init.zeros_(self.b.bias)\n"
        "    def forward(self, x):\n"
        "        return x + self.b(torch.relu(self.a(x)))\n"
        "net = nn.Sequential(*[Block() for _ in range(50)])\n"
        "x = torch.randn(3, 8)\n"
        "print(torch.equal(net(x), x))",
        ["True", "False", "RuntimeError", "ValueError"], 0,
        "Layer `a` is random, but what does layer `b` output whatever it is given?",
        "The last layer of every branch has zero weights and zero bias, so each branch outputs exactly 0 and each "
        "block returns x. Fifty blocks in a row are still an exact identity. Starting a deep residual stack this "
        "way means it begins as a well-behaved shallow function and adds depth gradually as `b` learns.",
        topic="residual", level=4),
    mcq("In an experiment, one block is deleted from the middle of a trained residual network, and one layer "
        "from the middle of a trained plain network of similar depth, with no retraining. Both deleted parts "
        "kept the shape unchanged. What do such experiments typically show?",
        ["Residual network: small drop. Plain network: collapse",
         "Residual network: collapse. Plain network: small drop",
         "Both networks lose only a little of their accuracy",
         "Both networks collapse to chance-level accuracy"], 0,
        "In y = x + F(x), what does the next block receive if F is removed? And in a plain chain?",
        "This is what is measured on trained image networks, not a guarantee. Removing a residual block leaves "
        "the shortcut, so later blocks still receive x, which is close to what they were trained on: each block "
        "only made a correction. In a plain chain the next layer suddenly receives a representation it has never "
        "seen, and everything after it breaks. Blocks that change the shape, and deleting many blocks at once, "
        "cost much more.",
        topic="residual", level=4,
        diagram="""
residual:  x --+--[F1]--(+)--+--[  ]--(+)--+--[F3]--(+)-->
               +---------^   +---------^   +---------^
               block 2 removed: its shortcut still carries x

plain:     x --[L1]--[  ]--[L3]-->
               layer 2 removed: L3 gets L1's raw output
"""),
    # ---------------- skip-paths ----------------
    mcq("In y = x + F(x), suppose the layers F are switched off, so F(x) = 0. If x goes up by 1, by how much "
        "does y go up?",
        ["By exactly 1", "By exactly 0", "By exactly 2", "It cannot be known"], 0,
        "Write the formula again with F(x) replaced by 0, then raise x by 1.",
        "With F(x) = 0, y = x, so y moves exactly as x does: a slope of 1. This is the '+1 path' of a skip "
        "connection. The same 1 is what the gradient is multiplied by on its way back, so it is passed on "
        "without shrinking.",
        topic="skip-paths", level=1,
        analogy="Like a bypass road around a crowded town: traffic on the bypass arrives at full speed, whatever "
                "is happening in the town's streets."),
    fill("A block has an input x with 16 features and its layers produce F(x) with 8 features. A concatenation "
         "skip joins the two side by side, so the block's output has ____ features.", "24",
         "Concatenating puts the two lists of numbers next to each other; nothing is added together.",
         "Concatenation keeps every number from both: 16 + 8 = 24 features. An additive skip would need both "
         "sides to have the same size and would keep that size.",
         topic="skip-paths", level=1,
         diagram="""
 x (16) ----+----------------+
            |                |
        layers F             |
            |                |
         F(x) (8)            |
            |                |
        [ concat ] <---------+
            |
      output ( ? )
"""),
    out("import torch, torch.nn as nn\n"
        "f = nn.Linear(16, 32)\n"
        "x = torch.zeros(4, 16)\n"
        "try:\n"
        "    y = x + f(x)\n"
        "    print(tuple(y.shape))\n"
        "except Exception as e:\n"
        "    print(type(e).__name__)",
        ["RuntimeError", "(4, 32)", "ValueError", "(4, 48)"], 0,
        "Write the shapes of the two things being added.",
        "x is (4, 16) and f(x) is (4, 32). Addition needs matching shapes (or a size of 1 to stretch), and 16 "
        "against 32 is neither, so PyTorch raises a RuntimeError (NumPy raises ValueError for the same mistake). "
        "(4, 48) would be concatenation, not addition.",
        topic="skip-paths", level=2),
    mcq("A residual block's layers change the feature count from 16 to 32, so x (16 features) cannot be added to "
        "F(x) (32 features). What is the standard fix?",
        ["Put a small linear layer (16 to 32) on the skip path",
         "Call x.view(-1, 32) so that the two sizes agree",
         "Rely on broadcasting to stretch x from 16 features to 32",
         "Apply the block's activation to x before adding"], 0,
        "The shortcut needs to produce 32 numbers per example from 16. Which option really does that?",
        "A projection shortcut passes x through a linear layer (a 1x1 convolution for images) that maps 16 "
        "features to 32, and then adds. view(-1, 32) would merge pairs of examples and halve the batch, "
        "broadcasting only stretches a size of 1, and an activation does not change the size.",
        topic="skip-paths", level=2,
        diagram="""
 x (16) ---+----------------+
           |                |
       layers F        projection
       16 -> 32         16 -> 32
           |                |
          (+) <-------------+
           |
        y (32)
"""),
    tf("A concatenation skip leaves the number of features unchanged, just as an additive skip does.", False,
       "Compare what '+' and 'put side by side' do to two vectors of length 10.",
       "False. Adding two length-10 vectors gives length 10; concatenating them gives length 20. Concatenation "
       "skips make the next layer's input wider, which is why networks built on them track a growing feature count.",
       topic="skip-paths", level=2,
       analogy="Adding is like pouring two paints into one tin; concatenating is like keeping both tins side "
               "by side on the shelf."),
    out("import torch\n"
        "def grad(skip):\n"
        "    x = torch.tensor(1.0, requires_grad=True)\n"
        "    h = x\n"
        "    for _ in range(3):\n"
        "        h = (h if skip else 0) + 0.5 * h   # each layer has slope 0.5\n"
        "    h.backward()\n"
        "    return x.grad.item()\n\n"
        "print(grad(False), grad(True))",
        ["0.125 3.375", "0.125 1.125", "1.5 4.5", "0.125 1.5"], 0,
        "Without the skip each layer multiplies by 0.5. With it, each layer multiplies by 1 + 0.5.",
        "Plain: 0.5 x 0.5 x 0.5 = 0.125, shrinking with every layer. With the skip each layer's slope is "
        "1 + 0.5 = 1.5, so the gradient is 1.5^3 = 3.375. The '1 +' stops the product from collapsing to zero; "
        "over many layers it can instead grow, which is one reason residual stacks also use normalisation.",
        topic="skip-paths", level=3),
    out("import torch, torch.nn as nn\n"
        "f = nn.Linear(1, 8)\n"
        "x = torch.zeros(4, 1)\n"
        "y = x + f(x)              # meant as a residual connection\n"
        "print(tuple(y.shape))",
        ["(4, 8)", "RuntimeError", "(4, 1)", "(4, 9)"], 0,
        "One side has size 1 in the last dimension. What does PyTorch do with a size of 1 in an addition?",
        "x is (4, 1) and f(x) is (4, 8). A dimension of size 1 is broadcast, so x is copied across all 8 "
        "features and no error is raised. The code runs, but the 'skip' is not an identity path. A mismatched "
        "skip only fails loudly when neither size is 1, so check the shapes yourself.",
        topic="skip-paths", level=3),
    mcq("A U-Net shrinks an image step by step to a small feature map, then grows it back to full size. It also "
        "concatenates each early feature map into the matching later stage. What do these long skips supply?",
        ["Fine position detail that the shrinking steps threw away",
         "Extra labelled examples for the later stages to train on",
         "A lower parameter count than the same network without skips",
         "The class label, so the later stages know what to draw"], 0,
        "What does a small, heavily downsampled feature map no longer know about the original image?",
        "The small middle feature map knows what is in the image but has lost exactly where edges are. The early "
        "feature maps still have full resolution, so concatenating them lets the growing half place boundaries "
        "pixel-accurately. Concatenation widens the inputs, so it adds parameters.",
        topic="skip-paths", level=3,
        diagram="""
 full size  [A]------------- skip ------------>[A']
              \\                               /
 half size    [B]-------- skip -------->[B']
                \\                     /
 small           +------>[ C ]------>+
        shrink: lose detail     grow: needs detail
"""),
    mcq("A teammate replaces every identity shortcut in a 100-block residual network with a learned projection "
        "(a linear layer), including blocks where the shapes already match. What is the main argument against this?",
        ["The gradient's direct path now multiplies 100 learned matrices",
         "The projections stop the blocks from changing the feature count",
         "The network can no longer be trained with mini-batches of data",
         "The forward pass now raises a shape error at the first block"], 0,
        "With y = P x + F(x), what does the gradient get multiplied by on the shortcut of each block?",
        "With an identity shortcut the gradient crosses every block multiplied by 1. With a projection P in every "
        "block the shortcut multiplies it by P each time, so over 100 blocks it is a product of 100 matrices "
        "that can shrink or blow up: the problem the skip was meant to remove. In very deep networks this has "
        "trained worse than identity shortcuts, so projections are kept for the places where shapes change.",
        topic="skip-paths", level=4,
        diagram="""
 identity:    x ---------------------(+)-->
              +------> F ------------^

 projection:  x ------> [ P ] -------(+)-->
              +------> F ------------^
"""),
    # ---------------- norm-placement ----------------
    mcq("A normalisation layer rescales the numbers it is given to a steady size. In a post-norm block, "
        "y = norm(x + F(x)). Which numbers does the norm rescale?",
        ["The sum of x and F(x)", "Only the input going into F", "Only the output of F", "Only the shortcut x"], 0,
        "Read the formula from the inside out: what is inside norm( ... )?",
        "The addition happens first and the norm is applied to its result, so both the shortcut and the branch "
        "pass through it. 'Post' means the norm comes after the addition.",
        topic="norm-placement", level=1,
        diagram="""
 x ---+--------+
      |        |
      F        |
      |        |
     (+) <-----+
      |
    norm        <- last step of the block
      |
      y
"""),
    fill("A block written as y = x + F(norm(x)) normalises the input of the branch before the layers F run. "
         "This layout is called ____-norm.", "pre",
         "The name says whether the norm comes before or after the block's layers.",
         "Pre-norm: the norm sits before F, inside the branch. Post-norm, y = norm(x + F(x)), puts it after the "
         "addition.",
         topic="norm-placement", level=1),
    tf("In a pre-norm block, y = x + F(norm(x)), the shortcut carries x to the addition without passing through "
       "the normalisation layer.", True,
       "Look at which x in the formula is wrapped by norm( ).",
       "True. Only the copy of x that enters the branch is normalised. The x on the shortcut is added as it is, "
       "so the main path through a stack of pre-norm blocks is a chain of plain additions.",
       topic="norm-placement", level=2,
       analogy="Like a main water pipe with a filter fitted only on a side branch: water in the main pipe "
               "flows straight through."),
    mcq("A stack of pre-norm blocks, y = x + F(norm(x)), is usually followed by one extra layer before the output "
        "head. Which layer, and why?",
        ["A normalisation, as the main path was never normalised",
         "A dropout layer, as pre-norm blocks cannot use dropout",
         "A second skip, as the last block has no shortcut of its own",
         "A ReLU layer, as pre-norm blocks contain no activation"], 0,
        "In pre-norm, which values get normalised: the ones on the main path or the ones entering each branch?",
        "Each block normalises only what enters its branch, and the main path just keeps adding branch outputs. "
        "The values reaching the head have therefore never been normalised and can be large, so one final norm "
        "is applied after the last block.",
        topic="norm-placement", level=2,
        diagram="""
 x -> [block] -> [block] -> ... -> [block] -> ( ? ) -> head

 inside each block:   x ----------------(+)--->
                      |                  ^
                      +--> norm --> F ---+
"""),
    tf("Moving the normalisation layer from after the addition (post-norm) to the start of the branch (pre-norm) "
       "changes the number of parameters in the block.", False,
       "The same layers are used in both layouts. What is different?",
       "False. Both layouts contain the same layers with the same sizes; only the order in which they are "
       "applied differs. The choice changes how well a deep stack trains, not how big it is.",
       topic="norm-placement", level=2),
    out("import torch, torch.nn as nn\n"
        "x = torch.tensor([[1.0, 2.0, 3.0, 6.0]])\n"
        "norm, f = nn.LayerNorm(4), nn.Linear(4, 4)\n"
        "nn.init.zeros_(f.weight); nn.init.zeros_(f.bias)   # branch outputs 0\n"
        "pre = x + f(norm(x))\n"
        "post = norm(x + f(x))\n"
        "print(torch.equal(pre, x), torch.equal(post, x))",
        ["True False", "False True", "True True", "False False"], 0,
        "With the branch at zero, what is left in each formula: x, or norm(x)?",
        "The branch outputs 0 either way. Pre-norm leaves x + 0 = x, an exact identity. Post-norm leaves "
        "norm(x), which shifts and rescales x to mean 0 and spread 1, so it is not x. A post-norm block always "
        "rescales what is on its main path, even when its branch does nothing.",
        topic="norm-placement", level=3),
    out("import torch, torch.nn as nn\n"
        "torch.manual_seed(0)\n"
        "bn = nn.BatchNorm1d(3)             # training mode: uses batch statistics\n"
        "h = torch.randn(8, 3)              # output of a linear layer\n"
        "a = bn(h)\n"
        "b = bn(h + 5.0)                    # the same layer with a bias of 5\n"
        "print(torch.allclose(a, b, atol=1e-4))",
        ["True", "False", "RuntimeError", "ValueError"], 0,
        "BatchNorm subtracts each feature's mean over the batch. What happens to a constant added to every row?",
        "Adding 5 to every row raises the batch mean by 5, and BatchNorm subtracts that mean, so the two outputs "
        "match. A bias placed directly before BatchNorm is cancelled, which is why such layers are usually built "
        "with bias=False: the norm's own shift parameter does the job.",
        topic="norm-placement", level=3),
    mcq("A teammate 'tidies' a pre-norm block into y = h + F(h) with h = norm(x), so the shortcut is normalised "
        "too. In a very deep stack, what has been lost?",
        ["The untouched path that carried x across all blocks",
         "The normalised input that each branch F relied on",
         "The ability to add, as h and F(h) differ in shape",
         "The trainable scale and shift inside each norm"], 0,
        "Trace x from the first block to the last. Is there still a route made of additions only?",
        "Pre-norm trains well at depth because the main path is x plus a sum of branch outputs, with nothing in "
        "the way. Normalising the shortcut puts a norm on that path in every block, so signal and gradient are "
        "rescaled at each step, as in post-norm. The branch still gets a normalised input and the shapes still match.",
        topic="norm-placement", level=4,
        diagram="""
 pre-norm:   x ----------------------(+)--> y
             +--> norm --> F ---------^

 'tidied':   x --> norm --+----------(+)--> y
                          +--> F -----^
"""),
    # ---------------- bottleneck ----------------
    mcq("In network design, what is a 'bottleneck' layer?",
        ["A layer much narrower than the layers on either side of it",
         "A layer much wider than the layers on either side of it",
         "The layer that takes the longest time to run on a GPU",
         "The last layer, which turns the features into the predictions"], 0,
        "Think of the shape of a bottle: where is the neck compared with the body?",
        "A bottleneck squeezes many features into a few and is followed by a layer that expands them again. "
        "It is used to cut the number of weights (and, in autoencoders, to force a compact summary). It is a "
        "statement about width, not about speed.",
        topic="bottleneck", level=1,
        analogy="Like a narrow bridge between two wide highways: it is cheap to build, but everything crossing "
                "must fit through its few lanes.",
        diagram="""
 wide        narrow        wide
 o o o o                  o o o o
 o o o o  ->   o o    ->  o o o o
 o o o o                  o o o o
  (12)         (2)         (12)
        squeeze     expand
"""),
    fill("Connecting 10 units straight to 10 units takes 10 x 10 = 100 weights. Going through a middle layer of "
         "2 units instead (10 -> 2 -> 10) takes ____ weights in total (ignore biases).", "40",
         "There are now two small weight matrices. Price each one and add.",
         "Squeeze: 10 x 2 = 20. Expand: 2 x 10 = 20. Total 40, against 100 for the direct connection.",
         topic="bottleneck", level=1),
    out("import torch.nn as nn\n"
        "n = lambda m: sum(p.numel() for p in m.parameters())\n"
        "full = nn.Linear(512, 512, bias=False)\n"
        "squeeze = nn.Sequential(nn.Linear(512, 64, bias=False),\n"
        "                        nn.Linear(64, 512, bias=False))\n"
        "print(n(full), n(squeeze))",
        ["262144 65536", "262144 32768", "262656 66112", "1024 1152"], 0,
        "Price each bias-free matrix as inputs x outputs. The squeezed version has two of them.",
        "Direct: 512 x 512 = 262144. Bottleneck: 512 x 64 + 64 x 512 = 65536, four times fewer. 32768 counts only "
        "the squeeze half; '262656 66112' adds biases that bias=False removed; '1024 1152' adds the layer sizes.",
        topic="bottleneck", level=2,
        diagram="""
 full:     512 ----------------> 512
 squeeze:  512 ----> 64 ----> 512
"""),
    fill("Two layers of width 600 are joined through a middle layer of width r, costing 2 x 600 x r weights "
         "instead of 600 x 600. The middle layer saves weights only when r is smaller than ____.", "300",
         "Set 2 x 600 x r equal to 600 x 600 and solve for r.",
         "2 x 600 x r < 600 x 600 gives r < 300, half the width. At exactly 300 the two designs cost the same, "
         "and a wider 'bottleneck' costs more than the direct connection.",
         topic="bottleneck", level=2),
    tf("When a wide layer feeds a narrow bottleneck and no skip connection goes around it, everything that later "
       "layers learn about the input has to be carried by the bottleneck's few numbers.", True,
       "Trace the routes from the wide layer to the layers after the bottleneck.",
       "True. The bottleneck is the only route, so its width limits how much information "
       "gets through. That is the trade: fewer weights in exchange for a tighter channel.",
       topic="bottleneck", level=2),
    out("def conv(c_in, c_out, k):            # weights of a k x k convolution, no bias\n"
        "    return c_in * c_out * k * k\n\n"
        "wide = conv(128, 128, 3)             # a 3x3 layer at full width\n"
        "narrow = conv(32, 32, 3)             # the same 3x3 layer after a 4x squeeze\n"
        "ends = conv(128, 32, 1) + conv(32, 128, 1)   # 1x1 squeeze and 1x1 expand\n"
        "print(wide // narrow, narrow + ends)",
        ["16 17408", "4 17408", "16 9216", "4 13312"], 0,
        "The squeeze cuts the channels going in AND the channels coming out of the 3x3 layer.",
        "The 3x3 layer costs c_in x c_out x 9, so 4 times fewer channels on both sides makes it 4 x 4 = 16 times "
        "cheaper: 147456 against 9216. The whole block is 9216 + 4096 + 4096 = 17408, about 8 times fewer than "
        "the plain layer. '4' treats the cost as growing in step with the width; 9216 leaves out the two 1x1 layers.",
        topic="bottleneck", level=3,
        diagram="""
 128 ch --[1x1]--> 32 ch --[3x3]--> 32 ch --[1x1]--> 128 ch
          squeeze          work             expand
"""),
    mcq("In a convolutional bottleneck block (1x1 squeeze, 3x3, 1x1 expand), why is the 3x3 layer the one placed "
        "on the squeezed channels?",
        ["Its cost per channel pair is 9 times that of a 1x1 layer",
         "A 3x3 layer cannot accept more than 64 input channels",
         "A 1x1 layer cannot change the number of channels itself",
         "Its output must be narrow for the skip addition to work"], 0,
        "Compare the weights in one 3x3 kernel with one 1x1 kernel, for the same channel counts.",
        "A 3x3 layer costs 9 weights (and 9 multiply-adds per position) for every input-output channel pair; a "
        "1x1 costs 1. So the expensive layer is run where the channel counts are small, and the cheap 1x1 "
        "layers handle the wide ends. 1x1 layers exist precisely to change channel counts.",
        topic="bottleneck", level=3),
    out("import torch, torch.nn as nn\n"
        "torch.manual_seed(0)\n"
        "down = nn.Linear(6, 2, bias=False)     # squeeze 6 -> 2\n"
        "up = nn.Linear(2, 6, bias=False)       # expand 2 -> 6\n"
        "w = up.weight @ down.weight            # the one matrix the pair equals\n"
        "# rank: how many independent directions the outputs of w can cover\n"
        "print(tuple(w.shape), torch.linalg.matrix_rank(w).item())",
        ["(6, 6) 2", "(6, 6) 6", "(2, 2) 2", "(6, 6) 4"], 0,
        "The pair maps 6 numbers to 6 numbers, but every output is built from only 2 middle numbers.",
        "up.weight is 6x2 and down.weight is 2x6, so their product is 6x6. Its rank cannot exceed the narrowest "
        "layer, 2: all six outputs are mixtures of just two numbers, whatever the random weights are. With no "
        "activation in between, a bottleneck is a low-rank version of the full matrix, cheaper but able to "
        "express less. A freely chosen 6x6 matrix would have rank 6.",
        topic="bottleneck", level=4),
    mcq("A block squeezes 256 features to 16, applies ReLU to those 16, then expands back to 256. Some designs "
        "avoid this and apply the ReLU only in the wide 256-feature space. What is the argument for doing so?",
        ["ReLU zeroes some of only 16 values, and no spare ones remain",
         "ReLU costs far more compute on 16 values than it does on 256",
         "ReLU makes the squeeze layer's weights impossible to update",
         "ReLU on only 16 values turns the whole block into one linear map"], 0,
        "ReLU sets negative values to 0. How much spare room is there in 16 numbers compared with 256?",
        "After the squeeze, all the information sits in 16 numbers, and ReLU wipes out every negative one. With "
        "so few dimensions there are no spare ones to carry what was lost. In a wide space the same information "
        "is spread over many values, so much more of it survives. This is a design argument backed by "
        "experiments, not a proof: it is why 'inverted' blocks expand first, apply the non-linearity wide, and "
        "keep the narrow layer linear.",
        topic="bottleneck", level=4),
    # ---------------- inductive-bias ----------------
    mcq("An MLP (fully connected network) connects every input to every unit in its first layer. How does it "
        "treat its inputs?",
        ["As separate numbers with no idea of neighbours or order",
         "As a grid in which nearby values are processed together",
         "As a sequence that is read one step after another",
         "As nodes that are linked to each other by edges"], 0,
        "If every input is wired to every unit in the same way, does input 3 know it sits next to input 4?",
        "A fully connected layer gives every input its own weight to every unit and has no notion of which "
        "inputs are close together or come first. Grids are the assumption of a CNN, sequences of an RNN and "
        "nodes with edges of a graph network.",
        topic="inductive-bias", level=1),
    mcq("Your data is a table of customers with 20 unrelated columns (age, income, city code, number of orders, "
        "...). If you use a neural network, which family is the natural first choice: fully connected (MLP), "
        "convolutional (CNN), recurrent (RNN) or graph (GNN)?",
        ["An MLP", "A CNN", "An RNN", "A GNN"], 0,
        "Do neighbouring columns have a special relation? Is there an order to read them in?",
        "The columns have no spatial neighbours, no order and no links between rows, so the assumptions of CNNs, "
        "RNNs and graph networks do not fit. An MLP, which assumes nothing about how inputs relate, is the "
        "matching neural family (tree models are also strong on such tables).",
        topic="inductive-bias", level=1),
    fill("A network that reads a sequence one step at a time, carrying a hidden state (a memory) from each step "
         "to the next, is called a ____ neural network.", "recurrent",
         "The same cell is applied again and again, step after step.",
         "A recurrent neural network (RNN) applies the same cell at every step and passes its hidden state "
         "forward. Its built-in assumption is that order matters, and its memory favours recent steps.",
         topic="inductive-bias", level=1,
         analogy="Like reading a book page by page while keeping a running summary in your head: the last pages "
                 "are fresh, the first ones have faded."),
    out("import torch.nn as nn\n"
        "n = lambda m: sum(p.numel() for p in m.parameters())\n"
        "conv = nn.Conv2d(1, 8, 3)             # 8 filters of 3x3, reused everywhere\n"
        "small = nn.Linear(28 * 28, 8)         # 8 units on a 28x28 image\n"
        "large = nn.Linear(56 * 56, 8)         # 8 units on a 56x56 image\n"
        "print(n(conv), n(small), n(large))",
        ["80 6280 25096", "72 6272 25088", "80 6280 12560", "80 6280 6280"], 0,
        "Which of the three layers has a weight for every pixel, and which reuses one small filter?",
        "The convolution has 8 filters of 3 x 3 x 1 weights plus 8 biases = 80, whatever the image size, because "
        "one filter is reused at every position. The linear layers need a weight per pixel per unit: "
        "784 x 8 + 8 = 6280, and four times the pixels gives 3136 x 8 + 8 = 25096.",
        topic="inductive-bias", level=2),
    mcq("You want to predict a property of a molecule from its atoms and the bonds between them. Renumbering the "
        "atoms must not change the answer. Which family builds in exactly this assumption?",
        ["A graph neural network", "A recurrent network", "A convolutional network", "A fully connected network"], 0,
        "The data is a set of things plus the links between them.",
        "A graph network passes messages along edges and combines them in a way that ignores how the nodes are "
        "numbered. An RNN would depend on the order the atoms are listed in, a CNN needs a regular grid, and an "
        "MLP would treat each numbering as a different input.",
        topic="inductive-bias", level=2,
        diagram="""
   H        H            atoms = nodes
    \\      /             bonds = edges
     C == C
    /      \\            any numbering of the
   H        H            atoms is the same molecule
"""),
    tf("A model that only averages its token vectors gives the same output for 'dog bites man' and 'man bites "
       "dog'.", True,
       "Does the mean of three numbers depend on the order you add them in?",
       "True. An average ignores order, so a model built only on it has no way to tell the two sentences apart. "
       "Order has to come from the architecture (an RNN reads in order) or be added to the input (position "
       "information in a transformer).",
       topic="inductive-bias", level=2),
    out("import torch, torch.nn as nn\n"
        "rnn = nn.RNN(input_size=4, hidden_size=8, batch_first=True)\n"
        "n = sum(p.numel() for p in rnn.parameters())\n"
        "short, _ = rnn(torch.zeros(1, 5, 4))      # 5 steps\n"
        "long, _ = rnn(torch.zeros(1, 500, 4))     # 500 steps\n"
        "print(n, tuple(short.shape), tuple(long.shape))",
        ["112 (1, 5, 8) (1, 500, 8)", "112 (1, 8) (1, 8)", "96 (1, 5, 8) (1, 500, 8)", "104 (1, 5, 8) (1, 500, 8)"], 0,
        "The same cell is reused at every step. PyTorch's RNN keeps two bias vectors of the hidden size.",
        "Weights: 4 x 8 (input to hidden) + 8 x 8 (hidden to hidden) + two biases of 8 = 112. The count does not "
        "depend on the sequence length, because one cell is shared across all steps: that sharing is the RNN's "
        "inductive bias. The first output holds one 8-number state per step.",
        topic="inductive-bias", level=3),
    mcq("Every image in a dataset has its pixels rearranged by the same fixed random shuffle. An MLP and a CNN "
        "are each trained again on the shuffled images. What should you expect?",
        ["MLP: about the same. CNN: clearly worse",
         "MLP: clearly worse. CNN: about the same",
         "Both models: about the same as before",
         "Both models: clearly worse than before"], 0,
        "Which of the two models relies on neighbouring pixels belonging together?",
        "An MLP has a separate weight for every pixel and no idea of position, so a fixed shuffle just renames "
        "its inputs. A CNN's small filters assume that nearby pixels form patterns; after shuffling, neighbours "
        "are unrelated and that assumption works against it.",
        topic="inductive-bias", level=3),
    out("def final_state(inputs):\n"
        "    h = 0.0                        # the memory\n"
        "    for x in inputs:\n"
        "        h = 0.5 * h + 0.5 * x      # keep half the memory, mix in the new input\n"
        "    return h\n\n"
        "early = final_state([1.0, 0.0, 0.0, 0.0])   # the signal comes first\n"
        "late = final_state([0.0, 0.0, 0.0, 1.0])    # the same signal comes last\n"
        "print(early, late)",
        ["0.0625 0.5", "0.5 0.5", "0.125 0.5", "0.5 0.0625"], 0,
        "After the first step the memory holds 0.5 of the early signal. What does each later step do to it?",
        "The early signal enters as 0.5 and is halved by each of the 3 later steps: 0.0625. The late signal is "
        "mixed in at the last step and is still 0.5. This toy update is a recurrent network in miniature: a real "
        "RNN learns its update, but every step still re-mixes the one state, so early inputs fade unless the "
        "network learns to protect them (a bias towards recent steps). A transformer can attend to any position directly.",
        topic="inductive-bias", level=3,
        diagram="""
 RNN:          t1 -> t2 -> t3 -> ... -> t2000 -> output
               t1 has to pass through every later step

 transformer:  t1 --------------------------> output
               every token is one step away
"""),
    mcq("A teammate runs a 1-D CNN across the 40 columns of a customer table (age, pin code, plan, last recharge, "
        "...). It scores worse than a plain MLP with a similar parameter count. What is the most likely reason?",
        ["Column order is arbitrary, so 'neighbouring columns' means nothing",
         "A 1-D CNN cannot be trained with fewer than a few hundred columns",
         "Convolutions only work when the input values are pixel intensities",
         "The MLP shares its weights across columns, which a CNN cannot do"], 0,
        "What does a small filter sliding over columns assume about columns 7, 8 and 9?",
        "A convolution assumes that adjacent inputs form local patterns and that the same pattern is meaningful "
        "at every position. Table columns can be listed in any order, so both assumptions are false here and the "
        "bias becomes a handicap. It is the CNN, not the MLP, that shares weights.",
        topic="inductive-bias", level=3),
    mcq("You must train from scratch, with no pretrained weights, on 2,000 labelled X-ray images. Which choice "
        "is best supported, and why?",
        ["A small CNN: its built-in image assumptions stand in for data",
         "A vision transformer: fewer assumptions suit a small dataset",
         "An MLP on raw pixels: it has no assumptions that could be wrong",
         "An RNN over pixel rows: order is what matters most in an image"], 0,
        "With little data, where can knowledge about images come from, if not from examples?",
        "Locality and 'a pattern means the same anywhere' are true of X-rays, and a CNN gets them for free. A "
        "transformer or an MLP would have to learn them from only 2,000 images and would tend to overfit. Weak "
        "assumptions pay off when data or pretraining is plentiful, which this scenario rules out.",
        topic="inductive-bias", level=4,
        analogy="Like giving a new joiner a checklist written by experienced staff: they need far fewer "
                "examples than someone who must work out the rules by trial and error."),
    # ---------------- embeddings ----------------
    mcq("A model takes a city name as input, one of 300 cities. An embedding layer handles it. What is an "
        "embedding layer?",
        ["A table with one learned row of numbers per city",
         "A fixed table of each city's latitude and longitude",
         "A layer that sorts the cities into alphabetical order",
         "A function that hashes each city name to one integer"], 0,
        "It is something you index into, and its contents change during training.",
        "An embedding is a lookup table: city number i selects row i, a short vector of numbers. The rows start "
        "random and are trained like any other weights, so cities that behave alike end up with similar rows.",
        topic="embeddings", level=1,
        analogy="Like an array of records indexed by ID: `table[42]` returns the record for item 42, except "
                "that here the records are learned.",
        diagram="""
 index   row (learned numbers)
   0     [ 0.2, -1.1,  0.5]
   1     [ 0.9,  0.3, -0.4]
   2     [-0.7,  0.8,  0.1]   <- input 2 returns this row
  ...
"""),
    fill("`nn.Embedding(50, 8)` is a table with 50 rows of 8 numbers each. It holds ____ trainable numbers "
         "in total.", "400",
         "Every row holds the same count of numbers.",
         "50 x 8 = 400. An embedding has no bias: its only parameters are the table itself.",
         topic="embeddings", level=1),
    out("import torch, torch.nn as nn\n"
        "emb = nn.Embedding(10, 4)                    # 10 categories, 4 numbers each\n"
        "ids = torch.tensor([[1, 5, 5], [2, 0, 7]])   # 2 examples, 3 IDs in each\n"
        "print(tuple(emb(ids).shape))",
        ["(2, 3, 4)", "(2, 3, 10)", "(6, 4)", "(2, 4)"], 0,
        "Each index is swapped for one row of the table. Does the layout of the indices change?",
        "Every index becomes its row of 4 numbers and the (2, 3) layout of the indices is kept, so the result is "
        "(2, 3, 4): the embedding adds one new last dimension. The repeated 5 simply returns the same row twice. "
        "(2, 3, 10) would be one-hot vectors, and (6, 4) flattens the two examples together.",
        topic="embeddings", level=1),
    out("import torch, torch.nn as nn\n"
        "emb = nn.Embedding(5, 3)\n"
        "try:\n"
        "    v = emb(torch.tensor([5]))\n"
        "    print(tuple(v.shape))\n"
        "except Exception as e:\n"
        "    print(type(e).__name__)",
        ["IndexError", "(1, 3)", "KeyError", "(0, 3)"], 0,
        "A table of 5 rows has which valid row numbers?",
        "Five rows are numbered 0 to 4, so index 5 is outside the table and PyTorch raises IndexError. In a real "
        "system this is what an unseen category does if IDs are simply numbered as they arrive.",
        topic="embeddings", level=2),
    out("vocab = {\"<unk>\": 0, \"mumbai\": 1, \"delhi\": 2}     # built from training data\n"
        "cities = [\"delhi\", \"pune\", \"mumbai\", \"kochi\"]      # seen at serving time\n"
        "ids = [vocab.get(c, vocab[\"<unk>\"]) for c in cities]\n"
        "print(ids)",
        ["[2, 0, 1, 0]", "[2, 3, 1, 4]", "KeyError", "[2, 1]"], 0,
        "`dict.get(key, default)` returns the default when the key is missing.",
        "delhi and mumbai are in the vocabulary (2 and 1). pune and kochi are not, so `.get` returns the index "
        "of the reserved '<unk>' (unknown) row, 0. Every unseen city shares that one row, and the lookup can "
        "never go outside the table.",
        topic="embeddings", level=2),
    tf("Two product IDs that are close as numbers, such as 1041 and 1042, start training with similar embedding "
       "rows.", False,
       "The ID is only used to pick a row. How were the rows filled in at the start?",
       "False. Each row is initialised independently at random, so the numeric distance between two IDs means "
       "nothing to the table. Rows become similar only if training finds that the two products behave alike.",
       topic="embeddings", level=2),
    mcq("A 'day of week' column has 7 possible values. Which embedding dimension is a sensible choice for it?",
        ["About 3 numbers", "About 64 numbers", "About 512 numbers", "About 7,000 numbers"], 0,
        "The dimension should grow with the number of categories, but much more slowly.",
        "Seven categories can already be told apart perfectly by 7 numbers (one-hot), so anything larger adds "
        "weights without adding information. A few dimensions is enough to place 7 days. Large dimensions are "
        "for columns with thousands or millions of categories, and even there the dimension grows far more "
        "slowly than the category count.",
        topic="embeddings", level=2),
    tf("Looking up row i of an embedding table gives the same vector as multiplying a one-hot vector for "
       "category i by that table.", True,
       "A one-hot vector is all zeros except a single 1. What does it pick out of a matrix?",
       "True. A one-hot row vector times a matrix returns exactly row i, because every other row is multiplied "
       "by 0. An embedding is that product done as a lookup, so the huge one-hot vector is never built.",
       topic="embeddings", level=3,
       diagram="""
 one-hot for i = 2        table          result
 [0, 0, 1, 0]       x    [row 0]    =    row 2
                         [row 1]
                         [row 2]
                         [row 3]
""",
       code="import torch, torch.nn as nn, torch.nn.functional as F\n"
            "torch.manual_seed(0)\n"
            "emb = nn.Embedding(6, 3)\n"
            "one_hot = F.one_hot(torch.tensor([4]), 6).float()\n"
            "same = torch.equal(one_hot @ emb.weight, emb(torch.tensor([4])))"),
    out("import torch, torch.nn as nn\n"
        "emb = nn.Embedding(4, 2, padding_idx=0)     # row 0 is reserved for padding\n"
        "out = emb(torch.tensor([0, 0, 3]))          # two pads and one real ID\n"
        "out.sum().backward()\n"
        "print(emb.weight.grad.sum(dim=1).tolist())  # gradient total per row",
        ["[0.0, 0.0, 0.0, 2.0]", "[4.0, 0.0, 0.0, 2.0]", "[2.0, 0.0, 0.0, 1.0]", "[0.0, 0.0, 0.0, 1.0]"], 0,
        "Only rows that were looked up can receive gradient, and one row is marked as padding.",
        "Row 3 was used once and each of its 2 numbers gets gradient 1, total 2. Rows 1 and 2 were never looked "
        "up. Row 0 was looked up twice, but `padding_idx=0` blocks its gradient, so padding positions never "
        "train the table. Without it, row 0 would show 4.0.",
        topic="embeddings", level=3),
    mcq("A shopping app gets new product IDs every day, between retrains. Which design keeps the model serving "
        "sensible predictions for a product it has never seen?",
        ["Send every unseen ID to a reserved, trained 'unknown' row",
         "Append a fresh random row to the table for each new ID",
         "Send every unseen ID to the last product's existing row",
         "Feed the raw ID number to the model as a numeric input"], 0,
        "Which option gives the model a vector it was actually trained to work with?",
        "A reserved 'unknown' row that was used during training (for rare IDs) gives an average, sensible "
        "vector for anything new. A fresh random row is noise the later layers have never seen, another "
        "product's row claims the new item is that product, and a raw ID number invents order and size.",
        topic="embeddings", level=3),
    mcq("A model reserves row 0 of its embedding table for unknown IDs, but every ID in the training set was "
        "known, so row 0 was never looked up. What happens at serving time for an unseen ID, and what is the fix?",
        ["Row 0 was never trained; map rare training IDs to row 0",
         "Row 0 is all zeros by default; nothing needs to be changed",
         "Row 0 is the average of all rows; nothing needs to be changed",
         "Row 0 raises an IndexError; make the table one row larger"], 0,
        "A row only changes when it is looked up during training. What does an unused row contain?",
        "A row that is never looked up gets a gradient of zero from the data, so it keeps its random starting "
        "values exactly (with weight decay switched on it only shrinks towards zero). Either way it has learned "
        "nothing, and the rest of the network has never learned to read it. The usual fix is to send rare "
        "training IDs (or a random few per cent of IDs) to row 0 during training, so that row learns what "
        "'unknown' looks like.",
        topic="embeddings", level=4,
        analogy="Like an 'Other' option on a form that nobody ticked during testing: the code behind it has "
                "never been exercised, so nobody knows what it does."),
    # ---------------- heads ----------------
    mcq("A network predicts two things about a house photo: its price and its type (flat, villa, plot). Most "
        "layers are shared, and two small parts sit at the end. What is each small end part called?",
        ["A head", "A trunk", "A kernel", "A skip"], 0,
        "The shared body has a name, and so does each task-specific part on top of it.",
        "The shared layers are the trunk (or backbone); each small task-specific part at the end is a head. "
        "The trunk turns the photo into features, and each head turns those features into one kind of answer.",
        topic="heads", level=1,
        analogy="Like one kitchen with two serving counters: the cooking is done once, and each counter plates "
                "the food for its own customers.",
        diagram="""
                      +--> [price head] --> one number
 photo --> [ trunk ] -+
                      +--> [type head]  --> 3 class scores
"""),
    tf("In a network with one trunk and two heads, the trunk must be run twice on each input, once for each "
       "head.", False,
       "Both heads read the same features. How many times do those features need computing?",
       "False. The trunk runs once and both heads read its output. That shared work is the saving: two answers "
       "for little more than the cost of one model.",
       topic="heads", level=1),
    out("import torch, torch.nn as nn\n"
        "trunk = nn.Linear(20, 64)\n"
        "price_head, type_head = nn.Linear(64, 1), nn.Linear(64, 5)\n"
        "h = torch.relu(trunk(torch.zeros(8, 20)))     # shared features\n"
        "print(tuple(price_head(h).shape), tuple(type_head(h).shape))",
        ["(8, 1) (8, 5)", "(8, 64) (8, 64)", "(8, 6) (8, 6)", "(1, 8) (5, 8)"], 0,
        "Both heads receive the same (8, 64) features. Each one maps 64 to its own output size.",
        "The trunk gives 64 features for each of the 8 examples. The price head maps them to 1 number and the "
        "type head to 5 class scores, so the shapes are (8, 1) and (8, 5). The batch size stays first.",
        topic="heads", level=2),
    mcq("A trunk has 20,000 parameters and each task head has 500. For three tasks, how many parameters does one "
        "shared trunk with three heads save compared with three separate models?",
        ["40,000", "61,500", "21,500", "60,000"], 0,
        "Work out both totals, then subtract.",
        "Separate: 3 x (20,000 + 500) = 61,500. Shared: 20,000 + 3 x 500 = 21,500. The saving is 40,000, the "
        "two extra trunks. 61,500 and 21,500 are the two totals; 60,000 is three trunks.",
        topic="heads", level=2),
    fill("A two-head model is trained on one number, the weighted sum of its task losses: "
         "total = w1 x loss1 + w2 x loss2. With w1 = 2, loss1 = 3, w2 = 10 and loss2 = 0.5, the total is ____.", "11",
         "Multiply each loss by its own weight first, then add.",
         "2 x 3 + 10 x 0.5 = 6 + 5 = 11. Each task loss is multiplied by its weight and the results are added, so "
         "the weights set how strongly each task pulls on the shared trunk: here the small loss2 counts almost "
         "as much as loss1.",
         topic="heads", level=2),
    out("reg_loss, cls_loss = 400.0, 0.5       # price error and class error\n"
        "total = reg_loss + cls_loss\n"
        "print(round(reg_loss / total * 100, 1))     # % of the loss from price\n"
        "w = 0.001\n"
        "weighted = w * reg_loss\n"
        "print(round(weighted / (weighted + cls_loss) * 100, 1))",
        ["99.9\n44.4", "99.9\n80.0", "99.9\n0.1", "0.1\n44.4"], 0,
        "First share: 400 out of 400.5. Then the price term becomes 0.001 x 400.",
        "Unweighted, price supplies 400 / 400.5 = 99.9% of the loss, so the trunk is trained almost only for "
        "price. With weight 0.001 the price term is 0.4, and 0.4 / 0.9 = 44.4%: the two tasks now have a "
        "similar say. 80.0 divides 0.4 by 0.5 instead of by the new total.",
        topic="heads", level=3,
        analogy="Like two people talking to you at once while one of them shouts: you only hear the loud one "
                "until that volume is turned down."),
    out("import torch\n"
        "w = torch.tensor(1.0, requires_grad=True)   # one shared trunk weight\n"
        "h = w * 2.0                                 # trunk output\n"
        "loss_a = 3.0 * h                            # head A's loss\n"
        "loss_b = 10.0 * h                           # head B's loss\n"
        "(loss_a + loss_b).backward()\n"
        "print(w.grad.item())",
        ["26.0", "13.0", "6.0", "60.0"], 0,
        "The shared weight feeds both losses. Work out what each loss adds to its gradient.",
        "total = 13 x h = 26 x w, so the gradient on the shared weight is 26: 6 from head A and 20 from head B "
        "added together. A shared trunk receives the sum of every head's gradient, and here head B supplies "
        "most of it. 13.0 forgets the trunk's factor of 2.",
        topic="heads", level=3,
        diagram="""
              +--> head A:  loss_a = 3 x h
 w --> h -----+
              +--> head B:  loss_b = 10 x h
"""),
    mcq("A yes/no task is given a head with one output, and this code fails with 'Target 1 is out of bounds'. "
        "Which change makes the head and the loss agree?",
        ["Give the head 2 outputs, or keep 1 and use BCEWithLogitsLoss",
         "Add a sigmoid after the head and keep the CrossEntropyLoss",
         "Change the labels to -1 and 0 and keep the CrossEntropyLoss",
         "Give the head 4 outputs, one for each example in the batch"], 0,
        "CrossEntropyLoss treats each output column as one class. How many classes does it see here?",
        "CrossEntropyLoss expects one logit per class, so a single output means 'one class' and label 1 does not "
        "exist. Either give the head 2 logits for cross-entropy, or keep 1 logit and use the binary loss "
        "BCEWithLogitsLoss with float labels of the same shape. A sigmoid does not add a class.",
        topic="heads", level=3,
        code="import torch, torch.nn as nn\n"
             "head = nn.Linear(16, 1)                 # one output for yes/no\n"
             "labels = torch.tensor([0, 1, 1, 0])\n"
             "try:\n"
             "    nn.CrossEntropyLoss()(head(torch.zeros(4, 16)), labels)\n"
             "except IndexError as e:\n"
             "    print(e)                            # Target 1 is out of bounds."),
    mcq("A model predicts click (yes/no) from a shared trunk. A second head for 'delivery time' is added, and "
        "click accuracy drops even after the loss weights are tuned. Which change targets the likely cause?",
        ["Share fewer layers, so each task has private layers",
         "Share more layers, so the two heads become smaller",
         "Raise the learning rate of the shared trunk layers",
         "Remove the loss weights and add the raw losses"], 0,
        "If two tasks want different features from the same layers, what must give?",
        "When tasks need different features, their gradients pull the shared weights in conflicting directions "
        "and one task pays for the other (negative transfer). Giving each task some private layers before its "
        "head lets the trunk keep only what is truly common. Sharing more, or a larger step, deepens the conflict.",
        topic="heads", level=4,
        diagram="""
 before:  x -> [shared][shared][shared] -+-> click head
                                         +-> time head

 after:   x -> [shared] -+-> [own][own] -> click head
                         +-> [own][own] -> time head
"""),
    mcq("A two-head model's regression target is changed from rupees to thousands of rupees (every target "
        "divided by 1,000) and the model is retrained. Its mean squared error term becomes about how many times "
        "smaller, so that the old loss weights no longer balance the tasks?",
        ["1,000,000 times", "1,000 times", "31.6 times", "2,000,000 times"], 0,
        "Squared error squares the difference. What happens to a squared number when the number shrinks 1,000 times?",
        "Errors shrink 1,000 times with the unit, and squaring them shrinks the loss 1,000 x 1,000 = 1,000,000 "
        "times. The regression task now pulls on the trunk a million times more weakly than before, so loss "
        "weights must be re-tuned whenever a target's scale changes. 1,000 forgets the square; 31.6 takes a root.",
        topic="heads", level=4),
    # ---------------- cost-arith ----------------
    fill("Each float32 number takes 4 bytes. A model with 25 million float32 parameters therefore has a weight "
         "file of about ____ MB (1 MB = 1 million bytes).", "100",
         "Multiply the number of parameters by the bytes each one takes.",
         "25,000,000 x 4 bytes = 100,000,000 bytes = 100 MB. Parameters times bytes per number is the first "
         "estimate to make for any design.",
         topic="cost-arith", level=1),
    out("batch, features = 32, 1000\n"
        "numbers = batch * features        # one layer's output for one batch\n"
        "print(numbers * 4, \"bytes\")       # float32: 4 bytes per number",
        ["128000 bytes", "32000 bytes", "4000 bytes", "1032 bytes"], 0,
        "One output number per feature per example, and 4 bytes per number.",
        "The layer outputs 32 x 1000 = 32,000 numbers for the batch, and each takes 4 bytes: 128,000 bytes. "
        "These outputs are called activations. Unlike weights, their memory grows with the batch size. "
        "32000 forgets the 4 bytes; 4000 forgets the batch.",
        topic="cost-arith", level=1),
    mcq("A model description says a network needs '4 billion FLOPs' for one image. What is being counted?",
        ["The arithmetic operations in one forward pass",
         "The trainable parameters stored inside the model",
         "The bytes of memory used during training",
         "The images processed in one second on a GPU"], 0,
        "The unit measures work that is done, not things that are stored.",
        "FLOPs count the multiplications and additions needed to push one input through the network. It is a "
        "measure of compute that does not depend on the hardware, and it is a different number from the "
        "parameter count or the memory use.",
        topic="cost-arith", level=1,
        analogy="Like counting the steps in a recipe instead of timing the cook: the count is the same in every "
                "kitchen, even though a faster cook finishes sooner."),
    fill("A fully connected layer with 20 inputs and 30 outputs multiplies every input by one weight for every "
         "output. For one example that is ____ multiplications.", "600",
         "One multiplication per weight in the layer's weight matrix.",
         "20 x 30 = 600 multiplications (plus about as many additions). For a fully connected layer the compute "
         "per example is about the same number as its weight count.",
         topic="cost-arith", level=2),
    tf("Doubling the batch size doubles the memory taken by the model's parameters.", False,
       "Does the model get more weights when you show it more examples at once?",
       "False. The parameters are stored once, whatever the batch size. What doubles is the activation memory: "
       "each layer's output has one row per example.",
       topic="cost-arith", level=2),
    out("params = 16 * 8 * 3 * 3 + 16          # a 3x3 conv layer, 8 -> 16 channels\n"
        "acts = 10 * 16 * 100 * 100            # its output for a batch of 10 images\n"
        "print(params, acts, acts // params)",
        ["1168 1600000 1369", "1152 1600000 1388", "1168 160000 136", "1168 800000 684"], 0,
        "The weights are counted once. The output has 16 channels at every pixel of every image.",
        "The layer has only 1,168 parameters, but its output for one batch is 10 x 16 x 100 x 100 = 1.6 million "
        "numbers: over 1,300 times more. In convolutional models on large images, activations, not weights, "
        "fill the memory. 1152 forgets the 16 biases, 160000 forgets the batch of 10, and 800000 uses the 8 "
        "input channels where the output has 16.",
        topic="cost-arith", level=3,
        diagram="""
 weights:      16 filters x (8 x 3 x 3) + 16
               stored once, whatever the batch

 activations:  10 images x 16 channels x 100 x 100
               one value per channel, per pixel, per image
"""),
    out("batch, width, layers = 256, 4096, 24\n"
        "per_layer = batch * width * 4            # bytes of one layer's output\n"
        "training = layers * per_layer            # every output kept for backward\n"
        "inference = per_layer                    # old outputs can be freed\n"
        "print(training / 2**20, inference / 2**20)",
        ["96.0 4.0", "24.0 1.0", "96.0 96.0", "4.0 4.0"], 0,
        "256 x 4096 x 4 bytes is exactly 4 x 2**20 bytes.",
        "One layer's output is 256 x 4096 x 4 = 4,194,304 bytes = 4 MiB. Training keeps all 24 outputs because "
        "the backward pass needs them: 96 MiB. Inference can drop each output once the next layer has used it, "
        "so only the newest output or two are live, a few MiB. (Training also stores gradients and optimiser "
        "state, which grow with the weights, not with the batch.) '24.0 1.0' forgets the 4 bytes per number.",
        topic="cost-arith", level=3,
        diagram="""
 forward:    x -> [L1] -> a1 -> [L2] -> a2 -> [L3] -> loss

 training:   a1 and a2 are held until backward has run
 predicting: a1 can be freed as soon as L2 has used it
"""),
    out("conv_params = 3 * 3 * 64 * 64            # a 3x3 conv, 64 -> 64 channels\n"
        "conv_madds = conv_params * 56 * 56       # used at every position of a 56x56 map\n"
        "fc_params = 4096 * 1000                  # a fully connected layer\n"
        "fc_madds = fc_params                     # each weight used once\n"
        "print(conv_params < fc_params, conv_madds > fc_madds)",
        ["True True", "True False", "False True", "False False"], 0,
        "How many times is each convolution weight used on one 56x56 map? And each fully connected weight?",
        "The convolution has 36,864 weights against 4,096,000, so it is about 100 times smaller. But every "
        "weight is applied at all 56 x 56 = 3,136 positions: about 116 million multiply-adds against 4 million. "
        "Parameter count and compute are different budgets; weight sharing makes a layer small in one and "
        "expensive in the other.",
        topic="cost-arith", level=4),
    mcq("A CNN with only 5 million parameters (20 MB of weights) runs out of GPU memory when trained on "
        "1024 x 1024 images. Which design change cuts the memory the most?",
        ["Downsample in the first layers, so feature maps are smaller",
         "Add a bottleneck before the classifier to cut its weights",
         "Store the 5 million weights as 16-bit floats instead of 32-bit",
         "Replace the final fully connected layer with a smaller one"], 0,
        "20 MB of weights cannot fill a GPU. What else is stored, and what sets its size?",
        "The memory is going to activations: every layer's feature map at full 1024 x 1024 resolution, for "
        "every image in the batch. Halving the height and width early (a stride or pooling) cuts every later "
        "feature map 4 times. The other three options only trim the 20 MB of weights.",
        topic="cost-arith", level=4),
    # ---------------- reading-debug ----------------
    out("import torch, torch.nn as nn\n"
        "net = nn.Sequential(nn.Linear(12, 6), nn.ReLU(), nn.Linear(6, 3))\n"
        "x = torch.zeros(5, 12)\n"
        "for layer in net:\n"
        "    x = layer(x)\n"
        "    print(tuple(x.shape))",
        ["(5, 6)\n(5, 6)\n(5, 3)", "(5, 6)\n(5, 3)", "(12, 6)\n(12, 6)\n(6, 3)", "(5, 12)\n(5, 6)\n(5, 3)"], 0,
        "The loop visits three layers, and the ReLU is one of them. Does a ReLU change the shape?",
        "The batch of 5 stays first. Linear(12, 6) gives (5, 6), ReLU keeps (5, 6), and Linear(6, 3) gives "
        "(5, 3). Printing the shape after every layer is the quickest way to read an architecture you did not write.",
        topic="reading-debug", level=1),
    mcq("A model you just wrote stops with a shape error somewhere inside its forward pass. What is the most "
        "useful first step?",
        ["Print the shape after each layer for one small batch",
         "Train for more epochs so that the shapes settle down",
         "Lower the learning rate and run the same code again",
         "Add more layers until the error message goes away"], 0,
        "A shape error has nothing to do with training. Where do the shapes stop matching your plan?",
        "Shapes are fixed by the architecture, not learned. Pushing one small batch through and printing the "
        "shape after every layer shows the first place where reality differs from what you intended, and "
        "that is the layer to fix.",
        topic="reading-debug", level=1,
        analogy="Like adding a log line between the stages of a data pipeline: the first stage whose output "
                "looks wrong is where the bug lives."),
    out("import torch, torch.nn as nn\n"
        "net = nn.Sequential(nn.Linear(10, 32), nn.ReLU(),\n"
        "                    nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 2))\n"
        "x = torch.zeros(4, 10)\n"
        "for i, layer in enumerate(net):\n"
        "    try:\n"
        "        x = layer(x)\n"
        "    except RuntimeError:\n"
        "        print(\"breaks at layer\", i)\n"
        "        break",
        ["breaks at layer 2", "breaks at layer 1", "breaks at layer 3", "breaks at layer 4"], 0,
        "Number the five entries from 0 and track the feature count leaving each one.",
        "Layer 0 gives 32 features and layer 1 (ReLU) keeps 32. Layer 2 was built for 64 input features, so it "
        "fails on 32. Counting only the Linear layers gives the wrong index 1: the ReLU is entry 1 of the "
        "Sequential.",
        topic="reading-debug", level=2),
    fill("A linear layer fails with 'mat1 and mat2 shapes cannot be multiplied (16x128 and 256x10)'. The first "
         "pair is the input (16 rows, 128 features). The layer was built to accept ____ input features.", "256",
         "The second pair describes the layer's weight, not the data. One of its numbers must match the input's features.",
         "The message shows the input, 16 x 128, and the layer's weight laid out as 256 x 10: it was built as "
         "Linear(256, 10). The input has 128 features, so either the layer or the layer before it is wrong.",
         topic="reading-debug", level=2),
    tf("If a model's forward pass finishes without an error, its layers must be wired the way the author "
       "intended.", False,
       "Can two tensors of different shapes ever be added without an error?",
       "False. Broadcasting can quietly stretch a size-1 dimension, a reshape can mix examples together, and a "
       "layer can be defined but never called. All of these run without complaint, so shapes and outputs still "
       "need checking by hand.",
       topic="reading-debug", level=2),
    out("import torch\n"
        "x = torch.zeros(4, 8, 2, 2)      # 4 images: 8 channels of 2x2\n"
        "flat = x.view(-1, 16)            # author assumed 16 features per image\n"
        "print(tuple(flat.shape))",
        ["(8, 16)", "(4, 16)", "(4, 32)", "RuntimeError"], 0,
        "How many numbers does one image hold? Then what must the -1 become to use up all of them?",
        "Each image holds 8 x 2 x 2 = 32 numbers, 128 in total. view(-1, 16) spreads 128 numbers over rows of "
        "16, giving 8 rows: every image has been cut in two and the 'batch' is now 8. No error is raised. "
        "Writing x.view(x.shape[0], -1), or checking that the batch size is unchanged, catches this.",
        topic="reading-debug", level=3),
    mcq("You call print(model) on a PyTorch model to understand its architecture. What does the printout NOT "
        "tell you?",
        ["How forward() connects the layers", "Which layer types the model contains",
         "The input and output size of each layer", "The names given to the layers"], 0,
        "The printout is built from the layers stored on the module. Where is the wiring written?",
        "print(model) lists the registered layers with their names and sizes, in the order they were defined. "
        "The wiring lives in forward(): skip connections, a layer used twice or a layer never used are all "
        "invisible in the printout. To see them, read forward() or trace a batch through it.",
        topic="reading-debug", level=3),
    out("import torch, torch.nn as nn\n"
        "class Net(nn.Module):\n"
        "    def __init__(self):\n"
        "        super().__init__()\n"
        "        self.a, self.b = nn.Linear(4, 4), nn.Linear(4, 1)\n"
        "        self.skip = nn.Linear(4, 4)\n"
        "    def forward(self, x):\n"
        "        return self.b(torch.relu(self.a(x)))\n"
        "net = Net()\n"
        "net(torch.ones(2, 4)).sum().backward()\n"
        "print([n for n, p in net.named_parameters() if p.grad is None])",
        ["['skip.weight', 'skip.bias']", "[]", "['a.weight', 'a.bias', 'b.weight', 'b.bias']", "['skip.weight']"], 0,
        "Which of the three layers does forward() never call?",
        "`skip` is created in __init__ but forward() never uses it, so the loss does not depend on it and its "
        "parameters get no gradient: .grad stays None. Listing parameters without a gradient after one backward "
        "pass is a quick way to find a layer that was defined but left out of the wiring.",
        topic="reading-debug", level=4),
    mcq("A new architecture drives the loss on one fixed batch of 16 examples to almost zero. Which fault could "
        "still be present after this check has passed?",
        ["Every label is attached to the wrong example",
         "The optimiser was given none of the model's weights",
         "The loss is computed on detached model outputs",
         "The learning rate has been set to zero"], 0,
        "Ask of each fault: with it in place, could the loss on these 16 examples still fall to zero?",
        "A network with enough capacity can memorise 16 fixed input-label pairs even when the labels are wrong, "
        "so mixed-up labels pass the check. The other three faults stop learning altogether: no weight is "
        "updated, or no gradient reaches the weights. Overfitting one batch proves the plumbing (output, loss, "
        "gradients, capacity). It says nothing about whether the data is right or whether the model will do "
        "well on new examples, which needs held-out data.",
        topic="reading-debug", level=4,
        analogy="Like a smoke test after a deployment: it shows that the service starts and answers one "
                "request, not that it will cope with real traffic."),
]
