from helpers import mcq, tf, out, fill, lesson

SUBJECT = "dl-loss-gd"

TOPICS = [
    ("loss-regression", "Regression losses: MSE, MAE, Huber"),
    ("loss-classification", "Classification losses: BCE, cross-entropy"),
    ("gradients", "Derivatives and gradients"),
    ("gd-update", "The gradient descent update and learning rate"),
    ("gd-variants", "Batch vs stochastic vs mini-batch"),
    ("landscape", "Loss landscapes, local minima, saddle points"),
    ("optimizers", "Momentum, RMSProp, Adam, AdamW"),
    ("lr-schedules", "Learning-rate schedules and warmup"),
    ("numerics", "Numerical stability: logits, log(0), PyTorch loss APIs"),
    ("training-loop", "The PyTorch training loop and autograd mechanics"),
    ("grad-clipping", "Exploding gradients and gradient clipping"),
    ("loss-options", "Loss options: reduction, class weights, pos_weight, ignore_index"),
]

LESSONS = {
    "loss-regression": lesson(
        "A loss turns \"how wrong were the predictions?\" into one number that training pushes down. "
        "For predicting numbers such as prices or sales, the loss you pick decides which mistakes hurt most.",
        ["The error of one prediction is prediction minus true value; a loss combines all the errors "
         "into one score, and lower means closer predictions.",
         "MSE (mean squared error) squares each error and averages them, so one big miss costs far more "
         "than several small ones.",
         "MAE (mean absolute error, `nn.L1Loss` in PyTorch) averages the sizes of the errors without "
         "their sign, so every extra unit of error costs the same.",
         "Because of the squaring, a few outliers or wrong labels dominate MSE, while MAE is much less "
         "disturbed by them.",
         "Huber loss is quadratic like MSE for errors below a threshold `delta` (1.0 by default in "
         "`nn.HuberLoss`) and linear like MAE above it."],
        example="""
import torch
import torch.nn as nn
y_hat = torch.tensor([2.0, 7.0, 4.0])
y = torch.tensor([3.0, 5.0, 14.0])  # errors -1, 2, -10
for f in [nn.MSELoss(), nn.L1Loss(), nn.HuberLoss()]:
    print(round(f(y_hat, y).item(), 4))
# 35.0     (1 + 4 + 100) / 3: the miss of 10 dominates
# 4.3333   (1 + 2 + 10) / 3
# 3.8333   (0.5 + 1.5 + 9.5) / 3
""",
        trap="A model output of shape (N, 1) with targets of shape (N,) does not fail in `nn.MSELoss`. "
             "It broadcasts to (N, N) with only a warning and gives a wrong loss. Make the two shapes equal first."),
    "loss-classification": lesson(
        "A classifier outputs a probability for each class. Cross-entropy scores those probabilities, "
        "and it is the standard loss for yes/no and multi-class problems.",
        ["Cross-entropy for one example is `-ln(p_true)`, where `p_true` is the probability the model "
         "gave to the correct class.",
         "It is 0 when `p_true` is 1 and grows without limit as `p_true` nears 0, so a confident wrong "
         "answer is punished hard.",
         "For a yes/no task, binary cross-entropy (BCE) is `-[y ln p + (1 - y) ln(1 - p)]`: with label 1 "
         "it is `-ln p`, with label 0 it is `-ln(1 - p)`.",
         "A model that spreads its probability evenly over K classes has loss `ln(K)`, so a fresh "
         "10-class model should start near 2.30.",
         "In PyTorch, use `nn.CrossEntropyLoss` for one label out of K classes and "
         "`nn.BCEWithLogitsLoss` for yes/no outputs."],
        example="""
import math
for p in [0.99, 0.5, 0.1, 0.01]:
    print(p, round(-math.log(p), 4))
# 0.99 0.0101   confident and right: almost no loss
# 0.5 0.6931
# 0.1 2.3026    same as guessing among 10 classes
# 0.01 4.6052   confident and wrong: large loss
""",
        trap="Using MSE or accuracy as a classification loss. MSE after a sigmoid gives tiny gradients when "
             "the model is confidently wrong, and accuracy is flat almost everywhere, so its gradient is 0."),
    "gradients": lesson(
        "Training needs to know which way to move every weight. The derivative answers that for one "
        "weight, and the gradient answers it for all of them at once.",
        ["The derivative of the loss with respect to a weight is a slope: how much the loss changes "
         "when that weight goes up a little.",
         "A positive slope means raising the weight raises the loss, so you lower the weight. "
         "A negative slope means you raise it.",
         "A partial derivative is the slope for one weight while the others stay fixed. The gradient "
         "is the vector of all of them, one entry per weight.",
         "The gradient points in the direction where the loss rises fastest, so training moves the "
         "opposite way.",
         "In PyTorch, `loss.backward()` applies the chain rule through every operation and stores "
         "each slope in the tensor's `.grad`."],
        example="""
import torch
w = torch.tensor([2.0, -1.0], requires_grad=True)
loss = w[0] ** 2 + w[0] * w[1]
loss.backward()
print(loss.item())      # 2.0  the value
print(w.grad.tolist())  # [3.0, 2.0]  the slopes
# d/dw0 = 2*w0 + w1 = 3,   d/dw1 = w0 = 2
""",
        trap="A gradient of zero does not prove you are at a minimum. The slope is also zero at a maximum "
             "and at a saddle point, which is a minimum along one direction and a maximum along another."),
    "gd-update": lesson(
        "Gradient descent is the rule that turns gradients into learning: take a small step downhill, "
        "then repeat. The learning rate sets the step size, and it is the first setting to check when "
        "training misbehaves.",
        ["The update is `w = w - lr * grad`: subtracting the gradient moves the weight in the direction "
         "that lowers the loss.",
         "The learning rate `lr` is a small positive number that scales the gradient into a step.",
         "Steps shrink on their own near a minimum, because the gradient itself gets smaller there.",
         "If `lr` is too small, the loss falls steadily but very slowly. If it is too large, each step "
         "jumps past the minimum, so the loss bounces, rises or becomes NaN.",
         "`torch.optim.SGD([w], lr=0.1)` applies this same update to every parameter when you call "
         "`step()`."],
        example="""
# loss = w**2, so grad = 2*w and the minimum is at 0
for lr in [0.1, 0.9, 1.1]:
    w = 4.0
    for _ in range(3):
        w = w - lr * 2 * w
    print(lr, round(w, 3))
# 0.1 2.048    steady progress towards 0
# 0.9 -2.048   overshoots and flips sign each step
# 1.1 -6.912   every step lands further away
""",
        trap="A bigger learning rate is not always faster. Past a threshold set by how sharply the loss "
             "curves, each step overshoots more than the last and training diverges."),
    "gd-variants": lesson(
        "Each update needs a gradient, and you choose how much data to use to compute it. That choice "
        "trades the cost of a step against how noisy the step is.",
        ["Batch gradient descent uses the whole dataset for one update: an accurate gradient, but a "
         "slow and costly step.",
         "Stochastic gradient descent (SGD) uses one example per update: very cheap steps, but each "
         "one is noisy.",
         "Mini-batch gradient descent uses a small group of examples, often 32 to 512, and averages "
         "their losses. This is what people usually mean by SGD in practice.",
         "An epoch is one full pass over the training data, so steps per epoch = number of examples "
         "divided by batch size, rounded up if the smaller last batch is kept.",
         "A mini-batch gradient is a noisy estimate of the full gradient. Some noise helps training "
         "move off saddle points and out of sharp minima."],
        example="""
import torch
from torch.utils.data import DataLoader, TensorDataset
ds = TensorDataset(torch.zeros(1000, 1))  # 1000 examples
for b in [1000, 32, 1]:
    print(b, len(DataLoader(ds, batch_size=b)))
# 1000 1    batch GD: one step per epoch
# 32 32     mini-batch: 31 full batches + one of 8
# 1 1000    one example per step
""",
        trap="Comparing two runs \"after 5 epochs\" when their batch sizes differ. The run with the smaller "
             "batch has made many more updates, so the comparison is not like for like."),
    "landscape": lesson(
        "Picture the loss as a hilly surface over all possible weights. Training is a walk downhill on "
        "it, and this picture explains where the walk can slow down or stop.",
        ["A loss landscape has one position for every setting of the weights, and the height at that "
         "position is the loss.",
         "A local minimum is a valley lower than everything close to it. The global minimum is the "
         "lowest point of the whole surface.",
         "Gradient descent sees only the slope where it stands, so it settles in the valley it reaches "
         "from its starting point, with no guarantee that it is the deepest one.",
         "A saddle point has zero gradient but is not a valley: the surface curves up in some "
         "directions and down in others.",
         "In networks with millions of weights, saddle points and flat regions are far more common "
         "than bad local minima."],
        example="""
# f(w) = w**4 - 3*w**2 + w has two valleys
for start in [-2.0, 2.0]:
    w = start
    for _ in range(200):
        w = w - 0.01 * (4 * w**3 - 6 * w + 1)
    f = w**4 - 3 * w**2 + w
    print(start, round(w, 3), round(f, 3))
# -2.0 -1.301 -3.514   the deeper (global) valley
# 2.0 1.131 -1.07      a local minimum
""",
        trap="Blaming slow training on being stuck in a local minimum. In deep networks a stalled loss "
             "usually means a saddle point or a flat region, where gradients are tiny but lower loss is still reachable."),
    "optimizers": lesson(
        "`loss.backward()` computes the gradients, and the optimizer decides how to turn them into "
        "weight updates. Knowing the main ones helps you pick sensible defaults.",
        ["An optimizer such as `torch.optim.SGD` or `torch.optim.Adam` holds the model's parameters "
         "and updates them each time you call `step()`.",
         "Momentum keeps a running velocity of past gradients (`v = mu*v + g`, then `w = w - lr*v`), "
         "like a ball rolling downhill: steady directions speed up and zig-zags cancel out.",
         "RMSProp divides each weight's step by a running average of its squared gradients, so every "
         "weight gets its own step size.",
         "Adam combines both ideas and corrects the averages for starting at zero. Its defaults are "
         "`lr=1e-3` and `betas=(0.9, 0.999)`.",
         "AdamW is Adam with weight decay applied directly to the weights. It is the usual choice for "
         "training and fine-tuning transformers."],
        example="""
import torch
w = torch.tensor(0.0, requires_grad=True)
opt = torch.optim.SGD([w], lr=0.1, momentum=0.9)
for _ in range(4):
    old = w.item()
    opt.zero_grad()
    w.backward()               # the gradient is always 1
    opt.step()
    print(round(old - w.item(), 4))
# 0.1, 0.19, 0.271, 0.3439 (one per line)
# The step keeps growing towards lr / (1 - 0.9) = 1.0
""",
        trap="`Adam(weight_decay=...)` is not the same as AdamW. Adam adds the decay to the gradient, which "
             "its per-weight scaling then changes. AdamW shrinks the weights directly, separate from that scaling."),
    "lr-schedules": lesson(
        "One fixed learning rate is rarely best for a whole run. A schedule changes it as training goes "
        "on: larger steps for fast early progress, smaller steps to settle at the end.",
        ["A learning-rate schedule is a rule that changes the learning rate during training instead of "
         "keeping it constant.",
         "Step decay multiplies the rate by a factor at fixed intervals: `StepLR(opt, step_size=2, "
         "gamma=0.1)` divides it by 10 after every 2 calls to `sched.step()`.",
         "Cosine decay lowers the rate along a smooth half-cosine curve: slowly at first, fastest in "
         "the middle, slowly again at the end.",
         "Warmup starts with a very small rate and raises it over the first steps, because the earliest "
         "updates of a fresh model are unreliable. It is standard for Adam with transformers.",
         "Call `opt.step()` first and `sched.step()` after it, once per epoch or once per batch, "
         "whichever unit the schedule was set up in."],
        example="""
import torch
w = torch.zeros(1, requires_grad=True)
opt = torch.optim.SGD([w], lr=0.1)
warm = lambda s: min(1.0, (s + 1) / 4)  # 4 warmup steps
sched = torch.optim.lr_scheduler.LambdaLR(opt, warm)
lrs = []
for step in range(6):
    lrs.append(round(sched.get_last_lr()[0], 3))
    opt.step()
    sched.step()
print(lrs)  # [0.025, 0.05, 0.075, 0.1, 0.1, 0.1]
""",
        trap="Calling `sched.step()` after every batch when the schedule was set up in epochs. The "
             "learning rate then decays hundreds of times too fast and training stalls early."),
    "numerics": lesson(
        "Many training bugs are not in the model but in what is fed to the loss. Knowing what each "
        "PyTorch loss expects prevents silently wrong numbers and NaN.",
        ["A logit is the raw score a model outputs before any softmax or sigmoid. Softmax or sigmoid "
         "turns logits into probabilities.",
         "`nn.CrossEntropyLoss` expects raw logits of shape (N, C) and integer class indices of shape "
         "(N,) with dtype `long`. It applies log-softmax itself.",
         "`nn.BCEWithLogitsLoss` expects raw logits and applies the sigmoid inside in a numerically "
         "stable way. `nn.BCELoss` expects probabilities between 0 and 1.",
         "`log(0)` is minus infinity, so computing a probability first and taking its log later can "
         "give inf or NaN when the probability rounds to exactly 0 or 1.",
         "The losses that take logits avoid this by combining the two steps in one stable formula, "
         "which is why they are preferred."],
        example="""
import torch
import torch.nn as nn
logits = torch.tensor([[10.0, 0.0, 0.0]])
y = torch.tensor([0])        # class index, dtype long
ce = nn.CrossEntropyLoss()
print(round(ce(logits, y).item(), 4))   # 0.0001
probs = logits.softmax(dim=1)           # softmax too early
print(round(ce(probs, y).item(), 4))    # 0.5515
# Softmax is applied twice: a confident, correct
# prediction now looks poor and its gradients shrink.
""",
        trap="Ending the model with a softmax layer and then using `nn.CrossEntropyLoss`. Nothing raises, "
             "but softmax runs twice, so the loss cannot get close to 0 and learning slows down."),
    "training-loop": lesson(
        "Every PyTorch model, from a single weight to a large language model, is trained by the same "
        "five lines in a loop. Knowing what each line does lets you spot most training bugs.",
        ["One iteration is: `opt.zero_grad()`, forward pass, compute the loss, `loss.backward()`, "
         "`opt.step()`.",
         "`loss.backward()` adds new gradients into `.grad` and does not replace the old ones, so "
         "without `zero_grad()` the gradients of every earlier batch pile up.",
         "`opt.step()` only reads the stored gradients and updates the weights, so it must come after "
         "`backward()`.",
         "`torch.no_grad()` stops autograd from recording operations. The loss values come out the "
         "same, but validation uses less memory and time.",
         "Training loss that keeps falling while validation loss starts to rise means overfitting: "
         "the model is memorising the training data."],
        example="""
import torch
x = torch.tensor([1.0, 2.0, 3.0])
y = 3 * x                        # the true rule
w = torch.tensor(0.0, requires_grad=True)
opt = torch.optim.SGD([w], lr=0.05)
for _ in range(50):
    opt.zero_grad()                   # clear old grads
    loss = ((w * x - y) ** 2).mean()  # forward + loss
    loss.backward()                   # fill w.grad
    opt.step()                        # update w
print(round(w.item(), 3))  # 3.0
""",
        trap="Logging with `running_loss += loss` keeps every batch's computation graph alive, so memory "
             "grows until it runs out. Add `loss.item()`, which is a plain Python number."),
    "grad-clipping": lesson(
        "Now and then one batch produces a huge gradient, and a single oversized step can wreck a model. "
        "Gradient clipping is the standard guard against that.",
        ["Exploding gradients are gradients that become very large, so the weights jump wildly and the "
         "loss shoots up to inf or NaN.",
         "The typical sign is a smooth loss curve that suddenly spikes and turns into NaN a few steps "
         "later.",
         "Gradient clipping caps the size of the gradient before the update. "
         "`torch.nn.utils.clip_grad_norm_(params, max_norm)` is the usual call.",
         "It measures one combined norm over all the parameters. If that is above `max_norm`, it "
         "scales every gradient by the same factor, so the direction is kept.",
         "Clip after `loss.backward()` and before `opt.step()`: the gradients must exist to be "
         "clipped, and the step must use the clipped ones."],
        example="""
import torch
w = torch.tensor([0.0, 0.0], requires_grad=True)
(3 * w[0] + 4 * w[1]).backward()
print(w.grad.tolist())   # [3.0, 4.0]  norm = 5
clip = torch.nn.utils.clip_grad_norm_
n = clip([w], max_norm=1.0)
print(n.item())          # 5.0  the norm BEFORE clipping
print([round(g, 4) for g in w.grad.tolist()])
# [0.6, 0.8]  same direction, norm is now 1
""",
        trap="`clip_grad_norm_` does not clip each tensor or each layer separately. It uses one norm over "
             "all parameters. Its sibling `clip_grad_value_` clamps each element instead, which changes the direction."),
    "loss-options": lesson(
        "PyTorch losses have a few options that change what the single loss number means. They matter "
        "for imbalanced data, padded sequences and per-example weighting.",
        ["`reduction` decides how per-example losses are combined: `'mean'` (the default) averages "
         "them, `'sum'` adds them and `'none'` returns one loss per example.",
         "`'mean'` keeps the gradient size about the same for any batch size. `'sum'` grows with the "
         "batch, which acts like a larger learning rate.",
         "`nn.CrossEntropyLoss` skips any target equal to `ignore_index` (-100 by default). That is how "
         "padding and masked tokens are left out of the loss.",
         "`pos_weight` in `nn.BCEWithLogitsLoss` multiplies the loss of positive examples only, so rare "
         "positives such as fraud cases are not drowned out by the many negatives.",
         "`weight=` in `nn.CrossEntropyLoss` gives each class its own weight, and the mean then divides "
         "by the sum of the weights used, not by the number of examples."],
        example="""
import torch
import torch.nn as nn
logits = torch.zeros(3, 4)         # 3 examples, 4 classes
y = torch.tensor([0, 1, -100])     # the last one is ignored
per = nn.CrossEntropyLoss(reduction='none')(logits, y)
print([round(v, 4) for v in per.tolist()])
# [1.3863, 1.3863, 0.0]
print(round(nn.CrossEntropyLoss()(logits, y).item(), 4))
# 1.3863  the mean is over the 2 kept targets, not 3
""",
        trap="Switching to `reduction='sum'` and keeping the same learning rate. The gradients become "
             "batch-size times larger, so with SGD it is like multiplying the learning rate by the batch size."),
}

