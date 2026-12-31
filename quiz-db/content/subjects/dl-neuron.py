from helpers import mcq, tf, out, fill, lesson

SUBJECT = "dl-neuron"

TOPICS = [
    ("neuron", "The neuron: weights, bias, weighted sum, perceptron"),
    ("activations", "Activation functions"),
    ("softmax", "Softmax"),
    ("nonlinearity", "Why non-linearity, universal approximation"),
    ("act-gradients", "Vanishing gradients and dying ReLU"),
    ("layers-mlp", "Layers, the MLP and shapes through nn.Linear"),
    ("param-count", "Counting parameters"),
    ("output-layer", "Output layer per task"),
    ("init", "Weight initialisation"),
    ("backprop-neuron", "Backprop through a neuron and nn.Linear"),
    ("nn-module", "Building networks with nn.Module"),
    ("gated-acts", "Modern activations: SiLU, softplus, ELU, GLU/SwiGLU"),
]

LESSONS = {
    "neuron": lesson(
        "Every neural network, small or huge, is built from one tiny unit: the neuron. "
        "Once you can compute one neuron by hand, the rest is the same step repeated.",
        ["A neuron multiplies each input by its own weight, adds the results, adds a bias, and passes "
         "the total through an activation function: `y = f(w . x + b)`.",
         "A weight says how much one input matters: a large weight pushes the output a lot, a weight "
         "near 0 nearly ignores that input, and a negative weight pushes the other way.",
         "The bias is a constant that is added, not multiplied, so it shifts the total up or down "
         "even when every input is 0.",
         "The sum `w1*x1 + ... + wn*xn` is the dot product of the weight vector and the input vector, "
         "which is why networks are mostly matrix maths.",
         "A perceptron is a neuron with a step activation (1 if the total is above a threshold, else "
         "0); it can only split classes with a straight line."],
        example="""
x = [1.0, 3.0]            # two inputs
w = [2.0, -1.0]           # one weight per input
b = 0.5                   # bias
z = x[0]*w[0] + x[1]*w[1] + b
print(z)                  # -0.5
print(1 if z > 0 else 0)  # 0  (step activation)
""",
        trap="One perceptron cannot learn XOR (1 when exactly one of two inputs is 1). No single "
             "straight line separates those points, so a hidden layer is needed."),
    "activations": lesson(
        "An activation function decides what a neuron sends on after its weighted sum. Knowing the "
        "shape and range of the common ones tells you which to put where.",
        ["Sigmoid squeezes any number into (0, 1) and gives 0.5 at input 0, so it suits a yes/no "
         "probability at the output.",
         "Tanh squeezes into (-1, 1) and gives 0 at input 0, so its outputs are centred on zero.",
         "ReLU is `max(0, x)`: negatives become 0 and positives pass unchanged. It is cheap and is the "
         "usual choice for hidden layers in MLPs and CNNs.",
         "Leaky ReLU keeps a small slope for negatives (for example `0.1 * x`) instead of a flat 0.",
         "GELU is a smooth curve close to ReLU that dips slightly below 0 for small negative inputs; "
         "it is the usual choice inside transformer blocks such as BERT and GPT."],
        example="""
import torch
import torch.nn.functional as F
x = torch.tensor([-2.0, 0.0, 2.0])
r = lambda t: [round(v, 3) for v in t.tolist()]
print(r(torch.sigmoid(x)))    # [0.119, 0.5, 0.881]
print(r(torch.tanh(x)))       # [-0.964, 0.0, 0.964]
print(r(torch.relu(x)))       # [0.0, 0.0, 2.0]
print(r(F.leaky_relu(x, 0.1)))  # [-0.2, 0.0, 2.0]
""",
        trap="Sigmoid is not centred on zero. Its outputs are always positive and sit around 0.5; "
             "tanh is the zero-centred one."),
    "softmax": lesson(
        "A classifier ends with one raw score per class. Softmax turns those scores into "
        "probabilities you can read and compare.",
        ["The raw scores a model gives before softmax or sigmoid are called logits; they can be any "
         "real number, including negative.",
         "Softmax raises e to each score and divides by the total, so every output is positive and "
         "all outputs add up to 1.",
         "Softmax keeps the order of the scores: the class with the biggest logit gets the biggest "
         "probability, so `argmax` is the same before and after.",
         "Adding the same constant to every logit does not change the softmax; only the gaps between "
         "scores matter.",
         "For a batch of shape (batch, classes), apply it over the class axis, `dim=1` or `dim=-1`, "
         "so each row sums to 1."],
        example="""
import torch
z = torch.tensor([2.0, 0.0, 0.0])     # logits
p = torch.softmax(z, dim=0)
print([round(v, 3) for v in p.tolist()])
# [0.787, 0.107, 0.107]
print(round(p.sum().item(), 4))       # 1.0
p2 = torch.softmax(z + 10, dim=0)     # shift all scores
print(torch.allclose(p, p2))          # True
""",
        trap="Softmax outputs are not independent: they compete and must sum to 1. If one photo can "
             "carry several tags at once, use one sigmoid per tag instead."),
    "nonlinearity": lesson(
        "Activations are what make depth worth having. Without them, a 100-layer network is no "
        "more powerful than a single layer.",
        ["A linear layer only multiplies and adds: `W x + b`. Feeding one into another gives "
         "`W2 (W1 x + b1) + b2`, which is again of the form `W x + b`.",
         "So any stack of linear layers with nothing between them equals one linear layer, and it can "
         "only draw straight decision boundaries.",
         "A non-linear activation between layers, such as ReLU, breaks this collapse and lets the "
         "network bend its boundary to fit curved patterns.",
         "The universal approximation theorem says one hidden layer with enough units can "
         "approximate any continuous function on a bounded region.",
         "That theorem only says such weights exist; it does not say how many units are needed or "
         "that training will find them."],
        example="""
f = lambda x: 2 * x + 1      # "layer 1"
g = lambda x: 3 * x - 4      # "layer 2"
# g(f(x)) = 3*(2x + 1) - 4 = 6x - 1, still a line
print(g(f(5)), 6 * 5 - 1)    # 29 29
relu = lambda x: max(0, x)
h = lambda x: g(relu(f(x)))  # now there is a bend
print(h(-2), h(-1), h(0), h(1))  # -4 -4 -1 5
""",
        trap="Adding more `nn.Linear` layers without activations does not make a stronger model. "
             "The whole stack is still one linear function."),
    "act-gradients": lesson(
        "A network learns from gradients that flow backwards through every activation. If an "
        "activation passes back almost nothing, the layers before it stop learning.",
        ["The gradient of an activation is the slope of its curve at the current input; a flat part "
         "of the curve means a slope near 0.",
         "Sigmoid is nearly flat for large positive or negative inputs (it saturates), so its gradient "
         "there is tiny. Its largest slope is only 0.25, at input 0.",
         "Backprop multiplies these slopes layer by layer, so many small numbers multiply to "
         "almost nothing in the early layers: the vanishing gradient problem.",
         "ReLU has slope 1 for positive inputs, which avoids this, but slope 0 for negative inputs.",
         "A ReLU unit whose input is negative for every example outputs 0 and gets zero gradient, so "
         "it cannot recover: a dead ReLU. Leaky ReLU and GELU keep a non-zero slope there."],
        example="""
import torch
x = torch.tensor([0.0, 4.0, -4.0], requires_grad=True)
torch.sigmoid(x).sum().backward()
print([round(g, 3) for g in x.grad.tolist()])
# [0.25, 0.018, 0.018]   flat tails, tiny slope
print(0.25 ** 10)   # 9.5367431640625e-07 (10 layers)
x = torch.tensor([-3.0, 2.0], requires_grad=True)
torch.relu(x).sum().backward()
print(x.grad.tolist())   # [0.0, 1.0]
""",
        trap="A ReLU unit that outputs 0 for some inputs is working normally. It is dead only if it "
             "outputs 0 for every example, because then no gradient ever reaches its weights."),
    "layers-mlp": lesson(
        "Neurons are used in groups called layers. Reading the shapes that go in and come out of "
        "`nn.Linear` is the skill that fixes most beginner errors.",
        ["A layer is many neurons side by side that all read the same inputs; `nn.Linear(6, 2)` holds "
         "2 neurons that each read 6 inputs.",
         "It is called fully connected because every input feeds every neuron in the layer.",
         "An MLP (multi-layer perceptron) is a stack of such layers with a non-linear activation "
         "between them; the layers between input and output are called hidden layers.",
         "`nn.Linear(in, out)` changes only the last dimension: a batch of shape (5, 6) comes out as "
         "(5, 2), and a single vector of shape (6,) comes out as (2,).",
         "In a stack, each layer's `in` must equal the previous layer's `out`; the final shape is "
         "(batch, last `out`)."],
        example="""
import torch
import torch.nn as nn
layer = nn.Linear(6, 2)     # 6 inputs -> 2 neurons
x = torch.zeros(5, 6)       # batch of 5 examples
print(tuple(layer(x).shape))       # (5, 2)
print(tuple(layer.weight.shape))   # (2, 6)
print(tuple(layer.bias.shape))     # (2,)
""",
        trap="`nn.Linear(in, out).weight` has shape (out, in), not (in, out): one row of weights per "
             "neuron. The layer computes `x @ W.T + b`."),
    "param-count": lesson(
        "The parameter count tells you how big a model is and how much memory it needs. You can "
        "work it out by hand for any stack of linear layers.",
        ["Parameters are the numbers a model learns during training: its weights and its biases.",
         "A linear layer has one weight for every input-neuron pair and one bias per neuron, so "
         "`nn.Linear(in, out)` has `in * out + out` parameters.",
         "With `bias=False` the biases are dropped and only `in * out` remain.",
         "For a whole network, add up the layers; activations such as ReLU have no parameters.",
         "In PyTorch, `sum(p.numel() for p in model.parameters())` gives the total, where `numel()` "
         "is the number of elements in one tensor."],
        example="""
import torch.nn as nn
net = nn.Sequential(nn.Linear(6, 4), nn.ReLU(),
                    nn.Linear(4, 2))
for name, p in net.named_parameters():
    print(name, p.numel())
# 0.weight 24
# 0.bias 4
# 2.weight 8
# 2.bias 2
print(sum(p.numel() for p in net.parameters()))  # 38
""",
        trap="Counting only `in * out` forgets the biases. Each neuron has one, so a layer with "
             "bias adds `out` more parameters."),
    "output-layer": lesson(
        "The hidden layers can look the same for many tasks. The output layer and the loss are "
        "what you change to match the kind of answer you want.",
        ["Regression (predicting a number, such as a price in rupees) uses one output unit with no "
         "activation, trained with mean squared error (MSE).",
         "Binary classification (yes or no) uses one output, a logit; sigmoid turns it into a "
         "probability and the loss is binary cross-entropy (BCE).",
         "Multi-class classification (exactly one of K classes) uses K logits with softmax and "
         "cross-entropy.",
         "Multi-label classification (any subset of K tags may be true) uses K logits with one "
         "sigmoid per tag, because the tags do not compete.",
         "PyTorch's `nn.CrossEntropyLoss` and `nn.BCEWithLogitsLoss` apply the softmax or sigmoid "
         "themselves, so the model should hand them raw logits."],
        example="""
Task                    Output layer         Loss
price of a flat         1 unit, no activation  MSE
fraud / not fraud       1 logit + sigmoid      BCE
which of 10 digits      10 logits + softmax    CE
tags on a photo (any)   K logits + K sigmoids  BCE
""",
        lang="text",
        trap="A ReLU on a regression output is not harmless: the model can then never predict a "
             "negative value, and a unit stuck at 0 gets no gradient."),
    "init": lesson(
        "Training has to start from some set of weights. A poor starting point can stop a network "
        "from learning at all, so the starting values are chosen with care.",
        ["Weights start as small random numbers; training then adjusts them step by step.",
         "If every weight in a layer starts with the same value, such as 0, every neuron in that layer "
         "computes the same output and receives the same gradient, so they stay copies of each other.",
         "Random starting values break this symmetry, so each neuron can learn a different feature.",
         "The scale matters too: weights that are too large make signals blow up through the layers, "
         "and weights that are too small make them fade away.",
         "Xavier (Glorot) initialisation suits tanh and sigmoid; He (Kaiming) initialisation, with "
         "variance `2 / fan_in`, suits ReLU. Biases can safely start at 0."],
        example="""
import torch
import torch.nn as nn
net = nn.Sequential(nn.Linear(2, 3), nn.Tanh(),
                    nn.Linear(3, 1))
for p in net.parameters():
    nn.init.constant_(p, 0.5)   # same value everywhere
net(torch.tensor([[1.0, 2.0]])).sum().backward()
g = net[0].weight.grad.tolist()
print([[round(v, 3) for v in row] for row in g])
# [[0.035, 0.071], [0.035, 0.071], [0.035, 0.071]]
# three neurons, identical gradients: really one neuron
""",
        trap="Starting all weights at zero is not a safe default. The neurons in a layer stay "
             "identical, so a layer of 128 units behaves like one unit."),
    "backprop-neuron": lesson(
        "Backpropagation is how a network finds out which way to nudge each weight. For a single "
        "neuron you can do it by hand in three lines.",
        ["Backprop computes the gradient of the loss for every weight and bias: how much the loss "
         "would change if that one number changed a little.",
         "It works backwards from the loss using the chain rule: multiply the local slopes of each "
         "step along the path.",
         "For `z = w*x + b`, the gradient for the weight is `dL/dz * x` and the gradient for the bias "
         "is `dL/dz`.",
         "Gradient descent then updates `w = w - lr * dL/dw`, so a positive gradient makes the weight "
         "smaller and a negative one makes it larger.",
         "Training changes only weights and biases; the number of layers, their sizes and the "
         "activations are fixed by you."],
        example="""
import torch
x = torch.tensor(3.0)
w = torch.tensor(2.0, requires_grad=True)
b = torch.tensor(0.0, requires_grad=True)
z = w * x + b            # 6.0
loss = (z - 4.0) ** 2    # 4.0
loss.backward()
# dL/dz = 2*(6 - 4) = 4, dL/dw = 4*x, dL/db = 4
print(w.grad.item(), b.grad.item())   # 12.0 4.0
""",
        trap="The weight's gradient includes the input `x`, the bias's does not. Forgetting the "
             "`* x` makes `dL/dw` look equal to `dL/db`, which is only true when x is 1."),
    "nn-module": lesson(
        "`nn.Module` is the base class for every PyTorch model. Its small set of rules is how "
        "PyTorch finds your layers, trains them and saves them.",
        ["Create the layers in `__init__` and write the computation from input to output in "
         "`forward`.",
         "Call `super().__init__()` first in `__init__`; without it, assigning a layer raises an "
         "error.",
         "Run the model by calling it, `model(x)`, which calls `forward` for you (and any hooks).",
         "A layer assigned to `self` is registered: its weights show up in `model.parameters()` under "
         "names like `fc1.weight`. In `nn.Sequential` the names are positions, such as `0.weight`.",
         "`nn.ReLU()` and `F.relu` compute the same thing: the first is a module you can place in "
         "`nn.Sequential`, the second is a plain function you call inside `forward`."],
        example="""
import torch, torch.nn as nn
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc1 = nn.Linear(4, 8)
        self.fc2 = nn.Linear(8, 1)
    def forward(self, x):
        return self.fc2(torch.relu(self.fc1(x)))
model = Net()
print(tuple(model(torch.zeros(5, 4)).shape))  # (5, 1)
print([n for n, _ in model.named_parameters()])
# ['fc1.weight', 'fc1.bias', 'fc2.weight', 'fc2.bias']
""",
        trap="Layers kept in a plain Python list, `self.layers = [...]`, are not registered: they do "
             "not train and do not move to the GPU. Use `nn.ModuleList`."),
    "gated-acts": lesson(
        "Newer models often replace ReLU with smoother relatives. Knowing a few names and shapes "
        "lets you read the code of a modern language model.",
        ["Softplus, `log(1 + e^x)`, is a smooth version of ReLU: close to 0 for large negatives, "
         "close to x for large positives, and always above 0.",
         "SiLU, also called swish, is `x * sigmoid(x)`. It is 0 at 0, close to x for large positives "
         "and slightly negative for negative inputs.",
         "SiLU is not monotonic: it dips to about -0.28 near x = -1.28 and then climbs back towards 0 "
         "as x gets more negative.",
         "ELU equals x for positives and `alpha * (e^x - 1)` for negatives, so it levels off at "
         "`-alpha` instead of 0.",
         "A gated unit multiplies one branch by a squashed second branch: GLU gives "
         "`a * sigmoid(b)`, and SwiGLU, used in LLaMA-style models, gives `W2(SiLU(W1 x) * W3 x)`."],
        example="""
import torch
import torch.nn.functional as F
x = torch.tensor([-5.0, -1.0, 0.0, 2.0])
r = lambda t: [round(v, 3) for v in t.tolist()]
print(r(F.relu(x)))      # [0.0, 0.0, 0.0, 2.0]
print(r(F.softplus(x)))  # [0.007, 0.313, 0.693, 2.127]
print(r(F.silu(x)))      # [-0.033, -0.269, 0.0, 1.762]
print(r(F.elu(x)))       # [-0.993, -0.632, 0.0, 2.0]
""",
        trap="Softplus is not exactly ReLU. At x = 0 it gives log(2), about 0.693, not 0, and it "
             "has no sharp corner there."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ neuron
    mcq("In a neuron, what is a 'weight'?",
        ["How much one input counts towards the output",
         "How many inputs the neuron is connected to",
         "How much the neuron adds when all inputs are 0",
         "How far the prediction is from the target"], 0,
        "Each input has one. What does the neuron do with the pair?",
        "Every input x_i is multiplied by its own weight w_i. A big weight means that input pushes the output a lot; a weight near 0 means it is mostly ignored.",
        analogy="Like the weighting of exams in a final grade: the final exam might count 3x, a quiz 1x.",
        topic="neuron", level=1),
    mcq("What does the bias b do in y = f(w1*x1 + w2*x2 + b)?",
        ["Shifts the weighted sum up or down by a constant",
         "Scales every input up or down by a constant",
         "Limits the output to a fixed range, like 0 to 1",
         "Removes the inputs that are unfair to one group"], 0,
        "What is the neuron's sum when every input is 0?",
        "The bias is a constant added to the weighted sum. It moves the point where the neuron 'switches on', independent of the inputs. It lets the neuron fire even when all inputs are 0.",
        topic="neuron", level=1),
    out("x = [1.0, 2.0]\nw = [0.5, -1.0]\nb = 2.0\nz = x[0]*w[0] + x[1]*w[1] + b\nprint(z)",
        ["0.5", "2.5", "-1.5", "4.5"], 0,
        "Multiply pairs, add them up, then add b.",
        "1*0.5 + 2*(-1.0) + 2.0 = 0.5 - 2.0 + 2.0 = 0.5.",
        question="One neuron's weighted sum (before activation). What does it print?",
        diagram="""
 x1=1 --(w1= 0.5)--\\
                    (+ b=2) --> z
 x2=2 --(w2=-1.0)--/
""",
        topic="neuron", level=1),
    out("import torch\nx = torch.tensor([1.0, 2.0, 3.0])\nw = torch.tensor([0.1, 0.2, 0.3])\nb = 0.4\nprint(round((torch.dot(w, x) + b).item(), 4))",
        ["1.8", "1.4", "0.6", "6.4"], 0,
        "torch.dot multiplies element-wise then sums.",
        "w . x = 0.1 + 0.4 + 0.9 = 1.4; plus b = 0.4 gives 1.8. The weighted sum IS a dot product.",
        topic="neuron", level=2),
    fill("The weighted sum w1*x1 + w2*x2 + ... + wn*xn is the ____ product of the weight vector and the input vector.",
         "dot",
         "Same operation as np.dot / torch.dot.",
         "Sum of element-wise products = dot product. That is why neural nets are mostly matrix multiplications.",
         topic="neuron", level=1),
    mcq("A perceptron is a neuron with which activation?",
        ["A step function: 1 above a threshold, else 0",
         "A sigmoid: a smooth value between 0 and 1",
         "A ReLU: the sum itself if positive, else 0",
         "An identity: the weighted sum, unchanged"], 0,
        "Its output is a decision, not a score.",
        "Rosenblatt's perceptron outputs a hard 0/1 via a step function. It draws one straight line (hyperplane) between two classes.",
        topic="neuron", level=2),
    tf("A single perceptron can learn the XOR function (output 1 when exactly one of two inputs is 1).",
       False,
       "Try drawing ONE straight line that separates the XOR points.",
       "XOR is not linearly separable: (0,1) and (1,0) are on one side, (0,0) and (1,1) on the other, and no single line splits them. You need a hidden layer.",
       diagram="""
 x2
 1 |  1     0
   |
 0 |  0     1
   +------------ x1
      0     1     (no single line separates 1s from 0s)
""",
       topic="neuron", level=2),
    mcq("A 2-input neuron has NO bias (b = 0). What does this force about its decision boundary w1*x1 + w2*x2 = 0?",
        ["It must pass through the origin (0, 0)",
         "It must run parallel to the x1 axis",
         "It must run parallel to the x2 axis",
         "It must have a slope of exactly 1"], 0,
        "Which point satisfies the equation whatever the weights are?",
        "With b = 0, the point (0, 0) always gives a sum of 0, so it is always on the boundary. The bias is what lets the boundary shift away from the origin.",
        topic="neuron", level=3),
    out("import torch\nx = torch.tensor([2.0, -1.0])\nw = torch.tensor([1.0, 3.0])\nb = 0.5\nz = torch.dot(w, x) + b\nstep = (z > 0).int().item()\nprint(round(z.item(), 4), step)",
        ["-0.5 0", "-0.5 1", "5.5 1", "0.5 1"], 0,
        "Compute z first, then ask: is it above 0?",
        "z = 2*1 + (-1)*3 + 0.5 = -0.5. The step function outputs 1 only if z > 0, so the perceptron says 0.",
        question="A perceptron's sum and step output. What does it print?",
        topic="neuron", level=3),
    mcq("A perceptron with a step activation and logistic regression both compute w . x + b. What is the key practical difference for training?",
        ["Sigmoid is smooth and gives a useful gradient; a step is flat almost everywhere",
         "Sigmoid is steep and gives a huge gradient; a step gives a small, constant one",
         "Sigmoid draws a curved boundary, which fits more data; a step draws a straight one",
         "Sigmoid needs no bias, which saves a parameter; a step can't work without one"], 0,
        "What is the slope of a staircase step?",
        "Both draw a linear boundary. The step function is flat everywhere except at the jump, so backprop gets zero gradient; sigmoid is smooth and gives a probability plus a usable gradient.",
        topic="neuron", level=4),

    # ------------------------------------------------------------- activations
    mcq("What range of outputs does tanh produce?",
        ["-1 to 1", "0 to 1", "0 to infinity", "Any real number"], 0,
        "It's like sigmoid, stretched and shifted.",
        "tanh squashes any input into (-1, 1) and is centred on 0. Sigmoid gives (0, 1).",
        topic="activations", level=1),
    out("import torch\nx = torch.tensor([-2.0, 0.0, 3.0])\nprint(torch.relu(x).tolist())",
        ["[0.0, 0.0, 3.0]", "[-2.0, 0.0, 3.0]", "[2.0, 0.0, 3.0]", "[0.0, 0.0, 0.0]"], 0,
        "ReLU(x) = max(0, x).",
        "Negatives become 0, zero stays 0, positives pass through unchanged.",
        topic="activations", level=1),
    out("import torch\nprint(round(torch.sigmoid(torch.tensor(0.0)).item(), 4))",
        ["0.5", "0.0", "1.0", "0.25"], 0,
        "1 / (1 + e^0).",
        "e^0 = 1, so sigmoid(0) = 1 / (1 + 1) = 0.5: exactly 'undecided'.",
        topic="activations", level=1),
    tf("Sigmoid outputs are centred around 0, just like tanh.",
       False,
       "What is sigmoid(0)? Can sigmoid ever be negative?",
       "Sigmoid is centred at 0.5 and its outputs are always positive. tanh is the zero-centred one, which is why it was preferred over sigmoid for hidden layers.",
       topic="activations", level=1),
    mcq("Which activation is the usual default for hidden layers in a plain MLP or CNN today?",
        ["ReLU",
         "Tanh",
         "Sigmoid",
         "Softmax"], 0,
        "Cheap, simple, and does not saturate for positive inputs.",
        "ReLU is fast (a max) and passes gradient 1 for positive inputs. Tanh and sigmoid saturate on both sides; sigmoid is mostly kept for binary outputs, softmax for multi-class outputs.",
        topic="activations", level=1),
    out("import torch\nimport torch.nn as nn\nact = nn.LeakyReLU(negative_slope=0.1)\nprint(act(torch.tensor([-5.0, 2.0])).tolist())",
        ["[-0.5, 2.0]", "[0.0, 2.0]", "[-5.0, 2.0]", "[0.5, 2.0]"], 0,
        "Negatives are multiplied by the slope instead of zeroed.",
        "Leaky ReLU: x if x > 0 else 0.1 * x. So -5 -> -0.5, 2 -> 2.",
        topic="activations", level=2),
    out("import torch\nx = torch.tensor([1.0, 2.0])\nprint([round(v, 4) for v in torch.tanh(x).tolist()])",
        ["[0.7616, 0.964]", "[0.7311, 0.8808]", "[1.0, 2.0]", "[0.4621, 0.7616]"], 0,
        "tanh grows towards 1 but never reaches it.",
        "tanh(1) = 0.7616, tanh(2) = 0.9640 (Python prints 0.964). [0.7311, 0.8808] would be sigmoid.",
        topic="activations", level=2),
    mcq("Match the activation to its typical place: GELU is mostly used...",
        ["Inside transformer feed-forward blocks",
         "On the output of binary classifiers",
         "On the output of regression models",
         "Inside the gates of LSTM cells"], 0,
        "Think of the models you'll fine-tune as an AI engineer.",
        "GELU is a standard activation in transformer MLP blocks (BERT, GPT). Sigmoid is for binary outputs and LSTM gates; regression outputs use no activation.",
        topic="activations", level=2),
    out("import torch\nx = torch.tensor(2.0, requires_grad=True)\ns = torch.sigmoid(x)\ns.backward()\nprint(round(s.item(), 4), round(x.grad.item(), 4))",
        ["0.8808 0.105", "0.8808 0.8808", "0.8808 0.25", "0.105 0.8808"], 0,
        "The sigmoid derivative is s * (1 - s).",
        "s = sigmoid(2) = 0.8808; derivative = 0.8808 * 0.1192 = 0.1050 (prints 0.105).",
        topic="activations", level=3),
    mcq("What is the largest value the derivative of sigmoid can ever take?",
        ["0.25",
         "0.50",
         "1.00",
         "2.00"], 0,
        "Write the derivative as s(1 - s).",
        "sigmoid'(x) = s(1 - s), which is largest at x = 0, where s = 0.5: that's 0.25. So every sigmoid layer's activation shrinks the gradient by at least 4x.",
        diagram="""
 sigmoid'(x)
 0.25 |      _-^-_
      |    _/     \\_
 0    |__--         --__
      +-------0--------- x
""",
        topic="activations", level=3),
    tf("tanh's derivative is 1 at x = 0, so near zero it passes gradients through without shrinking them, unlike sigmoid.",
       True,
       "tanh'(x) = 1 - tanh(x)^2.",
       "tanh(0) = 0 so tanh'(0) = 1. Sigmoid's peak derivative is only 0.25. Both still saturate (derivative near 0) for large |x|.",
       topic="activations", level=3),
    out("import torch\nx = torch.tensor(0.0, requires_grad=True)\ntorch.relu(x).backward()\nprint(x.grad.item())",
        ["0.0", "1.0", "0.5", "RuntimeError"], 0,
        "ReLU has a kink at 0; the library must pick a value.",
        "Mathematically the derivative at 0 is undefined. PyTorch uses 0 there. In practice an input of exactly 0.0 is rare, so it doesn't matter much.",
        topic="activations", level=4),
    out("import torch\nimport torch.nn.functional as F\nx = torch.tensor([-0.75, 0.0, 1.0])\nprint([round(v, 4) for v in F.gelu(x).tolist()])",
        ["[-0.17, 0.0, 0.8413]", "[0.0, 0.0, 1.0]", "[-0.75, 0.0, 1.0]", "[-0.0075, 0.0, 1.0]"], 0,
        "GELU(x) = x * P(Z <= x) for a standard normal Z.",
        "GELU(1) = 1 * 0.8413. GELU(-0.75) = -0.75 * 0.2266 = -0.17: unlike ReLU, GELU dips slightly below zero for small negative inputs, then returns to 0.",
        topic="activations", level=4),
    out("import torch\nx = torch.tensor([0.3, -1.2, 2.0])\nlhs = torch.tanh(x)\nrhs = 2 * torch.sigmoid(2 * x) - 1\nprint(torch.allclose(lhs, rhs))",
        ["True", "False", "RuntimeError", "tensor(True)"], 0,
        "tanh and sigmoid are the same S-curve, rescaled.",
        "tanh(x) = 2*sigmoid(2x) - 1 is an exact identity. torch.allclose returns a plain Python bool, so it prints True, not tensor(True).",
        topic="activations", level=4),

    # ----------------------------------------------------------------- softmax
    mcq("What does softmax do to a vector of raw scores like [2.0, 1.0, 0.1]?",
        ["Turns them into positive numbers that add up to 1",
         "Turns the biggest into 1 and all the others into 0",
         "Turns them into numbers between -1 and 1",
         "Turns them into numbers with mean 0 and spread 1"], 0,
        "What does a classifier need its scores to become?",
        "softmax(z)_i = e^(z_i) / sum_j e^(z_j). All outputs are in (0, 1) and sum to 1; order is preserved. 'Biggest to 1, rest 0' is argmax / one-hot, not softmax.",
        topic="softmax", level=1),
    out("import torch\nz = torch.tensor([1.0, 2.0, 3.0])\np = torch.softmax(z, dim=0)\nprint([round(v, 4) for v in p.tolist()])",
        ["[0.09, 0.2447, 0.6652]", "[0.1667, 0.3333, 0.5]", "[0.3333, 0.3333, 0.3333]", "[0.0, 0.0, 1.0]"], 0,
        "Exponentials grow fast; the gap gets amplified.",
        "e^1 : e^2 : e^3 = 2.72 : 7.39 : 20.09, divided by their sum 30.19. [0.1667, 0.3333, 0.5] would be plain normalising (z / sum z), which softmax is not.",
        topic="softmax", level=2),
    out("import torch\nz = torch.tensor([0.5, 3.0, -1.0])\nprint(torch.argmax(z).item(), torch.argmax(torch.softmax(z, dim=0)).item())",
        ["1 1", "1 0", "0 1", "2 2"], 0,
        "Does softmax ever change which entry is largest?",
        "Softmax is monotonic: the largest logit always gets the largest probability. That's why at inference you can take argmax of logits and skip softmax.",
        topic="softmax", level=2),
    tf("Adding the same constant (say +100) to every logit changes the softmax probabilities.",
       False,
       "e^(z+c) = e^z * e^c, and e^c appears top and bottom.",
       "softmax(z + c) = softmax(z): the e^c factor cancels. Only the differences between logits matter.",
       topic="softmax", level=3),
    out("import torch\nz = torch.tensor([1.0, 2.0])\nfor T in (1.0, 0.5):\n    p = torch.softmax(z / T, dim=0)\n    print(round(p[1].item(), 4))",
        ["0.7311\n0.8808", "0.7311\n0.6225", "0.8808\n0.7311", "0.5\n0.5"], 0,
        "Dividing by a temperature below 1 makes the gap between logits bigger.",
        "T = 1: softmax([1, 2])[1] = 0.7311. T = 0.5 doubles the logits to [2, 4]: 0.8808. Lower temperature = sharper, more confident distribution (this is the LLM 'temperature' knob).",
        topic="softmax", level=3),
    mcq("A model must tag a photo with ALL labels that apply (cat, dog, outdoor, ...). Why is a single softmax over the labels a poor choice?",
        ["The outputs must sum to 1, so two labels can't both be near 1",
         "The outputs are computed separately, so labels ignore each other",
         "The outputs are rounded to 0 or 1, so the confidence is lost",
         "The outputs can be negative, so no threshold can be set on them"], 0,
        "Try to write down good softmax outputs for a cat and a dog outdoors.",
        "Softmax outputs are one shared distribution. Multi-label needs an independent sigmoid per label (BCEWithLogitsLoss) so each label gets its own yes/no probability.",
        topic="softmax", level=3),
    out("import numpy as np\nz = np.array([1000.0, 1001.0])\nwith np.errstate(over='ignore', invalid='ignore'):\n    naive = np.exp(z) / np.exp(z).sum()\nstable = np.exp(z - z.max()) / np.exp(z - z.max()).sum()\nprint(naive, stable.round(4))",
        ["[nan nan] [0.2689 0.7311]", "[0.2689 0.7311] [0.2689 0.7311]", "[inf inf] [0.2689 0.7311]", "[0. 1.] [0.2689 0.7311]"], 0,
        "What is e^1000 in float64? And inf / inf?",
        "e^1000 overflows to inf, and inf / inf = nan. Subtracting the max first (allowed, because softmax is shift-invariant) keeps every exponent <= 0, so nothing overflows.",
        topic="softmax", level=4),
    out("import torch\nz = torch.tensor(1.3)\np2 = torch.softmax(torch.stack([z, torch.tensor(0.0)]), dim=0)[0]\nprint(round(p2.item(), 4), round(torch.sigmoid(z).item(), 4))",
        ["0.7858 0.7858", "0.7858 0.5", "0.5 0.7858", "0.6225 0.7858"], 0,
        "Write out e^z / (e^z + e^0) and divide top and bottom by e^z.",
        "A 2-class softmax over [z, 0] is e^z / (e^z + 1) = 1 / (1 + e^-z) = sigmoid(z). Binary classification with one logit + sigmoid is the 2-class softmax in disguise.",
        topic="softmax", level=4),

    # ----------------------------------------------------------- nonlinearity
    tf("If you stack 10 nn.Linear layers with no activation functions between them, the whole network can still only represent a linear function.",
       True,
       "A straight line of a straight line is...?",
       "W2(W1 x + b1) + b2 = (W2 W1) x + (W2 b1 + b2): one matrix and one bias. Depth without non-linearity buys nothing.",
       analogy="Like composing ten functions that each just do 'multiply then add': the result is still one 'multiply then add'.",
       topic="nonlinearity", level=1),
    mcq("What is the main job of a non-linear activation function in a hidden layer?",
        ["To let the network model curved patterns",
         "To keep the weights small during training",
         "To make matrix multiplication run faster",
         "To pick the class with the highest score"], 0,
        "What do you get if you stack purely linear layers?",
        "Non-linearities are what let stacked layers represent curves, XOR, images, language. Without them depth adds nothing.",
        topic="nonlinearity", level=1),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nnet = nn.Sequential(nn.Linear(3, 5), nn.Linear(5, 2))\nW = net[1].weight @ net[0].weight\nb = net[1].weight @ net[0].bias + net[1].bias\nx = torch.randn(4, 3)\nprint(torch.allclose(net(x), x @ W.T + b, atol=1e-6))",
        ["True", "False", "RuntimeError", "None"], 0,
        "Two Linear layers with nothing in between...",
        "Two stacked Linear layers equal ONE Linear layer with W = W2 W1 and b = W2 b1 + b2. The code checks this numerically.",
        topic="nonlinearity", level=2),
    mcq("What does the universal approximation theorem say?",
        ["One wide enough hidden layer can approximate any continuous function",
         "One wide enough hidden layer can be trained to zero error on new data",
         "One hidden layer needs fewer units than a deep network on any function",
         "One linear layer can approximate any function if it has enough weights"], 0,
        "It's an existence statement about what CAN be represented.",
        "With a suitable non-linear activation and enough units, weights exist that approximate any continuous function on a bounded region as closely as you like. It is a statement about expressiveness: it doesn't say how many units you need or that training will find those weights.",
        topic="nonlinearity", level=3),
    tf("The universal approximation theorem guarantees that gradient descent will find a one-hidden-layer network that fits your data and generalises well.",
       False,
       "Does 'there exists' say anything about 'how to find'?",
       "The theorem only proves suitable weights exist. It says nothing about how many units you need (could be astronomically many), whether training finds them, or whether the result generalises.",
       topic="nonlinearity", level=3),
    mcq("If one hidden layer is already a universal approximator, why do practitioners use deep networks?",
        ["Many functions need far fewer units in a deep network than in a wide one",
         "Many continuous functions can't be approximated by one layer of any width",
         "Deep networks have a convex loss, so they reach the global minimum",
         "Deep networks pass gradients through more layers, so they train more easily"], 0,
        "What does the theorem leave open about the hidden layer?",
        "Some functions need exponentially many units in one wide layer but few in a deep one (composition is efficient). Deep nets also learn hierarchies: edges -> shapes -> objects.",
        analogy="Like writing code with functions that call functions, instead of one giant switch statement listing every case.",
        topic="nonlinearity", level=4),

    # ----------------------------------------------------------- act-gradients
    mcq("Why does sigmoid make learning slow when its input is very large (e.g. x = 10)?",
        ["The curve is nearly flat there, so the gradient is close to 0",
         "The curve is very steep there, so each update overshoots",
         "The output is clipped to 0 there, so the input is ignored",
         "The output is negative there, so the gradient changes sign"], 0,
        "Look at the slope of the S-curve far to the right.",
        "sigmoid(10) is about 0.99995 and the slope there is about 0.00005. Saturated neurons pass back almost no gradient. So the weights barely change.",
        topic="act-gradients", level=2),
    out("import torch\nx = torch.tensor([0.0, 5.0, 10.0], requires_grad=True)\ntorch.sigmoid(x).sum().backward()\nprint([round(g, 5) for g in x.grad.tolist()])",
        ["[0.25, 0.00665, 5e-05]", "[0.5, 0.99331, 0.99995]", "[1.0, 1.0, 1.0]", "[0.25, 0.25, 0.25]"], 0,
        "Gradient = s(1 - s), evaluated at each point.",
        "At 0 the slope is 0.25; at 5 it's 0.0066; at 10 it is about 0.000045 (rounds to 5e-05). [0.5, 0.993, ...] are the sigmoid values themselves, not slopes.",
        topic="act-gradients", level=2),
    mcq("A 20-layer network uses sigmoid everywhere. Roughly what happens to the gradient reaching layer 1?",
        ["It shrinks about 4x or more per layer, so early layers barely learn",
         "It grows about 4x or more per layer, so early layers become unstable",
         "It keeps about the same size, so all the layers learn at one speed",
         "It changes sign at each layer, so early layers move the wrong way"], 0,
        "Backprop multiplies the local derivatives together.",
        "Chain rule: the gradient is a product of per-layer factors. Each sigmoid contributes at most 0.25, and 0.25^20 is about 1e-12; with ordinary weights (not large ones) nothing makes up for that. This is the vanishing gradient problem.",
        topic="act-gradients", level=3),
    mcq("What is a 'dead' (dying) ReLU unit?",
        ["A unit that outputs 0 for every example and gets no gradient",
         "A unit that outputs the same large value for every example",
         "A unit that was removed from the network to save memory",
         "A unit that dropout has switched off for one training step"], 0,
        "What is ReLU's slope on the negative side?",
        "If the pre-activation is <= 0 for all inputs, ReLU outputs 0 and its gradient is 0, so its weights never update. A large learning rate step that pushes the bias very negative is a common cause.",
        topic="act-gradients", level=3),
    tf("ReLU completely solves gradient problems: a ReLU network can never have units that stop learning.",
       False,
       "What is ReLU's gradient for negative inputs?",
       "ReLU fixes saturation for positive inputs, but negative inputs get gradient 0. Units stuck on the negative side are 'dead' and stop learning.",
       topic="act-gradients", level=3),
    out("import torch\nimport torch.nn as nn\nlayer = nn.Linear(2, 1)\nwith torch.no_grad():\n    layer.weight.fill_(0.5)\n    layer.bias.fill_(-100.0)\nx = torch.tensor([[1.0, 2.0], [3.0, -1.0], [0.5, 0.5]])\ntorch.relu(layer(x)).sum().backward()\nprint(layer.weight.grad.abs().sum().item())",
        ["0.0", "1.0", "6.0", "None"], 0,
        "With bias -100, can any of these inputs make the sum positive?",
        "Every pre-activation is around -99, so ReLU outputs 0 for all three inputs and passes back a gradient of exactly 0. The unit is dead: no update will ever move it.",
        topic="act-gradients", level=4),
    mcq("You suspect many dead ReLUs in a hidden layer. Which check and fix pair is right?",
        ["Count units that are 0 over a whole batch; lower the lr or use Leaky ReLU",
         "Count units that are 0 for one example; raise the lr or remove the biases",
         "Check whether the loss is negative; switch the hidden layers to softmax",
         "Check whether the weights are negative; restart from all-zero weights"], 0,
        "How would you tell a dead unit from one that is just off for this example?",
        "Log (activations == 0).all(dim=0).float().mean() over a batch. Leaky ReLU and GELU keep a non-zero gradient for negative inputs; a smaller lr avoids the big jump that killed them. He initialisation also gives a healthier start.",
        topic="act-gradients", level=4),

    # -------------------------------------------------------------- layers-mlp
    mcq("In a neural network, what is a 'hidden layer'?",
        ["A layer between the input and the output",
         "A layer that is switched off in training",
         "A layer that gives the final prediction",
         "A layer that holds the raw input values"], 0,
        "Which layers' values can you find in the dataset, and which not?",
        "Hidden layers sit between input and output. Their values are learned intermediate features.",
        diagram="""
 input      hidden      output
  x1 ---\\   o   /---
  x2 ----+- o -+---- y
  x3 ---/   o   \\---
""",
        topic="layers-mlp", level=1),
    mcq("What is an MLP (multi-layer perceptron)?",
        ["Fully connected layers with activations in between",
         "Convolution layers with pooling layers in between",
         "Fully connected layers with no activation between them",
         "A single neuron with a step function at its output"], 0,
        "'Multi-layer' + 'perceptron'.",
        "An MLP is Linear -> activation -> Linear -> activation -> ... -> Linear. Every unit connects to every unit in the next layer.",
        topic="layers-mlp", level=1),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nlayer = nn.Linear(4, 3)\nx = torch.randn(2, 4)\nprint(tuple(layer(x).shape))",
        ["(2, 3)", "(3, 2)", "(2, 4)", "(4, 3)"], 0,
        "A batch of 2 rows goes in; each row becomes how many numbers?",
        "nn.Linear(4, 3) maps each 4-number row to 3 numbers. The batch dimension (2) is untouched: (2, 4) -> (2, 3).",
        diagram="""
 x: (2, 4) --[Linear 4->3]--> (2, 3)
     ^batch                    ^batch kept
""",
        topic="layers-mlp", level=1),
    out("import torch.nn as nn\nlayer = nn.Linear(4, 3)\nprint(tuple(layer.weight.shape), tuple(layer.bias.shape))",
        ["(3, 4) (3,)", "(4, 3) (3,)", "(4, 3) (4,)", "(3, 4) (4,)"], 0,
        "PyTorch stores weights as (out_features, in_features).",
        "weight is (out, in) = (3, 4), bias is (out,) = (3,). The layer computes x @ W.T + b. Expecting (4, 3) is the classic mistake.",
        topic="layers-mlp", level=2),
    tf("For nn.Linear(in_features=10, out_features=5), layer.weight has shape (10, 5).",
       False,
       "The output size comes first.",
       "It is (5, 10): one row per output unit, each row holding that unit's 10 input weights. The forward pass is x @ W.T + b.",
       topic="layers-mlp", level=2),
    out("import torch\nimport torch.nn as nn\nnet = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 4), nn.ReLU(), nn.Linear(4, 1))\nx = torch.zeros(32, 8)\nprint(tuple(net(x).shape))",
        ["(32, 1)", "(32, 4)", "(1, 32)", "(8, 1)"], 0,
        "Follow the last dimension: 8 -> 16 -> 4 -> 1.",
        "Activations don't change shape. The batch of 32 stays; the feature dimension goes 8 -> 16 -> 4 -> 1, so (32, 1).",
        topic="layers-mlp", level=2),
    out("import torch\nimport torch.nn as nn\nlayer = nn.Linear(16, 8)\nx = torch.zeros(5, 7, 16)\nprint(tuple(layer(x).shape))",
        ["(5, 7, 8)", "RuntimeError", "(35, 8)", "(5, 8)"], 0,
        "nn.Linear only touches the LAST dimension.",
        "Linear applies to the last dimension and keeps all leading ones. This is exactly how a transformer applies the same Linear to every token in (batch, seq_len, d_model).",
        topic="layers-mlp", level=3),
    out("import torch\nimport torch.nn as nn\nlayer = nn.Linear(4, 3)\nx = torch.zeros(2, 5)\ntry:\n    layer(x)\nexcept RuntimeError as e:\n    print('shapes' in str(e))",
        ["True", "False", "(2, 3)", "ValueError"], 0,
        "The input's last dimension must equal in_features.",
        "Input last dim 5 != in_features 4, so the matmul fails with RuntimeError 'mat1 and mat2 shapes cannot be multiplied (2x5 and 4x3)'. Reading that message tells you exactly which sizes disagree.",
        topic="layers-mlp", level=3),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nlayer = nn.Linear(3, 2)\nx = torch.randn(4, 3)\nmanual = x @ layer.weight.T + layer.bias\nprint(torch.allclose(layer(x), manual))",
        ["True", "False", "RuntimeError", "tensor(True)"], 0,
        "Weight is (out, in); to multiply a (batch, in) matrix you need its transpose.",
        "nn.Linear computes x W^T + b with W of shape (out, in). x (4, 3) @ W.T (3, 2) + b (2,) broadcast = (4, 2). Using x @ W without .T would fail with a shape error.",
        topic="layers-mlp", level=4),

    # ------------------------------------------------------------ param-count
    mcq("In deep learning, the 'parameters' of a model are...",
        ["the weights and biases learned in training",
         "the settings you choose before training",
         "the examples used to train the model",
         "the features given to the model as input"], 0,
        "Which numbers are different after training?",
        "Parameters = learned numbers (weights and biases). Settings you choose yourself, like learning rate, are called hyperparameters.",
        analogy="Parameters are the compiled binary; hyperparameters are the compiler flags.",
        topic="param-count", level=1),
    fill("nn.Linear(10, 5) has ____ parameters in total (weights plus biases).",
         "55",
         "in * out weights, plus one bias per output.",
         "10 * 5 = 50 weights + 5 biases = 55.",
         topic="param-count", level=1),
    out("import torch.nn as nn\nlayer = nn.Linear(784, 128)\nprint(sum(p.numel() for p in layer.parameters()))",
        ["100480", "100352", "912", "100608"], 0,
        "784 * 128, then add the biases.",
        "784 * 128 = 100,352 weights + 128 biases = 100,480. 100,352 is the 'forgot the bias' answer.",
        topic="param-count", level=2),
    tf("The number of parameters in nn.Linear(in, out) is in * out.",
       False,
       "Each output unit has something extra.",
       "It is in * out + out: every output unit also has a bias. Only nn.Linear(in, out, bias=False) has exactly in * out.",
       topic="param-count", level=2),
    out("import torch.nn as nn\nnet = nn.Sequential(nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 10))\nprint(sum(p.numel() for p in net.parameters()))",
        ["101770", "101632", "100480", "101898"], 0,
        "Layer 1 + layer 2; ReLU has no parameters.",
        "784*128 + 128 = 100,480 and 128*10 + 10 = 1,290. Total 101,770. Activations like ReLU have zero parameters.",
        topic="param-count", level=3),
    out("import torch.nn as nn\na = nn.Linear(512, 512, bias=False)\nb = nn.Linear(512, 512)\nprint(sum(p.numel() for p in a.parameters()), len(list(b.parameters())))",
        ["262144 2", "262656 2", "262144 1", "262656 1"], 0,
        "numel counts numbers; parameters() lists tensors.",
        "bias=False leaves only the 512 x 512 = 262,144 weights. b has two parameter tensors (weight and bias), so len(list(...)) is 2.",
        topic="param-count", level=3),
    mcq("A transformer MLP block with d_model = 768 is Linear(768, 3072) -> GELU -> Linear(3072, 768). How many parameters?",
        ["4,722,432", "4,718,592", "2,362,368", "3,840"], 0,
        "Two Linear layers; don't forget either bias vector.",
        "768*3072 + 3072 = 2,362,368 and 3072*768 + 768 = 2,360,064; total 4,722,432. 4,718,592 forgets the biases.",
        topic="param-count", level=4),
    mcq("A model has 7 billion parameters stored in float16 (2 bytes each). Roughly how much memory do the weights alone need?",
        ["About 14 GB", "About 7 GB", "About 28 GB", "About 3.5 GB"], 0,
        "parameters x bytes per parameter.",
        "7e9 x 2 bytes = 14e9 bytes, about 14 GB. In float32 it would be 28 GB. Training needs far more (gradients, optimizer state, activations).",
        topic="param-count", level=4),

    # ----------------------------------------------------------- output-layer
    mcq("You are predicting house prices (any positive or negative number in principle). What should the output layer be?",
        ["One linear unit, with no activation",
         "One unit with a sigmoid activation",
         "One unit with a step activation",
         "One softmax unit per possible price"], 0,
        "What range of values must the output be able to reach?",
        "Regression uses a plain linear output so the model can output any number, usually trained with MSE. Sigmoid would cap it at (0, 1).",
        topic="output-layer", level=1),
    mcq("Spam or not spam (two classes). What is the standard output setup?",
        ["One logit, with sigmoid and binary cross-entropy",
         "One logit, with softmax and categorical cross-entropy",
         "One logit, with ReLU and mean squared error loss",
         "Two logits, with ReLU and mean absolute error loss"], 0,
        "You want to read the output as a probability of spam.",
        "Binary classification: one logit -> sigmoid -> P(spam). In PyTorch you feed the raw logit to BCEWithLogitsLoss, which applies the sigmoid inside. Softmax over a single logit is always 1, so it can't express a choice.",
        topic="output-layer", level=2),
    mcq("Classifying digits 0-9 (exactly one correct class). What is the standard output setup?",
        ["10 logits, with softmax and cross-entropy",
         "10 logits, with ReLU and mean squared error",
         "1 logit, with sigmoid and cross-entropy",
         "1 linear unit, rounded to the nearest digit"], 0,
        "As a class, is 7 any closer to 8 than to 1?",
        "Multi-class: K logits and softmax cross-entropy (nn.CrossEntropyLoss takes the raw logits). Predicting a digit as a number with regression would wrongly imply '7 is close to 8'.",
        topic="output-layer", level=2),
    tf("Putting a ReLU on the final output of a regression model is harmless.",
       False,
       "What can ReLU never output?",
       "ReLU clips everything below 0, so the model can never predict a negative value, and units stuck at 0 give no gradient. Regression outputs should be linear (no activation).",
       topic="output-layer", level=2),
    mcq("A model tags news articles with any number of topics from 20 (sports, politics, tech, ...). What output setup fits?",
        ["20 logits, with a separate sigmoid and BCE for each topic",
         "20 logits, with one softmax and cross-entropy over them all",
         "1 logit, with a sigmoid and BCE for the most likely topic",
         "1 linear unit, with MSE on the number of the topic"], 0,
        "An article can be sports AND politics.",
        "Multi-label = 20 independent yes/no questions: per-class sigmoid + BCE (BCEWithLogitsLoss on a (N, 20) multi-hot target). Softmax would force the topics to compete.",
        topic="output-layer", level=3),
    out("import torch\nlogits = torch.tensor([[2.0, -1.0, 0.5]])\nmulti_class = torch.softmax(logits, dim=1).sum().item()\nmulti_label = torch.sigmoid(logits).sum().item()\nprint(round(multi_class, 4), round(multi_label, 4))",
        ["1.0 1.7722", "1.0 1.0", "1.7722 1.0", "1.7722 1.7722"], 0,
        "Only one of these is forced to add up to 1.",
        "Softmax probabilities always sum to 1. Independent sigmoids don't: 0.8808 + 0.2689 + 0.6225 = 1.7722, because each label is its own yes/no.",
        topic="output-layer", level=3),
    mcq("Your regression target is always positive and spans several orders of magnitude (e.g. delivery time in seconds). Which output choice is most sensible?",
        ["A linear output that predicts the log of the target",
         "A linear output that predicts the raw target",
         "A sigmoid output that predicts the raw target",
         "A ReLU output that predicts the raw target"], 0,
        "Think about what range the output must cover and how errors should scale.",
        "Predicting log(y) and taking exp guarantees positivity and makes errors relative: 10s vs 20s counts like 1000s vs 2000s. (exp or softplus on the output also keeps it positive.) A raw linear output can go negative and lets the largest targets dominate the loss; ReLU can output a hard 0 and kill gradients; sigmoid caps at 1.",
        topic="output-layer", level=4),
    tf("In PyTorch, a classifier's model should usually return raw logits, not probabilities, and the softmax/sigmoid is applied only inside the loss or at prediction time.",
       True,
       "Where is the numerically stable log-softmax computed?",
       "nn.CrossEntropyLoss and nn.BCEWithLogitsLoss expect logits and fuse the activation with the log for numerical stability. Adding softmax in the model and then using CrossEntropyLoss applies softmax twice.",
       topic="output-layer", level=4),

    # -------------------------------------------------------------------- init
    mcq("Before training starts, the weights of a neural network are usually set to...",
        ["Small random numbers",
         "Small equal numbers",
         "All exactly zero",
         "All exactly one"], 0,
        "What would happen if two neurons in a layer started out identical?",
        "Small random values break symmetry, so different neurons learn different things. PyTorch's nn.Linear does this for you automatically.",
        topic="init", level=1),
    tf("Initialising all weights of an MLP to zero is a safe default because training will move them to good values anyway.",
       False,
       "If every neuron in a layer starts identical, do they get different gradients?",
       "All-equal weights mean every neuron in a layer computes the same output and receives the same gradient, so they stay clones forever (symmetry). With zeros, many gradients are exactly zero too.",
       topic="init", level=2),
    out("import torch\nimport torch.nn as nn\nnet = nn.Sequential(nn.Linear(3, 4), nn.ReLU(), nn.Linear(4, 1))\nfor p in net.parameters():\n    nn.init.zeros_(p)\nx = torch.tensor([[1.0, 2.0, 3.0]])\nnet(x).sum().backward()\nprint(net[0].weight.grad.abs().sum().item(), net[2].bias.grad.item())",
        ["0.0 1.0", "0.0 0.0", "6.0 1.0", "1.0 1.0"], 0,
        "The first layer's gradient flows back through the second layer's weights.",
        "With W2 = 0, nothing flows back to layer 1, so its gradient is exactly 0. Only the output bias gets a gradient (1.0). The hidden layer can't start learning.",
        topic="init", level=3),
    mcq("Which pairing of initialisation and activation is standard?",
        ["He init with ReLU; Xavier init with tanh",
         "Xavier init with ReLU; He init with tanh",
         "Zero init with ReLU; He init with sigmoid",
         "Xavier init with ReLU; zero init with tanh"], 0,
        "ReLU zeroes about half its inputs. What does that do to the signal?",
        "He (Kaiming) uses Var(w) = 2/fan_in to make up for ReLU discarding about half the signal. Xavier (Glorot) uses 2/(fan_in + fan_out), derived for symmetric activations like tanh and also used with sigmoid.",
        topic="init", level=3),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nnet = nn.Sequential(nn.Linear(2, 3), nn.Tanh(), nn.Linear(3, 1))\nfor p in net.parameters():\n    nn.init.constant_(p, 0.5)\nopt = torch.optim.SGD(net.parameters(), lr=0.1)\nx, y = torch.randn(8, 2), torch.randn(8, 1)\nfor _ in range(20):\n    opt.zero_grad(); ((net(x) - y) ** 2).mean().backward(); opt.step()\nW = net[0].weight\nprint(torch.allclose(W[0], W[1]), torch.allclose(W[1], W[2]))",
        ["True True", "False False", "True False", "RuntimeError"], 0,
        "Constant (not zero) init: are the three hidden units ever told apart?",
        "Every hidden unit starts identical and receives an identical gradient, so after 20 steps all three rows are still equal: you have 1 effective unit, not 3. This is the symmetry problem, even without zeros.",
        topic="init", level=4),
    mcq("What is the idea behind Xavier/He initialisation?",
        ["Keep the spread of activations about the same from layer to layer",
         "Keep the weights of all the units in a layer equal at the start",
         "Keep the activations of later layers larger than the earlier ones",
         "Keep the weights close to the ones of an already trained network"], 0,
        "If each layer multiplies the signal's spread by 2, what happens after 50 layers?",
        "Each layer sums fan_in terms; scaling Var(w) by 1/fan_in (times 2 for ReLU) keeps the output variance close to the input variance, so signals neither explode nor vanish with depth. The same reasoning applies to the gradients going backwards.",
        topic="init", level=4),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nlayer = nn.Linear(400, 300)\nbound = 1 / 400 ** 0.5\nprint(layer.weight.abs().max().item() <= bound, round(bound, 4))",
        ["True 0.05", "False 0.05", "True 0.0025", "False 0.0577"], 0,
        "PyTorch's default Linear init is uniform in a range that depends on in_features.",
        "nn.Linear's default (kaiming_uniform_ with a=sqrt(5)) works out to U(-1/sqrt(fan_in), 1/sqrt(fan_in)) = U(-0.05, 0.05) here. So no weight exceeds 0.05.",
        topic="init", level=4),
    # ------------------------------------------------------- backprop-neuron
    mcq("What does backpropagation compute?",
        ["The gradient of the loss for every weight and bias",
         "The value of the loss for every training example",
         "The new value of every weight after the update",
         "The prediction of the network for a new input"], 0,
        "It's the 'backward' half of a training step.",
        "Backprop applies the chain rule from the loss back through each layer and fills every parameter's .grad. The optimizer then uses those gradients to update the weights. The forward pass makes predictions; backprop assigns blame.",
        analogy="Like a post-incident review that walks a failed request backwards through every service to see how much each one contributed to the error.",
        topic="backprop-neuron", level=1),
    fill("Backprop gets each layer's gradient by multiplying local derivatives together, using the ____ rule of calculus.",
         "chain",
         "d(f(g(x)))/dx = f'(g(x)) * g'(x).",
         "The chain rule lets autograd compute dL/dw as (dL/dz) * (dz/dw), one layer at a time. Every loss.backward() call is the chain rule applied over the whole graph.",
         topic="backprop-neuron", level=1),
    out("import torch\nx = torch.tensor(2.0)\nw = torch.tensor(3.0, requires_grad=True)\nb = torch.tensor(1.0, requires_grad=True)\nloss = (w * x + b - 5.0) ** 2\nloss.backward()\nprint(w.grad.item(), b.grad.item())",
        ["8.0 4.0", "4.0 8.0", "4.0 4.0", "12.0 2.0"], 0,
        "First find dL/dz with z = w*x + b, then use dz/dw = x and dz/db = 1.",
        "z = 3*2 + 1 = 7, so dL/dz = 2*(7 - 5) = 4. dL/dw = 4 * x = 8 and dL/db = 4 * 1 = 4. The weight's gradient is the bias's gradient scaled by its input. Swapping them is the usual slip.",
        diagram="""
 x=2 --*w--> (+b) --> z=7 --> (z-5)^2
 dL/dz = 2(z-5) = 4
 dL/dw = 4 * x = 8     dL/db = 4 * 1 = 4
""",
        topic="backprop-neuron", level=2),
    tf("For a neuron z = w . x + b, the gradient dL/dw_i equals (dL/dz) * x_i, so an input feature that is always 0 never moves its weight.",
       True,
       "What is dz/dw_i?",
       "dz/dw_i = x_i, so a zero input gives a zero gradient for its weight. It also means large-valued features get proportionally large gradients, which is one reason you standardise inputs before training.",
       topic="backprop-neuron", level=3),
    out("import torch\nimport torch.nn as nn\nlayer = nn.Linear(3, 2)\nx = torch.tensor([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])\nlayer(x).sum().backward()\nprint(layer.weight.grad.tolist(), layer.bias.grad.tolist())",
        ["[[5.0, 7.0, 9.0], [5.0, 7.0, 9.0]] [2.0, 2.0]",
         "[[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]] [1.0, 1.0]",
         "[[5.0, 7.0, 9.0], [5.0, 7.0, 9.0]] [1.0, 1.0]",
         "[[2.5, 3.5, 4.5], [2.5, 3.5, 4.5]] [1.0, 1.0]"], 0,
        "With .sum(), dL/dout is 1 for every output. The batch gradients are added up.",
        "In matrix form, weight.grad = dOut^T @ x. With every upstream gradient equal to 1, each row is the sum of the inputs over the batch, [5, 7, 9]. Each bias gets 1 per example, so 2. The batch is summed, not averaged, because the loss is a sum. Use .mean() and the gradients halve.",
        topic="backprop-neuron", level=3),
    out("import torch\nimport torch.nn as nn\nlayer = nn.Linear(2, 2, bias=False)\nwith torch.no_grad():\n    layer.weight.copy_(torch.tensor([[1.0, 2.0], [3.0, 4.0]]))\nx = torch.ones(1, 2, requires_grad=True)\nlayer(x).sum().backward()\nprint(x.grad.tolist())",
        ["[[4.0, 6.0]]", "[[3.0, 7.0]]", "[[1.0, 1.0]]", "[[10.0, 10.0]]"], 0,
        "The gradient flowing back to the input is dOut @ W, not W @ dOut.",
        "dL/dx = dOut @ W = [1, 1] @ [[1, 2], [3, 4]] = column sums = [4, 6]. [3, 7] are the row sums (each neuron's own weights). The weight you multiply by in the forward pass is the weight you multiply by going backwards, transposed. That is how gradients reach earlier layers.",
        topic="backprop-neuron", level=3),
    mcq("One input feature is 'salary in rupees' (around 1,000,000) and another is 'age in decades' (around 3). You train a single neuron with plain SGD on the raw values. What goes wrong?",
        ["The salary weight's gradient is about 300,000x larger, so no single lr suits both",
         "The age weight's gradient is about 300,000x larger, so no single lr suits both",
         "The salary weight learns about 300,000x too slowly, so only age is ever used",
         "The two gradients have opposite signs, so the two weights cancel each other out"], 0,
        "What is the error signal multiplied by to give each weight's gradient?",
        "dL/dw_i is proportional to x_i, so an lr that is safe for the salary weight barely moves the age weight: the loss surface becomes a long, narrow valley, and training zig-zags or crawls. Standardising (mean 0, std 1) makes the valley rounder. Adam partly hides this, which is why the bug often appears only when someone switches to SGD.",
        topic="backprop-neuron", level=4),
    out("import torch\nimport torch.nn as nn\nlin = nn.Linear(1, 1, bias=False)\nwith torch.no_grad():\n    lin.weight.fill_(2.0)\nx = torch.tensor([[3.0]])\ny = lin(lin(x))\ny.backward()\nprint(y.item(), lin.weight.grad.item())",
        ["12.0 12.0", "12.0 6.0", "12.0 2.0", "6.0 3.0"], 0,
        "The same weight is used twice, so y = w * w * x.",
        "y = w^2 * x = 12 and dy/dw = 2wx = 12. Autograd adds the gradient from each use of the shared weight: 6 from the outer call plus 6 from the inner one. 6.0 is what you get if you count only one use. Weight tying in language models (sharing the input embedding and output head) relies on this summing.",
        topic="backprop-neuron", level=4),
    # ------------------------------------------------------------- nn-module
    mcq("In a custom PyTorch model (a subclass of nn.Module), where do you write the computation that turns an input into an output?",
        ["In forward, which you run by calling model(x)",
         "In __init__, which PyTorch runs on every batch",
         "In backward, which you run by calling loss.backward()",
         "In step, which you run by calling optimizer.step()"], 0,
        "__init__ builds the layers once; another method uses them.",
        "__init__ creates the layers (and registers their parameters). forward(x) says how data flows through them. You call model(x), which runs forward plus any hooks.",
        analogy="__init__ is like wiring up dependencies in a constructor; forward is the request handler that runs on every call.",
        topic="nn-module", level=1),
    mcq("What is the difference between nn.ReLU() and torch.nn.functional.relu?",
        ["nn.ReLU() is a module object; F.relu is a plain function",
         "nn.ReLU() has learnable weights; F.relu has none to learn",
         "nn.ReLU() works only on the CPU; F.relu works on the GPU",
         "nn.ReLU() leaks for negative inputs; F.relu returns zero"], 0,
        "Neither one has weights.",
        "Both compute max(0, x) and ReLU has no parameters, so the maths is the same. You need the module form for nn.Sequential; F.relu is handy inside forward. Layers WITH weights (nn.Linear) must be modules so their parameters get registered.",
        topic="nn-module", level=2),
    out("import torch.nn as nn\nnet = nn.Sequential(nn.Linear(2, 3), nn.ReLU(), nn.Linear(3, 1))\nprint([name for name, _ in net.named_parameters()])",
        ["['0.weight', '0.bias', '2.weight', '2.bias']",
         "['0.weight', '0.bias', '1.weight', '1.bias']",
         "['weight', 'bias', 'weight', 'bias']",
         "['0.weight', '0.bias', '1.weight', '1.bias', '2.weight', '2.bias']"], 0,
        "Sequential names children by their index; ReLU is index 1 and has no parameters.",
        "The children are named 0, 1, 2. ReLU (index 1) has nothing to list, so the names jump from 0 to 2. These names are the state_dict keys, which matters when you load a checkpoint or freeze layers by name.",
        topic="nn-module", level=2),
    out("import torch.nn as nn\nclass A(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.layers = [nn.Linear(4, 4) for _ in range(3)]\nclass B(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.layers = nn.ModuleList([nn.Linear(4, 4) for _ in range(3)])\nprint(len(list(A().parameters())), len(list(B().parameters())))",
        ["0 6", "6 6", "3 3", "0 3"], 0,
        "nn.Module only finds submodules stored as modules, not inside a plain Python list.",
        "A keeps its layers in a plain list, so they are not registered. parameters() finds nothing, the optimizer never updates them, and .to('cuda') skips them. ModuleList registers all 3 layers (weight + bias each = 6 tensors). The bug is silent: the model runs, but those layers never train.",
        topic="nn-module", level=3),
    fill("To store a variable number of layers so their parameters are registered, wrap the Python list in nn.____.",
         "ModuleList",
         "A list type that nn.Module knows about.",
         "nn.ModuleList (or nn.ModuleDict for a dict) registers every submodule, so parameters(), .to(device) and state_dict() all see them.",
         topic="nn-module", level=3),
    tf("model.eval() turns off gradient tracking, so you don't also need torch.no_grad() during validation.",
       False,
       "eval() changes how some layers behave. Does it touch autograd?",
       "model.eval() only switches layers like Dropout and BatchNorm to inference mode. Outputs still have requires_grad=True and the graph is still built. Wrap validation in torch.no_grad() (or torch.inference_mode()) to save memory and time. Use both.",
       topic="nn-module", level=3),
    tf("Calling model(x) and calling model.forward(x) are equivalent in every way.",
       False,
       "What does nn.Module.__call__ do around forward?",
       "model(x) goes through __call__, which runs registered forward/backward hooks around forward. Calling .forward directly skips them, which breaks tools built on hooks (some profilers, quantisation or pruning helpers). Always call model(x).",
       topic="nn-module", level=3),
    mcq("You want to fine-tune only the last layer of nn.Sequential(nn.Linear(10, 10), nn.Linear(10, 2)). You set requires_grad = False on every parameter of net[0]. How many trainable parameters are left?",
        ["22", "132", "110", "0"], 0,
        "Which layer still learns? Remember its biases.",
        "net[1] has 10*2 + 2 = 22 parameters; net[0]'s 110 are frozen. Check it with sum(p.numel() for p in net.parameters() if p.requires_grad). It is good practice to pass only the trainable parameters to the optimizer as well.",
        code="import torch.nn as nn\nnet = nn.Sequential(nn.Linear(10, 10), nn.Linear(10, 2))\nfor p in net[0].parameters():\n    p.requires_grad = False",
        topic="nn-module", level=3),
    mcq("A teammate does torch.from_numpy(features) on a NumPy array and feeds it to an nn.Linear layer. It fails with a RuntimeError about dtypes. Why?",
        ["NumPy floats default to float64, but nn.Linear weights are float32",
         "NumPy floats default to float32, but nn.Linear weights are float64",
         "NumPy arrays become integer tensors, but nn.Linear needs floats",
         "NumPy arrays stay on the CPU, but nn.Linear weights are on the GPU"], 0,
        "What dtype does np.array([1.5, 2.0]) have?",
        "from_numpy keeps the float64 dtype, nn.Linear has float32 weights, and PyTorch does not mix the two in a matmul. The message is along the lines of 'mat1 and mat2 must have the same dtype'. Call .float() on the tensor, or convert once in the Dataset (x.astype(np.float32)); float32 also uses half the memory.",
        topic="nn-module", level=3),
    out("import torch\nimport torch.nn as nn\nclass M(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.a = nn.Parameter(torch.ones(3))\n        self.b = torch.ones(3)\n        self.register_buffer('c', torch.ones(3))\nm = M()\nprint(len(list(m.parameters())), list(m.state_dict().keys()))",
        ["1 ['a', 'c']", "2 ['a', 'b', 'c']", "1 ['a']", "3 ['a', 'b', 'c']"], 0,
        "Three ways to attach a tensor; only one is trained, and two are saved.",
        "nn.Parameter is trained and saved. A buffer (like BatchNorm's running mean) is saved and moved with .to(device) but not trained. A plain tensor attribute is neither: it isn't saved in checkpoints and stays on the CPU when you call .cuda(), which leads to 'expected all tensors on the same device' errors.",
        topic="nn-module", level=4),
    out("import torch\nx = torch.tensor([1.0, 2.0], requires_grad=True)\ns = torch.sigmoid(x)\ns.mul_(2)\ntry:\n    s.sum().backward()\n    print('ok')\nexcept RuntimeError:\n    print('RuntimeError')",
        ["RuntimeError", "ok", "TypeError", "nan"], 0,
        "To compute sigmoid's backward pass, autograd keeps the sigmoid OUTPUT.",
        "sigmoid' = s(1 - s), so autograd keeps s for the backward pass. mul_ overwrites it in place, the version counter changes, and backward raises 'one of the variables needed for gradient computation has been modified by an inplace operation'. Use s = s * 2 instead.",
        topic="nn-module", level=4),
    # ------------------------------------------------------------- gated-acts
    mcq("Softplus, log(1 + e^x), is a smooth version of which activation?",
        ["ReLU",
         "Tanh",
         "Sigmoid",
         "Softmax"], 0,
        "What does it give for a large x, and for a very negative x?",
        "Softplus looks like ReLU with the sharp corner at 0 rounded off. It is always positive, so it is a common output activation when a value must be > 0 (a standard deviation or a rate). Its derivative is sigmoid(x).",
        topic="gated-acts", level=1),
    out("import torch\nimport torch.nn.functional as F\nx = torch.tensor([0.0, 1.0, -1.278])\nprint([round(v, 4) for v in F.silu(x).tolist()])",
        ["[0.0, 0.7311, -0.2785]", "[0.5, 0.7311, 0.2178]", "[0.0, 1.0, 0.0]", "[0.0, 0.7616, -0.8559]"], 0,
        "SiLU (Swish) is x * sigmoid(x).",
        "SiLU(0) = 0, SiLU(1) = 1 * 0.7311, SiLU(-1.278) = -1.278 * 0.2179 = -0.2785, which is about its lowest value. [0.5, 0.7311, ...] is plain sigmoid. SiLU is the activation used inside LLaMA-style SwiGLU blocks.",
        topic="gated-acts", level=2),
    tf("SiLU (x * sigmoid(x)) is non-monotonic: it dips to a minimum of about -0.28 near x = -1.28 and then rises back towards 0 for very negative inputs.",
       True,
       "Look at SiLU(-1.278) vs SiLU(-10).",
       "SiLU(-10) is about -0.0005, but SiLU(-1.28) is about -0.28, so the curve goes down and then back up. Like GELU, it lets small negative values through with a non-zero gradient, which ReLU doesn't.",
       diagram="""
  SiLU(x)
     |          /
     |        /
  0 -+------o--------
     |\\_  _/
     |  `-' min ~ -0.28 at x ~ -1.28
""",
       topic="gated-acts", level=3),
    mcq("For very negative inputs, ELU(x) = alpha * (e^x - 1) with the default alpha = 1 approaches what value?",
        ["-1", "0", "Minus infinity", "+1"], 0,
        "What is e^x when x is very negative?",
        "e^x goes to 0, so ELU goes to -alpha = -1 (F.elu(-10.0) is about -0.99995). Unlike ReLU it has a negative output and a non-zero gradient there, which pushes mean activations towards 0. Unlike Leaky ReLU it saturates, so it is robust to large negative noise.",
        topic="gated-acts", level=3),
    out("import torch\nimport torch.nn.functional as F\nx = torch.tensor([[1.0, 2.0, 0.0, 0.0]])\nprint(F.glu(x, dim=-1).tolist())",
        ["[[0.5, 1.0]]", "[[0.5, 1.0, 0.0, 0.0]]", "[[0.7311, 0.8808]]", "[[1.0, 2.0]]"], 0,
        "GLU splits the last dimension in half: a * sigmoid(b).",
        "a = [1, 2], b = [0, 0]; a * sigmoid(b) = [1, 2] * 0.5 = [0.5, 1.0]. The output is HALF the width of the input, because one half is the value and the other half is the gate. Forgetting this halving is a common shape bug when you build gated MLPs.",
        topic="gated-acts", level=3),
    mcq("LLaMA-style models replace the transformer MLP with SwiGLU: out = W2(SiLU(W1 x) * (W3 x)). What changes compared with the classic Linear -> GELU -> Linear block?",
        ["Three weight matrices instead of two, with one branch gating another",
         "Three weight matrices instead of two, with a SiLU after each of them",
         "Two weight matrices as before, with softmax in the place of GELU",
         "One weight matrix instead of two, with the input gating itself"], 0,
        "Count the Linear layers in the formula.",
        "W1 and W3 both project up and W2 projects down. The gate (SiLU(W1 x)) decides element by element how much of W3 x gets through. To match the 2-matrix FFN's budget, the hidden size drops from 4d to about (8/3)d. That's why LLaMA-7B's hidden size is 11008, not 16384.",
        diagram="""
 x --W1--> SiLU --\\
                   (*) --W2--> out
 x --W3-----------/
""",
        topic="gated-acts", level=3),
    mcq("A SwiGLU feed-forward block has d_model = 4096, hidden size 11008 and no biases (W1, W3: 4096 -> 11008, W2: 11008 -> 4096). How many parameters does it have?",
        ["135,266,304", "90,177,536", "134,217,728", "45,088,768"], 0,
        "How many weight matrices are there, and how big is each?",
        "4096 * 11008 = 45,088,768 per matrix, times 3 = 135,266,304. 90,177,536 counts only two matrices. 134,217,728 is the classic 2-matrix FFN with hidden 16384 (4d). The two are almost the same size on purpose.",
        topic="gated-acts", level=4),
    out("import torch\nimport torch.nn.functional as F\nx = torch.linspace(-3, 3, 61)\nd = (F.gelu(x) - F.gelu(x, approximate='tanh')).abs().max().item()\nprint(d < 1e-3, d == 0)",
        ["True False", "True True", "False False", "False True"], 0,
        "The tanh formula is an approximation of the exact erf-based GELU.",
        "The two GELUs differ by less than 0.0005 here, but not by zero. GPT-2 was trained with the tanh version ('gelu_new'). Loading those weights into a model that uses the exact GELU gives small, compounding output drift. When you port a checkpoint, match the activation variant exactly.",
        topic="gated-acts", level=4),
    tf("GELU(x) is closely approximated by x * sigmoid(1.702 * x), so GELU can be read as a 'SiLU with a steeper gate'.",
       True,
       "Both are 'x times a soft 0-to-1 gate'.",
       "GELU = x * Phi(x), and the standard normal CDF Phi(x) is close to sigmoid(1.702x) (max error about 0.02 on [-4, 4]). SiLU uses sigmoid(x). So GELU and SiLU are close relatives: both are smooth, slightly negative for small negative inputs, and close to ReLU for large |x|.",
       topic="activations", level=4),
    mcq("Sigmoid outputs are always positive. Why does that slow down learning of the NEXT layer's weights?",
        ["All of a neuron's weight gradients share one sign, so updates zig-zag",
         "All of a neuron's weight gradients are zero, so updates never happen",
         "All of a neuron's weights turn positive, so none can be reduced",
         "All of a neuron's inputs grow with depth, so updates soon overflow"], 0,
        "Look at dL/dw_i = delta * x_i for each input i.",
        "dL/dw_i = delta * x_i, so with all-positive inputs a neuron's weight gradients all take the sign of delta on a given example. Reaching a target where some weights must rise and others fall then needs a zig-zag path. Zero-centred activations (tanh) and input standardisation avoid this. It is one reason sigmoid disappeared from hidden layers.",
        topic="activations", level=4),
    # ------------------------------------------------------- more: neuron etc.
    fill("In PyTorch, nn.LeakyReLU() with no arguments uses a negative_slope of ____.",
         "0.01",
         "It is small: negatives keep only 1% of their value.",
         "The default negative_slope is 0.01, so LeakyReLU(-5) = -0.05. It's enough to keep a gradient alive on the negative side, which is the whole point.",
         topic="activations", level=3),
    tf("A single neuron with a sigmoid activation, trained with binary cross-entropy, is exactly logistic regression.",
       True,
       "Logistic regression = sigmoid(w . x + b).",
       "Same model, same loss. Logistic regression is the one-neuron special case of a neural network. sklearn fits it with a convex solver, a neural net framework with gradient descent, but they reach the same optimum.",
       topic="neuron", level=2),
    out("import numpy as np\nX = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])\ny = np.array([0, 0, 0, 1])\nw, b = np.zeros(2), 0.0\nfor _ in range(10):\n    for xi, yi in zip(X, y):\n        pred = int(w @ xi + b > 0)\n        w += (yi - pred) * xi\n        b += yi - pred\nprint([int(w @ xi + b > 0) for xi in X])",
        ["[0, 0, 0, 1]", "[0, 1, 1, 1]", "[0, 0, 0, 0]", "[1, 1, 1, 1]"], 0,
        "AND is linearly separable; the perceptron rule is guaranteed to find a separating line.",
        "The perceptron rule moves w towards misclassified positives and away from misclassified negatives. For linearly separable data like AND it converges after a few passes and then makes no more mistakes (perceptron convergence theorem).",
        topic="neuron", level=3),
    out("import numpy as np\nX = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])\ny = np.array([0, 1, 1, 0])\nw, b = np.zeros(2), 0.0\nfor _ in range(100):\n    for xi, yi in zip(X, y):\n        pred = int(w @ xi + b > 0)\n        w += (yi - pred) * xi\n        b += yi - pred\nprint(sum(int(w @ xi + b > 0) == yi for xi, yi in zip(X, y)))",
        ["2", "4", "3", "0"], 0,
        "Same rule, now on XOR. Can it ever stop making mistakes?",
        "XOR is not linearly separable, so the perceptron rule never converges: it keeps cycling. After 100 epochs this run gets only 2 of 4 right, no better than chance. More epochs don't help. The fix is a hidden layer, not a longer training run.",
        topic="neuron", level=4),
    mcq("How does a network with one hidden layer of two step-units solve XOR?",
        ["One unit computes OR, the other AND; the output fires for OR but not AND",
         "One unit computes OR, the other AND; the output fires for AND but not OR",
         "One unit copies a, the other copies b; the output fires if both are on",
         "One unit computes NOT a, the other NOT b; the output fires if either is on"], 0,
        "Which of the four points does a plain OR get wrong?",
        "XOR(a, b) = OR(a, b) AND NOT AND(a, b). In the (OR, AND) space the points become (0,0) -> 0, (1,0) -> 1, (1,0) -> 1, (1,1) -> 0, which one line can split. That's the core idea of hidden layers: they learn a new representation in which the problem becomes linear.",
        topic="neuron", level=3),
    out("import torch\nz = torch.tensor([[1.0, 2.0, 3.0], [1.0, 1.0, 1.0]])\np = torch.softmax(z, dim=0)\nprint([round(v, 4) for v in p.sum(dim=1).tolist()])",
        ["[2.1119, 0.8881]", "[1.0, 1.0]", "[1.5, 1.5]", "[0.5, 0.5]"], 0,
        "dim=0 normalises down each COLUMN, not across each row.",
        "With a (batch, classes) tensor, softmax must use dim=1 (or dim=-1). dim=0 makes each column sum to 1, so each example's 'probabilities' sum to 2.11 and 0.89. No error is raised, so this bug trains a model that quietly compares examples in the batch with each other.",
        topic="softmax", level=3),
    out("import torch\nimport torch.nn.functional as F\nz = torch.tensor([0.0, -200.0])\nprint(torch.log(torch.softmax(z, 0)).tolist(), F.log_softmax(z, 0).tolist())",
        ["[0.0, -inf] [0.0, -200.0]", "[0.0, -200.0] [0.0, -200.0]", "[0.0, nan] [0.0, -200.0]", "[-0.6931, -0.6931] [0.0, -200.0]"], 0,
        "e^-200 is far below the smallest float32 (about 1e-45).",
        "softmax gives exactly 0 for the second class (underflow), and log(0) = -inf. A loss built on it becomes inf and gradients become nan. log_softmax computes z - logsumexp(z) directly, giving -200 exactly. That's why CrossEntropyLoss works on logits, and why you never write torch.log(torch.softmax(...)).",
        topic="softmax", level=4),
    tf("If your loss is torch.softmax(logits, dim=-1).sum(), every gradient with respect to the logits is (essentially) zero.",
       True,
       "What does the sum of softmax outputs always equal?",
       "The probabilities always sum to 1 whatever the logits are, so this 'loss' is constant and its gradient is 0. It's a contrived example, but it shows why you must take the true class's log-probability (cross-entropy). A loss that ignores the label can't teach anything.",
       topic="softmax", level=4),
    tf("A network with several Linear layers and NO activation anywhere except a sigmoid on the final output can solve XOR.",
       False,
       "What do the stacked Linear layers collapse to?",
       "The linear layers collapse into one w . x + b, and a sigmoid on top is just logistic regression with a single straight boundary. Non-linearity must sit BETWEEN layers (in the hidden layers) for depth to help.",
       topic="nonlinearity", level=3),
    mcq("What do the decision boundaries of a ReLU MLP look like?",
        ["Straight pieces joined at kinks",
         "Smooth curves without any kinks",
         "One single straight line or plane",
         "Steps parallel to the input axes"], 0,
        "What does a sum of several ReLU curves look like?",
        "Each ReLU unit splits input space with a hyperplane, and the network is linear inside each region. So a ReLU net is a continuous piecewise-linear function. More units and depth give more regions (exponentially more with depth), which is how a curved boundary gets approximated.",
        topic="nonlinearity", level=3),
    # ------------------------------------------- more: gradients, shapes, init
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nnet = nn.Sequential(nn.Linear(3, 8, bias=False), nn.ReLU(), nn.Linear(8, 1, bias=False))\nx = torch.randn(5, 3)\nprint(torch.allclose(net(2 * x), 2 * net(x), atol=1e-6), torch.allclose(net(-x), -net(x), atol=1e-6))",
        ["True False", "True True", "False False", "False True"], 0,
        "relu(2a) = 2 relu(a), but relu(-a) is not -relu(a).",
        "A bias-free ReLU net is positively homogeneous: scaling the input by c > 0 scales the output by c. Flipping the sign does not just flip the output, because ReLU is not symmetric. So the network is non-linear, but it's piecewise linear along every ray from the origin. Biases break the scaling property.",
        topic="nonlinearity", level=4),
    out("import torch\nx = torch.tensor(0.0, requires_grad=True)\nh = x\nfor _ in range(10):\n    h = torch.sigmoid(h)\nh.backward()\nprint(f'{x.grad.item():.1e}')",
        ["3.9e-07", "9.5e-07", "2.5e-01", "1.0e+00"], 0,
        "Only the first layer sees input 0; the later ones see inputs around 0.6-0.7, where the slope is below 0.25.",
        "The gradient is a product of 10 sigmoid slopes. The first is 0.25 and the rest are about 0.22-0.23 (sigmoid'(0.66) is about 0.22), so the product is 3.9e-07, even smaller than 0.25^10 = 9.5e-07. This is vanishing gradient in ten lines: early layers of a deep sigmoid net hardly learn.",
        topic="act-gradients", level=3),
    out("import torch\nh = torch.tensor([[0.0, 1.0, 0.0],\n                  [0.0, 2.0, 0.5],\n                  [0.0, 0.0, 0.0]])\ndead = (h == 0).all(dim=0)\nprint(dead.tolist(), round(dead.float().mean().item(), 4))",
        ["[True, False, False] 0.3333", "[True, False, True] 0.6667", "[False, False, True] 0.3333", "[True, True, True] 1.0"], 0,
        "Rows are examples, columns are units. A unit is dead only if it is 0 for EVERY example.",
        "Unit 0 is zero in all rows: dead. Unit 2 is zero for 2 of 3 examples but fires on one, so it still gets gradient. That's normal ReLU sparsity, not death. Measuring 'fraction of zeros' instead of 'all zero over the batch' overstates the problem.",
        topic="act-gradients", level=3),
    mcq("In a deep network, each layer's backward pass multiplies the gradient by a factor of about 1.5. What happens, and what are the standard fixes?",
        ["The gradient explodes; clip it, lower the lr, or add normalisation",
         "The gradient explodes; raise the lr, or remove the normalisation",
         "The gradient vanishes; raise the lr, or swap sigmoid for ReLU",
         "The gradient vanishes; add residual connections or better init"], 0,
        "A repeated product of numbers above 1...",
        "Repeated multiplication is unstable both ways: factors < 1 vanish and factors > 1 explode (1.5^50 is about 6e8). Exploding gradients show up as sudden loss spikes and NaN. Clipping and a lower lr limit the step; good init and LayerNorm/BatchNorm keep the per-layer factor near 1.",
        topic="act-gradients", level=3),
    mcq("Why do residual connections (y = x + f(x)) make very deep networks trainable?",
        ["The identity path adds 1 to the derivative, so gradients reach early layers",
         "The identity path skips the activations, so no unit's output is ever 0",
         "The identity path halves the parameter count, so there is less to train",
         "The identity path makes the loss convex, so any depth finds the minimum"], 0,
        "Differentiate x + f(x) with respect to x.",
        "dy/dx = 1 + f'(x). Without the skip, the gradient is a product of many per-layer factors, which can vanish. With skips, there is always a '+1' path, a gradient highway from the loss to every layer, even when f'(x) is tiny. That's why ResNets and every standard transformer block use residuals around both the attention and the MLP.",
        diagram="""
 x ----------------(+)--> y
  \\               /
   `--> f(x) ----'      dy/dx = 1 + f'(x)
""",
        topic="act-gradients", level=4),
    out("import torch\nimport torch.nn as nn\nlayer = nn.Linear(3, 2)\nprint(tuple(layer(torch.ones(3)).shape))",
        ["(2,)", "(1, 2)", "(3, 2)", "RuntimeError"], 0,
        "nn.Linear works on the last dimension; the input here has no batch dimension.",
        "A 1-D input of shape (3,) is treated as a single example and gives (2,). There is no implicit batch dimension added. Code that later indexes out[:, 0] will then break, so add .unsqueeze(0) when you predict one example with a model built for batches.",
        topic="layers-mlp", level=2),
    mcq("Your data batch is (32, 32): 32 examples with 32 features. By mistake you pass x.T to nn.Linear(32, 10). What happens?",
        ["It runs and returns (32, 10), but each row mixes up all the examples",
         "It runs and returns (32, 10), because nn.Linear transposes x back",
         "It runs and returns (10, 32), with one column for each example",
         "It raises a RuntimeError, because the features are on the wrong axis"], 0,
        "Shape checks only compare sizes, and both sizes are 32.",
        "With square shapes, the transposed tensor has a valid shape, so nothing complains: each 'example' is now one feature read across the whole batch. Loss may even go down a little. Defensive habits: avoid batch size == feature size in tests, assert shapes, and give dimensions names in comments. It's the ML version of swapping two same-typed function arguments.",
        analogy="Like calling transfer(to_account, from_account) when both are strings: the type checker is happy and the money goes the wrong way.",
        topic="layers-mlp", level=4),
    fill("nn.Linear(256, 64, bias=False) has ____ parameters.",
         "16384",
         "No bias, so only in * out.",
         "256 * 64 = 16,384. With the default bias=True it would be 16,448. bias=False is common right before a normalisation layer, which has its own shift.",
         topic="param-count", level=2),
    out("import torch.nn as nn\nnet = nn.Sequential(nn.Linear(4, 4), nn.Linear(4, 4))\nnet[1].weight = net[0].weight\nprint(sum(p.numel() for p in net.parameters()))",
        ["24", "40", "20", "32"], 0,
        "parameters() yields each shared Parameter only once.",
        "Weights are tied: one 4x4 matrix (16) plus two separate biases (4 + 4) = 24. Without tying it would be 40. Tied input/output embeddings in language models save |vocab| * d_model parameters this way. Counting each module separately (summing per-layer counts) overstates the size.",
        topic="param-count", level=4),
    mcq("A model has 300M parameters. You freeze 250M of them and train the other 50M with Adam, all in float32. Roughly how much GPU memory do weights, gradients and optimizer state need, before activations?",
    ["About 1.8 GB", "About 1.2 GB", "About 1.4 GB", "About 4.8 GB"], 0,
    "Count the bytes per parameter for each of the two groups.",
    "A frozen parameter needs only its value: 250M x 4 bytes = 1.0 GB. A trained one needs its value, its gradient and Adam's two running averages: 50M x 16 bytes = 0.8 GB. Total 1.8 GB. Training everything would need 4.8 GB, 1.2 GB counts the weights alone, and 1.4 GB forgets Adam's averages. This is why freezing layers, or LoRA, makes fine-tuning fit on a small GPU.",
    diagram="""            value  grad   m    v
 frozen       4      -    -    -    x 250M = 1.0 GB
 trained      4      4    4    4    x  50M = 0.8 GB""",
    topic="param-count", level=4),
    mcq("A binary classifier will see about 1% positives. A common tip is to initialise the output layer's bias to log(p / (1 - p)) with p = 0.01. Why, and what is the value?",
        ["About -4.6, so the first predictions match the 1% base rate",
         "About -2.0, so the first predictions match the 1% base rate",
         "About +4.6, so the first predictions favour the rare class",
         "About -0.01, so the first predictions are close to neutral"], 0,
        "What should the sigmoid of the bias equal? Use the natural log.",
        "log(0.01 / 0.99) = -4.595, and sigmoid(-4.595) = 0.01 (-2.0 comes from using log10). With b = 0 the model starts at p = 0.5, the initial loss is far higher, and the first steps go into just learning 'say no', often with a 'hockey-stick' loss curve. Matching the prior removes that. The same idea works for regression: set the output bias to the target mean.",
        topic="output-layer", level=4),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nw = torch.empty(500, 1000)\nnn.init.kaiming_normal_(w, nonlinearity='relu')\nprint(round(w.std().item(), 3))",
        ["0.045", "0.032", "0.002", "1.0"], 0,
        "He init: std = sqrt(2 / fan_in), and fan_in is the second dimension here.",
        "The weight is (out=500, in=1000), so fan_in = 1000 and std = sqrt(2/1000) = 0.0447. The sample std prints 0.045. 0.032 = sqrt(1/1000) (no ReLU gain). Mixing up fan_in and fan_out would give sqrt(2/500) = 0.063.",
        topic="init", level=3),
    out("import torch\ntorch.manual_seed(0)\nfor s in (1.0, 0.1):\n    h = torch.randn(256, 100)\n    for _ in range(5):\n        h = h @ (torch.randn(100, 100) * s)\n    print(f'{h.std().item():.1e}')",
        ["9.5e+04\n1.0e+00", "1.0e+00\n1.0e+00", "5.0e+00\n5.0e-01", "1.0e+05\n1.0e-05"], 0,
        "Each layer sums 100 products. With weight std s, the output std is about sqrt(100) * s times the input std.",
        "With s = 1, every layer multiplies the spread by about 10, so 5 layers give about 1e5. With s = 0.1 = 1/sqrt(fan_in), the factor is about 1 and the signal keeps std near 1. This is the whole argument behind Xavier/He init: pick Var(w) so that fan_in * Var(w) (times the activation's gain) equals 1.",
        topic="init", level=4),
    tf("Initialising the biases (not the weights) of hidden layers to zero is standard and safe.",
       True,
       "What breaks the symmetry between neurons?",
       "The random weights already make every neuron different, so zero biases don't cause symmetry problems. PyTorch's nn.Linear uses a small uniform bias by default, but many libraries (and most transformer code) zero them. The 'never init to zero' rule is about weights.",
       topic="init", level=3),
    fill("He (Kaiming) initialisation for ReLU layers uses Var(w) = ____ / fan_in.",
         "2",
         "ReLU throws away about half of the signal; make up for it.",
         "Var(w) = 2 / fan_in. The factor 2 makes up for ReLU zeroing about half its inputs, which halves the second moment. Xavier's 1 / fan_in-style scale (2 / (fan_in + fan_out)) is for symmetric activations like tanh.",
         topic="init", level=3),
    mcq("GPT-2 scales the initial weights of each residual block's output projection by 1/sqrt(N), where N is the number of residual layers. Why?",
        ["Each block adds to the stream, so its variance would grow with N",
         "Each block multiplies the stream, so its variance would shrink with N",
         "Each block shares its weights, so N gradients would add up in one place",
         "Each block normalises its output, so N of them would erase the signal"], 0,
        "How does the spread of a sum depend on the number of terms?",
        "The residual stream is x + f1 + f2 + ... + fN. If each f has variance v, the total grows like N*v and activations blow up in deep stacks. Shrinking each block's output weights by 1/sqrt(N) cancels that. Same variance-preservation idea as Xavier/He, applied to depth instead of width.",
        topic="init", level=4),

    # ------------------------------------------------- round 3 type mix (14-Dec-2026)
    fill("A classifier's raw output scores, before softmax or sigmoid turns them into probabilities, are called ____.",
         "logits",
         "PyTorch loss functions like CrossEntropyLoss expect exactly these as input.",
         "Logits are the unnormalised scores straight out of the last Linear layer: any real number, not summing to 1. Softmax (or sigmoid) turns them into probabilities. In PyTorch the model usually returns logits and the loss applies the softmax itself, so if you see a variable named 'logits' you know it is NOT probabilities yet. Feeding probabilities into CrossEntropyLoss is a classic silent bug.",
         topic="softmax", level=1),
    mcq("A layer is nn.Linear(3, 2). How many neurons does this layer contain?",
        ["2",
         "3",
         "6",
         "8"], 0,
        "What does one neuron produce?",
        "A neuron = one weighted sum + bias = one output. nn.Linear(3, 2) gives 2 outputs, so it is 2 neurons, each with 3 weights and 1 bias (8 parameters in total). The 3 inputs are just the data coming in; they are not neurons of this layer. Counting weights (6) as neurons is the usual mix-up.",
        diagram="""inputs        neurons (this layer)
 x1 ---+----> [ n1: w11*x1+w12*x2+w13*x3+b1 ] -> y1
 x2 ---+
 x3 ---+----> [ n2: w21*x1+w22*x2+w23*x3+b2 ] -> y2
3 inputs, 2 neurons, 2 outputs""",
        topic="layers-mlp", level=1),
    fill("nn.Linear connects every input to every output, so a stack of them is often called a fully ____ network.",
         "connected",
         "Think 'FC layer' or 'dense layer'.",
         "Fully connected (also 'dense', 'FC'): every output neuron has a weight for every input. That is why an MLP is also called a fully connected network. A CNN, by contrast, connects each output only to a small local patch of the input, which is how it saves parameters on images.",
         analogy="Like a group chat where everyone can message everyone, versus a CNN that only talks to the neighbours.",
         topic="layers-mlp", level=1),
    tf("During training, backprop and the optimizer change the weights and biases, but the number of layers, the layer sizes and the choice of activation stay fixed.",
       True,
       "What exactly does optimizer.step() update?",
       "Training only updates parameters (weights and biases). The architecture (how many layers, how wide, which activation) is a design choice you make before training: a hyperparameter. If you want to try a different shape, you change the code and train again.",
       analogy="The architecture is your source code; the weights are the config values that a long-running job tunes. The job never rewrites the code.",
       topic="backprop-neuron", level=1),
    mcq("You build a spam classifier MLP: input -> hidden -> hidden -> one output. What is the standard choice of activations?",
        ["ReLU in the hidden layers, sigmoid on the output",
         "Sigmoid in the hidden layers, ReLU on the output",
         "Softmax in the hidden layers, sigmoid on the output",
         "No activation in the hidden layers, sigmoid on the output"], 0,
        "What does a hidden layer need from its gradient, and the output from its range?",
        "Hidden layers use ReLU/GELU because they pass a gradient of 1 (or close to it) for positive inputs and train fast. The output must be a probability of 'spam', so it uses sigmoid (in PyTorch you usually return the raw logit and let BCEWithLogitsLoss apply it). Sigmoid in hidden layers trains slowly (vanishing gradients); softmax there makes the units compete; no hidden activation collapses the whole net to logistic regression; ReLU on the output can't express a probability.",
        topic="activations", level=2),
    fill("nn.Linear(100, 10) has 100 x 10 = 1000 weights plus ____ biases.",
         "10",
         "One bias per neuron. How many neurons (outputs) are there?",
         "There is one bias per output neuron, so 10 biases, for 1010 parameters in total. The trap is giving 100 (one per input): inputs don't own biases, neurons do. Interview shortcut: params = in * out + out.",
         topic="param-count", level=2),
    fill("In a custom nn.Module, the first line of __init__ must be ____ before you assign any layers.",
         "super().__init__()",
         "The parent class needs to set up its internal bookkeeping first.",
         "super().__init__() runs nn.Module's own setup (the dictionaries that track parameters, submodules and buffers). Forget it and the first self.fc = nn.Linear(...) fails with AttributeError: cannot assign module before Module.__init__() call. Then __init__ CREATES the layers, and forward() USES them.",
         analogy="Like calling super() in a React class component constructor before touching this.state.",
         topic="nn-module", level=2),
    tf("In gradient descent, if dL/dw for a weight is positive, the update w = w - lr * dL/dw makes that weight smaller.",
       True,
       "A positive slope means increasing w increases the loss.",
       "A positive gradient says 'the loss goes up if w goes up', so the step moves w down. A negative gradient moves w up. The size of the step is lr times the gradient. This is the whole job of the backprop gradient: it tells each weight which way to move and roughly how hard.",
       topic="backprop-neuron", level=2),
    fill("SiLU, x * sigmoid(x), is also known by another name: the ____ activation.",
         "swish",
         "It was found by an automated search and named after a sound.",
         "SiLU = swish (with beta = 1); PyTorch's docs say so directly. It is the gate inside SwiGLU ('Swish-Gated Linear Unit'), which LLaMA-style LLMs use in their MLP blocks. Knowing both names helps when a paper says swish and the code says nn.SiLU.",
         topic="gated-acts", level=2),
    mcq("Training with a very high learning rate, many hidden ReLU units suddenly output 0 for every example and never recover. What most likely happened?",
        ["A huge update made their inputs negative for all data, where ReLU's slope is 0",
         "A huge update made their outputs overflow, and the overflow was stored as 0",
         "A huge update set their weights to exactly 0, where ReLU has no derivative",
         "A huge update saturated the output softmax, which switches hidden units off"], 0,
        "What would keep the next update from repairing the unit?",
        "That is dying ReLU. One big step (high lr, or a bad gradient spike) moves the bias strongly negative, so w . x + b < 0 for the whole dataset. The output is 0 and the local gradient is 0, so the weights get zero updates forever: a dead unit. Fixes: lower lr or warm-up, Leaky ReLU/GELU, sensible init. Seeing a sudden jump in 'fraction of zero activations' after an lr spike is the tell.",
        diagram="""ReLU and its gradient
 out |      /          grad |     ______ 1
     |     /                |    |
  ___|____/___         ____0|____|
     0      z               0      z
dead unit: z < 0 for ALL inputs -> grad 0 -> no update""",
        topic="act-gradients", level=3),
    mcq("Softmax is standard on a classifier's output, but almost never used as the activation of a hidden layer. Why?",
        ["Its outputs must sum to 1, so features can't all be strong at once",
         "Its outputs are linear in the inputs, so stacked layers would collapse",
         "Its outputs can't be differentiated, so backpropagation would stop there",
         "Its outputs are rounded to 0 or 1, so the next layer loses the detail"], 0,
        "What does a hidden layer want when a photo shows wheels AND windows?",
        "A hidden layer is a set of feature detectors that should fire independently ('has wheels' AND 'has windows'). Softmax forces a fixed budget of 1 shared across all units, so one unit rising pushes the others down; it also costs an exp per unit and squashes gradients. At the output, that competition is exactly right for 'pick one class'. Softmax is differentiable and non-linear. Attention uses it inside transformers, but there it is choosing WHERE to look, which is again a 'shares of 1' job.",
        analogy="Softmax is a pie chart: great for 'what share does each class get', useless for 'how much of each ingredient is present'.",
        topic="softmax", level=3),
    mcq("Two layers with no activation: h = W1 x + b1, then y = W2 h + b2. Written as one layer y = W x + b, what is b?",
        ["W2 b1 + b2",
         "W1 b2 + b1",
         "b1 + b2",
         "b2"], 0,
        "Substitute h into the second line and expand.",
        "y = W2(W1 x + b1) + b2 = (W2 W1) x + (W2 b1 + b2). So the stack is exactly one Linear layer with W = W2 W1 and b = W2 b1 + b2. The first bias does not vanish, it gets transformed by W2. This is the algebra behind 'no activation means depth is useless': you paid for two layers of parameters and got the power of one.",
        diagram="""x -> [W1, b1] -> h -> [W2, b2] -> y
            (no activation)
      ==  x -> [ W2 W1 , W2 b1 + b2 ] -> y
             one Linear layer""",
        topic="nonlinearity", level=3),
    tf("Initialising every weight to the same small non-zero constant (say 0.01) avoids the symmetry problem that all-zero weights cause.",
       False,
       "If two neurons start with identical weights and see identical inputs, what are their gradients?",
       "Any identical value has the same problem as zero: every neuron in the layer computes the same output, gets the same gradient and takes the same step, so they stay clones forever. The cure is RANDOM init (different starting values per weight), with a scale chosen by Xavier/He. Zero is just the most famous case of 'all equal'.",
       topic="init", level=3),
    fill("To keep a fixed (non-trained) tensor like a causal mask inside a module so it moves with .to(device) and is saved in state_dict, use self.____('mask', tensor).",
         "register_buffer",
         "It is not a Parameter, and a plain attribute is ignored by .to() and state_dict.",
         "self.register_buffer('mask', t) makes it a buffer: saved in state_dict and moved by .to()/.cuda(), but not returned by parameters(), so the optimizer never touches it. A plain self.mask = t stays on the CPU after model.to('cuda') and causes a device-mismatch error in forward. nn.Parameter would be wrong too: the optimizer would 'train' your mask.",
         topic="nn-module", level=4),
    tf("A network with one hidden layer of H ReLU units and a single scalar input computes a piecewise-linear function with at most H + 1 straight pieces.",
       True,
       "Where can each ReLU unit put a 'bend' in the output?",
       "Each hidden unit max(0, w*x + b) has one kink at x = -b/w, and the output is a weighted sum of these, so there are at most H bends and H + 1 linear pieces. This is universal approximation in plain words: with enough units you can trace any continuous curve (like sin x on a range) as closely as you like with straight segments. It also shows the cost: a wiggly target needs many units, and depth can create far more pieces per parameter.",
       diagram="""ReLU net with H = 3: up to 3 bends, 4 pieces
y |        ___
  |   /\\  /
  |  /  \\/
  |_/________ x""",
       topic="nonlinearity", level=4),
    mcq("nn.Linear(in, out) stores its weight with shape (out, in), not (in, out), and computes x @ W.T + b. Why is this layout sensible?",
        ["Row W[i] holds one neuron's weights, matching y = W x + b",
         "Row W[i] holds one input's weights, matching y = x W + b",
         "Row W[i] holds one example's weights, matching the batch",
         "Column W[:, i] holds one neuron's weights, matching x @ W.T"], 0,
        "In y = W x + b, which numbers of W go into y[i]?",
        "Row i of W holds the 'in' weights of output neuron i, so W[i] is a neuron and W @ x is the textbook formula. With a batch stored as rows (batch, in), the same thing is x @ W.T, and .T just swaps strides (no data moved). The practical consequence: when you load weights from another framework (TensorFlow/Keras stores (in, out)) you must transpose them, and if in == out a missing transpose fails silently.",
        topic="layers-mlp", level=4),
]
