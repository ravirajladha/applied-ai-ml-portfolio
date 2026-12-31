from helpers import mcq, tf, out, fill, lesson

SUBJECT = "dl-training"

TOPICS = [
    ("fwd-bwd", "Forward/backward pass, chain rule, computational graphs"),
    ("autograd", "Autograd: requires_grad, .grad, backward, zero_grad"),
    ("loop-arith", "Epochs, batches, iterations and DataLoader"),
    ("modes", "train vs eval mode, torch.no_grad"),
    ("normalization", "BatchNorm and LayerNorm"),
    ("dropout", "Dropout"),
    ("curves", "Reading loss curves: overfitting, underfitting, early stopping"),
    ("grad-health", "Exploding/vanishing gradients and clipping"),
    ("precision-memory", "Mixed precision (fp16/bf16) and GPU memory"),
    ("checkpoint-repro", "Checkpointing and reproducibility"),
    ("debugging", "Debugging a training loop"),
    ("grad-accum", "Gradient accumulation for large effective batches"),
    ("loop-anatomy", "The PyTorch training loop, line by line"),
    ("optim-wd", "Optimizers, momentum and weight decay vs L2"),
    ("lr-schedule", "Learning-rate schedulers and warmup"),
]

LESSONS = {
    "fwd-bwd": lesson(
        "Every training step has two halves: a forward pass that makes a prediction and a backward pass "
        "that works out how to improve it. Once you can follow both, a training loop stops being magic.",
        ["The forward pass sends the input through the layers to get a prediction, then computes the loss, "
         "one number that says how wrong the prediction is.",
         "The backward pass computes a gradient for every weight: how much the loss would change if that "
         "weight changed a little. It does not change any weight.",
         "Backpropagation is the chain rule: when the loss depends on a weight through several steps, "
         "multiply the local derivative of each step, working from the loss back to the weight.",
         "During the forward pass PyTorch records each operation in a graph (every result keeps a "
         "`grad_fn`), and `backward()` walks that graph in reverse.",
         "One backward sweep gives the gradients of all weights and costs about as much as one or two "
         "forward passes, but it needs the values saved in the forward pass, so training uses more memory."],
        example="""
import torch
x = torch.tensor(1.0, requires_grad=True)
u = 3 * x                # forward: u = 3
z = u ** 2               # forward: z = 9
z.backward()             # backward: chain rule
print(z.item())          # 9.0
# dz/dx = dz/du * du/dx = (2 * 3) * 3
print(x.grad.item())     # 18.0
print(type(z.grad_fn).__name__)   # PowBackward0
""",
        trap="The backward pass does not update the weights. It only fills in the gradients; the weights "
             "change later, when the optimizer takes its step."),
    "autograd": lesson(
        "Autograd is the part of PyTorch that computes gradients for you. Four names cover most of it: "
        "`requires_grad`, `backward()`, `.grad` and `zero_grad()`.",
        ["`requires_grad=True` tells PyTorch to record the operations on a tensor so it can compute "
         "gradients for it; plain tensors default to `False`, model parameters to `True`.",
         "A result computed from a tracked tensor is tracked too, which is how the graph grows from the "
         "weights up to the loss.",
         "After `loss.backward()`, each parameter's `.grad` holds the gradient of the loss with respect to "
         "it, in the same shape as the parameter.",
         "`backward()` adds to `.grad` instead of replacing it, so you must clear the gradients once per "
         "training step with `optimizer.zero_grad()`.",
         "Only leaf tensors (ones you created directly, such as parameters) keep `.grad`; in-between "
         "results show `None`, and `backward()` with no argument needs a single-number output."],
        example="""
import torch
w = torch.tensor(2.0, requires_grad=True)
(w * 5).backward()
print(w.grad.item())   # 5.0
(w * 5).backward()     # adds, does not replace
print(w.grad.item())   # 10.0
w.grad = None          # what zero_grad() does
(w * 5).backward()
print(w.grad.item())   # 5.0
""",
        trap="Leaving out `zero_grad()` raises no error. Gradients from earlier batches keep adding up, so "
             "each update uses the sum of all past gradients and the steps become wrong and far too large."),
    "loop-arith": lesson(
        "Epoch, batch and iteration are the units every training log and every schedule is counted in. "
        "With one division you can say how many weight updates a run will make.",
        ["A batch is the small group of examples the model processes together, and `batch_size` is how "
         "many examples are in it.",
         "One iteration (or step) is one batch going through forward, backward and one weight update; one "
         "epoch is one full pass over the dataset, which takes many iterations.",
         "Iterations per epoch = ceil(N / batch_size), because the leftover examples form a smaller last "
         "batch; `len(loader)` gives this number, and `drop_last=True` drops that batch (floor).",
         "Total steps = epochs x iterations per epoch, and this is the number a per-batch learning-rate "
         "schedule must be given.",
         "A `DataLoader` stacks examples from a `Dataset` into batches; shuffle the training data every "
         "epoch, and keep validation in a fixed order."],
        example="""
import torch
from torch.utils.data import TensorDataset, DataLoader
ds = TensorDataset(torch.zeros(250, 2))
loader = DataLoader(ds, batch_size=64)
print(len(loader))         # 4 = ceil(250 / 64)
sizes = [b[0].shape[0] for b in loader]
print(sizes)               # [64, 64, 64, 58]
print(5 * len(loader))     # 20 steps in 5 epochs
""",
        trap="An epoch is not an iteration. Passing the number of epochs where a schedule expects the "
             "number of steps (or the other way round) makes the learning rate change at the wrong speed."),
    "modes": lesson(
        "A PyTorch model has a training mode and an evaluation mode, and gradient tracking is a separate "
        "switch. Setting both correctly is what makes validation results trustworthy.",
        ["`model.train()` and `model.eval()` run no training or evaluation; they only set a flag "
         "(`training`) on every layer of the model.",
         "Only layers that behave differently in training read that flag: in eval mode dropout is switched "
         "off and BatchNorm uses its saved running statistics instead of the current batch.",
         "`torch.no_grad()` is the other switch: inside the block PyTorch records no graph, which saves "
         "memory and time, and results have `requires_grad=False`.",
         "The two switches are independent, so evaluation uses both: `model.eval()` and then the loop "
         "inside `with torch.no_grad():`.",
         "The flag stays set until you change it, so call `model.train()` again before the next training "
         "epoch."],
        example="""
import torch
import torch.nn as nn
net = nn.Sequential(nn.Linear(2, 2), nn.Dropout(0.5))
x = torch.ones(1, 2)
net.eval()                         # dropout off
print(net(x).requires_grad)        # True: still tracked
with torch.no_grad():              # no graph recorded
    print(net(x).requires_grad)    # False
net.train()                        # back to training
print(net[1].training)             # True
""",
        trap="`model.eval()` does not stop gradient tracking, and `torch.no_grad()` does not switch dropout "
             "off. Using only one of them gives either wasted memory or randomly changing predictions."),
    "normalization": lesson(
        "Normalisation layers keep the numbers that flow between layers on a steady scale, which makes "
        "deep networks train faster and more reliably. The two you will meet most are BatchNorm and LayerNorm.",
        ["Both subtract a mean and divide by a standard deviation, so the values come out with mean about "
         "0 and spread about 1, then apply a learnable scale (gamma) and shift (beta).",
         "BatchNorm computes the mean and variance of each feature across the examples in the batch, so "
         "its output for one example depends on the others in that batch.",
         "LayerNorm computes them for each example across its own features, so it needs no batch and "
         "behaves the same in training and evaluation.",
         "In eval mode BatchNorm stops using the batch and uses running averages of the mean and variance "
         "that it collected during training.",
         "Transformers use LayerNorm because sentences vary in length and batches can be tiny, which "
         "makes batch statistics unreliable."],
        example="""
import torch
import torch.nn as nn
x = torch.tensor([[1.0, 10.0], [3.0, 30.0]])
bn = nn.BatchNorm1d(2)    # per column (feature)
ln = nn.LayerNorm(2)      # per row (example)
r = lambda t: [[round(v, 2) for v in row] for row in t]
print(r(bn(x).tolist()))  # [[-1.0, -1.0], [1.0, 1.0]]
print(r(ln(x).tolist()))  # [[-1.0, 1.0], [-1.0, 1.0]]
""",
        trap="BatchNorm in training mode cannot work with a batch of one example: the variance of a single "
             "value is 0, and `nn.BatchNorm1d` raises a `ValueError`. Very small batches give noisy statistics."),
    "dropout": lesson(
        "Dropout is a simple way to reduce overfitting, which is when a model memorises its training data "
        "and does worse on new data. It works by making the network a little unreliable on purpose while it trains.",
        ["During training, `nn.Dropout(p)` sets each input value to zero with probability `p`, choosing a "
         "new random set on every forward pass.",
         "Because any unit may vanish, the network cannot lean on a single unit and has to spread what it "
         "learns, which helps it generalise.",
         "The values that survive are multiplied by 1 / (1 - p) during training, so the average size of "
         "the output stays the same (this is called inverted dropout).",
         "In eval mode dropout does nothing at all: the output equals the input, so predictions are "
         "repeatable.",
         "Since dropout makes training harder but is off in evaluation, validation loss can be a little "
         "lower than training loss without anything being wrong."],
        example="""
import torch
import torch.nn as nn
torch.manual_seed(0)
drop = nn.Dropout(p=0.2)
x = torch.ones(6)
print(drop(x).tolist())   # training mode
# [1.25, 1.25, 0.0, 1.25, 1.25, 1.25]
drop.eval()
print(drop(x).tolist())   # eval: unchanged
# [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
""",
        trap="PyTorch does not rescale outputs at prediction time. The 1 / (1 - p) scaling happens in "
             "training, and eval is a plain pass-through; forgetting `model.eval()` leaves dropout on and "
             "predictions random."),
    "curves": lesson(
        "Plotting training loss and validation loss against epochs is the quickest health check for a "
        "model. The shape of the two curves tells you whether to train longer, stop, or change the model.",
        ["Training loss is measured on the data the model learns from; validation loss is measured on "
         "held-out data it never trains on, so it shows how well the model generalises.",
         "Overfitting looks like this: training loss keeps falling while validation loss turns and starts "
         "to rise, because the model is memorising the training set.",
         "Underfitting looks like this: both losses stay high and close together, because the model is "
         "too simple, the learning rate is wrong, or training was too short.",
         "Early stopping watches validation loss, keeps the weights from the best epoch, and stops after "
         "`patience` epochs in a row with no improvement.",
         "Validation loss below training loss is common and not a bug by itself, because dropout and "
         "data augmentation are active only in training."],
        example="""
epoch  train  val
  1    0.90   0.95
  2    0.60   0.70
  3    0.45   0.62   <- best val: keep these weights
  4    0.35   0.66   val rising: overfitting starts
  5    0.25   0.74
patience = 2 -> stop after epoch 5, restore epoch 3
""",
        lang="text",
        trap="Do not pick the stopping epoch with the test set. That is a choice made from the test data, "
             "so the test score you report afterwards looks better than it really is; use a validation split."),
    "grad-health": lesson(
        "In a deep network the gradient reaching the early layers is a product of many factors, one per "
        "layer. That product can blow up or shrink to nothing, and each case has clear symptoms and fixes.",
        ["Exploding gradients: when the factors are larger than 1 the product grows very fast with depth, "
         "so updates are huge and the loss spikes or turns into `inf` or NaN.",
         "Vanishing gradients: when the factors are smaller than 1 the product shrinks towards 0, so the "
         "early layers barely learn and the loss hardly moves.",
         "Gradient clipping with `clip_grad_norm_(params, max_norm)` shrinks all gradients together so "
         "their combined length is at most `max_norm`; the direction is kept.",
         "Clipping goes after `loss.backward()` and before `optimizer.step()`, and the function returns "
         "the norm measured before clipping, which is worth logging.",
         "Clipping cannot enlarge a tiny gradient; vanishing gradients are handled with ReLU-type "
         "activations, residual (skip) connections, normalisation layers and good initialisation."],
        example="""
import torch
print(f"{1.2 ** 100:.1e}")    # 8.3e+07  explodes
print(f"{0.8 ** 100:.1e}")    # 2.0e-10  vanishes
p = torch.nn.Parameter(torch.zeros(2))
p.grad = torch.tensor([6.0, 8.0])        # length 10
clip = torch.nn.utils.clip_grad_norm_
n = clip([p], max_norm=2.0)
print(n.item())                          # 10.0
print([round(g, 4) for g in p.grad.tolist()])
# [1.2, 1.6]  same direction, length 2
""",
        trap="Clipping after `optimizer.step()` does nothing useful: the weights have already moved using "
             "the unclipped gradients. Clip between `backward()` and `step()`."),
    "precision-memory": lesson(
        "How many bytes each number takes decides whether a model fits on your GPU. Mixed precision "
        "halves that cost for much of the work, but the smaller number formats have limits you must know.",
        ["A `float32` number takes 4 bytes; `float16` (fp16) and `bfloat16` (bf16) take 2 bytes, so the "
         "same weights need half the memory.",
         "Weight memory = number of parameters x bytes per number: 100 million `float32` weights take "
         "about 400 MB, and about 200 MB in a 16-bit format.",
         "The memory for saved activations grows with batch size, so the first fix for an out-of-memory "
         "error is a smaller batch.",
         "fp16 has a narrow range: values above 65504 overflow to `inf`, and very small gradients round "
         "to 0. bf16 has the range of `float32` but keeps only about 3 significant digits.",
         "Training with fp32 Adam needs about 16 bytes per parameter before activations: the weights, the "
         "gradients and Adam's two moving averages, 4 bytes each."],
        example="""
import torch
for dt in (torch.float32, torch.float16, torch.bfloat16):
    print(torch.zeros(1, dtype=dt).element_size())
# 4, then 2, then 2 (bytes per number)
big = torch.tensor(1e5)
print(big.half().item())       # inf: above fp16's max
print(big.bfloat16().item())   # 99840.0: fits, rounded
tiny = torch.tensor(1e-9)
print(tiny.half().item())      # 0.0: underflow
""",
        trap="fp16 is not a free saving. A value above 65504 becomes `inf` and a tiny gradient becomes 0 "
             "with no error raised, which is why fp16 training scales the loss up with a `GradScaler`."),
    "checkpoint-repro": lesson(
        "A checkpoint lets you stop a long run and continue later, or ship a trained model. Seeds let you "
        "repeat an experiment. Both save hours when a job crashes or a result must be rechecked.",
        ["A model's learned weights live in `model.state_dict()`, a dictionary that maps each parameter's "
         "name to its tensor.",
         "Save it with `torch.save(model.state_dict(), path)`, and load it into a model built by the same "
         "code with `model.load_state_dict(torch.load(path))`.",
         "Random numbers come from a generator; setting a seed with `torch.manual_seed(n)` restarts it, "
         "so the same seed gives the same random numbers again.",
         "The weights alone are enough for prediction, but to resume training you must also save the "
         "optimizer state, the scheduler state and the current epoch or step.",
         "Even with a seed, GPU runs may not match bit for bit, because some GPU operations are not "
         "deterministic and Python, NumPy and data-loading workers have their own random generators."],
        example="""
import torch
import torch.nn as nn
torch.manual_seed(7)
a = torch.rand(2)
torch.manual_seed(7)             # same seed again
b = torch.rand(2)
print(torch.equal(a, b))         # True
model = nn.Linear(3, 1)
print(list(model.state_dict()))  # ['weight', 'bias']
# save: torch.save(model.state_dict(), "model.pt")
# load: model.load_state_dict(torch.load("model.pt"))
""",
        trap="Saving only the model's `state_dict` is not enough to resume training. The optimizer's "
             "running averages, the learning-rate schedule position and the step count start again from "
             "zero, and the loss often jumps."),
    "debugging": lesson(
        "A training loop can run without any error and still learn nothing. A short, fixed set of checks "
        "finds most of these silent bugs in minutes.",
        ["If the loss does not go down, first check that the weights change at all: `optimizer.step()` "
         "must be called, and nothing may clear the gradients between `backward()` and `step()`.",
         "Next check the learning rate (too small crawls, too large makes the loss jump or grow) and that "
         "every label still belongs to its input.",
         "Know the starting loss: a classifier with C classes that knows nothing has cross-entropy "
         "ln(C), about 2.30 for 10 classes, and a loss stuck there means no learning is happening.",
         "A NaN loss (NaN means 'not a number') comes from exploding values or invalid maths such as "
         "log(0) or 0 / 0; lower the learning rate, clip gradients and check the inputs.",
         "Log the loss with `loss.item()`, a plain number; adding up loss tensors keeps every graph alive "
         "and memory grows step after step."],
        example="""
import torch
w = torch.tensor(1.0, requires_grad=True)
opt = torch.optim.SGD([w], lr=0.1)
loss = (w - 3) ** 2
loss.backward()
print(torch.isfinite(loss).item())  # True: no NaN or inf
print(w.grad.item())                # -4.0: gradient arrived
before = w.item()
opt.step()
print(w.item() != before)           # True: weight moved
""",
        trap="Calling `optimizer.zero_grad()` between `backward()` and `step()` wipes the gradients just "
             "before they are used. No error appears; the weights never move and the loss stays flat."),
    "grad-accum": lesson(
        "Sometimes the batch size you want does not fit in GPU memory. Gradient accumulation gets the "
        "effect of a big batch by adding up the gradients of several small ones before each update.",
        ["It relies on `backward()` adding into `.grad`: run k small batches (micro-batches), call "
         "`backward()` on each, and call `optimizer.step()` only once after the k-th.",
         "Effective batch size = micro-batch size x accumulation steps (x number of GPUs), for example "
         "16 x 4 = 64, while memory use stays that of a batch of 16.",
         "Divide each micro-batch loss by k, so that the summed gradient is the average over all the "
         "examples and not k times too large.",
         "Call `zero_grad()` once per optimizer step, after `step()`, and never inside the micro-batch "
         "loop.",
         "The optimizer steps once every k micro-batches, so a learning-rate schedule must count "
         "optimizer steps, not micro-batches."],
        example="""
import torch
w = torch.tensor(0.0, requires_grad=True)
opt = torch.optim.SGD([w], lr=0.1)
k = 4                              # accumulation steps
for i, g in enumerate([2.0, 4.0, 6.0, 8.0]):
    (w * g / k).backward()         # gradients add up
    if (i + 1) % k == 0:
        print(w.grad.item())       # 5.0: the average
        opt.step()
        opt.zero_grad()
print(round(w.item(), 4))          # -0.5: one step
""",
        trap="If you forget to divide the loss by the number of accumulation steps, the gradient is k "
             "times too large. That acts like a learning rate k times higher and can make training unstable."),
    "loop-anatomy": lesson(
        "Nearly every PyTorch model is trained by the same four calls in a loop. If you can say what each "
        "one does to the gradients and the weights, you can read and debug any training script.",
        ["`optimizer.zero_grad()` clears the old gradients; in PyTorch 2.x it sets each `.grad` to "
         "`None` by default, not to zeros.",
         "The forward pass, `loss = loss_fn(model(x), y)`, makes predictions and scores them with a "
         "single loss number.",
         "`loss.backward()` fills `.grad` for every parameter; it changes no weight.",
         "`optimizer.step()` is the only call that changes the weights, using the values in `.grad` "
         "(for plain SGD: w = w - lr * grad).",
         "`zero_grad()` may sit at the start of the iteration or after `step()`; the one wrong place is "
         "between `backward()` and `step()`."],
        example="""
import torch
torch.manual_seed(0)
x = torch.randn(32, 1)
y = 3 * x + 1                         # the rule to learn
model = torch.nn.Linear(1, 1)
opt = torch.optim.SGD(model.parameters(), lr=0.1)
for _ in range(200):
    opt.zero_grad()                   # 1 clear
    loss = ((model(x) - y) ** 2).mean()   # 2 forward
    loss.backward()                   # 3 gradients
    opt.step()                        # 4 update
print(round(model.weight.item(), 2))  # 3.0
""",
        trap="A loop with no `optimizer.step()`, or with `step()` called before `backward()`, still runs "
             "without errors. The weights do not move (or move using stale gradients), so the loss never "
             "improves."),
    "optim-wd": lesson(
        "Autograd works out the gradients; the optimizer decides how to turn them into weight changes. "
        "Its settings (learning rate, momentum, weight decay) shape how fast and how well a model learns.",
        ["Plain SGD moves each weight against its gradient: w_new = w - lr * grad. With w = 2, grad = 5 "
         "and lr = 0.1 the new weight is 2 - 0.5 = 1.5.",
         "The learning rate `lr` sets the step size: too large and the loss overshoots and diverges, too "
         "small and training crawls.",
         "Momentum keeps a running sum of past gradients (buf = momentum * buf + grad) and steps with "
         "it, so steady directions speed up and zig-zags cancel out.",
         "Weight decay shrinks every weight a little towards 0 on each step to limit overfitting; for "
         "plain SGD it is the same as adding an L2 penalty on the weights to the loss.",
         "For Adam the two are not the same, which is why `torch.optim.AdamW` exists: it applies the "
         "decay directly to the weights and is the usual choice for transformers."],
        example="""
import torch
w = torch.tensor(1.0, requires_grad=True)
opt = torch.optim.SGD([w], lr=0.1, momentum=0.9)
for _ in range(2):
    opt.zero_grad()
    (3 * w).backward()           # gradient is 3 each time
    opt.step()
    print(round(w.item(), 4))    # 0.7, then 0.13
# step 1: buf = 3            w = 1 - 0.3 = 0.7
# step 2: buf = 2.7 + 3      w = 0.7 - 0.57 = 0.13
""",
        trap="`Adam(weight_decay=...)` is not AdamW. Adam mixes the decay into the gradient and then "
             "rescales it, so the same `weight_decay` value can act very differently; use `AdamW` when you "
             "want real weight decay."),
    "lr-schedule": lesson(
        "One fixed learning rate is rarely best for a whole run. A schedule changes it as training goes "
        "on, and a wrong schedule is a common reason a good model trains badly.",
        ["A learning-rate schedule is a rule that changes the learning rate during training, usually "
         "larger early for fast progress and smaller later so the weights can settle.",
         "`StepLR(opt, step_size=s, gamma=g)` multiplies the learning rate by `g` after every `s` calls "
         "to `scheduler.step()`.",
         "Warmup is a short opening phase in which the learning rate climbs from near 0 to its peak, so "
         "the first updates on random weights are not too large.",
         "Call `scheduler.step()` after `optimizer.step()`; the scheduler changes the `lr` stored in the "
         "optimizer, which the next update then uses.",
         "Know what your scheduler counts: one meant to step once per epoch decays far too fast if you "
         "call it once per batch."],
        example="""
import torch
w = torch.zeros(1, requires_grad=True)
opt = torch.optim.SGD([w], lr=1.0)
sched = torch.optim.lr_scheduler.StepLR(
    opt, step_size=3, gamma=0.1)
lrs = []
for epoch in range(7):
    lrs.append(round(opt.param_groups[0]["lr"], 4))
    opt.step()
    sched.step()              # after opt.step()
print(lrs)  # [1.0, 1.0, 1.0, 0.1, 0.1, 0.1, 0.01]
""",
        trap="Putting `scheduler.step()` inside the batch loop when the schedule was planned in epochs "
             "raises no error. The learning rate drops to almost 0 within the first epoch and the model "
             "stops learning."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ fwd-bwd
    mcq("What happens in the 'forward pass'?",
        ["The input flows through the layers to give a prediction",
         "The gradients flow through the layers back to the input",
         "The weights move a small step to reduce the loss",
         "The examples are shuffled and split into batches"], 0,
        "Which has to come first: the prediction, the gradients or the update?",
        "Forward pass = run the model: input -> layers -> output -> loss. The backward pass then computes gradients, and the optimizer step changes the weights.",
        topic="fwd-bwd", level=1),
    tf("The chain rule is what lets backpropagation compute how a weight deep inside the network affects the final loss.",
       True,
       "The loss depends on the weight through a chain of functions.",
       "If loss = f(g(h(w))), then dloss/dw = f' * g' * h'. Backprop multiplies these local derivatives from the loss back to each weight.",
       topic="fwd-bwd", level=1),
    out("import torch\nx = torch.tensor(1.0, requires_grad=True)\nz = (2 * x + 1) ** 2\nz.backward()\nprint(x.grad.item())",
        ["12.0", "9.0", "6.0", "4.0"], 0,
        "Outer derivative times inner derivative: 2(2x+1) * 2.",
        "Let u = 2x + 1 = 3. dz/du = 2u = 6, du/dx = 2, so dz/dx = 12. 9.0 is the value of z.",
        diagram="""
 x=1 --(*2 +1)--> u=3 --(^2)--> z=9
 dz/dx = dz/du * du/dx = 6 * 2 = 12
""",
        topic="fwd-bwd", level=2),
    out("import torch\nx = torch.tensor(2.0, requires_grad=True)\ny = x * 3\nz = y.exp()\nprint(type(y.grad_fn).__name__, type(z.grad_fn).__name__)",
        ["MulBackward0 ExpBackward0", "None None", "AddBackward0 ExpBackward0", "MulBackward0 None"], 0,
        "Every operation on a tensor that requires grad records a backward node.",
        "During the forward pass PyTorch records a computational graph: each result remembers the function that made it (grad_fn). backward() walks these nodes in reverse.",
        topic="fwd-bwd", level=3),
    mcq("Roughly how expensive is the backward pass compared with the forward pass?",
        ["About one to two times the forward pass",
         "About one forward pass per parameter",
         "About one forward pass per layer",
         "Almost free compared with the forward pass"], 0,
        "Reverse-mode autodiff reuses the intermediate results it saved.",
        "Reverse-mode differentiation gets the gradient for EVERY parameter in a single backward sweep that costs a small multiple of forward (about 2x in practice). That's why training costs about 3x a forward pass.",
        topic="fwd-bwd", level=3),
    mcq("Why does PyTorch use reverse-mode (not forward-mode) automatic differentiation for training?",
        ["There are many parameters but one loss, so one backward pass is enough",
         "There are many examples but one model, so one backward pass is enough",
         "Forward mode gives only rough estimates, while reverse mode is exact",
         "Forward mode must store all the activations, while reverse mode needs none"], 0,
        "Count inputs vs outputs of the function being differentiated.",
        "Forward mode costs one pass per INPUT; reverse mode one pass per OUTPUT. With 1e9 parameters and 1 loss, reverse mode wins massively. The price is memory: the forward activations must be kept for the backward pass.",
        topic="fwd-bwd", level=4),
    tf("To compute gradients, the backward pass needs intermediate values (activations) saved during the forward pass, which is why training uses much more memory than inference.",
       True,
       "What does the derivative of x * w with respect to w need?",
       "d(x*w)/dw = x, so x must be saved. Every layer saves what its backward needs. Activation memory grows with batch size and depth; inference under no_grad saves none of it.",
       topic="fwd-bwd", level=4),

    # ----------------------------------------------------------------- autograd
    mcq("What does requires_grad=True on a tensor tell PyTorch?",
        ["Record operations on it so gradients can be computed",
         "Update its values automatically after every batch",
         "Keep its values fixed while other tensors are trained",
         "Move it to the GPU, where gradients are computed"], 0,
        "Model parameters have it switched on automatically.",
        "Autograd tracks every operation on tensors with requires_grad=True. After loss.backward(), their .grad holds dloss/dtensor. nn.Parameter sets it to True for you.",
        topic="autograd", level=1),
    fill("After loss.backward(), the gradient of the loss with respect to a parameter w is stored in w.____",
         "grad",
         "Four letters.",
         "w.grad has the same shape as w and holds dloss/dw. The optimizer reads it in step().",
         topic="autograd", level=1),
    out("import torch\nx = torch.tensor([1.0, 2.0])\nw = torch.tensor([1.0, 2.0], requires_grad=True)\nprint(x.requires_grad, w.requires_grad, (x * w).requires_grad)",
        ["False True True", "False True False", "True True True", "False False False"], 0,
        "Tensors don't track gradients by default. What about a result computed from a tracked tensor?",
        "Plain tensors default to requires_grad=False. Any result involving a tensor that requires grad also requires grad, so the graph extends through it.",
        topic="autograd", level=1),
    out("import torch\nx = torch.tensor(3.0, requires_grad=True)\nfor _ in range(2):\n    y = x ** 2\n    y.backward()\nprint(x.grad.item())",
        ["12.0", "6.0", "9.0", "0.0"], 0,
        "Does a second backward() replace .grad or add to it?",
        "Each backward() ADDS dy/dx = 6 into x.grad: 6 + 6 = 12. That's why every training step needs optimizer.zero_grad() (or x.grad = None).",
        topic="autograd", level=2),
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nfor _ in range(3):\n    loss = 2 * w\n    loss.backward()\n    opt.step()\nprint(round(w.item(), 4), w.grad.item())",
        ["-0.2 6.0", "0.4 2.0", "0.4 6.0", "-0.2 2.0"], 0,
        "There's no zero_grad, so .grad goes 2, 4, 6 across the steps.",
        "The gradient of 2w is 2 every time, but without zero_grad it accumulates: the steps use 2, 4, 6, so w = 1 - 0.2 - 0.4 - 0.6 = -0.2. With zero_grad it would be 1 - 3 * 0.2 = 0.4.",
        topic="autograd", level=2),
    tf("Forgetting optimizer.zero_grad() in a training loop is harmless because each backward() overwrites the old gradients.",
       False,
       "Remember the 6 + 6 = 12 example.",
       "backward() adds into .grad. Without zeroing, each step uses the sum of all past gradients, so the updates grow and point the wrong way. PyTorch does this on purpose so you can accumulate gradients deliberately.",
       analogy="Like a counter you forgot to reset between requests: every response includes the totals of all earlier ones.",
       topic="autograd", level=2),
    out("import torch\nx = torch.tensor([1.0, 2.0], requires_grad=True)\ny = x * 2\nz = y.sum()\nz.backward()\nprint(x.grad.tolist(), y.grad)",
        ["[2.0, 2.0] None", "[2.0, 2.0] [1.0, 1.0]", "[1.0, 1.0] None", "None None"], 0,
        "Which tensors are 'leaves' that you created directly?",
        "x is a leaf, so it keeps its gradient [2, 2]. y is an intermediate (non-leaf) result: PyTorch doesn't store its .grad to save memory (it warns and returns None). Call y.retain_grad() before backward if you need it.",
        topic="autograd", level=3),
    out("import torch\nx = torch.tensor([1.0, 2.0], requires_grad=True)\ny = x * 2\ntry:\n    y.backward()\nexcept RuntimeError:\n    print('RuntimeError')",
        ["RuntimeError", "None", "[2.0, 2.0]", "ValueError"], 0,
        "y has two numbers. Which one's gradient do you mean?",
        "backward() without an argument needs a scalar output ('grad can be implicitly created only for scalar outputs'). Reduce first (y.sum(), or a loss), or pass y.backward(torch.ones_like(y)).",
        topic="autograd", level=3),
    out("import torch\nw = torch.tensor(2.0, requires_grad=True)\na = (w * 3).detach()\nb = w * 3\nprint(a.requires_grad, b.requires_grad)",
        ["False True", "True True", "False False", "True False"], 0,
        "detach() cuts the result out of the graph.",
        "detach() returns a tensor that shares the same data but has no history: gradients won't flow through it. Used for targets, logging and frozen features.",
        topic="autograd", level=3),
    out("import torch\nx = torch.tensor(2.0, requires_grad=True)\ny = x * x\ny.backward()\ny.backward()",
        ["RuntimeError", "None", "8.0", "ValueError"], 0,
        "After the first backward, PyTorch frees the saved values of this graph.",
        "Backward frees the graph's saved tensors to save memory, so a second backward on the same graph raises 'Trying to backward through the graph a second time'. Use retain_graph=True only if you truly need it; normally you recompute the forward.",
        question="What happens when this runs?",
        topic="autograd", level=4),
    out("import torch\nw = torch.ones(2, requires_grad=True)\ntry:\n    w += 1\nexcept RuntimeError:\n    print('RuntimeError')\nwith torch.no_grad():\n    w += 1\nprint(w.tolist())",
        ["RuntimeError\n[2.0, 2.0]", "[2.0, 2.0]\n[3.0, 3.0]", "RuntimeError\n[3.0, 3.0]", "[3.0, 3.0]"], 0,
        "An in-place change to a leaf would corrupt the graph's history; no_grad says 'don't record this'.",
        "In-place ops on a leaf that requires grad raise RuntimeError. Inside torch.no_grad() the change isn't recorded, so it's allowed: that's exactly how optimizers update weights (w -= lr * w.grad under no_grad).",
        topic="autograd", level=4),

    # --------------------------------------------------------------- loop-arith
    mcq("What is one 'iteration' (also called a step) in a training loop?",
        ["Processing one batch and updating the weights once",
         "Processing the whole dataset once, batch by batch",
         "Processing one example through a single layer",
         "Processing the validation set after an epoch"], 0,
        "Smaller than an epoch.",
        "One iteration = one batch = one optimizer.step(). One epoch = enough iterations to see every example once.",
        topic="loop-arith", level=1),
    tf("'Epoch' and 'iteration' mean the same thing.",
       False,
       "How many batches does it take to go through the data once?",
       "An epoch is a full pass over the data, which takes many iterations (one per batch). 1,000 examples with batch size 100: 1 epoch = 10 iterations.",
       topic="loop-arith", level=1),
    fill("A dataset of 1,000 examples with batch size 50 gives ____ iterations per epoch.",
         "20",
         "Divide.",
         "1000 / 50 = 20 batches, so 20 optimizer steps per epoch.",
         topic="loop-arith", level=1),
    out("import torch\nfrom torch.utils.data import TensorDataset, DataLoader\nds = TensorDataset(torch.arange(100).float().unsqueeze(1))\nloader = DataLoader(ds, batch_size=32)\nprint(len(loader), [b[0].shape[0] for b in loader])",
        ["4 [32, 32, 32, 4]", "3 [32, 32, 32]", "4 [25, 25, 25, 25]", "100 [32, 32, 32, 4]"], 0,
        "100 = 3 * 32 + 4.",
        "len(DataLoader) is the number of batches: ceil(100 / 32) = 4. The last one has only the 4 leftover examples.",
        topic="loop-arith", level=2),
    mcq("You train for 10 epochs on 2,000 examples with batch size 64 (keeping the partial last batch). How many optimizer steps happen in total?",
        ["320", "310", "640", "20,000"], 0,
        "Work out the steps per epoch first, and mind the partial batch.",
        "ceil(2000 / 64) = 32 steps per epoch, x 10 epochs = 320. Schedulers that count steps (warmup, cosine) need this number.",
        topic="loop-arith", level=2),
    out("import torch\nfrom torch.utils.data import TensorDataset, DataLoader\nds = TensorDataset(torch.zeros(100, 3))\nloader = DataLoader(ds, batch_size=32, drop_last=True)\nprint(len(loader), 10 * len(loader))",
        ["3 30", "4 40", "3 40", "4 30"], 0,
        "drop_last throws away the incomplete final batch.",
        "With drop_last=True only full batches are kept: floor(100 / 32) = 3 per epoch, 30 over 10 epochs. Useful when a layer (BatchNorm) misbehaves on tiny batches.",
        topic="loop-arith", level=3),
    mcq("Which DataLoader setting is standard for training vs validation?",
        ["shuffle=True for training, shuffle=False for validation",
         "shuffle=False for training, shuffle=True for validation",
         "shuffle=True for training, shuffle=True for validation",
         "shuffle=False for training, shuffle=False for validation"], 0,
        "Does the ORDER of validation examples change the validation loss?",
        "Shuffling training data each epoch prevents the model from learning the data order (e.g. all cats, then all dogs). Validation order doesn't change the metric, so keep it fixed for reproducible results.",
        topic="loop-arith", level=3),
    mcq("You use a linear-warmup-then-cosine schedule that steps once per batch, with 5% warmup. Data: 12,800 examples, batch 32, 3 epochs. What should num_warmup_steps and num_training_steps be?",
        ["60 and 1,200",
         "20 and 400",
         "640 and 12,800",
         "1,920 and 38,400"], 0,
        "Per-batch scheduler: count batches, not epochs or examples.",
        "12,800 / 32 = 400 steps per epoch x 3 = 1,200 total steps; 5% of that = 60 warmup steps. 400 covers only one epoch. Counting examples (12,800 per epoch, 38,400 in all) instead of batches is the classic schedule bug: the run ends long before the schedule does.",
        topic="loop-arith", level=4),

    # -------------------------------------------------------------------- modes
    mcq("Before measuring your model on the validation set, what should you call?",
        ["model.eval(), with the loop inside torch.no_grad()",
         "model.train(), with the loop inside torch.no_grad()",
         "model.eval(), with loss.backward() after each batch",
         "model.train(), with optimizer.step() after each batch"], 0,
        "What does training need that validation doesn't?",
        "model.eval() switches dropout off and BatchNorm to its saved statistics; torch.no_grad() stops recording the graph. No backward or step during validation.",
        diagram="""
model.eval()
with torch.no_grad():
    for x, y in val_loader:
        val_loss += loss_fn(model(x), y).item()
model.train()    # back to training mode
""",
        topic="modes", level=1),
    out("import torch\nx = torch.tensor(1.0, requires_grad=True)\nwith torch.no_grad():\n    y = x * 2\nprint(y.requires_grad)",
        ["False", "True", "None", "RuntimeError"], 0,
        "no_grad = 'don't record a graph in this block'.",
        "Inside torch.no_grad(), results don't require grad even if their inputs do. This saves memory and time at inference.",
        topic="modes", level=2),
    mcq("Which layers behave differently after model.eval()?",
        ["Dropout and BatchNorm",
         "Linear and Conv2d",
         "ReLU and Softmax",
         "Embedding and LayerNorm"], 0,
        "Only layers that have training-specific behaviour.",
        "eval() sets self.training = False on every module. Only modules that check that flag change behaviour, mainly Dropout (switched off) and BatchNorm (uses its running statistics instead of the batch's). Linear, LayerNorm and activation layers such as ReLU compute the same thing either way.",
        topic="modes", level=2),
    out("import torch\nimport torch.nn as nn\nnet = nn.Sequential(nn.Linear(3, 2), nn.Dropout(0.5))\nnet.eval()\nout_ = net(torch.ones(1, 3))\nprint(out_.requires_grad, net.training)",
        ["True False", "False False", "True True", "False True"], 0,
        "eval() changes layer behaviour. Does it switch off gradient tracking?",
        "model.eval() does NOT disable autograd: the output still requires grad and a graph is still built. You need torch.no_grad() (or torch.inference_mode()) for that.",
        topic="modes", level=3),
    tf("Wrapping evaluation in torch.no_grad() is enough to switch dropout off.",
       False,
       "no_grad controls the graph; what controls dropout?",
       "Dropout looks at module.training, which only model.eval() / model.train() change. no_grad and eval() are independent switches; evaluation needs both.",
       topic="modes", level=3),
    mcq("A training loop runs validation at the end of every epoch with model.eval() but never calls model.train() again. What happens from epoch 2 on?",
        ["Dropout stays off and BatchNorm's running statistics stop updating",
         "Dropout stays on and BatchNorm's running statistics keep updating",
         "Gradients are no longer computed, so the weights stop updating",
         "The first backward() call of epoch 2 stops with a RuntimeError"], 0,
        "When does the flag set by eval() go away?",
        "The flag stays set. Training still updates the weights, but without dropout the model overfits more easily, and BatchNorm keeps using running statistics that go stale. Always pair eval() with train() at the top of each training epoch.",
        topic="modes", level=4),

    # ------------------------------------------------------------ normalization
    mcq("What is the basic idea of batch normalisation?",
        ["Rescale each feature to mean 0 and std 1 over the batch",
         "Rescale each example's label to mean 0 and std 1",
         "Rescale the gradients so that their norm is at most 1",
         "Rescale the learning rate to match the batch size"], 0,
        "It keeps the numbers flowing between layers on a stable scale.",
        "BatchNorm subtracts the batch mean and divides by the batch std for each feature, then applies learnable gamma (scale) and beta (shift). Stable scales make training faster and less sensitive to init and lr.",
        topic="normalization", level=1),
    mcq("BatchNorm and LayerNorm both normalise. Over which values does each compute the mean and variance?",
        ["BatchNorm: each feature over the batch. LayerNorm: each example over its features",
         "BatchNorm: each example over its features. LayerNorm: each feature over the batch",
         "BatchNorm: each feature over the dataset. LayerNorm: each feature over the batch",
         "BatchNorm: all values in the batch. LayerNorm: each feature over the dataset"], 0,
        "Which of the two still works with a batch of one example?",
        "For x of shape (batch, features): BN averages down the columns (dim 0); LN averages along each row (last dim).",
        diagram="""
          f1  f2  f3
 ex1  [ .   .   . ]  <- LayerNorm: one row
 ex2  [ .   .   . ]
 ex3  [ .   .   . ]
        ^ BatchNorm: one column
""",
        topic="normalization", level=2),
    out("import torch\nimport torch.nn as nn\nln = nn.LayerNorm(4)\nx = torch.tensor([[1.0, 2.0, 3.0, 4.0]])\ny = ln(x)\nprint(round(y.mean().item(), 4), sum(p.numel() for p in ln.parameters()))",
        ["0.0 8", "2.5 8", "0.0 4", "0.0 0"], 0,
        "LayerNorm centres each row; it has a learnable scale and shift per feature.",
        "Each row is normalised to mean 0 (then gamma=1, beta=0 at init leave it so). LayerNorm(4) has gamma (4) + beta (4) = 8 parameters.",
        topic="normalization", level=2),
    out("import torch\nimport torch.nn as nn\nbn = nn.BatchNorm1d(10)\nprint(sum(p.numel() for p in bn.parameters()), len(bn.state_dict()))",
        ["20 5", "20 2", "40 5", "10 3"], 0,
        "Learnable: gamma and beta. Saved but not learned: running statistics.",
        "Parameters: weight (gamma, 10) + bias (beta, 10) = 20. state_dict also holds buffers running_mean, running_var and num_batches_tracked: 5 entries. Buffers are saved in checkpoints but not updated by the optimizer.",
        topic="normalization", level=3),
    out("import torch\nimport torch.nn as nn\nbn = nn.BatchNorm1d(2)\nbn.eval()\nx = torch.tensor([[5.0, -3.0]])\nprint([round(v, 3) for v in bn(x)[0].tolist()])",
        ["[5.0, -3.0]", "[0.0, 0.0]", "ValueError", "[1.0, -1.0]"], 0,
        "In eval mode BN uses running statistics. What are they before any training?",
        "A fresh BN has running_mean = 0 and running_var = 1, so in eval mode it computes (x - 0) / sqrt(1 + eps), essentially the identity. In eval mode it never looks at the batch, so batch size 1 is fine.",
        topic="normalization", level=3),
    out("import torch\nimport torch.nn as nn\nbn = nn.BatchNorm1d(3)\nbn.train()\ntry:\n    bn(torch.randn(1, 3))\n    print('ok')\nexcept ValueError:\n    print('ValueError')",
        ["ValueError", "ok", "RuntimeError", "ZeroDivisionError"], 0,
        "What is the variance of a single number?",
        "With one example per batch, each feature's batch variance is 0 and the normalisation is meaningless, so BatchNorm1d raises ValueError ('Expected more than 1 value per channel when training'). LayerNorm has no such issue.",
        topic="normalization", level=4),
    out("import torch\nimport torch.nn as nn\nbn = nn.BatchNorm1d(1)\nbn(torch.tensor([[8.0], [12.0]]))\nprint(round(bn.running_mean.item(), 4), round(bn.running_var.item(), 4))",
        ["1.0 1.7", "10.0 4.0", "1.0 1.4", "10.0 8.0"], 0,
        "running = (1 - momentum) * running + momentum * batch_stat, momentum 0.1; the running variance uses the unbiased (n-1) estimate.",
        "Batch mean 10 -> 0.9 * 0 + 0.1 * 10 = 1.0. Unbiased batch var of [8, 12] = 8 -> 0.9 * 1 + 0.1 * 8 = 1.7. Running stats are an exponential moving average, so a few batches aren't enough for good eval-mode statistics.",
        topic="normalization", level=4),
    mcq("Why do transformers use LayerNorm rather than BatchNorm?",
        ["It treats each token alone, so batch size and padding don't matter",
         "It averages over the batch, so padding tokens are smoothed out",
         "It keeps running statistics, so long sequences are generated faster",
         "It has no learnable parameters, so deep models need less memory"], 0,
        "Think: variable-length sentences, small per-GPU batches, generation one token at a time.",
        "BN statistics across a batch of padded, variable-length sequences are noisy and differ between training and generation. LN normalises each token's vector on its own, so there's no train/eval mismatch.",
        topic="normalization", level=4),

    # ------------------------------------------------------------------ dropout
    mcq("What does a Dropout(p=0.2) layer do during training?",
        ["Sets a random 20% or so of its inputs to zero on each pass",
         "Sets the smallest 20% of its inputs to zero on each pass",
         "Removes a random 20% of its units for the whole training run",
         "Skips a random 20% of the examples in each batch"], 0,
        "Is the choice made once, or again and again?",
        "Each forward pass, every unit is zeroed with probability 0.2. The network can't rely on any single unit, which reduces overfitting. The values that survive are scaled up by 1/(1 - p) to keep the expected sum the same.",
        analogy="Like a team where random people are out sick each day: everyone has to be able to cover, so no single person becomes a bottleneck.",
        topic="dropout", level=1),
    tf("Dropout should normally stay active when you make predictions on new data in production.",
       False,
       "Would you want random answers from the same input?",
       "Dropout is only for training. model.eval() turns it into the identity so predictions are deterministic. (Keeping it on deliberately, 'MC dropout', is a special uncertainty technique.)",
       topic="dropout", level=2),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\ndrop = nn.Dropout(p=0.5)\nx = torch.ones(1000)\ndrop.train()\ntrain_vals = torch.unique(drop(x)).tolist()\ndrop.eval()\neval_vals = torch.unique(drop(x)).tolist()\nprint(train_vals, eval_vals)",
        ["[0.0, 2.0] [1.0]", "[0.0, 1.0] [1.0]", "[0.0, 1.0] [0.5]", "[0.0, 2.0] [0.5]"], 0,
        "PyTorch uses 'inverted' dropout: survivors are scaled during training.",
        "In training, kept values are scaled by 1/(1 - p) = 2, so the expected output stays 1. In eval, dropout does nothing. [0.0, 1.0] / [0.5] would be the old-style 'scale at test time' version.",
        topic="dropout", level=3),
    tf("PyTorch's nn.Dropout multiplies the outputs by (1 - p) at inference time to compensate for the units that were dropped during training.",
       False,
       "Look at the [0.0, 2.0] result in training mode.",
       "PyTorch uses inverted dropout: the 1/(1 - p) scaling happens during training, so inference is a plain pass-through with no rescaling.",
       topic="dropout", level=3),
    mcq("One common way to explain why dropout works is that it...",
        ["trains many thinned sub-networks that share their weights",
         "trains many full networks that each have their own weights",
         "removes the weak units for good, leaving a smaller network",
         "adds new training examples by hiding some of the labels"], 0,
        "What is left of the network after one random mask? And after the next?",
        "Each mask is a different sub-network; training updates them all through shared weights. Using all units with the right scaling at test time approximates averaging that ensemble's predictions, which reduces variance.",
        topic="dropout", level=4),

    # ------------------------------------------------------------------- curves
    mcq("Training loss keeps going down, but validation loss starts going UP after epoch 8. What is happening?",
        ["Overfitting: it is memorising the training data",
         "Underfitting: it needs more layers or more training",
         "Slow convergence: the learning rate is too small",
         "Vanishing gradients: the early layers don't learn"], 0,
        "Good on practice questions, worse on the real exam.",
        "The growing gap means the model is fitting noise in the training set. Fixes: stop early (keep the epoch-8 checkpoint), more data/augmentation, dropout, weight decay, a smaller model.",
        diagram="""
 loss
  |\\  val
  | \\_      __/--   <- val goes up: overfit
  |   \\____/
  |\\
  |  \\___ train
  |      \\______
  +-------8--------- epoch
""",
        topic="curves", level=1),
    mcq("Both training and validation loss are high and flat, close to each other. What does this suggest?",
        ["Underfitting: it hasn't learned even the training data",
         "Overfitting: it has memorised the training data",
         "Good fit: the two losses agree, so training is done",
         "Data leakage: validation data is in the training set"], 0,
        "What does the training loss alone tell you?",
        "If training loss itself is high, the model hasn't learned the patterns: it may be too simple, the lr may be wrong, or training too short. Try a bigger model, a better lr, longer training or better features. Two losses that agree are only good news when both are low.",
        topic="curves", level=2),
    fill("Stopping training when the validation loss hasn't improved for several epochs, and keeping the best checkpoint, is called ____ stopping.",
         "early",
         "It stops before the planned number of epochs.",
         "Early stopping uses the validation curve to pick the epoch with the best generalisation. The 'patience' is how many bad epochs you wait.",
         topic="curves", level=2),
    tf("If validation loss is lower than training loss, there must be a bug such as data leakage.",
       False,
       "Which regularisers are only active during training?",
       "Dropout and data augmentation make training harder than evaluation, and training loss is averaged over an epoch while the model was still improving. Val < train is common; leakage is only one possible cause.",
       topic="curves", level=3),
    mcq("A training-loss curve is smooth for 2,000 steps, then suddenly spikes up by 10x and slowly comes back down. Most likely cause and fix?",
        ["A gradient spike from one big update; clip gradients or lower the lr",
         "Vanishing gradients in early layers; raise the lr or add skip connections",
         "Overfitting to the training set; add dropout or increase weight decay",
         "A learning rate that is too small; raise it or train for more epochs"], 0,
        "What can change the weights a lot in a single step?",
        "Loss spikes come from occasional huge gradients (outlier batch, high lr, sharp region). Gradient clipping caps the update; a lower lr or warmup makes it less likely. Spikes that never recover end in divergence/NaN.",
        topic="curves", level=4),

    # -------------------------------------------------------------- grad-health
    mcq("What is the 'exploding gradients' problem?",
        ["Gradients grow layer by layer, so updates become huge",
         "Gradients shrink layer by layer, so updates become tiny",
         "Gradients pile up over batches, as zero_grad() is missing",
         "Gradients take more memory each step, so the GPU fills up"], 0,
        "The opposite of vanishing.",
        "If each layer multiplies the gradient by more than 1, the product grows exponentially with depth (common in RNNs). Symptoms: loss spikes, inf/NaN, huge weight changes.",
        topic="grad-health", level=2),
    out("print(f'{1.5 ** 50:.2e}', f'{0.5 ** 50:.2e}')",
        ["6.38e+08 8.88e-16", "7.50e+01 2.50e+01", "6.38e+08 0.00e+00", "1.50e+50 5.00e-50"], 0,
        "A gradient multiplied by the same factor 50 times (50 layers).",
        "1.5^50 = 638 million (explodes), 0.5^50 = 9e-16 (vanishes). Backprop through depth is a long product, so factors slightly above or below 1 compound dramatically.",
        topic="grad-health", level=2),
    out("import torch\np = torch.nn.Parameter(torch.zeros(2))\np.grad = torch.tensor([3.0, 4.0])\ntotal = torch.nn.utils.clip_grad_norm_([p], max_norm=1.0)\nprint(round(total.item(), 4), [round(g, 4) for g in p.grad.tolist()])",
        ["5.0 [0.6, 0.8]", "1.0 [0.6, 0.8]", "5.0 [1.0, 1.0]", "5.0 [3.0, 4.0]"], 0,
        "The norm of [3, 4] is 5. Clipping keeps the direction and shrinks the length to 1.",
        "clip_grad_norm_ returns the original total norm (5.0) and rescales the gradients by 1/5: [0.6, 0.8]. [1.0, 1.0] would be clip_grad_value_, which clips each element and changes the direction.",
        topic="grad-health", level=3),
    mcq("Where in the training step must gradient clipping go?",
        ["After loss.backward(), before optimizer.step()",
         "After the forward pass, before loss.backward()",
         "After optimizer.step(), before optimizer.zero_grad()",
         "After optimizer.zero_grad(), before the forward pass"], 0,
        "Which call fills .grad, and which one reads it?",
        "Before backward there are no fresh gradients; after step the update has already used the unclipped ones. (With AMP: scaler.unscale_(optimizer) first, then clip, then scaler.step.)",
        diagram="""
loss.backward()                 # fills .grad
clip_grad_norm_(params, 1.0)    # caps .grad
optimizer.step()                # reads .grad
optimizer.zero_grad()           # clears .grad
""",
        topic="grad-health", level=3),
    mcq("Which change does NOT help with vanishing gradients in a very deep network?",
        ["Switching hidden activations from ReLU to sigmoid",
         "Adding residual (skip) connections around layers",
         "Adding normalisation layers such as LayerNorm",
         "Using He initialisation for the ReLU layers"], 0,
        "For each change, does the per-layer gradient factor get closer to 1 or further away?",
        "Sigmoid makes vanishing worse. Residual connections give the gradient a direct path (d(x + f(x))/dx = 1 + f'), normalisation keeps activations in a healthy range, and He init keeps the variance stable.",
        topic="grad-health", level=4),
    tf("Gradient clipping fixes vanishing gradients as well as exploding ones.",
       False,
       "Clipping caps the length. Can it make a tiny gradient bigger?",
       "Clipping only shrinks gradients above a threshold. Vanishing gradients need architectural fixes: ReLU-family activations, residual connections, normalisation, good init.",
       topic="grad-health", level=4),

    # --------------------------------------------------------- precision-memory
    mcq("How many bytes does one float32 number take?",
        ["4", "2", "8", "32"], 0,
        "How many bits are there in one byte?",
        "float32 = 32 bits = 4 bytes. float16 and bfloat16 take 2 bytes; float64 takes 8.",
        topic="precision-memory", level=1),
    out("import torch\ndtypes = (torch.float32, torch.float16, torch.bfloat16, torch.int8)\nprint([torch.zeros(1, dtype=dt).element_size() for dt in dtypes])",
        ["[4, 2, 2, 1]", "[4, 2, 1, 1]", "[8, 4, 4, 1]", "[4, 4, 2, 1]"], 0,
        "element_size() is bytes per number.",
        "float32 = 4, float16 = 2, bfloat16 = 2, int8 = 1. Halving the bytes halves the memory for weights: why 8-bit and 4-bit quantised LLMs fit on small GPUs.",
        topic="precision-memory", level=2),
    mcq("Your training run hits 'CUDA out of memory'. Which change most directly reduces activation memory?",
        ["Reduce the batch size",
         "Reduce the learning rate",
         "Reduce the number of epochs",
         "Reduce the validation set"], 0,
        "Which of these changes what is held in memory at one time?",
        "Saved activations grow linearly with batch size. Gradient accumulation keeps the effective batch size the same. Other levers: mixed precision, activation (gradient) checkpointing, a smaller model. Epochs and lr don't change peak memory.",
        topic="precision-memory", level=2),
    out("import torch\nbig = torch.tensor(70000.0)\nprint(big.half().item(), big.bfloat16().item())",
        ["inf 70144.0", "70000.0 70000.0", "inf inf", "65504.0 70144.0"], 0,
        "float16's largest value is 65504. bfloat16 keeps float32's exponent range but only 8 bits of precision.",
        "70,000 overflows float16 to inf. bfloat16 can hold it, but rounds it to the nearest representable value, 70,144. fp16 = more precision, less range; bf16 = range of fp32, less precision.",
        topic="precision-memory", level=3),
    out("import torch\ng = torch.tensor(1e-8)\nprint(g.half().item(), (g * 65536).half().item() > 0)",
        ["0.0 True", "1e-08 True", "0.0 False", "1e-08 False"], 0,
        "fp16 can't represent numbers much below 6e-8. What if you multiply first?",
        "A gradient of 1e-8 underflows to 0 in fp16: the update silently disappears. GradScaler multiplies the loss (and so every gradient) by a large factor like 65536 before backward, then divides it back out in fp32 before the step.",
        topic="precision-memory", level=3),
    out("import torch\nimport torch.nn as nn\nlayer = nn.Linear(4, 4)\nx = torch.randn(2, 4)\nwith torch.autocast(device_type='cpu', dtype=torch.bfloat16):\n    y = layer(x)\nprint(y.dtype, layer.weight.dtype)",
        ["torch.bfloat16 torch.float32", "torch.float32 torch.float32", "torch.bfloat16 torch.bfloat16", "torch.float32 torch.bfloat16"], 0,
        "autocast changes the precision of the operation, not the stored weights.",
        "Under autocast, matmuls run in the low-precision dtype (output bfloat16) while the master weights stay float32, so small updates aren't lost to rounding. That's 'mixed' precision.",
        topic="precision-memory", level=4),
    mcq("Roughly how much GPU memory does full fine-tuning of a 1B-parameter model with plain fp32 Adam need, before counting activations?",
        ["About 16 GB",
         "About 12 GB",
         "About 8 GB",
         "About 4 GB"], 0,
        "Count the tensors of size 'number of parameters' that live in memory.",
        "Weights (4 B) + grads (4 B) + Adam's first moment m (4 B) + second moment v (4 B) = 16 bytes/param = 16 GB for 1B params. Mixed precision with fp32 master weights is similar or more. That's why LoRA (train few params) and 8-bit optimizers exist.",
        topic="precision-memory", level=4),
    tf("bfloat16 training usually doesn't need a GradScaler, while float16 training usually does.",
       True,
       "Which one has float32's exponent range?",
       "bf16 has 8 exponent bits like fp32, so small gradients don't underflow and large activations don't overflow. fp16's 5 exponent bits make underflow common, hence loss scaling.",
       topic="precision-memory", level=4),

    # -------------------------------------------------------- checkpoint-repro
    mcq("What is the recommended way to save a PyTorch model's learned weights?",
        ["torch.save(model.state_dict(), 'model.pt')",
         "torch.save(model.parameters(), 'model.pt')",
         "torch.save(optimizer.state_dict(), 'model.pt')",
         "torch.load(model.state_dict(), 'model.pt')"], 0,
        "When loading, each tensor has to find the right layer again.",
        "state_dict() maps names like '0.weight' to tensors. Load with model.load_state_dict(torch.load('model.pt')) into a model built by the same code.",
        topic="checkpoint-repro", level=1),
    out("import torch\ntorch.manual_seed(0)\na = torch.randn(3)\ntorch.manual_seed(0)\nb = torch.randn(3)\nc = torch.randn(3)\nprint(torch.equal(a, b), torch.equal(b, c))",
        ["True False", "True True", "False False", "False True"], 0,
        "Resetting the seed restarts the same random sequence.",
        "After the same seed, the generator produces the same numbers (a == b). Without reseeding, the next draw continues the sequence and differs (b != c).",
        topic="checkpoint-repro", level=2),
    out("import io\nimport torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nsrc = nn.Linear(3, 2)\nbuf = io.BytesIO()\ntorch.save(src.state_dict(), buf)\nbuf.seek(0)\ndst = nn.Linear(3, 2)\ndst.load_state_dict(torch.load(buf))\nprint(torch.equal(src.weight, dst.weight), list(dst.state_dict().keys()))",
        ["True ['weight', 'bias']", "False ['weight', 'bias']", "True ['weight']", "True ['bias', 'weight']"], 0,
        "load_state_dict copies the saved tensors into the new model.",
        "dst started with different random weights, but load_state_dict overwrote them with src's. The state_dict holds one entry per parameter/buffer: 'weight' and 'bias'.",
        topic="checkpoint-repro", level=2),
    mcq("You saved only model.state_dict() at epoch 10 of an Adam + cosine-schedule run. What goes wrong when you 'resume' from it?",
        ["Adam's moment estimates and the schedule restart from the beginning",
         "Adam's moment estimates are recomputed from the weights, which is slow",
         "The weights can't be loaded without the optimizer that trained them",
         "The weights load, but they are frozen until the optimizer is loaded"], 0,
        "What else carries state across steps?",
        "The resumed run behaves differently, often with a loss jump, because the moments, the scheduler position and the step count are gone. A resumable checkpoint stores model, optimizer, scheduler (and GradScaler) state_dicts plus epoch/step and ideally RNG states. Weights alone are fine for inference, not for resuming.",
        code="""
import io
import torch
import torch.nn as nn
model = nn.Linear(3, 1)
optimizer = torch.optim.Adam(model.parameters())
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=50)
ckpt_file = io.BytesIO()   # a real run would use "ckpt.pt"
# ... after 10 of the 50 epochs:
torch.save(model.state_dict(), ckpt_file)
""",
        topic="checkpoint-repro", level=3),
    tf("Calling torch.manual_seed(0) once at the top guarantees bit-identical training runs on a GPU.",
       False,
       "Are all GPU kernels deterministic? Who else uses randomness?",
       "Some CUDA ops (e.g. atomic-add based reductions) are non-deterministic; you also need seeds for random/NumPy and DataLoader workers. torch.use_deterministic_algorithms(True) and cudnn settings get closer, at some speed cost.",
       topic="checkpoint-repro", level=3),
    out("import io, argparse\nimport torch\nbuf = io.BytesIO()\ntorch.save({'w': torch.ones(2), 'args': argparse.Namespace(lr=0.1)}, buf)\nbuf.seek(0)\ntry:\n    torch.load(buf)\n    print('loaded')\nexcept Exception as e:\n    print(type(e).__name__)",
        ["UnpicklingError", "loaded", "TypeError", "KeyError"], 0,
        "Since PyTorch 2.6, torch.load defaults to weights_only=True.",
        "weights_only=True only unpickles tensors and basic containers, refusing arbitrary Python objects (a security fix: pickle can run code). Save plain dicts/numbers in checkpoints, or pass weights_only=False only for files you trust.",
        topic="checkpoint-repro", level=4),

    # ---------------------------------------------------------------- debugging
    mcq("Your training loss doesn't go down at all. Which is NOT a likely cause?",
        ["Shuffling is off in the validation DataLoader",
         "The call to optimizer.step() is missing",
         "The learning rate is far too small or too large",
         "The labels don't line up with their inputs"], 0,
        "Ask of each one: can it change a weight update?",
        "Missing step() means weights never change; a bad lr stalls or diverges; misaligned labels make the task unlearnable. Validation shuffling has no effect on training.",
        topic="debugging", level=2),
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.5)\nfor _ in range(3):\n    loss = (w - 3) ** 2\n    loss.backward()\n    opt.zero_grad()\n    opt.step()\nprint(w.item())",
        ["1.0", "3.0", "2.0", "5.0"], 0,
        "Look at the line between backward() and step().",
        "zero_grad() runs right after backward(), wiping the gradients before step() can use them, so w never moves. The loss stays flat: a common copy-paste bug.",
        topic="debugging", level=2),
    out("import torch\ntotal_t, total_f = 0, 0.0\nw = torch.tensor(1.0, requires_grad=True)\nfor _ in range(3):\n    loss = (w * 2) ** 2\n    total_t += loss\n    total_f += loss.item()\nprint(total_t.requires_grad, type(total_f).__name__)",
        ["True float", "False float", "True Tensor", "False Tensor"], 0,
        "Adding a tensor that has a graph keeps the graph attached.",
        "total_t is a tensor still linked to all three graphs; over thousands of steps this keeps their memory alive and the run slowly OOMs. Log with loss.item() (a plain Python float).",
        topic="debugging", level=3),
    out("import torch\nx = torch.tensor([0.0, 1.0])\nloss = (x * torch.log(x)).sum()\nprint(loss.item(), torch.isfinite(loss).item())",
        ["nan False", "0.0 True", "-inf False", "inf False"], 0,
        "log(0) = -inf, and 0 * -inf is...?",
        "log(0) = -inf and 0 * (-inf) = nan; any sum with nan is nan. One bad element poisons the whole loss. Clamp inputs (torch.log(x.clamp_min(1e-12))) or use the library's stable losses.",
        topic="debugging", level=3),
    mcq("Your loss becomes NaN after a few hundred steps. Which is the BEST first set of checks?",
        ["Check the lr, the inputs, log(0) or 0/0 in the loss, and fp16 overflow",
         "Check the batch size, the number of epochs, and the shuffling order",
         "Check the validation split, the metric, and the early-stopping patience",
         "Check the number of layers, the dropout rate, and the class balance"], 0,
        "Which operations can produce a NaN or an inf in the first place?",
        "Typical sources: exploding gradients (high lr), invalid ops (log(0), sqrt of a negative, 0/0), NaN/inf in the data, fp16 overflow. Lowering the lr or adding gradient clipping is a quick test for the first. torch.autograd.set_detect_anomaly(True) pinpoints the op whose backward first produced NaN.",
        topic="debugging", level=3),
    mcq("A classic sanity check before a long training run is to try to overfit a single small batch. What does it tell you?",
        ["Whether the model, loss, labels and loop are wired up correctly",
         "Whether the model will generalise well to new and unseen examples",
         "Whether the learning rate is the best one for the full dataset",
         "Whether the dataset is large enough for a model of this size"], 0,
        "What should a healthy model with enough capacity do with 10 examples?",
        "Memorising about 10 examples should be trivial, with the loss close to zero. Failure points to wiring bugs, not to a lack of data: wrong loss/target format, missing step, detached graph, softmax applied twice, frozen params. It's the training-loop equivalent of a smoke test.",
        analogy="Like running one unit test locally before kicking off the full CI pipeline.",
        topic="debugging", level=4),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nmodel = nn.Linear(2, 1)\nopt = torch.optim.SGD(model.parameters(), lr=0.1)\nfor p in model.parameters():\n    p.requires_grad_(False)\nx, y = torch.randn(4, 2), torch.randn(4, 1)\ntry:\n    ((model(x) - y) ** 2).mean().backward()\nexcept RuntimeError:\n    print('RuntimeError')",
        ["RuntimeError", "None", "0.0", "nothing is printed"], 0,
        "If nothing in the graph requires grad, what can backward() differentiate?",
        "With every parameter frozen, the loss has no grad_fn and backward() raises 'element 0 of tensors does not require grad'. The same error shows up if the graph was cut by .detach(), .item() or torch.no_grad() somewhere in the forward.",
        topic="debugging", level=4),

    # --------------------------------------------------------------- grad-accum
    mcq("What is gradient accumulation?",
        ["Summing gradients over several small batches before one step",
         "Taking one step per small batch with a larger learning rate",
         "Keeping a running average of the gradients of all past steps",
         "Averaging the weights of several models after each epoch"], 0,
        "How could you imitate a batch that doesn't fit in memory?",
        "If batch 64 doesn't fit in memory, run 4 micro-batches of 16, call backward() on each with the loss divided by 4 (gradients add up in .grad), then step and zero once. For layers that don't mix examples it's the same update as batch 64, at about the memory cost of 16.",
        topic="grad-accum", level=2),
    mcq("Per-GPU micro-batch = 8, gradient accumulation steps = 4, 2 GPUs (data parallel). What is the effective batch size?",
        ["64", "32", "16", "8"], 0,
        "How many examples contribute to one optimizer step?",
        "8 examples x 4 accumulation steps x 2 GPUs = 64 examples per optimizer step. That's the number to use when choosing the lr.",
        topic="grad-accum", level=3),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nmodel = nn.Linear(3, 1)\nx, y = torch.randn(8, 3), torch.randn(8, 1)\nloss_fn = nn.MSELoss()\nloss_fn(model(x), y).backward()\nfull = model.weight.grad.clone(); model.zero_grad()\nfor xb, yb in zip(x.chunk(2), y.chunk(2)):\n    (loss_fn(model(xb), yb) / 2).backward()\nprint(torch.allclose(full, model.weight.grad, atol=1e-6))",
        ["True", "False", "RuntimeError", "None"], 0,
        "Each micro-batch loss is a mean over 4; the full loss is a mean over 8.",
        "Dividing each micro-batch's mean loss by the number of micro-batches (2) makes the summed gradients equal the full-batch gradient. This check is a good unit test for any accumulation code.",
        topic="grad-accum", level=3),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nmodel = nn.Linear(3, 1)\nx, y = torch.randn(8, 3), torch.randn(8, 1)\nloss_fn = nn.MSELoss()\nloss_fn(model(x), y).backward()\nfull = model.weight.grad.clone(); model.zero_grad()\nfor xb, yb in zip(x.chunk(4), y.chunk(4)):\n    loss_fn(model(xb), yb).backward()\nprint(round((model.weight.grad / full).mean().item(), 4))",
        ["4.0", "1.0", "0.25", "2.0"], 0,
        "Four micro-batches, each giving a mean loss, and nobody divided by 4.",
        "Without dividing by the accumulation steps, the gradient is 4x the full-batch gradient, which is like silently using a 4x learning rate. Use loss / accum_steps.",
        topic="grad-accum", level=4),
    mcq("A model with BatchNorm is trained with micro-batch 4 and 16 accumulation steps (effective batch 64). How does this compare with a true batch of 64?",
        ["BatchNorm's mean and variance still come from 4 examples at a time",
         "BatchNorm's mean and variance come from all 64 examples together",
         "BatchNorm's gradients are lost, since only the last batch counts",
         "BatchNorm's scale and shift are updated 16 times per optimizer step"], 0,
        "Accumulation sums gradients. What does BN compute in the forward pass?",
        "BN's mean/variance (and running stats) come from the 4 examples in each forward pass, so it has the noise of batch 4. Accumulation fixes the gradient's batch size, not BN's; layers that don't mix examples do match batch 64. Options: GroupNorm/LayerNorm, or frozen BN statistics when fine-tuning.",
        topic="grad-accum", level=4),
    out("import torch\nw = torch.tensor(0.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\naccum = 2\nsteps = 0\nfor i, g in enumerate([1.0, 3.0, 2.0, 2.0]):\n    (w * g / accum).backward()\n    if (i + 1) % accum == 0:\n        opt.step(); opt.zero_grad(); steps += 1\nprint(round(w.item(), 4), steps)",
        ["-0.4 2", "-0.8 4", "-0.4 4", "-0.2 2"], 0,
        "Two optimizer steps, each using the average of two micro-batch gradients.",
        "Step 1 uses (1 + 3)/2 = 2 -> w = -0.2. Step 2 uses (2 + 2)/2 = 2 -> w = -0.4. Four micro-batches, but only two optimizer steps: schedulers must count 2, not 4.",
        topic="grad-accum", level=4),
    mcq("What does calling model.train() do?",
        ["It switches layers such as dropout to training mode",
         "It runs one full epoch of training over the DataLoader",
         "It sets requires_grad=True on all the parameters",
         "It resets all the weights to new random values"], 0,
        "Does this call need any data?",
        "model.train() sets a 'training' flag on every module: dropout is on and BatchNorm uses batch statistics. It runs no training by itself; that happens in your loop (forward, backward, step). Its partner is model.eval().",
        topic="modes", level=1),
    tf("Storing a model's weights in float16 instead of float32 halves the memory they take.",
       True,
       "Bytes per number: 4 vs 2.",
       "float32 uses 4 bytes per number, float16 uses 2. A 1B-parameter model goes from about 4 GB to about 2 GB of weights.",
       topic="precision-memory", level=1),

    # ============================================================ round 2
    # ------------------------------------------------------------- loop-anatomy
    mcq("Which order of calls makes one correct PyTorch training step?",
        ["optimizer.zero_grad(), loss = loss_fn(model(x), y), loss.backward(), optimizer.step()",
         "loss.backward(), optimizer.zero_grad(), optimizer.step(), loss = loss_fn(model(x), y)",
         "optimizer.step(), loss = loss_fn(model(x), y), loss.backward(), optimizer.zero_grad()",
         "loss = loss_fn(model(x), y), optimizer.step(), loss.backward(), optimizer.zero_grad()"], 0,
        "You need a loss before gradients, and gradients before an update.",
        "Clear old gradients, run the forward pass to get the loss, backward fills .grad, step reads .grad and moves the weights. Calling step before backward updates with stale (or no) gradients, which is the classic copy-paste bug.",
        diagram="""
 zero_grad -> forward -> loss -> backward -> step
   clear      predict   score   fill .grad  move w
""",
        analogy="Like a request handler: reset the request context, handle the request, compute the error report, then commit the change.",
        topic="loop-anatomy", level=1),
    mcq("In a training loop, what does optimizer.step() do?",
        ["Changes the parameters using their gradients",
         "Computes the gradients of the parameters",
         "Clears the gradients of the parameters",
         "Changes the learning rate for the next step"], 0,
        "backward() already did the calculus. What is left?",
        "backward() fills .grad; step() reads it and changes the weights (for plain SGD: w = w - lr * grad). A loop without step() computes gradients forever and never learns: the loss stays flat.",
        topic="loop-anatomy", level=1),
    tf("Putting optimizer.zero_grad() at the very start of each iteration (before the forward pass) is just as correct as putting it after optimizer.step().",
       True,
       "What matters is that .grad is clean before backward() adds to it.",
       "Both placements clear the gradients between backward calls. The only wrong place is between backward() and step(), which wipes the gradients before they are used.",
       topic="loop-anatomy", level=2),
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\n(w * 3).backward()\nopt.step()\nopt.zero_grad()\nprint(w.grad)",
        ["None", "tensor(0.)", "tensor(3.)", "0.0"], 0,
        "In PyTorch 2.x, zero_grad's set_to_none argument defaults to True.",
        "zero_grad() now sets .grad to None instead of filling it with zeros: it saves a memory write and lets the next backward simply assign. Code that does w.grad.abs() right after zero_grad will crash with an AttributeError on None.",
        topic="loop-anatomy", level=2),
    out("import torch\ntorch.manual_seed(0)\nx = torch.randn(64, 1)\ny = 2 * x\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nfor _ in range(50):\n    loss = ((x * w - y) ** 2).mean()\n    opt.zero_grad()\n    loss.backward()\n    opt.step()\nprint(round(w.item(), 3))",
        ["2.0", "0.0", "0.2", "1.0"], 0,
        "The data is exactly y = 2x. Does a correct loop find the slope?",
        "A complete loop (zero_grad, forward, backward, step) drives w to the true slope 2.0. Writing this tiny 'learn y = 2x' loop is a great first test of any new training code: if it can't learn a line, nothing bigger will work.",
        topic="loop-anatomy", level=2),
    out("losses = [0.5, 0.5, 0.5, 2.0]   # mean loss of each batch\nsizes = [32, 32, 32, 4]\nnaive = sum(losses) / len(losses)\nexact = sum(l * n for l, n in zip(losses, sizes)) / sum(sizes)\nprint(round(naive, 4), round(exact, 4))",
        ["0.875 0.56", "0.56 0.875", "0.875 0.875", "0.5 0.56"], 0,
        "The last batch has only 4 examples but gets a full vote in the naive average.",
        "Averaging batch means treats the 4-example batch like a 32-example one, so 0.875 overstates the epoch loss; weighting by batch size gives the true per-example mean 0.56. Log loss.item() * len(batch) and divide by the dataset size to get comparable epoch numbers.",
        topic="loop-anatomy", level=3),
    tf("model.zero_grad() and optimizer.zero_grad() always clear exactly the same tensors.",
       False,
       "Which parameters does each object know about?",
       "model.zero_grad() clears every parameter of the model; optimizer.zero_grad() clears only the parameters it was given. If the optimizer holds just the new head (fine-tuning), the frozen backbone's grads are left alone by optimizer.zero_grad(). Usually harmless, but it matters when you mix optimizers or train parts of a model.",
       topic="loop-anatomy", level=3),
    out("import torch\nimport torch.nn as nn\nlayer = nn.Linear(2, 1)\nwith torch.no_grad():\n    y = layer(torch.ones(1, 2))\nprint(layer.weight.requires_grad, y.requires_grad, y.grad_fn)",
        ["True False None", "False False None", "True True None", "False True AddmmBackward0"], 0,
        "no_grad changes what gets recorded, not the parameters' flags.",
        "Inside no_grad the parameters still have requires_grad=True, but the result has no graph (grad_fn None). That is why it is safe for the validation loop: nothing is recorded, so activation memory is freed right away.",
        topic="loop-anatomy", level=3),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nmodel = nn.Sequential(nn.Linear(2, 2), nn.Linear(2, 1))\nopt = torch.optim.SGD(model.parameters(), lr=0.1)\nmodel[1] = nn.Linear(2, 1)   # replace the head AFTER building opt\nbefore = model[1].weight.clone()\nloss = model(torch.randn(4, 2)).pow(2).mean()\nloss.backward()\nopt.step()\nprint(torch.equal(before, model[1].weight), model[1].weight.grad is None)",
        ["True False", "False False", "True True", "False True"], 0,
        "The optimizer stored references to the OLD head's tensors.",
        "The new head gets gradients (grad is not None) but the optimizer never heard of its parameters, so step() leaves it unchanged. Build (or rebuild) the optimizer after you finish changing the model, e.g. after swapping the classifier head for fine-tuning.",
        topic="loop-anatomy", level=4),
    out("import torch\nw = torch.tensor(2.0, requires_grad=True)\nwith torch.inference_mode():\n    feats = torch.ones(3) * 5\ntry:\n    (feats * w).sum().backward()\n    print(w.grad.item())\nexcept RuntimeError:\n    print('RuntimeError')",
        ["RuntimeError", "15.0", "5.0", "None"], 0,
        "inference_mode is stricter than no_grad about where its tensors can go later.",
        "Tensors created under torch.inference_mode() are 'inference tensors' and can't be saved for backward, so using them in a graph raises RuntimeError. Under no_grad the same code would print 15.0. Use inference_mode for pure serving; use no_grad when outputs (cached features) may feed training later.",
        topic="loop-anatomy", level=4),

    # ---------------------------------------------------------------- optim-wd
    mcq("You swap torch.optim.SGD for torch.optim.Adam and change nothing else. Which part of a training step now works differently?",
    ["How the gradients are turned into weight changes",
     "How the gradients are computed from the loss",
     "How the loss is computed from the predictions",
     "How the predictions are computed from the inputs"], 0,
    "Which line of the loop belongs to the object you swapped?",
    "The model makes predictions, the loss scores them and autograd computes the gradients: none of that depends on the optimizer. The optimizer only decides how far to move each weight. SGD takes a plain step against the gradient; Adam adapts the step size for each parameter.",
    topic="optim-wd", level=1),
    fill("Plain gradient descent updates a weight as: w_new = w - ____ * grad",
         "lr",
         "The step-size knob, two letters.",
         "The learning rate (lr) scales each step. Too high: you overshoot and the loss diverges; too low: training crawls.",
         topic="optim-wd", level=1),
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nloss = 2 * w ** 2\nloss.backward()\nopt.step()\nprint(round(w.item(), 4))",
        ["0.6", "0.8", "0.9", "1.4"], 0,
        "d(2w^2)/dw = 4w = 4 at w = 1.",
        "w = 1 - 0.1 * 4 = 0.6. 1.4 is the sign mistake (adding the gradient instead of subtracting it); 0.8 forgets the factor 2 in the derivative.",
        topic="optim-wd", level=2),
    mcq("What does momentum add to SGD?",
        ["A decaying sum of past gradients that steers each step",
         "A decaying sum of squared gradients that scales each step",
         "A random change of direction that is added to each step",
         "An upper limit on the gradient norm that caps each step"], 0,
        "Picture a ball rolling downhill.",
        "With momentum the update uses buf = momentum * buf + grad. Consistent directions build up speed; directions that flip sign each step average out. Typical value 0.9.",
        analogy="Like a heavy ball rolling down a bumpy valley: small bumps don't stop it, and it speeds up on a long slope.",
        topic="optim-wd", level=2),
    out("import torch\na = torch.zeros(2, requires_grad=True)\nb = torch.zeros(2, requires_grad=True)\nopt = torch.optim.SGD([{'params': [a]}, {'params': [b], 'lr': 0.01}], lr=0.1, momentum=0.9)\nprint([g['lr'] for g in opt.param_groups], [g['momentum'] for g in opt.param_groups])",
        ["[0.1, 0.01] [0.9, 0.9]", "[0.1, 0.1] [0.9, 0.9]", "[0.01, 0.01] [0.9, 0.0]", "[0.1, 0.01] [0.9, 0.0]"], 0,
        "Settings inside a group win; anything missing falls back to the keyword defaults.",
        "Each param group can override lr, weight_decay and so on. Group 2 sets its own lr; both inherit momentum=0.9. Fine-tuning uses this for a small lr on the pretrained backbone and a bigger one on the new head.",
        topic="optim-wd", level=2),
    out("import torch\nw = torch.tensor(0.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1, momentum=0.9)\nfor _ in range(2):\n    opt.zero_grad()\n    w.backward()          # dloss/dw = 1 every step\n    opt.step()\nprint(round(w.item(), 4))",
        ["-0.29", "-0.2", "-0.19", "-0.38"], 0,
        "buf starts as the first gradient, then buf = 0.9 * buf + grad.",
        "Step 1: buf = 1, w = -0.1. Step 2: buf = 0.9 * 1 + 1 = 1.9, w = -0.1 - 0.19 = -0.29. Plain SGD would give -0.2. Momentum is why the effective step size is roughly lr / (1 - momentum) on a steady slope.",
        topic="optim-wd", level=3),
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.5, weight_decay=0.1)\nloss = 0 * w            # the data says: don't move\nloss.backward()\nopt.step()\nprint(round(w.item(), 4))",
        ["0.95", "1.0", "0.9", "0.5"], 0,
        "SGD's weight_decay adds weight_decay * w to the gradient.",
        "grad = 0 + 0.1 * 1 = 0.1, so w = 1 - 0.5 * 0.1 = 0.95. Weight decay pulls every weight toward 0 each step even when the data gradient is zero: that's the regularising pressure that keeps weights small.",
        topic="optim-wd", level=3),
    tf("For plain SGD, using weight_decay=lambda gives the same updates as adding (lambda / 2) * sum(w ** 2) to the loss.",
       True,
       "Differentiate (lambda / 2) * w^2.",
       "The gradient of (lambda/2) w^2 is lambda * w, exactly what SGD's weight_decay adds. This equivalence is why people use 'weight decay' and 'L2' as synonyms, but it breaks for adaptive optimizers like Adam.",
       topic="optim-wd", level=3),
    mcq("Why was AdamW introduced instead of just using Adam(weight_decay=...)?",
        ["Adam rescales the L2 term per parameter, so the decay is uneven",
         "Adam ignores the weight_decay argument, so nothing is decayed",
         "Adam applies the L2 term twice, so the weights shrink too fast",
         "Adam applies the L2 term to the biases only, so weights keep growing"], 0,
        "Follow the L2 term through Adam's m / sqrt(v) division.",
        "In Adam, lambda * w enters the gradient and is normalised away for parameters with large gradients, so those barely decay. AdamW applies w -= lr * lambda * w on its own (decoupled). It's the default for transformers; Adam + weight_decay is a common silent mistake.",
        topic="optim-wd", level=3),
    fill("The Adam variant with decoupled weight decay, the default for fine-tuning transformers, is torch.optim.____",
         "AdamW",
         "Adam plus one letter.",
         "torch.optim.AdamW applies weight decay directly to the weights instead of mixing it into the gradient. Typical settings: lr 1e-5 to 5e-4, weight_decay 0.01 to 0.1.",
         topic="optim-wd", level=2),
    out("import torch\na = torch.tensor(1.0, requires_grad=True)\nb = torch.tensor(1.0, requires_grad=True)\nopt_a = torch.optim.Adam([a], lr=0.1, weight_decay=0.01)\nopt_b = torch.optim.AdamW([b], lr=0.1, weight_decay=0.01)\nfor p, opt in ((a, opt_a), (b, opt_b)):\n    (0 * p).backward()   # zero gradient from the loss\n    opt.step()\nprint(round(a.item(), 4), round(b.item(), 4))",
        ["0.9 0.999", "0.999 0.999", "0.999 0.9", "0.99 0.999"], 0,
        "Adam's first step moves each parameter by about lr * sign(grad), whatever the gradient's size.",
        "Adam: the only gradient is the L2 term 0.01 * 1, and Adam normalises it to a full lr-sized step: 1 - 0.1 = 0.9. AdamW: decay is w *= 1 - lr * wd = 0.999, and the zero data gradient adds no Adam step. Same 'weight_decay=0.01', a 100x different effect: the reason AdamW exists.",
        topic="optim-wd", level=4),
    out("import torch\nbig = torch.tensor(0.0, requires_grad=True)\nsmall = torch.tensor(0.0, requires_grad=True)\nopt = torch.optim.Adam([big, small], lr=0.1)\n(1000 * big + 0.001 * small).backward()\nopt.step()\nprint(round(big.item(), 4), round(small.item(), 4))",
        ["-0.1 -0.1", "-100.0 -0.0001", "-0.1 -0.0", "-1.0 -0.001"], 0,
        "Adam divides the first moment by the square root of the second moment.",
        "On step 1, m_hat / sqrt(v_hat) = g / |g| = 1 for both, so both move by lr = 0.1 despite a million-fold gradient difference. Adam is scale-invariant per parameter: lr is roughly 'max distance per step', which is why Adam lrs (1e-3) look nothing like SGD lrs.",
        topic="optim-wd", level=4),
    mcq("A common recipe excludes biases and LayerNorm/BatchNorm weights from weight decay. How is that done in PyTorch, and why?",
        ["Put them in a param group with weight_decay=0, as decay can hurt them",
         "Put them in a param group with lr=0, as any update can hurt them",
         "Set requires_grad=False on them, as their values should stay fixed",
         "Leave them out of the optimizer, as the forward pass updates them"], 0,
        "Which settings can differ from one set of parameters to another?",
        "Weight decay controls model complexity through the big weight matrices. Biases and norm scales are few and act as offsets and gains, so decaying them does little against overfitting, and pulling LayerNorm's gamma toward 0 shrinks whole activations. Typical code: params with p.ndim < 2 go into the no-decay group. Freezing them (requires_grad=False) would stop them learning at all.",
        topic="optim-wd", level=4),
    mcq("SGD with momentum: one parameter's .grad is None after zero_grad(set_to_none=True), another's is a tensor of zeros. What does step() do to each?",
        ["The None one is skipped; the zero one still moves by its momentum",
         "The None one still moves by its momentum; the zero one is skipped",
         "Both are skipped, because neither of them has a useful gradient",
         "Both still move by momentum, because their buffers are kept"], 0,
        "Is 'no gradient' the same as 'a gradient of zero' to an optimizer?",
        "The optimizer passes over any parameter whose .grad is None: no momentum, no weight decay. A zero grad is real data: buf = 0.9 * buf + 0 still moves the weight. That's one of the behaviour changes that came with set_to_none=True as the default, and why parameters whose grad stays None really stay frozen.",
        diagram="""
 p.grad = None   -> skipped: w unchanged
 p.grad = 0      -> buf = 0.9*buf + 0 -> w -= lr*buf
""",
        topic="optim-wd", level=4),

    # ------------------------------------------------------------- lr-schedule
    mcq("What is a learning-rate schedule?",
        ["A rule that changes the learning rate during training",
         "A rule that changes the batch size during training",
         "A rule that stops training when the loss is flat",
         "A rule that sets a learning rate for each layer"], 0,
        "Is one step size right for the whole run?",
        "Early on, a large lr makes fast progress; later, a smaller lr lets the weights settle into a minimum instead of bouncing around it. StepLR, cosine and warmup schedules all follow this idea.",
        analogy="Like parking a car: fast down the street, then slow and careful in the last metre.",
        topic="lr-schedule", level=1),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nsched = torch.optim.lr_scheduler.StepLR(opt, step_size=2, gamma=0.5)\nlrs = []\nfor epoch in range(5):\n    lrs.append(round(opt.param_groups[0]['lr'], 4))\n    opt.step()\n    sched.step()\nprint(lrs)",
        ["[0.1, 0.1, 0.05, 0.05, 0.025]", "[0.1, 0.05, 0.025, 0.0125, 0.0063]", "[0.1, 0.1, 0.1, 0.05, 0.05]", "[0.05, 0.05, 0.025, 0.025, 0.0125]"], 0,
        "StepLR multiplies the lr by gamma every step_size calls to sched.step().",
        "Epochs 0-1 use 0.1, epochs 2-3 use 0.05, epoch 4 uses 0.025. The scheduler changes the lr stored in optimizer.param_groups, which is what step() reads.",
        topic="lr-schedule", level=2),
    fill("The phase at the start of training where the learning rate ramps up from near 0 to its peak value is called ____.",
         "warmup",
         "The engine needs to get warm first.",
         "Warmup (often the first 1-10% of steps) avoids huge, destabilising updates while Adam's moment estimates and the randomly initialised weights are still unreliable.",
         topic="lr-schedule", level=2),
    tf("In PyTorch 1.1 and later, scheduler.step() should be called after optimizer.step().",
       True,
       "The scheduler sets the lr for the NEXT update.",
       "The order is optimizer.step() then scheduler.step(). Reversing it skips the first lr value of the schedule, and PyTorch prints a warning about it.",
       topic="lr-schedule", level=2),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nsched = torch.optim.lr_scheduler.StepLR(opt, step_size=10, gamma=0.1)  # meant: every 10 epochs\nfor epoch in range(5):\n    for batch in range(4):\n        opt.step()\n        sched.step()   # bug: inside the batch loop\nprint(round(opt.param_groups[0]['lr'], 6))",
        ["0.001", "0.1", "0.01", "1e-05"], 0,
        "How many times did sched.step() run?",
        "5 epochs x 4 batches = 20 scheduler steps, so the lr decayed twice: 0.1 -> 0.01 -> 0.001, although only 5 'epochs' passed and the plan was no decay yet. Know whether your scheduler counts epochs or batches; on a real dataset with 1,000 batches per epoch the lr hits ~0 within the first epoch.",
        topic="lr-schedule", level=3),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nsched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 4))\nlrs = []\nfor step in range(6):\n    lrs.append(round(opt.param_groups[0]['lr'], 4))\n    opt.step()\n    sched.step()\nprint(lrs)",
        ["[0.025, 0.05, 0.075, 0.1, 0.1, 0.1]", "[0.0, 0.025, 0.05, 0.075, 0.1, 0.1]", "[0.1, 0.1, 0.1, 0.1, 0.1, 0.1]", "[0.025, 0.05, 0.075, 0.1, 0.125, 0.15]"], 0,
        "LambdaLR sets lr = base_lr * lambda(step), starting at step 0.",
        "lambda(0) = 0.25 -> 0.025, then 0.5, 0.75, and min(1, ...) caps it at 1.0 -> 0.1. That's a 4-step linear warmup. Forgetting the min() cap makes the lr grow forever, the last option.",
        diagram="""
 lr
 0.1 |        ______
     |      /
     |    /
     |  /
     +-------------- step
       warmup  flat
""",
        topic="lr-schedule", level=3),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nsched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, factor=0.5, patience=1)\nlrs = []\nfor val_loss in [1.0, 0.9, 0.95, 0.96, 0.97, 0.98]:\n    sched.step(val_loss)\n    lrs.append(round(opt.param_groups[0]['lr'], 4))\nprint(lrs)",
        ["[0.1, 0.1, 0.1, 0.05, 0.05, 0.025]", "[0.1, 0.1, 0.05, 0.025, 0.0125, 0.0063]", "[0.1, 0.1, 0.05, 0.05, 0.025, 0.025]", "[0.1, 0.1, 0.1, 0.1, 0.1, 0.1]"], 0,
        "It cuts the lr when there have been MORE than `patience` epochs without improvement, then resets its counter.",
        "Best is 0.9. Then 0.95 (1 bad epoch, still within patience), 0.96 (2 bad > 1): halve to 0.05 and reset. 0.97 is bad #1, 0.98 bad #2: halve to 0.025. Unlike other schedulers it needs the metric: sched.step(val_loss), not sched.step().",
        topic="lr-schedule", level=3),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nsched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=4)\nlrs = []\nfor step in range(7):\n    lrs.append(round(opt.param_groups[0]['lr'], 4))\n    opt.step()\n    sched.step()\nprint(lrs)",
        ["[0.1, 0.0854, 0.05, 0.0146, 0.0, 0.0146, 0.05]", "[0.1, 0.0854, 0.05, 0.0146, 0.0, 0.0, 0.0]", "[0.1, 0.075, 0.05, 0.025, 0.0, 0.0, 0.0]", "[0.1, 0.0854, 0.05, 0.0146, 0.0, 0.1, 0.0854]"], 0,
        "CosineAnnealingLR follows a cosine wave; it doesn't stop at the bottom.",
        "The lr reaches 0 at step T_max = 4 and then climbs back up along the same cosine. If T_max is smaller than your real number of steps, the lr rises again late in training and the loss can get worse at the end. Set T_max to the total scheduler steps (epochs, or epochs x batches if you step per batch).",
        diagram="""
 0.1 |*                 *
     | *               *
 .05 |   *           *
     |     *       *
 0.0 |        *        <- T_max=4, then back up
     +------------------ step
""",
        topic="lr-schedule", level=4),
    mcq("You switch from batch size 256 to 1,024 with SGD and want similar training dynamics. What is the usual starting point for the learning rate?",
        ["Multiply it by about 4, usually with a warmup",
         "Divide it by about 4, usually with a warmup",
         "Multiply it by about 16, usually with a warmup",
         "Keep it the same, but add a longer warmup"], 0,
        "A bigger batch gives a less noisy gradient but 4x fewer steps per epoch.",
        "With 4x fewer steps, each step must go further to cover the same ground, so lr scales roughly with batch size for SGD (the linear scaling rule, with warmup to avoid early blow-ups). It breaks down at very large batches, and for Adam a square-root rule is often closer. Either way it's a starting point for tuning, not a law.",
        topic="lr-schedule", level=4),
    tf("Warmup is mainly needed because, in the first steps, the weights are random and Adam's second-moment estimates are based on very few gradients, so full-size updates can push the model into a bad region it never recovers from.",
       True,
       "What is unreliable at step 0?",
       "Early gradients can be large and Adam's v estimate is noisy, so the effective step can be huge. Ramping the lr up over a few hundred to a few thousand steps avoids early divergence; it matters most for transformers and large batches.",
       topic="lr-schedule", level=3),
    mcq("A resumed run's lr curve restarts at the warmup value even though training restarted at step 5,000. What is missing?",
        ["The scheduler's state_dict was not loaded",
         "The model's state_dict was not loaded",
         "The GradScaler's state_dict was not loaded",
         "The DataLoader's random state was not loaded"], 0,
        "The formula for the lr is fine. What has forgotten how far the run had got?",
        "A scheduler is a counter plus a formula. Unless you save scheduler.state_dict() and load it back (or fast-forward it), it starts from step 0 and repeats the warmup and the high-lr phase, which often shows up as a loss spike after resuming.",
        topic="lr-schedule", level=3),

    # --------------------------------------------- deeper: curves / early stopping
    out("val = [0.9, 0.7, 0.72, 0.71, 0.75, 0.6]\nbest, best_epoch, bad, patience = float('inf'), -1, 0, 2\nfor epoch, v in enumerate(val):\n    if v < best:\n        best, best_epoch, bad = v, epoch, 0\n    else:\n        bad += 1\n        if bad >= patience:\n            break\nprint(best_epoch, epoch, best)",
        ["1 3 0.7", "5 5 0.6", "1 4 0.7", "3 3 0.71"], 0,
        "0.72 and 0.71 are both worse than the best 0.7.",
        "Best is 0.7 at epoch 1; epochs 2 and 3 don't beat it, so with patience 2 training stops at epoch 3 and never sees the 0.6 at epoch 5. Patience trades compute for the chance that the curve was only on a plateau; noisy val curves need larger patience.",
        topic="curves", level=3),
    out("import copy\nimport torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nmodel = nn.Linear(2, 1)\nbest_ref = model.state_dict()\nbest_copy = copy.deepcopy(model.state_dict())\nwith torch.no_grad():\n    model.weight += 1.0   # 'keep training' after the best epoch\nprint(torch.equal(best_ref['weight'], model.weight), torch.equal(best_copy['weight'], model.weight))",
        ["True False", "False False", "True True", "False True"], 0,
        "state_dict() returns references to the live tensors, not copies.",
        "best_ref shares storage with the model, so it silently follows every later update: your 'best' checkpoint is really the last one. Use copy.deepcopy(model.state_dict()) or torch.save it to disk at the best epoch. This bug makes early stopping look like it did nothing.",
        analogy="Like saving a pointer to a mutable object as your 'backup' instead of cloning it.",
        topic="curves", level=4),
    tf("Using the test set to decide when to early-stop is fine as long as you don't train on it.",
       False,
       "Choosing the epoch is a decision made from the data.",
       "Picking the stopping epoch by test loss is model selection on the test set, so the reported test score is optimistically biased. Early-stop on a validation split and touch the test set once at the end.",
       topic="curves", level=3),
    mcq("After epoch 6, validation loss (cross-entropy) starts rising, but validation accuracy keeps slowly improving until epoch 12. What is the most likely explanation?",
        ["A few wrong predictions become very confident, which the loss punishes",
         "The learning rate is too low, so the loss lags behind the accuracy",
         "The model is underfitting, so the loss and the accuracy both go up",
         "The validation set is too easy, so the loss stops being meaningful"], 0,
        "What does cross-entropy see in a prediction that accuracy doesn't?",
        "Loss and accuracy measure different things: cross-entropy looks at confidence, accuracy only at which class wins. Overconfidence on a few wrong examples can raise the loss while more examples end up on the right side. Early-stop on the metric you actually care about, and consider calibration (temperature scaling) if you need good probabilities.",
        topic="curves", level=4),

    # ----------------------------------------------- deeper: debugging / NaN
    out("import torch\nimport torch.nn.functional as F\npred = torch.tensor([[1.0], [2.0], [3.0]])   # shape (3, 1)\ny = torch.tensor([1.0, 2.0, 3.0])            # shape (3,)\nprint(round(F.mse_loss(pred, y).item(), 4), round(F.mse_loss(pred.squeeze(1), y).item(), 4))",
        ["1.3333 0.0", "0.0 0.0", "RuntimeError", "0.0 1.3333"], 0,
        "(3, 1) minus (3,) broadcasts to (3, 3).",
        "The predictions are perfect, but the shapes broadcast into a 3x3 grid of every pred minus every target, so the loss is 12 / 9 = 1.3333 and can never reach 0. PyTorch only prints a UserWarning. A model 'stuck' at a weird loss floor often has this (N, 1) vs (N,) bug: squeeze the output or reshape the target.",
        topic="debugging", level=4),
    out("import torch\nimport torch.nn.functional as F\nprobs = torch.tensor([[1.0, 0.0, 0.0]])   # already a 'perfect' softmax output\ntarget = torch.tensor([0])\nprint(round(F.cross_entropy(probs, target).item(), 4))",
        ["0.5514", "0.0", "1.0986", "nan"], 0,
        "cross_entropy expects raw logits and applies softmax itself.",
        "The 'probabilities' are treated as logits: softmax([1, 0, 0]) gives class 0 only e / (e + 2) = 0.576, so the loss is -ln(0.576) = 0.5514 even for a 'perfect' prediction. Softmax before CrossEntropyLoss squashes gradients and puts a floor under the loss. Feed logits, not probabilities.",
        topic="debugging", level=3),
    out("import torch\nx = torch.tensor([-1.0, 4.0], requires_grad=True)\ny = torch.where(x > 0, x.sqrt(), torch.zeros_like(x))\ny.sum().backward()\nprint(y.tolist(), x.grad.tolist())",
        ["[0.0, 2.0] [nan, 0.25]", "[0.0, 2.0] [0.0, 0.25]", "[nan, 2.0] [nan, 0.25]", "[0.0, 2.0] [0.0, 0.5]"], 0,
        "torch.where picks values in the forward pass, but both branches were computed.",
        "The forward output is clean, yet sqrt(-1) = nan was computed and its local gradient is nan; backward multiplies it by the 0 from where's mask, and 0 * nan = nan. The fix is to make the unused branch safe: x.clamp_min(1e-12).sqrt() inside the where. A NaN gradient with a finite loss often comes from exactly this.",
        topic="debugging", level=4),
    out("import torch\nx = torch.tensor(0.0, requires_grad=True)\ntorch.sqrt(x).backward()\nprint(x.grad.item())",
        ["inf", "0.0", "nan", "0.5"], 0,
        "d sqrt(x)/dx = 1 / (2 sqrt(x)).",
        "At x = 0 the derivative is 1 / 0 = inf. One inf gradient times the lr turns the weight into inf, and the next forward pass gives NaN. Norms like sqrt(sum(x^2)) of an all-zero vector hit this: add an epsilon inside the sqrt.",
        topic="debugging", level=3),
    mcq("A 10-class classifier's training loss sits at about 2.30 from the first step and never moves. What does that number tell you?",
        ["The model predicts all classes as equally likely",
         "The model is sure of the same class every time",
         "The model is right on about 23% of the examples",
         "The model is overfitting to its first batches"], 0,
        "Which probability p gives -ln(p) = 2.30?",
        "Uniform predictions give -ln(1/10) = ln(10) = 2.303. Seeing it at step 0 is a good sign (sane init); being stuck there means no learning signal is getting to the weights: lr 0, step() missing, frozen params, or labels unrelated to the inputs. Knowing the expected starting loss, ln(num_classes), is a quick sanity check. A model that was sure of one class would have a far higher loss, because it would be confidently wrong on most examples.",
        topic="debugging", level=3),
    fill("To make PyTorch raise an error at the operation that first produced a NaN during backward, call torch.autograd.set_detect_____(True).",
         "anomaly",
         "Something that isn't normal.",
         "Anomaly detection records forward stack traces and checks each backward result, so the error points at the line that made the NaN. It is slow, so switch it on only while debugging.",
         topic="debugging", level=3),
    out("import torch\nw = torch.tensor(0.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nfor i, g in enumerate([1.0, 3.0]):\n    opt.zero_grad()      # bug: zeroing every micro-batch\n    (w * g / 2).backward()\nopt.step()\nprint(round(w.item(), 4))",
        ["-0.15", "-0.2", "-0.05", "-0.4"], 0,
        "Which micro-batch gradient survives until step()?",
        "zero_grad inside the micro-batch loop throws away the first micro-batch, so step() uses only 3 / 2 = 1.5: w = -0.15. Correct accumulation would use (1 + 3) / 2 = 2 -> -0.2. Zero once per optimizer step, not once per micro-batch.",
        topic="grad-accum", level=3),

    # ---------------------------------------------- deeper: modes / BN / dropout
    out("import torch.nn as nn\nmodel = nn.Sequential(nn.Linear(4, 4), nn.BatchNorm1d(4), nn.Dropout(0.1))\nmodel[1].eval()        # freeze BN statistics for fine-tuning\nmodel.train()          # top of the next epoch\nprint(model[1].training, model[2].training)",
        ["True True", "False True", "False False", "True False"], 0,
        "train() is applied recursively to every submodule.",
        "model.train() resets every child to training mode, undoing the earlier bn.eval(), so the 'frozen' BN statistics start updating again. Re-apply the freeze after each model.train() (or override train() in your model). A common cause of fine-tuning runs that quietly drift.",
        topic="modes", level=4),
    out("import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nnet = nn.Sequential(nn.Linear(8, 8), nn.Dropout(0.5))\nx = torch.randn(1, 8)\nnet.train()\nt = torch.equal(net(x), net(x))\nnet.eval()\ne = torch.equal(net(x), net(x))\nprint(t, e)",
        ["False True", "True True", "False False", "True False"], 0,
        "In training mode, each call draws a new dropout mask.",
        "Two forward passes on the same input differ in train mode (different random masks) and match in eval mode. If your 'deterministic' predictions change between calls in production, check that the model was put in eval().",
        topic="modes", level=2),
    out("import torch\nimport torch.nn as nn\nbn = nn.BatchNorm1d(1)\nbn.train()\ny = bn(torch.tensor([[1.0], [3.0]]))\nprint([round(v, 3) for v in y.flatten().tolist()], round(bn.running_var.item(), 3))",
        ["[-1.0, 1.0] 1.1", "[-0.707, 0.707] 1.2", "[-1.0, 1.0] 1.2", "[-0.707, 0.707] 1.1"], 0,
        "To normalise, BN uses the biased batch variance; to update running_var it uses the unbiased one.",
        "Mean 2, biased variance 1, so the outputs are (1-2)/1 = -1 and (3-2)/1 = 1. For running_var it uses the unbiased variance 2: 0.9 * 1 + 0.1 * 2 = 1.1. The two estimates differ most for tiny batches, one more reason small-batch BN is unreliable.",
        topic="normalization", level=3),

    # ------------------------------------- deeper: precision / clipping / ckpt
    out("import torch\nw16 = torch.tensor(2048.0, dtype=torch.float16)\nwbf = torch.tensor(256.0, dtype=torch.bfloat16)\nprint((w16 + 1).item(), (wbf + 1).item())",
        ["2048.0 256.0", "2049.0 257.0", "2049.0 256.0", "inf 257.0"], 0,
        "Low-precision floats have big gaps between neighbouring values once numbers get large.",
        "Near 2048, float16 values are 2 apart; near 256, bfloat16 values are 2 apart, so adding 1 rounds straight back. A small update to a large weight simply vanishes. That's why mixed precision keeps fp32 'master' weights for the optimizer step and uses fp16/bf16 only for the forward/backward math.",
        topic="precision-memory", level=3),
    mcq("In fp16 training with torch.amp.GradScaler, what happens on a step where the scaled gradients contain inf or NaN?",
        ["The step is skipped and the scale factor is lowered",
         "The step is skipped and the scale factor is raised",
         "The infs become zeros and the step goes ahead",
         "The run stops with an overflow RuntimeError"], 0,
        "The scale adjusts itself. What does an overflow say about its current value?",
        "GradScaler starts with a large scale (65536). scaler.step() skips optimizer.step() when the gradients overflowed, scaler.update() halves the scale, and it slowly grows again after a run of clean steps. A few skipped steps early on are normal; skipping every step means a real NaN source in the model.",
        topic="precision-memory", level=4),
    mcq("With AMP you call scaler.scale(loss).backward(), then clip_grad_norm_(params, 1.0), then scaler.step(optimizer), and never unscale_. The scale is 65,536 and the true gradient norm is 0.5. What gradient norm does the optimizer use?",
    ["About 1/65,536: clipped to 1.0, then divided by the scale",
     "About 0.5: it is below 1.0, so clipping leaves it unchanged",
     "About 1.0: clipped to 1.0, then used without any other change",
     "About 32,768: clipping skips any gradient that is still scaled"], 0,
    "Follow the norm through the three calls, one at a time.",
    "The clip sees 0.5 x 65,536 = 32,768 and cuts it to 1.0. scaler.step then divides by the scale, as nobody has unscaled yet, so about 0.000015 is left. With plain SGD the model almost stops learning, and no error is raised. Call scaler.unscale_(optimizer) before clipping: the true norm of 0.5 then passes untouched.",
    diagram=""" true norm             0.5
 scaled backward   32768
 clip to 1.0           1.0
 step() unscales       0.000015   <- what SGD applies""",
    topic="grad-health", level=4),
    out("import torch\nx = torch.tensor(0.0, requires_grad=True)\nh = x\nfor _ in range(10):\n    h = torch.sigmoid(h)\nh.backward()\nprint(f'{x.grad.item():.1e}')",
        ["3.9e-07", "2.5e-01", "1.0e+00", "0.0e+00"], 0,
        "Each sigmoid multiplies the gradient by its derivative, at most 0.25.",
        "Ten sigmoid layers multiply ten factors of 0.25 or less, leaving about 4e-7 of the gradient at the input: vanishing gradients in action. ReLU (derivative 1 for positive inputs) and residual connections avoid this long product of small factors.",
        topic="grad-health", level=3),
    mcq("You fully fine-tune a 7B-parameter model with mixed precision and AdamW (bf16 weights and gradients for compute, fp32 master weights and Adam moments). Roughly how much memory goes to weights, gradients and optimizer state, before activations?",
        ["About 112 GB",
         "About 56 GB",
         "About 28 GB",
         "About 14 GB"], 0,
        "List every per-parameter tensor and its number of bytes.",
        "Per parameter: bf16 weight 2 + bf16 gradient 2 + fp32 master weight 4 + Adam's m 4 + v 4 = 16 bytes, and 7e9 x 16 = 112 GB. Mixed precision saves activation memory and speeds up the math, but NOT optimizer memory. 14 GB is only bf16 inference weights. This arithmetic is why 7B full fine-tuning needs multi-GPU sharding (ZeRO/FSDP), or LoRA.",
        topic="precision-memory", level=4),
    out("import torch\nw = torch.zeros(3, requires_grad=True)\nopt = torch.optim.Adam([w], lr=0.1)\nprint(len(opt.state_dict()['state']))\nw.sum().backward()\nopt.step()\nprint(sorted(opt.state_dict()['state'][0].keys()))",
        ["0\n['exp_avg', 'exp_avg_sq', 'step']", "1\n['exp_avg', 'exp_avg_sq', 'step']", "0\n['lr', 'momentum']", "0\n['exp_avg', 'step']"], 0,
        "Adam creates its buffers lazily, on the first step.",
        "Before any step the state is empty; after one step each parameter has a step count plus the first (exp_avg) and second (exp_avg_sq) moments, each the size of the parameter. That's the state lost when you checkpoint only the model, and why Adam costs 2 extra copies of the weights.",
        topic="checkpoint-repro", level=3),
    out("import torch.nn as nn\nold = nn.Sequential(nn.Linear(4, 4), nn.ReLU())\nnew = nn.Sequential(nn.Linear(4, 4), nn.ReLU(), nn.Linear(4, 2))\nres = new.load_state_dict(old.state_dict(), strict=False)\nprint(res.missing_keys, res.unexpected_keys)",
        ["['2.weight', '2.bias'] []", "[] ['2.weight', '2.bias']", "RuntimeError", "[] []"], 0,
        "Missing = the new model wants it but the checkpoint doesn't have it.",
        "With strict=False, loading succeeds and reports what didn't match: the new head '2.*' keeps its random init. Without strict=False it raises RuntimeError. Always print these lists when loading a pretrained backbone: a typo or a 'module.' prefix can make EVERY key missing and leave the whole model random.",
        topic="checkpoint-repro", level=4),
    mcq("A checkpoint saved from a model wrapped in nn.DataParallel fails to load into a plain model with 'Missing key(s): 0.weight ... Unexpected key(s): module.0.weight'. What is the fix?",
        ["Strip the 'module.' prefix from the checkpoint's keys",
         "Load the checkpoint with strict=False and carry on",
         "Call model.eval() on the plain model before loading",
         "Move the plain model to the GPU before loading"], 0,
        "Compare the key names in the error.",
        "The wrapper stores the real model as .module, so every key gets a 'module.' prefix. Rename the keys ({k.removeprefix('module.'): v}) or save the inner model. strict=False would 'succeed' but load nothing, leaving random weights.",
        topic="checkpoint-repro", level=3),
    mcq("What two methods must a map-style torch.utils.data.Dataset define so a DataLoader can batch it?",
        ["__len__ and __getitem__",
         "__iter__ and __next__",
         "__init__ and __call__",
         "__enter__ and __exit__"], 0,
        "What must a sampler know before it can ask for example i?",
        "__len__ tells the sampler how many indices exist; __getitem__(i) returns one example (e.g. an (x, y) tuple). The DataLoader picks indices, calls __getitem__ for each and stacks them into batch tensors.",
        analogy="Like a paginated REST API: one endpoint for the total count, one to fetch a record by id.",
        topic="loop-arith", level=1),
    out("import torch\nfrom torch.utils.data import TensorDataset, DataLoader\nds = TensorDataset(torch.zeros(10, 3), torch.zeros(10))\nxb, yb = next(iter(DataLoader(ds, batch_size=4)))\nprint(tuple(xb.shape), tuple(yb.shape))",
        ["(4, 3) (4,)", "(4, 3) (4, 1)", "(10, 3) (10,)", "(3, 4) (4,)"], 0,
        "The DataLoader stacks examples along a new first (batch) dimension.",
        "Each example is (x of shape (3,), y scalar); stacking 4 gives (4, 3) and (4,). Note y is (4,), not (4, 1): compare that with the model's output shape before the loss, or MSE will silently broadcast.",
        topic="loop-arith", level=2),
]