QUESTIONS = [
    # --------------------------------------------------------- loss-regression
    out("y_true = [3.0, 5.0]\ny_pred = [2.0, 7.0]\nmse = sum((t - p) ** 2 for t, p in zip(y_true, y_pred)) / 2\nprint(mse)",
        ["2.5", "1.5", "5.0", "3.0"], 0,
        "Errors are 1 and -2. Square, then average.",
        "(1^2 + (-2)^2) / 2 = (1 + 4) / 2 = 2.5. MSE = mean squared error.",
        topic="loss-regression", level=1),
    mcq("What does MAE (mean absolute error) measure?",
        ["The average size of the errors, ignoring their sign",
         "The average of the squared errors, in squared units",
         "The size of the largest error, ignoring its sign",
         "The average of the signed errors, so they can cancel"], 0,
        "What happens to -3 when you take its absolute value?",
        "MAE = mean(|y - y_hat|). An MAE of 3 on house prices in lakhs means 'off by 3 lakh on average'.",
        topic="loss-regression", level=1),
    out("import torch\nimport torch.nn as nn\ny_hat = torch.tensor([1.0, 2.0, 3.0])\ny = torch.tensor([1.0, 2.0, 5.0])\nprint(round(nn.MSELoss()(y_hat, y).item(), 4), round(nn.L1Loss()(y_hat, y).item(), 4))",
        ["1.3333 0.6667", "4.0 2.0", "0.6667 1.3333", "1.3333 2.0"], 0,
        "Only one prediction is wrong, by 2. Both losses average over 3 items.",
        "MSE = (0 + 0 + 4) / 3 = 1.3333. MAE (nn.L1Loss) = (0 + 0 + 2) / 3 = 0.6667.",
        topic="loss-regression", level=2),
    mcq("Your house-price data has a few wildly wrong labels (typos like 10x the real price). Which loss is least thrown off by them?",
        ["MAE (mean absolute error)",
         "MSE (mean squared error)",
         "RMSE (root mean squared error)",
         "Half MSE (MSE divided by two)"], 0,
        "Squaring a huge error makes it enormous.",
        "MSE squares errors, so one error of 100 counts like 10,000 errors of 1 and drags the model toward the outliers. Halving MSE or taking its root doesn't change which model wins. MAE grows only linearly.",
        topic="loss-regression", level=2),
    out("import torch\nimport torch.nn as nn\ny_hat = torch.tensor([0.5, 3.0])\ny = torch.tensor([0.0, 0.0])\nprint(round(nn.HuberLoss(delta=1.0)(y_hat, y).item(), 4))",
        ["1.3125", "4.625", "1.75", "2.5"], 0,
        "Below delta: 0.5*e^2. Above delta: delta*(|e| - 0.5*delta).",
        "Error 0.5 -> 0.5 * 0.25 = 0.125. Error 3 -> 1 * (3 - 0.5) = 2.5. Mean = 1.3125. MSE would give 4.625; Huber caps the outlier's influence.",
        diagram="""
 loss       MSE /
  |            /   / Huber (linear part)
  |           /  /
  |         _/_/
  |  ____--      <- quadratic near 0
  +-----------------> |error|
          delta
""",
        topic="loss-regression", level=3),
    tf("Huber loss behaves like MSE for small errors and like MAE for large errors.",
       True,
       "Look at the two branches of its formula.",
       "Quadratic inside |e| <= delta (smooth gradient near the target), linear outside (outliers get a bounded gradient).",
       topic="loss-regression", level=3),
    out("import numpy as np\ny = np.array([1.0, 2.0, 3.0, 4.0, 100.0])\nc = np.linspace(0, 100, 10001)\nmse = ((y[None, :] - c[:, None]) ** 2).mean(axis=1)\nmae = np.abs(y[None, :] - c[:, None]).mean(axis=1)\nprint(round(float(c[mse.argmin()]), 2), round(float(c[mae.argmin()]), 2))",
        ["22.0 3.0", "3.0 22.0", "22.0 22.0", "3.0 3.0"], 0,
        "Which summary statistic does each loss pick for a single constant prediction?",
        "The constant that minimises MSE is the mean (22.0, pulled up by the outlier 100). The constant that minimises MAE is the median (3.0). That's why MAE is 'robust'.",
        topic="loss-regression", level=4),
    mcq("Near the end of training, errors are tiny. Why can MAE make the final convergence jittery compared with MSE?",
        ["MAE's gradient keeps the same size as the error shrinks",
         "MAE's gradient grows towards infinity as the error shrinks",
         "MAE's gradient drops to zero before the error gets small",
         "MAE's gradient flips its sign only when the error is large"], 0,
        "d|e|/de vs d(e^2)/de near e = 0.",
        "d|e|/de = sign(e): constant magnitude, so the optimizer overshoots back and forth around the target. d(e^2)/de = 2e naturally slows down. Huber gets both benefits.",
        topic="loss-regression", level=4),

    # ----------------------------------------------------- loss-classification
    mcq("Cross-entropy loss for a classifier is large when...",
        ["it gives the true class a low probability",
         "it gives the true class a high probability",
         "it gives every wrong class a low probability",
         "it ranks the true class above every other class"], 0,
        "Which single probability goes inside the -log?",
        "If p_true = 0.99, loss = 0.01. If p_true = 0.01, loss = 4.6. Confident wrong answers are punished hard.",
        topic="loss-classification", level=1),
    out("import math\np_true = 0.5\nprint(round(-math.log(p_true), 4))",
        ["0.6931", "0.5", "1.0", "-0.6931"], 0,
        "Cross-entropy for one example is -ln(p of the true class).",
        "-ln(0.5) = 0.6931. The minus sign makes the loss positive (log of a probability is <= 0).",
        topic="loss-classification", level=1),
    out("import torch\nimport torch.nn as nn\np = torch.tensor([0.9])\ny = torch.tensor([1.0])\nprint(round(nn.BCELoss()(p, y).item(), 4))",
        ["0.1054", "0.9", "0.1", "2.3026"], 0,
        "y = 1, so only the -log(p) part counts.",
        "BCE = -[y log p + (1 - y) log(1 - p)] = -log(0.9) = 0.1054.",
        topic="loss-classification", level=2),
    out("import torch\nimport torch.nn as nn\nlogits = torch.zeros(4, 10)\ntargets = torch.tensor([0, 3, 7, 9])\nprint(round(nn.CrossEntropyLoss()(logits, targets).item(), 4))",
        ["2.3026", "0.0", "0.1", "10.0"], 0,
        "All-zero logits = uniform probabilities 1/10.",
        "Each class gets 0.1, so loss = -ln(0.1) = ln(10) = 2.3026. That's the expected loss of a fresh 10-class model: a great sanity check at step 0.",
        topic="loss-classification", level=2),
    tf("A 10-class classifier whose loss is about 2.30 on the very first batch definitely has a bug.",
       False,
       "What loss does random guessing among 10 classes give?",
       "ln(10) = 2.3026 is exactly what a model predicting near-uniform probabilities gets. A first-batch loss far ABOVE ln(K) is the warning sign.",
       topic="loss-classification", level=2),
    out("import torch\nimport torch.nn as nn\nlogits = torch.tensor([[1.0, 2.0, 3.0]])\ntarget = torch.tensor([2])\nprint(round(nn.CrossEntropyLoss()(logits, target).item(), 4))",
        ["0.4076", "0.6652", "1.4076", "3.0"], 0,
        "Softmax first, then -log of the probability of class 2.",
        "softmax([1, 2, 3])[2] = 0.6652, and -ln(0.6652) = 0.4076. 0.6652 is the probability itself, not the loss.",
        topic="loss-classification", level=3),
    out("import torch\nz = torch.tensor(-6.0, requires_grad=True)\np = torch.sigmoid(z)\n((p - 1.0) ** 2).backward()\nmse_grad = z.grad.item(); z.grad = None\np = torch.sigmoid(z)\n(-torch.log(p)).backward()\nprint(round(mse_grad, 4), round(z.grad.item(), 4))",
        ["-0.0049 -0.9975", "-0.9975 -0.0049", "-0.0049 -0.0049", "-0.9975 -0.9975"], 0,
        "The true label is 1 but the model is confidently saying 0. Which loss pushes harder?",
        "With sigmoid + MSE the gradient includes p(1 - p) = 0.0025, so it almost vanishes exactly when the model is confidently wrong. With BCE the gradient is p - y = -0.9975: a full-strength push.",
        topic="loss-classification", level=3),
    tf("Accuracy would make a good training loss because it is exactly what we care about.",
       False,
       "If you nudge one weight a tiny bit, does accuracy usually change?",
       "Accuracy is piecewise constant (it changes only when a prediction flips), so its gradient is 0 almost everywhere. We train on a smooth surrogate like cross-entropy and report accuracy as a metric.",
       analogy="Like trying to tune performance using only a pass/fail test: a 10% speed-up still just says 'pass'.",
       topic="loss-classification", level=3),
    out("import torch\nimport torch.nn.functional as F\nlogits = torch.tensor([[1.0, 2.0, 3.0]], requires_grad=True)\nF.cross_entropy(logits, torch.tensor([2])).backward()\nprint([round(g, 4) for g in logits.grad[0].tolist()])",
        ["[0.09, 0.2447, -0.3348]", "[0.09, 0.2447, 0.6652]", "[0.0, 0.0, -1.0]", "[-0.09, -0.2447, 0.3348]"], 0,
        "The gradient of softmax + CE w.r.t. the logits has a famously simple form.",
        "dL/dz = softmax(z) - one_hot(y) = [0.09, 0.2447, 0.6652 - 1]. Wrong classes get pushed down by their probability; the true class gets pushed up by (1 - p).",
        topic="loss-classification", level=4),
    out("import torch\nimport torch.nn as nn\nlogits = torch.tensor([[10.0, 0.0, 0.0]])\ny = torch.tensor([0])\nplain = nn.CrossEntropyLoss()(logits, y).item()\nsmooth = nn.CrossEntropyLoss(label_smoothing=0.3)(logits, y).item()\nprint(round(plain, 4), smooth > plain)",
        ["0.0001 True", "0.0001 False", "0.0 False", "2.3026 True"], 0,
        "Label smoothing changes the target from 'all on class 0' to 'mostly class 0'.",
        "Without smoothing a confident correct prediction has near-zero loss. With label_smoothing=0.3 the target puts 0.1 on each other class, so extreme confidence is penalised: the loss is higher and the model is discouraged from infinite logits.",
        topic="loss-classification", level=4),

    # ---------------------------------------------------------------- gradients
    mcq("In plain terms, what does the derivative of the loss with respect to a weight tell you?",
        ["How much, and which way, the loss moves if you nudge the weight",
         "How far, and which way, the weight is from its best value",
         "How much the loss has dropped since the weight was first set",
         "How much of the total loss this one weight is responsible for"], 0,
        "It's a slope.",
        "A derivative is a slope: +3 means 'increase this weight a little and the loss goes up about 3x as much'. Training uses it to decide which way to move each weight.",
        topic="gradients", level=1),
    out("import torch\nx = torch.tensor(3.0, requires_grad=True)\ny = x ** 2\ny.backward()\nprint(x.grad.item())",
        ["6.0", "9.0", "3.0", "2.0"], 0,
        "d(x^2)/dx = 2x.",
        "The derivative of x^2 is 2x; at x = 3 that's 6.0. 9.0 is the value of y, not its slope.",
        topic="gradients", level=1),
    tf("The gradient vector points in the direction in which the loss DEcreases fastest.",
       False,
       "Gradient descent SUBTRACTS the gradient. Why?",
       "The gradient points uphill (steepest increase). That's why the update is w - lr * grad: we go the opposite way.",
       topic="gradients", level=2),
    out("import torch\nw = torch.tensor([1.0, 2.0], requires_grad=True)\nloss = w[0] ** 2 + 3 * w[1]\nloss.backward()\nprint(w.grad.tolist())",
        ["[2.0, 3.0]", "[1.0, 6.0]", "[2.0, 6.0]", "[1.0, 3.0]"], 0,
        "Take each partial derivative separately, holding the other weight fixed.",
        "d/dw0 of w0^2 = 2*w0 = 2.0; d/dw1 of 3*w1 = 3.0. The gradient is the vector of partial derivatives [2.0, 3.0].",
        topic="gradients", level=2),
    fill("The vector of all partial derivatives of the loss with respect to every weight is called the ____.",
         "gradient",
         "It's what loss.backward() fills into .grad.",
         "The gradient collects one partial derivative per parameter. For a model with 1M weights it's a 1M-long vector.",
         topic="gradients", level=2),
    mcq("You estimate a gradient numerically: (L(w + h) - L(w - h)) / (2h). Why is this used in practice?",
        ["To check a hand-written backward pass on a few parameters",
         "To train big networks faster than backpropagation can",
         "To get exact gradients where backpropagation only estimates",
         "To let loss.backward() handle functions without a formula"], 0,
        "How many forward passes would a 1M-parameter model need?",
        "Finite differences cost 2 forward passes per parameter, hopeless for training. Backprop gets all gradients in about one backward pass. Finite differences are a unit test for custom gradients (torch.autograd.gradcheck).",
        analogy="It's a slow but trustworthy reference implementation used only in tests.",
        topic="gradients", level=3),
    tf("If the gradient of the loss is exactly zero at some point, that point must be a minimum.",
       False,
       "Think of the top of a hill, or a horse saddle.",
       "Zero gradient means a flat spot (a critical point): it could be a minimum, a maximum, or a saddle point. f(x, y) = x^2 - y^2 has zero gradient at (0, 0), which is a saddle.",
       topic="gradients", level=3),

    # ---------------------------------------------------------------- gd-update
    mcq("In gradient descent, what is the 'learning rate'?",
        ["How big a step each weight update takes",
         "How many examples each weight update uses",
         "How much the accuracy improves in each epoch",
         "How many weight updates there are in an epoch"], 0,
        "w_new = w - (this) * gradient.",
        "The learning rate scales the gradient into a step. Typical values: 0.1-0.001 for SGD, 1e-3 to 1e-5 for Adam.",
        analogy="Walking downhill in fog: the gradient tells you which way is down, the learning rate is your stride length.",
        topic="gd-update", level=1),
    fill("The gradient descent update is: w_new = w - ____ * gradient.",
         "learning_rate",
         "The step-size knob.",
         "w <- w - lr * grad. Also written with eta or alpha.",
         topic="gd-update", level=1),
    out("w = 0.0\nlr = 0.1\nfor _ in range(2):\n    grad = 2 * (w - 3)\n    w = w - lr * grad\nprint(round(w, 4))",
        ["1.08", "0.6", "1.2", "3.0"], 0,
        "Loss (w - 3)^2 has gradient 2(w - 3). Do step 1, then step 2 from the new w.",
        "Step 1: grad = -6, w = 0.6. Step 2: grad = -4.8, w = 0.6 + 0.48 = 1.08. Steps shrink as we approach the minimum at 3 because the gradient shrinks.",
        diagram="""
 loss (w-3)^2
  |\\
  | o w=0
  |  \\o w=0.6
  |    \\o w=1.08 ...   __/
  |      \\______o_____/
  +-------------3-------- w
""",
        topic="gd-update", level=2),
    out("import torch\nw = torch.tensor(2.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nloss = w ** 2\nloss.backward()\nopt.step()\nprint(round(w.item(), 4))",
        ["1.6", "2.4", "1.8", "0.4"], 0,
        "grad of w^2 at 2 is 4; step = lr * grad.",
        "grad = 2w = 4.0; w = 2.0 - 0.1 * 4.0 = 1.6. optimizer.step() does exactly this for every parameter.",
        topic="gd-update", level=2),
    mcq("Training loss goes down extremely slowly but steadily for hours. The most likely learning-rate issue?",
        ["The learning rate is too small",
         "The learning rate is too large",
         "The learning rate decays too slowly",
         "The learning rate rises too quickly"], 0,
        "Is the direction wrong, or only the pace?",
        "A too-small lr is stable but crawls. Too large shows up as a jumpy, rising or NaN loss.",
        topic="gd-update", level=2),
    tf("Increasing the learning rate always makes training converge faster.",
       False,
       "What happens if each step jumps past the bottom of the valley?",
       "Beyond a threshold, steps overshoot the minimum; the loss oscillates and then diverges (often to NaN). Faster only up to a point.",
       topic="gd-update", level=2),
    out("w = 0.0\nlr = 1.0\nhistory = []\nfor _ in range(4):\n    w = w - lr * 2 * (w - 3)\n    history.append(w)\nprint(history)",
        ["[6.0, 0.0, 6.0, 0.0]", "[3.0, 3.0, 3.0, 3.0]", "[6.0, 12.0, 24.0, 48.0]", "[2.0, 2.67, 2.89, 2.96]"], 0,
        "Loss (w - 3)^2, gradient 2(w - 3), lr = 1.0. Compute the first step carefully.",
        "From 0: grad = -6, w = 6. From 6: grad = 6, w = 0. The step lands exactly on the mirror point every time, so it oscillates forever and never reaches 3.",
        topic="gd-update", level=3),
    mcq("For the loss L(w) = (w - 3)^2 (curvature L'' = 2), plain gradient descent converges only if...",
        ["0 < lr < 1",
         "0 < lr < 0.5",
         "0.5 < lr < 1",
         "1 < lr < 2"], 0,
        "Write w_new - 3 as a multiple of (w - 3).",
        "w_new - 3 = (1 - 2 lr)(w - 3). It shrinks only if |1 - 2 lr| < 1, i.e. 0 < lr < 1. lr = 1 oscillates, lr > 1 diverges. In general, the sharpest direction (largest curvature) sets the max stable lr = 2 / curvature.",
        topic="gd-update", level=4),
    out("w = 0.0\nfor lr in (0.5, 1.1):\n    w = 0.0\n    for _ in range(10):\n        w = w - lr * 2 * (w - 3)\n    print(round(abs(w - 3), 2))",
        ["0.0\n18.58", "0.0\n0.0", "18.58\n0.0", "3.0\n3.0"], 0,
        "Each step multiplies the distance to 3 by |1 - 2 lr|.",
        "lr = 0.5: factor 0 -> lands on 3 in one step. lr = 1.1: factor |1 - 2.2| = 1.2 -> distance 3 * 1.2^10 = 18.58 and growing. Just past the threshold, training explodes.",
        topic="gd-update", level=4),

    # -------------------------------------------------------------- gd-variants
    mcq("What is the difference between batch gradient descent and stochastic gradient descent (SGD)?",
        ["Batch uses the whole dataset for each step; SGD uses one or a few examples",
         "Batch uses one or a few examples for each step; SGD uses the whole dataset",
         "Batch updates all the weights in each step; SGD updates a random few of them",
         "Batch follows the gradient in each step; SGD moves in a random direction"], 0,
        "'Stochastic' means random. What is picked at random?",
        "Batch GD: accurate gradient, expensive step. SGD: cheap, noisy step. Mini-batch (e.g. 32-512 examples) is the practical middle and is what people usually mean by SGD.",
        topic="gd-variants", level=1),
    mcq("With 50,000 training examples and a mini-batch size of 128 (keeping the smaller last batch), how many update steps are in one epoch?",
        ["391", "390", "128", "50,000"], 0,
        "What happens to the examples left over after the last full batch?",
        "50,000 / 128 = 390.6, so 390 full batches + 1 partial batch = 391 steps. With drop_last=True it would be 390.",
        topic="gd-variants", level=2),
    tf("Mini-batch gradients are noisy estimates of the full-dataset gradient, and that noise can actually help training.",
       True,
       "Think about getting stuck on a flat saddle.",
       "Noise jostles the parameters off saddle points and out of sharp, narrow minima, which often generalise worse. It's a feature, within limits.",
       topic="gd-variants", level=2),
    out("import torch\ntorch.manual_seed(0)\nx = torch.randn(1000)\ny = 3 * x\nw = torch.tensor(0.0)\nfull = (2 * (w * x - y) * x).mean()\nmini = (2 * (w * x[:32] - y[:32]) * x[:32]).mean()\nprint(round(full.item(), 2) != round(mini.item(), 2), full.item() < 0)",
        ["True True", "False True", "True False", "False False"], 0,
        "A 32-example estimate vs the 1000-example gradient: same sign, slightly different value?",
        "The mini-batch gradient is an estimate of the full one: same direction on average (both negative, pointing towards w = 3), but not equal. That gap is the 'noise' in SGD.",
        topic="gd-variants", level=3),
    mcq("A published recipe trains with SGD at batch size 1,024 and learning rate 0.4. Your GPU only fits batch size 128. Which learning rate is the usual first try?",
    ["0.05", "0.14", "0.4", "3.2"], 0,
    "How many of your steps cover the same data as one step of the recipe?",
    "Your batch is 8 times smaller, so you take 8 steps where the recipe takes one, and each should go about an eighth as far: 0.4 / 8 = 0.05. This is the linear scaling rule for SGD. Keeping 0.4 pairs a noisier gradient with a step that is too big. Dividing by sqrt(8) gives 0.14, a rule of thumb more often used with Adam. Either is a starting point for tuning.",
    topic="gd-variants", level=3),
    mcq("A team trains with a huge batch (64k) and gets lower training loss but worse test accuracy than with batch 256 at the same number of epochs. Which explanation is most widely cited?",
        ["Less gradient noise leads to sharper minima, which generalise worse",
         "More gradient noise keeps the model from settling into any minimum",
         "Fewer updates leave the model underfitted on its own training data",
         "Larger batches let information from the test set leak into training"], 0,
        "What did the noise of small batches do for you?",
        "Large batches have little gradient noise and make fewer updates per epoch. Keskar et al. linked this to sharp minima and the 'generalisation gap'. It isn't underfitting: the training loss is lower. Remedies: scale lr with warmup, train longer, or use the LARS/LAMB optimizers. How far sharpness explains the gap is still debated.",
        topic="gd-variants", level=4),

    # ----------------------------------------------------------------- landscape
    mcq("What is a 'loss landscape'?",
        ["The loss value for every possible setting of the weights",
         "The loss value for every epoch of one training run",
         "The loss value for every single example in the training set",
         "The loss value for every layer of a trained network"], 0,
        "Training is a walk on it.",
        "Each point is one set of weights; its height is the loss. Gradient descent walks downhill on this surface.",
        topic="landscape", level=1),
    mcq("What is the difference between a local minimum and the global minimum?",
        ["Local: lower than everything nearby; global: the lowest point of all",
         "Local: the lowest point of all; global: lower than everything nearby",
         "Local: the lowest for one weight; global: the lowest for one layer",
         "Local: the lowest on training data; global: the lowest on test data"], 0,
        "Think of valleys on a map: how far do you look before you call one the lowest?",
        "Gradient descent only sees the local slope, so it settles into some valley, not necessarily the deepest one.",
        diagram="""
 loss
  |  \\      /\\        /
  |   \\_o_/  \\      /
  |   local   \\_o__/
  |          global
  +--------------------- w
""",
        topic="landscape", level=2),
    tf("For deep networks with millions of parameters, most points where the gradient is zero are saddle points rather than bad local minima.",
       True,
       "For a true minimum, the loss must curve upward in EVERY one of a million directions.",
       "A critical point is a minimum only if every direction curves up. In high dimensions it's far more likely that some curve up and some down: a saddle. Plateaus and saddles, not local minima, are the usual slowdown.",
       topic="landscape", level=3),
    out("import torch\np = torch.tensor([0.0, 0.0], requires_grad=True)\nf = p[0] ** 2 - p[1] ** 2\nf.backward()\nprint(p.grad.tolist(), (torch.tensor([0.0, 0.1]) ** 2 * torch.tensor([1.0, -1.0])).sum().item() < 0)",
        ["[0.0, 0.0] True", "[0.0, 0.0] False", "[2.0, -2.0] True", "[1.0, -1.0] False"], 0,
        "Gradient at the origin; then: is the function lower if you move along y?",
        "f = x^2 - y^2 has zero gradient at (0, 0), yet moving along y lowers f (f(0, 0.1) = -0.01 < 0). Zero gradient, not a minimum: a saddle point.",
        diagram="""
   saddle f = x^2 - y^2
        up along x
          \\   /
   down --  o  -- down along y
          /   \\
""",
        topic="landscape", level=3),
    mcq("Why are 'flat' minima often believed to generalise better than 'sharp' ones?",
        ["A small shift between training and test data barely raises the loss",
         "A small training loss is guaranteed wherever the surface is flat",
         "A large gradient there keeps pushing the weights to better values",
         "A large share of the weights is zero there, so the model is simpler"], 0,
        "How similar are the loss surfaces of the training data and the test data?",
        "If the test-loss surface is the training surface nudged a little, a wide basin stays low while a narrow spike can rise sharply. This motivates small-batch noise, SAM (sharpness-aware minimisation) and weight averaging.",
        topic="landscape", level=4),
    tf("The loss of a neural network with hidden layers is a convex function of its weights, so any minimum gradient descent finds is the global one.",
       False,
       "Swap two hidden units: does the loss change?",
       "Neural-net losses are non-convex: permuting hidden units alone gives many equivalent minima, with ridges between them. Only special cases (linear/logistic regression) are convex.",
       topic="landscape", level=4),

    # ----------------------------------------------------------------- optimizers
    mcq("What is an 'optimizer' in PyTorch (like torch.optim.SGD or Adam)?",
        ["The object that updates the weights using the gradients",
         "The object that computes the gradients from the loss",
         "The object that measures how wrong the predictions are",
         "The object that picks the examples for the next batch"], 0,
        "You call .step() on it.",
        "loss.backward() computes gradients; optimizer.step() turns them into weight updates following its rule (plain SGD, momentum, Adam...).",
        topic="optimizers", level=1),
    mcq("What does 'momentum' add to gradient descent?",
        ["A decaying sum of past gradients, which smooths and speeds up the steps",
         "A decaying sum of squared gradients, which rescales each weight's step",
         "A decaying learning rate, which makes the steps smaller near the end",
         "A decaying noise term, which helps the steps escape from a minimum"], 0,
        "A ball rolling downhill doesn't stop instantly at every bump.",
        "Momentum: v = mu*v + g; w -= lr*v. Directions where gradients agree speed up; directions where they flip sign cancel out.",
        analogy="A ball rolling down a valley: it builds speed along the valley floor and stops bouncing between the walls.",
        topic="optimizers", level=2),
    fill("The default learning rate of torch.optim.Adam is ____ (write it like 1e-2).",
         "1e-3",
         "A power of ten; most training scripts start Adam from it.",
         "Adam defaults: lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.",
         topic="optimizers", level=2),
    out("import torch\nw = torch.tensor(0.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1, momentum=0.9)\nfor _ in range(2):\n    opt.zero_grad()\n    (w * 1.0).backward()\n    opt.step()\nprint(round(w.item(), 4))",
        ["-0.29", "-0.2", "-0.19", "-0.1"], 0,
        "Constant gradient 1. PyTorch: v = 0.9*v + g, w -= lr*v.",
        "Step 1: v = 1, w = -0.1. Step 2: v = 0.9 + 1 = 1.9, w = -0.1 - 0.19 = -0.29. Plain SGD would give -0.2; momentum has sped up.",
        topic="optimizers", level=3),
    mcq("What does RMSProp (and the second half of Adam) do with squared gradients?",
        ["Divides each parameter's step by the root of a running average of g^2",
         "Multiplies each parameter's step by the root of a running average of g^2",
         "Divides every parameter's step by the largest g^2 in the network",
         "Adds a running average of g^2 to the loss as a penalty on big steps"], 0,
        "What would help when one parameter's gradients are 1000x bigger than another's?",
        "step = lr * g / (sqrt(E[g^2]) + eps). It normalises the step size per parameter, so parameters with big gradients take smaller steps than plain SGD would give them, and a tiny-gradient parameter (rare word embedding) still moves.",
        topic="optimizers", level=3),
    tf("Adam combines momentum (a running mean of gradients) with RMSProp-style scaling (a running mean of squared gradients), plus a bias correction for the first steps.",
       True,
       "The name stands for 'adaptive moment estimation'.",
       "m = b1*m + (1-b1)*g, v = b2*v + (1-b2)*g^2, both bias-corrected because they start at 0, then w -= lr * m_hat / (sqrt(v_hat) + eps).",
       topic="optimizers", level=3),
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\nopt = torch.optim.Adam([w], lr=0.1)\n(1000.0 * w).backward()\nopt.step()\nprint(round(w.item(), 4))",
        ["0.9", "-99.0", "0.999", "1.0"], 0,
        "After bias correction, the first step is m_hat / sqrt(v_hat) = g / |g|.",
        "On step 1, m_hat = g and v_hat = g^2, so the update is lr * g / |g| = lr * 1 = 0.1, whatever the gradient's size. Plain SGD would jump to -99. This scale-invariance is why Adam is forgiving about loss scale.",
        topic="optimizers", level=4),
    out("import torch\nresults = []\nfor Opt in (torch.optim.Adam, torch.optim.AdamW):\n    w = torch.tensor(1.0, requires_grad=True)\n    opt = Opt([w], lr=0.1, weight_decay=0.1)\n    (0.0 * w).backward()\n    opt.step()\n    results.append(round(w.item(), 4))\nprint(results)",
        ["[0.9, 0.99]", "[0.99, 0.99]", "[0.99, 0.9]", "[1.0, 1.0]"], 0,
        "The loss gradient is 0; only weight decay acts. Adam folds decay INTO the gradient, AdamW applies it to the weight directly.",
        "Adam: g = 0 + 0.1*w = 0.1, then Adam normalises it into a full lr-size step: 1 - 0.1 = 0.9. AdamW: w *= (1 - lr*wd) = 0.99, and the zero gradient gives no Adam step. Decoupled decay behaves like true shrinkage, independent of gradient statistics.",
        topic="optimizers", level=4),
    mcq("Two weights both equal 1.0 and are trained by torch.optim.Adam with weight_decay=0.01. The loss gradient of the first is noise of about +/-10; that of the second is noise of about +/-0.001. Which one does the decay shrink faster?",
    ["The second: its decay term is large next to its own gradient",
     "The first: large gradients make Adam apply the decay harder",
     "Neither: Adam's division by sqrt(v) cancels the decay fully",
     "Both alike: the decay term is 0.01 x 1.0 for each of them"], 0,
    "The decay term joins the gradient first. What is that sum then divided by?",
    "Adam adds 0.01 x w to the gradient and divides by the typical gradient size. For the first weight 0.01 is lost beside 10, so it hardly decays; for the second, 0.01 is ten times its gradient, so it shrinks at almost the full step size. AdamW takes the decay out of that division, so both shrink by the same factor, which is why transformer recipes prefer it.",
    diagram="""            gradient   decay term   decay / size
 weight 1     ~10         0.01         ~0.001
 weight 2     ~0.001      0.01         ~1""",
    topic="optimizers", level=4),

    # -------------------------------------------------------------- lr-schedules
    mcq("With a fixed learning rate, the training loss drops quickly at first, then keeps jumping up and down around the same value. What could a learning-rate schedule do to help?",
    ["Lower the rate later on, so that smaller steps can settle",
     "Raise the rate later on, so that bigger steps can settle",
     "Lower the rate at the start, then raise it until the end",
     "Turn the rate to zero as soon as the loss first goes up"], 0,
    "What happens when each step is longer than the distance left to go?",
    "A learning-rate schedule changes the step size as training goes on. Big steps make fast progress early, but near a minimum they jump over it again and again. Step decay, cosine and linear decay all shrink the steps later, so the weights can settle.",
    topic="lr-schedules", level=1),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nsched = torch.optim.lr_scheduler.StepLR(opt, step_size=2, gamma=0.1)\nlrs = []\nfor epoch in range(4):\n    opt.step()\n    sched.step()\n    lrs.append(round(sched.get_last_lr()[0], 6))\nprint(lrs)",
        ["[0.1, 0.01, 0.01, 0.001]", "[0.01, 0.001, 0.0001, 1e-05]", "[0.1, 0.1, 0.01, 0.01]", "[0.1, 0.01, 0.001, 0.0001]"], 0,
        "StepLR multiplies by gamma every step_size calls to sched.step().",
        "After 1 call: still 0.1. After 2: 0.01. After 3: 0.01. After 4: 0.001. The lr drops 10x every 2 epochs.",
        topic="lr-schedules", level=2),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nsched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=10)\nfor _ in range(5):\n    opt.step()\n    sched.step()\nprint(round(sched.get_last_lr()[0], 4))",
        ["0.05", "0.0", "0.1", "0.0707"], 0,
        "Halfway along a cosine curve from 0.1 down to 0.",
        "lr = 0.1 * (1 + cos(pi * 5/10)) / 2 = 0.1 * (1 + 0) / 2 = 0.05. Cosine decays slowly at first, fastest in the middle, slowly at the end.",
        diagram="""
 lr
 0.1 |--._
     |    `-.
 0.05|       o   <- step 5 of 10
     |        `-.
 0   |           `--._
     +------------------ step
""",
        topic="lr-schedules", level=2),
    mcq("What is learning-rate warmup?",
        ["Ramping the lr up from a tiny value over the first steps",
         "Ramping the lr down to a tiny value over the last steps",
         "Holding the lr at its highest value for the first epoch",
         "Raising the lr again each time the loss stops improving"], 0,
        "The model is most fragile at the very start.",
        "Early on, the weights are random and Adam's running statistics are based on very few steps, so full-size updates can push the model into a bad region. Warmup (e.g. linear over the first 500-2000 steps) avoids this; it's standard for transformers.",
        topic="lr-schedules", level=3),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.AdamW([w], lr=1e-3)\nsched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 4))\nlrs = []\nfor _ in range(5):\n    lrs.append(round(opt.param_groups[0]['lr'], 6))\n    opt.step(); sched.step()\nprint(lrs)",
        ["[0.00025, 0.0005, 0.00075, 0.001, 0.001]", "[0.001, 0.001, 0.001, 0.001, 0.001]", "[0.0, 0.00025, 0.0005, 0.00075, 0.001]", "[0.001, 0.00075, 0.0005, 0.00025, 0.0]"], 0,
        "LambdaLR sets lr = base_lr * lambda(step), starting with step 0 at construction.",
        "lambda(0..4) = 0.25, 0.5, 0.75, 1.0, 1.0, times base 1e-3. A linear warmup over 4 steps, then constant.",
        topic="lr-schedules", level=3),
    tf("In PyTorch (1.1+), you should call optimizer.step() before scheduler.step(); calling them in the reverse order skips the first value of the schedule and triggers a warning.",
       True,
       "The scheduler moves to the NEXT lr after the current one was used.",
       "Order per step: loss.backward(); optimizer.step(); scheduler.step(). Reversing it makes the scheduler advance before the first update was done with the initial lr.",
       topic="lr-schedules", level=3),
    mcq("You set CosineAnnealingLR(opt, T_max=num_epochs) but call scheduler.step() inside the batch loop. What happens?",
        ["The lr bottoms out after num_epochs batches, then climbs and cycles",
         "The lr bottoms out after one full epoch, then stays there to the end",
         "The lr falls num_epochs times too slowly, so it hardly ever changes",
         "The lr follows the intended curve, just in smaller and smoother steps"], 0,
        "What unit does T_max count in?",
        "Schedulers count calls. Either set T_max = epochs * len(loader) and step per batch, or step once per epoch. CosineAnnealingLR goes back up after T_max: training quietly runs at oscillating lrs.",
        topic="lr-schedules", level=4),
    mcq("Why is warmup especially important for Adam-family optimizers on transformers?",
        ["The second-moment estimate rests on few gradients, so steps can be too big",
         "The second-moment estimate starts out very large, so steps are too small",
         "The first-moment estimate is reset at each step, so steps lose direction",
         "The weight decay is strongest at the start, so weights shrink to zero"], 0,
        "Look at the denominator of Adam's update early on.",
        "The step is lr * m / sqrt(v). Early on, v is based on very few gradients and can be far too small for some weights, so their steps are larger than they should be; combined with large gradients around attention and LayerNorm this can cause divergence. Warmup (or RAdam, which rectifies the variance) keeps the first updates small until the statistics are reliable.",
        topic="lr-schedules", level=4),

    # ----------------------------------------------------------------- numerics
    mcq("What does nn.CrossEntropyLoss expect as its first argument?",
        ["Raw unnormalised logits, shape (batch, num_classes)",
         "Softmax probabilities, shape (batch, num_classes)",
         "Independent sigmoid outputs, shape (batch, num_classes)",
         "Predicted class indices from argmax, shape (batch,)"], 0,
        "What does this loss compute internally, before the negative log-likelihood?",
        "CrossEntropyLoss = log_softmax + negative log-likelihood. Feed it raw logits. (If you already have log-probabilities, use nn.NLLLoss.)",
        topic="numerics", level=2),
    out("import torch\nimport torch.nn as nn\nlogits = torch.tensor([[10.0, 0.0, 0.0]])\ny = torch.tensor([0])\nce = nn.CrossEntropyLoss()\nright = ce(logits, y).item()\ndouble = ce(torch.softmax(logits, dim=1), y).item()\nprint(round(right, 4), round(double, 4))",
        ["0.0001 0.5515", "0.0001 0.0001", "0.5515 0.0001", "0.0 1.0986"], 0,
        "In the second call the 'logits' are already probabilities between 0 and 1.",
        "Correct usage: a confident, correct prediction gives loss about 0. With softmax applied twice, the inputs are squashed into [0, 1], so the second softmax can't get confident: the loss is stuck around 0.55 (0.5515) and the gradients are weak. A classic silent bug.",
        topic="numerics", level=3),
    out("import torch\nimport torch.nn as nn\np = torch.tensor([0.0])\ny = torch.tensor([1.0])\nprint(nn.BCELoss()(p, y).item())",
        ["100.0", "inf", "nan", "0.0"], 0,
        "-log(0) would be infinite... unless the library guards against it.",
        "PyTorch's BCELoss clamps log outputs at -100, so the loss is 100.0 instead of inf. The model is told 'very wrong' but the gradient through the clamped value is unhelpful.",
        topic="numerics", level=3),
    tf("nn.BCEWithLogitsLoss is preferred over sigmoid followed by nn.BCELoss because it combines them using the log-sum-exp trick, which is numerically stable for large logits.",
       True,
       "What is sigmoid(50) in float32?",
       "sigmoid(50) rounds to exactly 1.0 in float32, so log(1 - p) = log(0). BCEWithLogitsLoss computes log(1 + e^-|z|)-style terms directly from the logit and never forms that 0.",
       topic="numerics", level=3),
    out("import torch\nimport torch.nn as nn\nz = torch.tensor([200.0])\ny = torch.tensor([0.0])\nstable = nn.BCEWithLogitsLoss()(z, y).item()\nnaive = nn.BCELoss()(torch.sigmoid(z), y).item()\nprint(stable, naive)",
        ["200.0 100.0", "200.0 200.0", "100.0 100.0", "inf nan"], 0,
        "In float32, sigmoid(200) is exactly 1.0. One of the two losses hits its clamp.",
        "True loss = log(1 + e^200) = 200. BCEWithLogitsLoss gets it right. sigmoid(200) = 1.0 exactly, so BCELoss computes -log(0) and clamps it to 100: the loss and gradient are wrong for every very confident mistake.",
        topic="numerics", level=4),
    out("import torch\nimport torch.nn as nn\nlogits = torch.randn(3, 4)\ntargets = torch.tensor([1.0, 0.0, 3.0])\ntry:\n    nn.CrossEntropyLoss()(logits, targets)\n    print('ok')\nexcept RuntimeError:\n    print('RuntimeError')",
        ["RuntimeError", "ok", "TypeError", "ValueError"], 0,
        "Class-index targets must be integers. Float targets mean 'probabilities' and must match the logits' shape.",
        "Targets of shape (N,) must be class indices of dtype long (torch.tensor([1, 0, 3])). Float targets are read as class probabilities of shape (N, C), so (3,) floats vs (3, 4) logits raises RuntimeError.",
        topic="numerics", level=4),
    out("import torch\nz = torch.tensor([1000.0, 1000.0])\nnaive = torch.log(torch.exp(z).sum())\nstable = torch.logsumexp(z, dim=0)\nprint(naive.item(), round(stable.item(), 4))",
        ["inf 1000.6932", "1000.6932 1000.6932", "nan 1000.6932", "inf inf"], 0,
        "exp(1000) in float32 is way above the largest float (~3.4e38).",
        "exp(1000) overflows to inf, so the naive log-sum-exp is inf. logsumexp computes max + log(sum(exp(z - max))) = 1000 + log(2), which prints 1000.6932 in float32. Every CE implementation uses this trick internally.",
        topic="numerics", level=4),
    fill("MSE stands for mean ____ error.",
         "squared",
         "Each error is multiplied by itself before averaging.",
         "Mean Squared Error: average of (y - y_hat)^2. Squaring makes every error positive and punishes big errors much more than small ones.",
         topic="loss-regression", level=1),
    tf("Cross-entropy loss for one example is 0 when the model gives the true class a probability of exactly 1.",
       True,
       "What is -log(1)?",
       "-ln(1) = 0: a perfect, fully confident correct answer costs nothing. Any lower probability gives a positive loss.",
       topic="loss-classification", level=1),
    mcq("The slope (derivative) of the loss with respect to a weight w is +2. To make the loss smaller, you should...",
        ["Decrease w a little",
         "Increase w a little",
         "Leave w unchanged",
         "Set w to 2"], 0,
        "As w grows, is the loss going uphill or downhill?",
        "Positive slope: increasing w raises the loss, so move w down. That is exactly w - lr * grad.",
        topic="gradients", level=1),
    tf("Gradient descent always finds the lowest possible loss value (the global minimum).",
       False,
       "It only feels the slope where it is standing.",
       "Gradient descent follows the local slope, so it settles in whatever valley or flat region it reaches. For deep nets that is usually good enough, but there is no guarantee of the global minimum.",
       topic="landscape", level=1),
    mcq("Which optimizer is the usual default when fine-tuning a transformer model (for example with Hugging Face Trainer)?",
        ["AdamW",
         "Adagrad",
         "RMSprop",
         "Rprop"], 0,
        "Which one combines momentum with per-parameter step sizes?",
        "AdamW is the standard choice for transformers. Plain SGD (with momentum) is still common for CNNs on images.",
        topic="optimizers", level=1),
    out("import torch\nimport torch.nn as nn\nz = torch.tensor([4.0])\ny = torch.tensor([1.0])\nloss_fn = nn.BCEWithLogitsLoss()\nprint(round(loss_fn(z, y).item(), 4), round(loss_fn(torch.sigmoid(z), y).item(), 4))",
        ["0.0181 0.3181", "0.0181 0.0181", "0.3181 0.0181", "0.0181 0.982"], 0,
        "BCEWithLogitsLoss applies a sigmoid itself. What if the input was already a probability?",
        "Correct: logit 4 -> p = 0.982 -> loss 0.0181. Passing sigmoid(z) applies sigmoid twice: sigmoid(0.982) = 0.73, loss 0.318. The model can never look confident, and no error is raised. Feed logits to BCEWithLogitsLoss, probabilities to BCELoss.",
        topic="numerics", level=3),
    # ------------------------------------------------------------ training-loop
    mcq("A new training loop runs without errors, but the loss on the same data never changes. The line loss.backward() is missing. Why does the model not learn?",
    ["No gradients are computed, so step() has nothing to apply",
     "No loss is computed, so step() can't see how wrong it is",
     "No predictions are made, so the loss compares empty values",
     "No old gradients are cleared, so they cancel the new ones"], 0,
    "What does step() read in order to know which way to move each weight?",
    "The forward pass gives a loss, backward() turns that loss into a gradient for every weight, and step() uses those gradients to move the weights. Without backward(), every .grad stays None, and step() skips such weights without a warning. A loss that stays exactly flat is a good reason to check the loop before the model.",
    diagram=""" zero_grad -> model(x) -> loss -> [backward] -> step
                                    missing      no .grad to use""",
    topic="training-loop", level=1),
    fill("Before each backward pass you call optimizer.____() so gradients from the previous batch don't pile up.",
         "zero_grad",
         "It clears the .grad fields.",
         "PyTorch ADDS new gradients into .grad. optimizer.zero_grad() (or model.zero_grad()) resets them every iteration.",
         topic="training-loop", level=1),
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\n(3 * w).backward()\n(3 * w).backward()\nprint(w.grad.item())",
        ["6.0", "3.0", "0.0", "9.0"], 0,
        "backward() adds into .grad; it doesn't overwrite.",
        "Each backward contributes 3, and they accumulate: 6.0. Forgetting zero_grad() makes every step use the sum of all past gradients, so the effective step keeps growing and training goes erratic.",
        analogy="Like appending to a log file you never rotate: each run adds on top of the last one.",
        topic="training-loop", level=2),
    out("import torch\nimport torch.nn as nn\nimport torch.nn.functional as F\ntorch.manual_seed(0)\nx = torch.linspace(-1, 1, 20).unsqueeze(1)\ny = 2 * x + 1\nmodel = nn.Linear(1, 1)\nopt = torch.optim.SGD(model.parameters(), lr=0.5)\nfor _ in range(100):\n    opt.zero_grad(); F.mse_loss(model(x), y).backward(); opt.step()\nprint(round(model.weight.item(), 2), round(model.bias.item(), 2))",
        ["2.0 1.0", "1.0 2.0", "0.0 0.0", "nan nan"], 0,
        "The data is exactly y = 2x + 1 with no noise.",
        "The full loop recovers the generating line: weight 2.0, bias 1.0. The same five lines, scaled up, train every neural network. If you ever see nan here, the lr is above the stability limit.",
        topic="training-loop", level=2),
    tf("Wrapping validation in torch.no_grad() changes the loss values you compute.",
       False,
       "What does no_grad turn off: the maths or the bookkeeping?",
       "The forward pass gives identical numbers. no_grad only stops autograd from recording the graph, which saves memory and time. It does not replace model.eval(), which changes Dropout/BatchNorm behaviour.",
       topic="training-loop", level=2),
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\n(2 * w).backward()\nopt.zero_grad()\nprint(w.grad)",
        ["None", "tensor(0.)", "tensor(2.)", "0.0"], 0,
        "In PyTorch 2.x, zero_grad's set_to_none defaults to True.",
        "zero_grad() now sets .grad to None instead of filling it with zeros. It saves memory and a kernel launch. Code that does w.grad.norm() right after zero_grad (for example in logging) then crashes with AttributeError on None.",
        topic="training-loop", level=3),
    out("import torch\nx = torch.tensor([1.0, 2.0], requires_grad=True)\ny = torch.sigmoid(x).sum()\ny.backward()\ntry:\n    y.backward()\n    print('ok')\nexcept RuntimeError:\n    print('RuntimeError')",
        ["RuntimeError", "ok", "nan", "TypeError"], 0,
        "After backward, autograd frees the tensors it saved for the backward pass.",
        "The first backward frees the saved sigmoid output, so the second one fails with 'Trying to backward through the graph a second time'. Pass retain_graph=True only if you really need two backward passes (it keeps memory alive). Usually the fix is to recompute the forward pass.",
        topic="training-loop", level=3),
    out("import torch\nw = torch.tensor(2.0, requires_grad=True)\ny = w * 3.0\nz = y.detach() * w\nz.backward()\nprint(w.grad.item())",
        ["6.0", "12.0", "3.0", "0.0"], 0,
        "detach() turns y into a constant as far as autograd is concerned.",
        "Without detach, z = 3w^2 and dz/dw = 6w = 12. With y detached, z = (constant 6) * w, so the gradient is 6. detach() is how you stop gradients, for example target networks in RL, or making sure a teacher's outputs in distillation aren't trained.",
        topic="training-loop", level=3),
    out("import torch\nimport torch.nn as nn\nimport torch.nn.functional as F\ntorch.manual_seed(0)\nX, Y = torch.randn(8, 3), torch.randn(8, 1)\nm = nn.Linear(3, 1)\nF.mse_loss(m(X), Y).backward(); g_full = m.weight.grad.clone()\nm.zero_grad()\nfor i in range(2):\n    (F.mse_loss(m(X[i*4:(i+1)*4]), Y[i*4:(i+1)*4]) / 2).backward()\nprint(torch.allclose(g_full, m.weight.grad, atol=1e-6))",
        ["True", "False", "RuntimeError", "None"], 0,
        "Two halves, each loss divided by 2, gradients summed by backward().",
        "Gradient accumulation: the mean over 8 = average of the two 4-example means, so dividing each micro-batch loss by the number of accumulation steps and calling backward twice gives exactly the full-batch gradient. This is how you train with an 'effective batch' of 64 on a GPU that only fits 8.",
        topic="training-loop", level=3),
    mcq("You use gradient accumulation over 4 micro-batches but forget to divide each loss by 4. With a mean-reduced loss, what is the effect?",
        ["The gradient is 4x too big, as if the learning rate were 4x higher",
         "The gradient is 4x too small, as if the learning rate were 4x lower",
         "The gradient is correct, because the optimizer averages the 4 calls",
         "The gradient comes from the last micro-batch only, so it is noisier"], 0,
        "Does backward() overwrite .grad or add to it?",
        "Each backward adds a full mean-gradient, so 4 of them sum to 4x. With SGD that's exactly a 4x lr. With Adam the scale mostly cancels, but the effective epsilon and clipping threshold change. Divide by accum_steps, and call step() and zero_grad() only every 4 micro-batches.",
        topic="training-loop", level=3),
    # ------------------------------------------------------------ grad-clipping
    mcq("What is gradient clipping?",
        ["Scaling the gradient down when its norm exceeds a limit",
         "Scaling the gradient up when its norm falls below a limit",
         "Setting the gradient to zero when its norm exceeds a limit",
         "Skipping the optimizer step when the loss exceeds a limit"], 0,
        "What could one bad batch do to the weights, and how would you soften it?",
        "If the gradient norm exceeds a threshold (often 1.0), it is scaled down to that norm before the optimizer step, so one bad batch can't make a huge update. The direction is kept. It's a standard guard in RNN and transformer training against sudden loss spikes.",
        analogy="Like a rate limiter on an API: normal traffic passes through untouched, and bursts get capped.",
        topic="grad-clipping", level=1),
    mcq("Your training loss is smooth for 2,000 steps, then suddenly jumps 10x and becomes NaN a few steps later. Which is the most likely cause, and a first fix?",
        ["Exploding gradients: clip the gradient norm or lower the lr",
         "Vanishing gradients: raise the lr or remove normalisation",
         "Overfitting: add dropout or stop the training run earlier",
         "Underfitting: add more layers or train for more epochs"], 0,
        "What could go so wrong in a single update after 2,000 good ones?",
        "One batch produced a huge gradient, the update threw the weights into a region with even bigger gradients, and the values overflowed. clip_grad_norm_ caps the step; a lower lr or warmup also helps. Logging the gradient norm every step shows the spike before the NaN.",
        topic="grad-clipping", level=2),
    out("import torch\nw = torch.zeros(2, requires_grad=True)\n(w * torch.tensor([3.0, 4.0])).sum().backward()\nnorm = torch.nn.utils.clip_grad_norm_([w], max_norm=1.0)\nprint(round(norm.item(), 4), [round(g, 4) for g in w.grad.tolist()])",
        ["5.0 [0.6, 0.8]", "1.0 [0.6, 0.8]", "5.0 [1.0, 1.0]", "5.0 [3.0, 4.0]"], 0,
        "It returns the norm BEFORE clipping and rescales the gradient to the max norm.",
        "The gradient [3, 4] has norm 5, so it is multiplied by 1/5 to [0.6, 0.8]. Its direction is kept and its length becomes 1. The return value is the original total norm (5.0), which is the number to log as a training-health metric.",
        diagram="""
  g = (3,4), |g| = 5
        clip to norm 1
  g' = g * 1/5 = (0.6, 0.8)   same direction
""",
        topic="grad-clipping", level=3),
    out("import torch\nw = torch.zeros(2, requires_grad=True)\n(w * torch.tensor([3.0, 0.5])).sum().backward()\ntorch.nn.utils.clip_grad_value_([w], clip_value=1.0)\nprint(w.grad.tolist())",
        ["[1.0, 0.5]", "[0.9864, 0.1644]", "[1.0, 1.0]", "[3.0, 0.5]"], 0,
        "Value clipping clamps each component separately.",
        "clip_grad_value_ clamps each entry to [-1, 1]: 3 becomes 1, 0.5 stays. The direction has changed (it was 6:1, now 2:1). Norm clipping would give [0.9864, 0.1644], the same direction but shorter. Norm clipping is the default choice because it keeps the descent direction.",
        topic="grad-clipping", level=3),
    tf("torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0) clips each parameter tensor separately so that each one has a gradient norm of at most 1.",
       False,
       "How many norms does it compute?",
       "It computes ONE total norm over all the gradients (as if they were concatenated into a single vector) and scales all of them by the same factor. Per-tensor clipping would change the overall direction. That's why its return value is a single number.",
       topic="grad-clipping", level=4),
    mcq("You train with mixed precision using torch.amp.GradScaler and want gradient clipping. What is the correct order?",
        ["backward -> unscale_ -> clip_grad_norm_ -> scaler.step -> update",
         "backward -> clip_grad_norm_ -> unscale_ -> scaler.step -> update",
         "clip_grad_norm_ -> backward -> unscale_ -> scaler.step -> update",
         "backward -> unscale_ -> scaler.step -> clip_grad_norm_ -> update"], 0,
        "With a GradScaler, the gradients are multiplied by a big scale factor (e.g. 65536).",
        "In code: scaler.scale(loss).backward(); scaler.unscale_(opt); clip_grad_norm_(...); scaler.step(opt); scaler.update(). Until you unscale, the gradients are scale-times too big, so clipping to 1.0 would clip almost everything to a tiny fraction of the real step. scaler.step then knows they are already unscaled and skips the step if any are inf/NaN.",
        topic="grad-clipping", level=4),

    # ------------------------------------------------------------- loss-options
    out("import torch\nimport torch.nn as nn\na = torch.tensor([1.0, 2.0, 3.0])\nb = torch.tensor([1.0, 0.0, 0.0])\nprint(nn.MSELoss(reduction='none')(a, b).tolist(), nn.MSELoss(reduction='sum')(a, b).item())",
        ["[0.0, 4.0, 9.0] 13.0", "[0.0, 2.0, 3.0] 5.0", "[0.0, 4.0, 9.0] 4.3333", "4.3333 13.0"], 0,
        "'none' keeps one loss per element; 'sum' adds them; the default 'mean' averages.",
        "Per-element squared errors are [0, 4, 9], and the sum is 13. The default mean would give 4.3333. reduction='none' is how you apply per-sample weights or masks yourself before averaging.",
        topic="loss-options", level=2),
    out("import torch\nimport torch.nn as nn\nlogits = torch.tensor([[2.0, 0.0], [0.0, 0.0], [0.0, 2.0]])\ntargets = torch.tensor([0, -100, 1])\nprint(round(nn.CrossEntropyLoss()(logits, targets).item(), 4))",
        ["0.1269", "0.3157", "RuntimeError", "0.0846"], 0,
        "The default ignore_index of CrossEntropyLoss is -100.",
        "The -100 row is skipped, and the mean is over the 2 remaining rows (each -log(sigmoid(2)) = 0.1269). 0.0846 divides by 3 and 0.3157 includes the middle row. LLM fine-tuning sets prompt and padding tokens to -100 so only the answer tokens are trained.",
        topic="loss-options", level=3),
    out("import torch\nimport torch.nn as nn\nloss = nn.CrossEntropyLoss(weight=torch.tensor([1.0, 3.0]))\nprint(round(loss(torch.zeros(2, 2), torch.tensor([0, 1])).item(), 4))",
        ["0.6931", "1.3863", "2.7726", "0.3466"], 0,
        "With class weights, 'mean' divides by the sum of the weights used, not by N.",
        "Both examples have loss ln 2. The weighted sum is 1*ln2 + 3*ln2 = 4 ln2, divided by the weight total 4, gives ln2 = 0.6931. Expecting (4 ln2)/2 = 1.3863 is the trap. So class weights change the relative pull between classes, but the loss value isn't comparable to an unweighted run.",
        topic="loss-options", level=4),
    out("import torch\nimport torch.nn as nn\nloss = nn.BCEWithLogitsLoss(pos_weight=torch.tensor([3.0]))\nz = torch.tensor([0.0])\nprint(round(loss(z, torch.tensor([1.0])).item(), 4), round(loss(z, torch.tensor([0.0])).item(), 4))",
        ["2.0794 0.6931", "2.0794 2.0794", "0.6931 2.0794", "0.6931 0.6931"], 0,
        "pos_weight multiplies only the positive-label term.",
        "At logit 0 both terms are ln 2 = 0.6931. pos_weight = 3 triples the loss for positive targets (2.0794) and leaves negatives alone. A common setting is pos_weight = n_negative / n_positive, so rare positives get as much total pull as the common negatives.",
        topic="loss-options", level=3),
    tf("The default reduction of nn.CrossEntropyLoss (and of most PyTorch losses) is 'mean'.",
       True,
       "Why doesn't the loss scale with batch size?",
       "reduction='mean' averages over the batch (or over the non-ignored targets). That's what keeps the gradient scale, and so a good lr, roughly independent of batch size.",
       topic="loss-options", level=1),
    mcq("A teammate changes the loss from reduction='mean' to reduction='sum' with batch size 64 and keeps lr = 0.1 for SGD. What happens?",
        ["Gradients are 64x larger, as if lr were 6.4, so training may diverge",
         "Gradients are 64x smaller, as if lr were 0.0016, so training crawls",
         "Gradients are 8x larger, as if lr were 0.8, so training gets noisier",
         "Gradients are unchanged, and only the printed loss is 64x larger"], 0,
        "How does a sum over 64 examples compare with their mean?",
        "The sum is N times the mean, and so is its gradient. With SGD this rescales the effective lr (0.1 * 64 = 6.4), so with 'sum' you must divide lr by the batch size; with Adam it mostly cancels. It also makes the lr depend on batch size, so 'mean' is the safer default.",
        topic="loss-options", level=3),
    mcq("Focal loss multiplies cross-entropy by (1 - p_true)^gamma. With gamma = 2, an easy example with p_true = 0.9 has CE 0.105. What is its focal loss, and why is that useful?",
        ["About 0.00105: easy examples count 100x less, so hard ones dominate",
         "About 0.0105: easy examples count 10x less, so hard ones dominate",
         "About 0.0851: easy examples count 19% less, so training is steadier",
         "About 10.5: easy examples count 100x more, so they are learned first"], 0,
        "Work out (1 - p_true)^gamma first, then multiply.",
        "0.105 * 0.01 = 0.00105. A hard example with p_true = 0.1 keeps 81% of its CE. Focal loss was introduced for dense object detection, where easy background boxes hugely outnumber objects. Class weights rebalance by CLASS; focal loss rebalances by DIFFICULTY. Both distort the probabilities, so recalibrate if you need them.",
        topic="loss-options", level=4),
    out("import torch\nimport torch.nn as nn\nimport warnings\nwarnings.simplefilter('ignore')\npred = torch.tensor([[1.0], [2.0], [3.0], [4.0]])\ny = torch.tensor([1.0, 2.0, 3.0, 4.0])\nprint(nn.MSELoss()(pred, y).item())",
        ["2.5", "0.0", "RuntimeError", "10.0"], 0,
        "pred is (4, 1) and y is (4,). What does broadcasting make of them?",
        "(4, 1) - (4,) broadcasts to a (4, 4) matrix of every pred minus every target, so the 'MSE' averages 16 pairwise differences: 40/16 = 2.5 instead of 0. PyTorch only prints a UserWarning. Keep model output and target the same shape (squeeze the (N, 1) output). This bug makes regression models look like they can't learn.",
        diagram="""
 pred (4,1)   y (4,)   ->  diff (4,4)
 [1]          [1 2 3 4]    [0 -1 -2 -3]
 [2]                       [1  0 -1 -2]
 [3]                       [2  1  0 -1]
 [4]                       [3  2  1  0]
""",
        topic="loss-regression", level=4),
    out("import torch\nimport torch.nn as nn\ny_hat = torch.tensor([1.0, 2.0, 3.0], requires_grad=True)\nnn.MSELoss()(y_hat, torch.tensor([1.0, 2.0, 5.0])).backward()\nprint([round(g, 4) for g in y_hat.grad.tolist()])",
        ["[0.0, 0.0, -1.3333]", "[0.0, 0.0, -2.0]", "[0.0, 0.0, -4.0]", "[0.0, 0.0, 1.3333]"], 0,
        "d/dy_hat of mean((y_hat - y)^2) = 2(y_hat - y) / N.",
        "Only the third prediction is wrong: 2 * (3 - 5) / 3 = -1.3333. The negative sign means 'increasing this prediction lowers the loss', so gradient descent pushes it up towards 5. The /N comes from the mean reduction.",
        topic="loss-regression", level=3),
    out("import torch\nimport torch.nn as nn\np, t = torch.tensor([3.0]), torch.tensor([0.0])\nprint(nn.SmoothL1Loss(beta=2.0)(p, t).item(), nn.HuberLoss(delta=2.0)(p, t).item())",
        ["2.0 4.0", "4.0 4.0", "2.0 2.0", "4.0 2.0"], 0,
        "They have the same shape, but different scaling: Huber = delta * SmoothL1.",
        "Error 3 > 2, so both are in the linear region. SmoothL1 = |e| - 0.5*beta = 2, and Huber = delta * (|e| - 0.5*delta) = 4. They match only when beta = delta = 1. If you swap one for the other with delta != 1, the gradient scale changes and so does the effective lr.",
        topic="loss-regression", level=4),
    mcq("From a probabilistic point of view, what does minimising MSE (or MAE) assume about the noise in the targets?",
        ["MSE assumes Gaussian noise; MAE assumes Laplace noise",
         "MSE assumes Laplace noise; MAE assumes Gaussian noise",
         "MSE assumes Gaussian noise; MAE assumes uniform noise",
         "MSE assumes Poisson noise; MAE assumes Bernoulli noise"], 0,
        "Take -log of a Gaussian density and look at what's left.",
        "Minimising the loss is maximum likelihood under that noise. -log N(y | y_hat, sigma^2) = (y - y_hat)^2 / 2sigma^2 + const, which is MSE. -log Laplace gives |y - y_hat|. So choosing a loss is choosing a noise model: heavy-tailed noise (outliers) suits MAE or Huber. In the same way, cross-entropy is the negative log-likelihood of a categorical model.",
        topic="loss-regression", level=4),
    out("import torch\nimport torch.nn.functional as F\nimport math\nlogits = torch.tensor([[0.0, math.log(3)]])\nsoft = torch.tensor([[0.25, 0.75]])\nprint(round(F.cross_entropy(logits, soft).item(), 4))",
        ["0.5623", "0.0", "0.2877", "0.6931"], 0,
        "The model predicts exactly [0.25, 0.75], the same as the target. Is the loss 0?",
        "With soft targets, CE = H(target) + KL(target || pred). Here KL = 0, so the loss equals the target's entropy, 0.5623, which is its floor and not 0. In knowledge distillation, a teacher's soft labels never let the loss reach 0, so watch the KL part (or subtract the entropy) when judging progress.",
        topic="loss-classification", level=4),
    mcq("An LLM's starting loss on a 50,257-token vocabulary should be about what, if the model predicts near-uniformly?",
        ["About 10.82",
         "About 15.62",
         "About 4.70",
         "About 2.30"], 0,
        "What probability does each token get, and what is its -log?",
        "ln(50257) = 10.82 (cross-entropy uses the natural log, not log2 or log10). If a fresh GPT-2-sized model starts near 11, the init is fine; if it starts at 30, the output logits are badly scaled. The same ln K check works for any classifier.",
        topic="loss-classification", level=3),
    fill("For a language model, exp(mean cross-entropy per token) is called ____.",
         "perplexity",
         "It's 'the effective number of choices' the model is torn between.",
         "Perplexity = e^CE. A loss of 2.0 nats/token is a perplexity of 7.39: about as unsure as picking uniformly from 7.4 tokens. Uniform over the vocabulary gives perplexity = vocabulary size.",
         topic="loss-classification", level=3),
    # ------------------------------------------- more: gradients, gd, landscape
    out("import torch\nx = torch.tensor(1.0, requires_grad=True)\ny = (3 * x + 1) ** 2\ny.backward()\nprint(x.grad.item())",
        ["24.0", "8.0", "16.0", "6.0"], 0,
        "Chain rule: outer derivative 2u, inner derivative 3.",
        "u = 3x + 1 = 4; dy/du = 2u = 8; du/dx = 3; dy/dx = 24. 8.0 forgets the inner factor 3. Autograd applies this chain rule automatically for any composition.",
        topic="gradients", level=2),
    out("import torch\nx = torch.tensor([1.0, 2.0], requires_grad=True)\ny = x * 2\ntry:\n    y.backward()\n    print('ok')\nexcept RuntimeError:\n    print('RuntimeError')",
        ["RuntimeError", "ok", "TypeError", "[2.0, 2.0]"], 0,
        "backward() with no argument needs a single number to differentiate.",
        "y is a vector, and 'the gradient of a vector' is ambiguous, so PyTorch raises 'grad can be implicitly created only for scalar outputs'. Reduce to a scalar first (y.sum() or y.mean(), which is what a loss does) or pass y.backward(gradient=torch.ones_like(y)).",
        topic="gradients", level=3),
    mcq("Why does the gradient point in the direction of steepest increase?",
        ["The slope along a unit vector u is grad . u, largest when u lines up with grad",
         "The slope along a unit vector u is grad . u, largest when u is at 90 degrees to grad",
         "The loss is convex around any point, so its gradient points to the maximum",
         "The gradient holds second derivatives, so it shows where the slope grows fastest"], 0,
        "Write the directional derivative as a dot product.",
        "For a small step eps*u, L changes by about eps * (grad . u). A dot product with a unit vector is largest when the two are aligned (Cauchy-Schwarz), so the steepest ascent is along grad and the steepest descent along -grad. The magnitude |grad| is the slope in that direction.",
        topic="gradients", level=3),
    out("x, y = 1.0, 1.0\nlr = 0.019\nfor _ in range(50):\n    x -= lr * x          # dL/dx for 0.5*x^2\n    y -= lr * 100 * y    # dL/dy for 0.5*100*y^2\nprint(round(abs(x), 3), round(abs(y), 3))",
        ["0.383 0.005", "0.0 0.0", "0.005 0.383", "0.383 117.391"], 0,
        "Each step multiplies x by (1 - lr) and y by (1 - 100 lr).",
        "The steep y direction (curvature 100) caps lr below 2/100 = 0.02. At 0.019, y oscillates but shrinks (factor -0.9), while the flat x direction crawls (factor 0.981) and is still 0.38 after 50 steps. At lr = 0.021, y would explode to 117. Ill-conditioning (a curvature ratio of 100) is why plain GD is slow, and why feature scaling and adaptive optimizers help.",
        diagram="""
  y |   ___________
    |  (  o-->     )   steep in y: lr capped
    |   ~~~~~~~~~~~    flat in x: crawls
    +----------------- x
""",
        topic="gd-update", level=4),
    tf("For plain torch.optim.SGD, weight_decay=wd is the same as adding (wd/2) * ||w||^2 to the loss (L2 regularisation).",
       True,
       "SGD adds wd * w to the gradient. What is the gradient of (wd/2) * w^2?",
       "For plain SGD, L2 regularisation and weight decay are the same thing: both add wd*w to the gradient. The difference only appears with adaptive optimizers like Adam, which rescale that term. That's why AdamW exists.",
       topic="gd-update", level=3),
    mcq("Why should you shuffle the training data every epoch?",
        ["Sorted data gives biased batches, so the model drifts to what it saw last",
         "Sorted data gives smaller batches, so the last examples are never used",
         "A fixed order gives slower loading, so each epoch takes longer to finish",
         "A fixed order gives larger gradients, so the loss overflows to infinity"], 0,
        "Picture 10 epochs where every epoch ends with 1,000 examples of class 9.",
        "SGD assumes each mini-batch is a fair random sample. Sorted data breaks that: the model 'forgets' early classes during the late ones. DataLoader(shuffle=True) reshuffles each epoch. Keep shuffle=False for validation, where order doesn't matter and reproducibility does.",
        topic="gd-variants", level=3),
    mcq("Theory and experiments suggest the 'noise level' of SGD scales roughly with lr / batch_size. What does that imply?",
        ["Doubling the batch size at a fixed lr cuts the noise, much like halving the lr",
         "Doubling the batch size at a fixed lr adds noise, much like doubling the lr",
         "Halving both the lr and the batch size cuts the noise level to about a quarter",
         "Halving the lr at a fixed batch size keeps the noise but slows down training"], 0,
        "The variance of a mean over B samples is about sigma^2 / B.",
        "Each step's noise has variance about lr^2 * sigma^2 / B. Over a fixed span of 'training time', the effective temperature is about lr/B, so changing both by the same factor keeps it the same. This is the basis of the linear scaling rule (scale lr with batch size to keep similar dynamics), and of the observation that 'decrease lr' and 'increase batch size' are partly interchangeable (Smith et al., 'Don't decay the learning rate, increase the batch size').",
        topic="gd-variants", level=4),
    tf("One epoch means one full pass over the training set, so the number of optimizer steps in an epoch depends on the batch size.",
       True,
       "Steps = examples / batch size.",
       "1,000 examples with batch 100 is 10 steps per epoch; with batch 10 it's 100 steps. That's why comparing runs 'after 5 epochs' with different batch sizes compares different numbers of updates.",
       topic="gd-variants", level=1),
    out("for start in (-2.0, 2.0):\n    w = start\n    for _ in range(500):\n        w -= 0.01 * (4 * w**3 - 6 * w + 1)   # grad of w^4 - 3w^2 + w\n    print(round(w, 2))",
        ["-1.3\n1.13", "-1.3\n-1.3", "1.13\n1.13", "0.17\n0.17"], 0,
        "The function has two valleys. Gradient descent only goes downhill from where it starts.",
        "From -2 it settles in the left (deeper, global) minimum at -1.30. From +2 it settles in the right, shallower local minimum at 1.13. (0.17 is the hill top in between.) On non-convex losses the result depends on the start, which is why seeds matter and why deep-learning results are reported over several seeds.",
        topic="landscape", level=3),
    mcq("A hidden layer has 4 units. Ignoring other symmetries, how many different weight settings give exactly the same network function just by reordering the hidden units?",
        ["24",
         "16",
         "6",
         "4"], 0,
        "Swap units 1 and 2 together with their outgoing weights: same function.",
        "Any permutation of hidden units, with their incoming and outgoing weights moved along, leaves the output unchanged: 4! = 24 equivalent minima per layer, and the counts multiply across layers. That's one concrete reason neural losses are non-convex. It's also why you can't average the weights of two independently trained networks without first aligning their units.",
        topic="landscape", level=4),
    # --------------------------------------- more: optimizers, schedules, numerics
    out("import torch\nw = torch.tensor(1.0, requires_grad=True)\nopt = torch.optim.RMSprop([w], lr=0.01)\n(5.0 * w).backward()\nopt.step()\nprint(round(w.item(), 4))",
        ["0.9", "0.99", "0.95", "-0.05"], 0,
        "PyTorch RMSprop: alpha = 0.99, v = 0.01 * g^2 on step 1, and no bias correction.",
        "v = (1 - 0.99) * 25 = 0.25, sqrt(v) = 0.5, step = 0.01 * 5 / 0.5 = 0.1. So the first step is 10x the lr. Adam's bias correction exists exactly to avoid this early blow-up (Adam's first step would be 0.01). One more reason RMSprop runs often need warmup or a smaller lr.",
        topic="optimizers", level=4),
    mcq("With SGD momentum mu = 0.9 and a gradient that stays the same for many steps, how big does the step become compared with plain SGD at the same lr?",
        ["About 10x",
         "About 1.9x",
         "About 0.9x",
         "About 1x"], 0,
        "Follow v = mu*v + g until v stops changing.",
        "v converges to g/(1 - 0.9) = 10g, so the effective lr in a consistent direction is lr / (1 - mu), 10x here. That's why switching from SGD to SGD+momentum=0.9 with the same lr often diverges: drop the lr about 10x. With 0.99, it's 100x.",
        topic="optimizers", level=4),
    mcq("What does Nesterov momentum (SGD(..., nesterov=True)) change compared with classical momentum?",
        ["It takes the gradient at the point momentum is about to reach",
         "It takes the gradient at the point where the last step began",
         "It takes the square of the gradient, as Adam and RMSProp do",
         "It takes the velocity back to zero at the start of each epoch"], 0,
        "Look before you leap.",
        "Classical momentum adds the current gradient to the velocity. Nesterov computes the gradient after a provisional momentum step, so if the ball is about to overshoot, the correction comes one step earlier. It's often slightly better for convex problems and CNN training.",
        analogy="Like checking the road ahead where your car will be in a second, not only where it is right now.",
        topic="optimizers", level=3),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.Adam([w])\nw.sum().backward()\nopt.step()\nprint(sorted(opt.state[w].keys()))",
        ["['exp_avg', 'exp_avg_sq', 'step']", "['momentum_buffer']", "['exp_avg', 'step']", "[]"], 0,
        "Adam keeps two running averages and a step counter per parameter.",
        "exp_avg is m (mean of gradients), exp_avg_sq is v (mean of squared gradients), and step drives the bias correction. m and v are each the same size as the parameter, so Adam's state is 2x the model size. SGD with momentum stores one 'momentum_buffer'. That's why optimizer.state_dict() is saved in checkpoints: resuming without it restarts the averages.",
        topic="optimizers", level=3),
    out("import torch\nbackbone = torch.nn.Parameter(torch.ones(1))\nhead = torch.nn.Parameter(torch.ones(1))\nopt = torch.optim.AdamW([{'params': [backbone], 'lr': 1e-5}, {'params': [head]}], lr=1e-3)\nprint([g['lr'] for g in opt.param_groups])",
        ["[1e-05, 0.001]", "[0.001, 0.001]", "[1e-05, 1e-05]", "[0.001, 1e-05]"], 0,
        "A group's own 'lr' overrides the default; groups without one use the default.",
        "Parameter groups give each part of the model its own hyperparameters. Fine-tuning often uses a small lr for the pretrained backbone and a larger one for the new head (discriminative learning rates). Schedulers scale every group's lr by the same factor.",
        topic="optimizers", level=3),
    mcq("You fine-tune with gradient accumulation of 4, 1,000 batches per epoch, 3 epochs, and a warmup + cosine schedule that steps once per optimizer step. What should num_training_steps be?",
        ["750",
         "3000",
         "250",
         "12000"], 0,
        "With accumulation, how often does optimizer.step() run?",
        "The optimizer steps once every 4 batches: 250 times per epoch, 750 in total. Setting 3000 means training ends a quarter of the way along the cosine, with the lr still close to its peak. Hugging Face's Trainer does this division for you; hand-written loops often get it wrong.",
        topic="lr-schedules", level=4),
    out("import torch\nw = torch.zeros(1, requires_grad=True)\nopt = torch.optim.SGD([w], lr=0.1)\nsched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, factor=0.5, patience=1)\nlrs = []\nfor val_loss in [1.0, 0.9, 0.9, 0.9, 0.9]:\n    sched.step(val_loss)\n    lrs.append(opt.param_groups[0]['lr'])\nprint(lrs)",
        ["[0.1, 0.1, 0.1, 0.05, 0.05]", "[0.1, 0.1, 0.05, 0.025, 0.0125]", "[0.1, 0.05, 0.05, 0.05, 0.05]", "[0.1, 0.1, 0.1, 0.1, 0.1]"], 0,
        "patience=1 allows ONE bad epoch; the lr drops on the second bad epoch in a row.",
        "0.9 improves on 1.0. The next 0.9 is bad epoch 1 (allowed), the one after is bad epoch 2 (> patience), so the lr halves to 0.05 and the counter resets. The last one is bad epoch 1 again. Unlike other schedulers, ReduceLROnPlateau needs the metric passed to step(val_loss).",
        topic="lr-schedules", level=3),
    mcq("How does the learning-rate range test (the 'LR finder') pick a starting lr?",
        ["Raise the lr batch by batch and pick a value well below the blow-up point",
         "Raise the lr batch by batch and pick the last value before the loss is NaN",
         "Lower the lr batch by batch and pick the value where the loss stops falling",
         "Train in full at several lrs and pick the one with the lowest final loss"], 0,
        "One short sweep, not many full runs.",
        "Raise the lr exponentially over a few hundred batches and plot loss against lr. The loss stays flat for tiny lrs, drops at useful ones, and explodes when the lr is too big. Picking about 10x below the explosion point (or near the steepest descent) gives a good max lr for one-cycle or cosine schedules. The very edge of the blow-up is already unstable.",
        topic="lr-schedules", level=3),
    out("import torch\nprint(torch.tensor(70000.0, dtype=torch.float16).item(), torch.tensor(70000.0, dtype=torch.bfloat16).item())",
        ["inf 70144.0", "70000.0 70000.0", "65504.0 70144.0", "inf inf"], 0,
        "float16's maximum is 65504; bfloat16 has float32's exponent range but only 8 bits of mantissa.",
        "70000 overflows float16 to inf. bfloat16 represents it, but coarsely: the spacing near 2^16 is 512, so it rounds to 70144. This is why fp16 training needs loss scaling and overflow checks, while bf16 usually trains without a GradScaler but loses precision.",
        topic="numerics", level=4),
    mcq("Why does fp16 mixed-precision training multiply the loss by a large scale factor (GradScaler) before backward()?",
        ["Tiny gradients would underflow to 0 in fp16; scaling lifts them into range",
         "Large gradients would overflow to inf in fp16; scaling brings them into range",
         "The loss would be rounded off in fp16; scaling keeps more of its decimals",
         "The weights would be rounded in fp16; scaling makes their updates larger"], 0,
        "How small a number can fp16 still store?",
        "Gradients flow back in fp16, so tiny values (e.g. 1e-8) become exactly 0 and those weights stop learning. Scaling by 2^16 lifts them into range, and they are unscaled again before the optimizer step. If scaling causes inf, GradScaler skips the step and lowers the scale. bf16 has about float32's range, so it rarely needs this.",
        topic="numerics", level=4),
    out("import torch\ny = torch.tensor(0.0)\np = torch.tensor(0.0)\nprint((-(y * torch.log(p))).item())",
        ["nan", "0.0", "inf", "-inf"], 0,
        "log(0) = -inf, and what is 0 * -inf?",
        "A hand-written BCE term y*log(p) with y = 0 and p = 0 gives 0 * -inf = nan, even though that term should contribute 0. One nan poisons the mean, then the gradients, then every weight. Use BCEWithLogitsLoss, or clamp p (p.clamp(1e-7, 1 - 1e-7)) in custom losses.",
        topic="numerics", level=3),
    mcq("Your training loop does running_loss += loss every step to report the epoch average, and GPU memory grows until it runs out of memory. Why?",
        ["loss still holds its graph, so the sum keeps every step's graph alive",
         "loss is a GPU tensor, so each addition stores a new copy of the model",
         "running_loss is a Python float, so each += adds one more CUDA scalar",
         "running_loss is never zeroed, so the gradients pile up on the GPU"], 0,
        "What does a tensor with grad_fn hold a reference to?",
        "Adding a loss that has a grad_fn makes running_loss part of one ever-growing graph, so no step's graph can be released. backward() frees most saved activations, but the rest of each graph stays, and a loop without backward() keeps everything. Use running_loss += loss.item(), a plain Python float, or loss.detach(). It's a classic 'memory leak' that may only show up after many steps.",
        analogy="Like caching whole request objects (with their DB connections) when you only needed the status code.",
        topic="training-loop", level=4),

    # ------------------------------------------- round 3 type mix (14-Dec-2026)
    tf("A lower loss value means the model's predictions are, on the whole, closer to the true answers.",
       True,
       "Loss is an error score. Is a high or a low score good?",
       "A loss function turns 'how wrong were we?' into one number, and training tries to push it down. Zero would mean perfect predictions on that data. The catch: a low TRAINING loss only says the model fits the data it saw; you still need a validation loss to know it generalises.",
       analogy="Like a golf score or a page's error count in monitoring: lower is better, and the goal is to drive it down.",
       topic="loss-regression", level=1),
    mcq("You are building a spam filter: each email is either spam (1) or not spam (0). Which loss is the standard choice?",
        ["Binary cross-entropy",
         "Mean squared error",
         "Mean absolute error",
         "Huber (smooth L1) loss"], 0,
        "Two possible answers, and the model outputs a probability for one of them.",
        "Yes/no tasks use binary cross-entropy (in PyTorch, nn.BCEWithLogitsLoss on one raw output): it heavily punishes confident wrong answers (saying 0.99 'not spam' for a spam email). MSE/MAE/Huber are for predicting numbers like prices; on a sigmoid they give tiny gradients exactly when the model is confidently wrong.",
        topic="loss-classification", level=1),
    mcq("In 'mini-batch gradient descent', what is a mini-batch?",
        ["A small group of examples used for one weight update",
         "A small copy of the model used for quick experiments",
         "A small part of the weights changed in one update",
         "A small number of epochs run before each validation"], 0,
        "The data is cut into pieces. What is done with each piece?",
        "Instead of using all the data (slow) or one example (very noisy) per step, you take a handful, average their losses, backprop once and update. In PyTorch, DataLoader(batch_size=32) hands you these mini-batches. 'SGD' in practice almost always means mini-batch SGD.",
        topic="gd-variants", level=1),
    fill("When gradients become huge, weights jump wildly and the loss shoots up to inf or NaN. These are called ____ gradients.",
         "exploding",
         "The opposite of 'vanishing'.",
         "Exploding gradients usually come from a too-high learning rate, deep or recurrent networks multiplying many large factors, or a bad batch. The standard guard is gradient clipping (clip_grad_norm_), plus a lower lr or warmup.",
         topic="grad-clipping", level=1),
    mcq("Which learning-rate problem does this training-loss curve show?",
        ["Too high: each step overshoots the minimum",
         "Too low: each step barely moves the weights",
         "Decayed too early: the steps shrank to zero",
         "Warmed up too slowly: the first steps are tiny"], 0,
        "A healthy curve trends down. This one zig-zags and trends UP.",
        "Overshooting: the step is so big it jumps past the valley floor to a higher point on the other side, again and again. Next comes inf/NaN. Fix: cut the lr (try 3x-10x smaller), add warmup, or clip gradients. Too LOW an lr looks the opposite: a smooth, painfully slow decline.",
        lang="text", code="""
 loss
  |                    /\\  /
  |          /\\   /\\  /  \\/
  |    /\\   /  \\_/  \\/
  |   /  \\_/
  | \\/
  +--------------------------> step
""",
        topic="gd-update", level=2),
    fill("For a 3-class classifier (cat / dog / bird) whose model outputs one raw score (logit) per class, the standard PyTorch loss is nn.____.",
         "CrossEntropyLoss",
         "Multi-class, one correct class per example.",
         "nn.CrossEntropyLoss takes logits of shape (N, 3) and integer class indices of shape (N,). It applies log-softmax itself, so the model's last layer must NOT have a softmax.",
         topic="loss-classification", level=2),
    fill("For binary classification where the model outputs ONE raw logit (no sigmoid), the numerically stable PyTorch loss is nn.____.",
         "BCEWithLogitsLoss",
         "Binary cross-entropy that takes logits.",
         "BCEWithLogitsLoss = sigmoid + BCE fused with the log-sum-exp trick, so a logit of 200 doesn't turn into log(0). nn.BCELoss needs probabilities and is the less stable option.",
         topic="numerics", level=2),
    tf("Training loss keeps falling, but after epoch 10 the validation loss starts rising. This is a sign of overfitting.",
       True,
       "Which of the two curves tells you about unseen data?",
       "The model is memorising the training set (training loss keeps dropping) while getting worse on data it hasn't seen (validation loss rises). Usual fixes: keep the checkpoint from the validation minimum (early stopping), more data or augmentation, weight decay, dropout, a smaller model.",
       diagram="""
 loss
  | \\
  |  \\         ___----  validation
  |   \\___----
  |    \\____
  |         \\______    training
  +----------|-------------> epoch
            ~10 (best checkpoint)
""",
       analogy="Like code that passes every unit test because the tests were hard-coded into it, then fails in staging.",
       topic="training-loop", level=2),
    mcq("You predict daily sales. A miss of 20 units is much worse for the business than two misses of 10 units each, and the data has no crazy outliers. Which loss matches that?",
        ["Mean squared error (MSE)",
         "Mean absolute error (MAE)",
         "Mean signed error (bias)",
         "Binary cross-entropy (BCE)"], 0,
        "Compute both losses for one miss of 20 vs two misses of 10.",
        "MSE: 20^2 = 400 vs 10^2 + 10^2 = 200, so it punishes the big miss twice as hard. MAE: 20 vs 10 + 10, a tie. Choosing a loss is choosing what 'bad' means for the business. MSE's dislike of big errors is the same reason outliers hurt it, which is why the 'no outliers' condition matters.",
        topic="loss-regression", level=2),
    fill("The PyTorch function that rescales ALL gradients together so their combined norm is at most max_norm is torch.nn.utils.____.",
         "clip_grad_norm_",
         "Clip by norm, in place (trailing underscore).",
         "Call it after loss.backward() and before optimizer.step(). It keeps the gradient's direction and only shrinks its length. Its sibling clip_grad_value_ clamps each element separately, which can change the direction.",
         topic="grad-clipping", level=2),
    mcq("A fraud dataset is 1% fraud. Your BCE-trained model learns to say 'not fraud' for everything, and the loss still looks low. Which loss option is designed for this?",
        ["pos_weight in nn.BCEWithLogitsLoss",
         "reduction='sum' in nn.BCEWithLogitsLoss",
         "ignore_index in nn.CrossEntropyLoss",
         "label_smoothing in nn.CrossEntropyLoss"], 0,
        "Which mistakes are too cheap for the model right now?",
        "pos_weight multiplies the loss of positive examples (a common start is negatives/positives, about 99 here), so missing fraud costs as much as the 99 easy negatives. reduction='sum' scales every example equally, and ignore_index is a CrossEntropyLoss option for skipping positions. Also judge the model by precision/recall, not accuracy.",
        analogy="Like alerting: one missed outage should page louder than 99 healthy health-checks.",
        topic="loss-options", level=2),
    tf("Gradient clipping goes after loss.backward() and before optimizer.step().",
       True,
       "Clipping needs gradients to exist, and must happen before they are used.",
       "backward() fills .grad, clipping shrinks it, step() uses it. Clip before backward and there's nothing to clip (or last step's leftovers); clip after step and the oversized update has already happened.",
       code="import torch\nimport torch.nn as nn\ntorch.manual_seed(0)\nmodel = nn.Linear(3, 1)\nopt = torch.optim.SGD(model.parameters(), lr=0.1)\nx, y = torch.randn(8, 3), torch.randn(8, 1)\nopt.zero_grad()\nloss = nn.MSELoss()(model(x), y)\nloss.backward()\ntorch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)\nopt.step()",
       topic="grad-clipping", level=2),
    mcq("Why do nn.CrossEntropyLoss and nn.BCEWithLogitsLoss take raw logits instead of probabilities?",
        ["Fusing the log with softmax or sigmoid is stable, so log(0) never appears",
         "Logits stay between 0 and 1, so the loss can't overflow in float32",
         "Probabilities need one-hot targets, which take up much more memory",
         "Softmax and sigmoid have no gradient, so they must stay out of training"], 0,
        "What does float32 store for the second value of softmax([200, 0]), before you take its log?",
        "softmax then log in two steps can round a tiny probability to 0, and log(0) = -inf, then NaN gradients. Fused log-softmax computes z - logsumexp(z) without ever forming that probability, and the gradient on the logits is the clean p - y. Passing probabilities is NOT harmless: CrossEntropyLoss would softmax them again (double softmax), squashing the loss and the gradients.",
        topic="numerics", level=3),
    fill("A point where the gradient is zero but the loss curves UP in some directions and DOWN in others is called a ____ point.",
         "saddle",
         "Shaped like something you sit on while riding a horse.",
         "At a saddle point the gradient is zero, so plain GD slows to a crawl, yet it isn't a minimum. In networks with millions of weights, most zero-gradient points are saddles, not bad local minima. Mini-batch noise and momentum help roll off them.",
       diagram="""
   down this way      up this way
        \\                 /
         \\___   ___   ___/
             \\_/   \\_/
              saddle point
   (min along one axis, max along the other)
""",
         topic="landscape", level=3),
    mcq("Your loss is nan on the VERY FIRST batch, before optimizer.step() has run even once. Which cause is most likely?",
        ["The input data or the loss formula produced a NaN or inf",
         "The learning rate was so high that the weights overflowed",
         "The momentum buffer had built up a very large velocity",
         "The schedule had already decayed the learning rate to zero"], 0,
        "No update has happened yet, so can the lr be to blame?",
        "lr, momentum and schedules only act through updates; with zero updates, a NaN must come from the data or the math of the forward/loss. Check torch.isnan(x).any() on a batch, and look for log(p) or division by a std of 0. A NaN that appears after thousands of steps, following a spike, points to lr / exploding gradients instead.",
        topic="training-loop", level=3),
    fill("torch.optim.lr_scheduler.____ lowers the learning rate only when a monitored metric (such as validation loss) stops improving for a while.",
         "ReduceLROnPlateau",
         "'Plateau' = the flat part of a curve.",
         "Unlike StepLR or cosine, which follow a fixed timetable, it reacts to the metric: call scheduler.step(val_loss) and after `patience` epochs with no improvement it multiplies the lr by `factor` (0.1 by default).",
         topic="lr-schedules", level=3),
    mcq("A photo can be tagged with several labels at once ('beach', 'sunset', 'people'). Which loss setup fits?",
        ["One logit per label, with nn.BCEWithLogitsLoss",
         "One logit per label, with nn.CrossEntropyLoss",
         "One label index per photo, with nn.MSELoss",
         "One label index per photo, with nn.NLLLoss"], 0,
        "Softmax probabilities must add up to 1. Can 'beach' AND 'sunset' both be 0.9?",
        "Multi-label = several independent binary questions, so use one sigmoid per label (BCEWithLogitsLoss with a multi-hot float target). CrossEntropyLoss's softmax makes the labels compete for a probability total of 1, which suits exactly-one-class problems (multi-class), not multi-label.",
        topic="loss-classification", level=3),
    mcq("Why is pure SGD with batch size 1 usually SLOWER per epoch on a GPU than mini-batches of 64, even though each step does less work?",
        ["The GPU sits mostly idle and pays the per-step overhead 64x as often",
         "The GPU needs more memory for one example than for a batch of 64",
         "The gradient of one example takes more operations than that of 64",
         "The gradient of one example is noisy, so an epoch needs more data"], 0,
        "Count the optimizer steps per epoch, and think about how a GPU likes its work.",
        "Per-step cost stays almost flat from batch 1 to batch 64 (the matrix multiply just gets wider), so 64x more steps is close to 64x more time. Mini-batches use the hardware's parallelism and still keep some helpful gradient noise.",
        analogy="Like inserting 10,000 rows one INSERT at a time versus batched inserts: the per-call overhead dominates.",
        topic="gd-variants", level=3),
    mcq("Which learning-rate schedule produced this training-loss curve?",
        ["Step decay, with the lr cut at epochs 30 and 60",
         "Cosine decay, with the lr at its lowest by epoch 60",
         "Linear warmup, with the lr rising until epoch 60",
         "A constant lr, with clipping turned on at epoch 30"], 0,
        "Smooth curves come from smooth schedules. These drops are sudden.",
        "With a big lr the model bounces around a valley; cutting the lr 10x lets it settle into the floor, so the loss drops in steps right at the milestones. Cosine gives a smooth bend instead, and a constant lr gives one long flattening curve with no cliffs.",
       lang="text", code="""
 loss
  |\\
  | \\___________
  |             |
  |             \\__________
  |                        |
  |                        \\_______
  +------------|-----------|---------> epoch
              30          60
""",
         topic="lr-schedules", level=3),
    mcq("You clip with clip_grad_norm_(params, max_norm=1.0) and log its return value. It reads 50-200 on almost EVERY step for the whole run. What does that tell you?",
        ["Clipping sets the size of every step, often hiding a too-high lr",
         "Clipping changes nothing, since it scales every step by the same factor",
         "Clipping is failing, since the returned norm should be at most 1.0",
         "Clipping makes the gradients vanish, so max_norm must be lowered"], 0,
        "Clipping is meant as a seatbelt for rare spikes. What if it's ALWAYS engaged?",
        "clip_grad_norm_ returns the norm BEFORE clipping, so 50-200 means it fires every step, each time with a different factor (1/50 to 1/200). With plain SGD every update then has length lr x 1: it has become normalised-gradient descent. Healthy runs clip occasionally (spikes); constant clipping means the gradient's size no longer affects the step, so check the lr, the loss scale (e.g. reduction='sum' or unscaled AMP gradients) and whether max_norm is too low for this model.",
        diagram="""
 grad norm (pre-clip, log scale)
 200 |  *  * ** *  ** * *  *   <- always clipped
   1 |------------------------- max_norm
     | healthy run: mostly below, rare spikes above
     +---------------------------> step
""",
        topic="grad-clipping", level=4),
    tf("With Adam, multiplying the loss by 100 (for example by switching reduction from 'mean' to 'sum') barely changes the parameter updates, while with plain SGD it makes every update 100x larger.",
       True,
       "Adam divides the running mean of g by the square root of the running mean of g^2.",
       "Scaling g by c scales m by c and sqrt(v) by c, so m / sqrt(v) is unchanged (only eps breaks the tie). SGD's step is lr * g, so it grows 100x. That's why a loss-scale bug can be invisible with Adam and explode with SGD, and why Adam's lr is roughly 'how far each weight moves', not 'how far relative to the gradient'.",
       topic="optimizers", level=4),
    fill("log(sum(exp(z))) overflows for z = [1000, 1000]. Stable code first subtracts the ____ of z, computes the sum of exps, then adds it back.",
         "max",
         "Shift so that the largest exponent becomes exp(0) = 1.",
         "logsumexp(z) = m + log(sum(exp(z - m))) with m = max(z). Every exponent is now <= 0, so nothing overflows, and at least one term is 1, so the log never sees 0. torch.logsumexp, log_softmax and CrossEntropyLoss all do this internally.",
         topic="numerics", level=4),
    mcq("A job is killed at batch 6,000 of a 10,000-batch epoch. Its checkpoint restores the model, the optimizer and the scheduler, but the resumed loop starts that epoch again from batch 0 with the same shuffle seed. What is the effect?",
    ["The first 6,000 batches are trained on twice in that epoch",
     "The last 4,000 batches are never trained on in that epoch",
     "Nothing changes: the same seed gives the same training run",
     "The gradients of 6,000 old batches are added to the first step"], 0,
    "The seed fixes the order of the batches. What fixes the place in that order?",
    "The same seed gives the same order, so batches 0 to 5,999 come round again while the optimizer and the scheduler carry on from step 6,000. Those examples get extra weight, and the schedule runs ahead of the data. With frequent restarts, early batches are seen many times and late ones rarely. Save the position in the data as well, and skip to it on resume.",
    analogy="Like a queue consumer that restores its database but not its offset: it processes the same messages again.",
    topic="training-loop", level=4),
    tf("In PyTorch 2.6, nn.CrossEntropyLoss accepts class PROBABILITIES as targets (a float tensor with the same shape as the logits) as well as integer class indices.",
       True,
       "Think about label smoothing and knowledge distillation: their targets are not single classes.",
       "Since PyTorch 1.10, a float target of shape (N, C) is treated as a probability distribution, so soft labels, label smoothing done by hand and distillation targets work directly. A one-hot float target gives the same loss as the matching index target. The logits still go in raw; only the target changes form.",
       topic="numerics", level=4),
    fill("Calling .backward() on a NON-scalar tensor fails ('grad can be implicitly created only for scalar outputs') unless you pass a ____ argument, the vector in the vector-Jacobian product.",
         "gradient",
         "The keyword name of backward()'s first parameter.",
         "y.backward(gradient=v) computes v^T J, i.e. the gradient of (v * y).sum(). Normal training avoids this by reducing to a scalar loss first (mean/sum), which is the same as using v = ones (or ones/N).",
         topic="gradients", level=4),
    fill("AdamW's weight decay is called ____ weight decay because it shrinks the weights directly instead of being added to the gradient (where Adam's per-parameter scaling would distort it).",
         "decoupled",
         "It is separated from the gradient-based update.",
         "Adam(weight_decay=wd) adds wd*w to the gradient, and that term is then divided by sqrt(v), so parameters with large gradients get almost no decay. AdamW does w -= lr*wd*w separately, so every weight decays at the same rate. This is the version transformer recipes use (default wd 0.01).",
         topic="optimizers", level=4),
]
