from helpers import mcq, tf, out, fill, lesson

SUBJECT = "dl-tensors"

TOPICS = [
    ("creating", "Creating tensors and dtypes"),
    ("shapes", "Shape, dim and reading a shape error"),
    ("reshape-view", "reshape, view, permute and contiguity"),
    ("indexing", "Indexing, slicing and boolean masks"),
    ("broadcasting", "Broadcasting rules"),
    ("reductions", "Reductions and the dim argument"),
    ("matmul-einsum", "matmul, batched products and einsum"),
    ("stack-cat", "Stacking, concatenating and splitting"),
    ("inplace-autograd", "In-place operations and autograd"),
    ("numpy-device", "Moving between NumPy, devices and dtypes"),
]

LESSONS = {
    "creating": lesson(
        "A tensor is PyTorch's grid of numbers: every input, weight and output of a network is one. Creating "
        "it with the right dtype (the kind of number stored) avoids a whole class of errors later.",
        ["`torch.tensor(data)` builds a tensor from a Python list; `torch.zeros`, `torch.ones` and `torch.full` build one from a shape.",
         "Every element has the same dtype. Whole numbers become `int64`; a single decimal point makes the whole tensor `float32`.",
         "`float32` is the default for weights and inputs. Class labels for a classification loss are `int64`, also called long.",
         "`.float()` and `.long()` return a converted tensor. Going from float to integer drops the fraction; it does not round.",
         "Small integer dtypes wrap around: a `uint8` holds 0 to 255, and counting past 255 starts again from 0."],
        example="""
import torch
a = torch.tensor([5, 6])
b = torch.tensor([5.0, 6])
print(a.dtype, b.dtype)    # torch.int64 torch.float32
z = torch.ones(2, 2)
print(z.dtype)             # torch.float32
print(torch.tensor([2.7]).long().tolist())   # [2]
""",
        trap="Storing a large whole number such as an ID in a float tensor. `float32` is exact for integers only "
             "up to about 16.7 million; beyond that, neighbouring integers collapse into one value."),
    "shapes": lesson(
        "The shape says how many numbers a tensor has along each axis. Most deep-learning bugs are shape bugs, "
        "so reading a shape, and the error message that names two shapes, is the first debugging skill.",
        ["`x.shape` lists the size of each axis, `x.dim()` counts the axes, and `x.numel()` is the total count: the product of the sizes.",
         "Axis 0 is the batch by convention: images are (batch, channels, height, width), text is (batch, tokens, features).",
         "A single number is a tensor with shape `()` and zero axes; `.item()` turns it into a Python number.",
         "`unsqueeze(i)` inserts an axis of size 1 at position `i`; `squeeze(i)` removes that axis if its size is 1.",
         "A shape error prints the sizes that clashed. Compare them with what you expected before changing any code."],
        example="""
import torch
x = torch.zeros(6, 2, 5)       # 6 items, 2 x 5 each
print(x.dim(), x.numel())      # 3 60
print(tuple(x[0].shape))       # (2, 5)
y = x.unsqueeze(1)
print(tuple(y.shape))          # (6, 1, 2, 5)
print(tuple(y.squeeze(1).shape))   # (6, 2, 5)
""",
        trap="Calling `squeeze()` with no argument. It removes every axis of size 1, so a batch that happens to "
             "hold one item loses its batch axis as well. Name the axis you mean."),
    "reshape-view": lesson(
        "Layers want data in particular layouts, so you keep regrouping the same numbers: flattening an image, "
        "splitting an axis, swapping axes. Two different tools do this, and mixing them up scrambles data silently.",
        ["`view` and `reshape` keep the numbers in the same reading order (row by row) and only regroup them into a new shape.",
         "One size may be -1: PyTorch works it out from the total number of elements.",
         "`permute` and `transpose` move whole axes, so the reading order changes. Use them to change what an axis means.",
         "A view shares memory with the original: writing through one changes the other.",
         "After `permute` the memory order no longer matches the shape (the tensor is not contiguous). `view` then fails; `reshape` or `.contiguous()` copies."],
        example="""
import torch
x = torch.tensor([[1, 2, 3], [4, 5, 6]])
print(x.view(3, 2).tolist())
# [[1, 2], [3, 4], [5, 6]]
print(x.permute(1, 0).tolist())
# [[1, 4], [2, 5], [3, 6]]
print(x.view(-1).tolist())   # [1, 2, 3, 4, 5, 6]
""",
        trap="Using `view` or `reshape` to swap axes. The result has the shape you asked for and no error, but "
             "the numbers sit in the wrong places. Swapping axes needs `permute` or `transpose`."),
    "indexing": lesson(
        "Indexing picks out part of a tensor: one sample, one time step, the elements that pass a test. The "
        "thing to hold on to is what each kind of index does to the shape.",
        ["An integer index removes its axis: on shape (4, 7), `x[2]` has shape (7,).",
         "A slice keeps its axis: `x[:, 0:1]` still has two axes. A negative index counts from the end.",
         "A boolean mask (True/False values, same shape as the tensor) keeps only the True elements and returns them as a flat 1-D tensor.",
         "Assigning through a mask, `x[mask] = 0`, changes the selected elements in place.",
         "Indexing with a tensor of integers picks one whole row per index: this is all an embedding lookup does."],
        example="""
import torch
x = torch.tensor([[5, -2, 7], [-1, 8, -4]])
print(x[1].tolist())         # [-1, 8, -4]
print(x[:, 1].tolist())      # [-2, 8]
print(x[x < 0].tolist())     # [-2, -1, -4]
x[x < 0] = 0
print(x.tolist())            # [[5, 0, 7], [0, 8, 0]]
""",
        trap="Reading the last position of a padded batch with `x[:, -1]`. For short sequences that position is "
             "padding, not the last real item. Pick each row's own last position from its length."),
    "broadcasting": lesson(
        "Broadcasting lets PyTorch combine tensors of different shapes, such as a whole batch and one bias "
        "vector, without a loop. It also causes the quietest bugs, so know the rule exactly.",
        ["Line the two shapes up from the right. Each pair of sizes must be equal, or one of them must be 1.",
         "A missing axis on the left counts as size 1, and a size-1 axis is reused as many times as needed.",
         "The result takes the larger size in every position.",
         "To line a vector up with an axis that is not the last one, give it size-1 axes: `v[:, None]` or `v.view(-1, 1)`.",
         "Nothing is copied: a broadcast value is reused, and its gradient is the sum over every place it was used."],
        example="""
import torch
x = torch.ones(2, 3, dtype=torch.int64)
row = torch.tensor([10, 20, 30])      # shape (3,)
col = torch.tensor([[1], [2]])        # shape (2, 1)
print((x + row).tolist())
# [[11, 21, 31], [11, 21, 31]]
print((x + col).tolist())
# [[2, 2, 2], [3, 3, 3]]
print(tuple((row + col).shape))       # (2, 3)
""",
        trap="Trusting code because it ran. When two axes happen to have the same size, a vector meant for one "
             "lines up with the other and no error appears. Check the result's shape and one value by hand."),
    "reductions": lesson(
        "A reduction (sum, mean, max, argmax) turns many numbers into fewer. The `dim` argument picks which "
        "axis is collapsed, and choosing the wrong one averages over the wrong thing.",
        ["With no `dim`, the reduction runs over every element and returns a single number.",
         "`dim=k` collapses axis `k`: that axis leaves the shape and the others stay.",
         "`keepdim=True` leaves the collapsed axis in place with size 1, so the result broadcasts back against the input.",
         "`argmax(dim=1)` gives the position of the largest value in each row: for class scores, the predicted class.",
         "`mean` needs a floating-point tensor; convert integers or booleans with `.float()` first."],
        example="""
import torch
x = torch.tensor([[2., 4.], [6., 8.], [1., 3.]])
print(x.sum().item())              # 24.0
print(x.sum(dim=0).tolist())       # [9.0, 15.0]
print(x.mean(dim=1).tolist())      # [3.0, 7.0, 2.0]
m = x.mean(dim=1, keepdim=True)
print(tuple(m.shape))              # (3, 1)
print(x.argmax(dim=0).tolist())    # [1, 1]
""",
        trap="Combining a tensor with its own reduction after the axis is gone, as in `x - x.mean(dim=1)`. The "
             "shorter result lines up with the last axis, not the one you reduced. Use `keepdim=True`."),
    "matmul-einsum": lesson(
        "Matrix multiplication is the workhorse of every layer: it turns a batch of inputs into a batch of "
        "outputs. Its shape rule, plus the `einsum` notation for anything fancier, lets you read any model's maths.",
        ["`A @ B` needs the last size of `A` to equal the second-last size of `B`: (n, m) @ (m, p) gives (n, p).",
         "Each output entry is a dot product: a row of `A` and a column of `B`, multiplied pairwise and added up.",
         "With more than two axes, `@` treats the leading axes as a batch and multiplies the last two, pair by pair.",
         "`torch.einsum` names each axis with a letter. A letter shared by two inputs is multiplied along; a letter missing from the output is summed away.",
         "`*` is not matrix multiplication: it multiplies element by element, with broadcasting."],
        example="""
import torch
A = torch.tensor([[1, 0], [2, 1], [0, 3]])   # (3, 2)
B = torch.tensor([[4, 5], [6, 7]])           # (2, 2)
print((A @ B).tolist())
# [[4, 5], [14, 17], [18, 21]]
print(torch.einsum('ik,kj->ij', A, B).tolist())
# [[4, 5], [14, 17], [18, 21]]
print(torch.einsum('ik->k', A).tolist())     # [3, 4]
""",
        trap="Reading a successful `@` as proof that the shapes mean what you think. When two sizes are equal, a "
             "wrongly ordered operand still multiplies. Writing the `einsum` letters makes the intent checkable."),
    "stack-cat": lesson(
        "Batches are built by joining tensors, and outputs are collected by joining tensors. Two functions do "
        "it, and they differ in one thing: whether a new axis appears.",
        ["`torch.cat` joins tensors along an axis that already exists. That axis grows; every other size must match.",
         "`torch.stack` joins tensors of exactly the same shape along a new axis, so the result has one more axis than the inputs.",
         "Stacking samples makes a batch: a new axis 0 whose length is the number of samples.",
         "`split(n)` cuts pieces of size `n` (the last may be smaller); `chunk(k)` aims for `k` pieces.",
         "`cat` and `stack` copy the data into a new tensor; the pieces from `split` and `chunk` are views of the original."],
        example="""
import torch
a = torch.tensor([1, 2])
b = torch.tensor([3, 4])
print(torch.cat([a, b]).tolist())     # [1, 2, 3, 4]
print(torch.stack([a, b]).tolist())   # [[1, 2], [3, 4]]
print(tuple(torch.stack([a, b]).shape))   # (2, 2)
parts = torch.arange(7).split(3)
print([p.tolist() for p in parts])
# [[0, 1, 2], [3, 4, 5], [6]]
""",
        trap="Reaching for `stack` when the pieces differ in size, such as a smaller final batch. `stack` demands "
             "identical shapes; `cat` only needs the other axes to match."),
    "inplace-autograd": lesson(
        "An in-place operation overwrites a tensor's memory instead of making a new tensor. It saves memory, "
        "but autograd (PyTorch's automatic gradient engine) may still need the values you overwrote.",
        ["Methods ending in an underscore (`add_`, `mul_`, `zero_`), the operators `+=` and `*=`, and `x[i] = v` all change the tensor in place.",
         "`y = x + 1` builds a new tensor and leaves `x` alone; every other name for the old tensor still sees the old values.",
         "During the forward pass autograd remembers some tensors so it can compute gradients later. Overwriting one of them makes `backward()` raise a RuntimeError.",
         "`detach()` returns a tensor cut off from the graph that shares the same memory; `clone()` makes a real copy and stays in the graph.",
         "Weight updates are in-place on purpose, done inside `torch.no_grad()` so they are not recorded."],
        example="""
import torch
x = torch.tensor([1., 2., 3.])
y = x              # second name, same memory
x.mul_(10)         # in place
print(y.tolist())  # [10.0, 20.0, 30.0]
x = x + 1          # new tensor
print(y.tolist())  # [10.0, 20.0, 30.0]
print(x.tolist())  # [11.0, 21.0, 31.0]
""",
        trap="Hunting for the bug on the line that crashed. The in-place error appears at `backward()`, but the "
             "cause is an earlier `+=`, underscore method or indexed assignment on a tensor the graph had saved."),
    "numpy-device": lesson(
        "Data usually arrives as NumPy arrays and results go back to NumPy for plotting. Each crossing has "
        "rules about memory, dtype and device (the CPU or a GPU), and each rule has a classic bug.",
        ["`torch.from_numpy(a)` and `t.numpy()` share memory with the other side: a change through one shows in the other. `torch.tensor(a)` copies.",
         "NumPy stores decimals as `float64`; PyTorch layers use `float32`. Convert once with `.float()`.",
         "Mixing dtypes in one operation promotes to the wider one: int with float gives float, `float32` with `float64` gives `float64`.",
         "On integer tensors `/` is true division and gives floats; `//` rounds down and stays integer.",
         "A tensor lives on one device and both operands must be on the same one. `t.to(device)` returns a new tensor: assign it."],
        example="""
import numpy as np
import torch
a = np.array([1.5, 2.5])
t = torch.from_numpy(a)
print(t.dtype)               # torch.float64
print(t.float().dtype)       # torch.float32
t[0] = 9
print(a.tolist())            # [9.0, 2.5]
k = torch.tensor([7, 9])
print((k / 2).tolist(), (k // 2).tolist())
# [3.5, 4.5] [3, 4]
""",
        trap="Writing `x.to(device)` on its own line and expecting `x` to move. For a tensor the call returns a "
             "moved copy and leaves `x` where it was; only a module, as in `model.to(device)`, moves in place."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ creating
    mcq("What is a tensor in PyTorch?",
        ["A grid of numbers of one dtype with any number of axes",
         "A Python list that can mix numbers, text and objects",
         "A table of numbers that is limited to rows and columns",
         "A function that maps a layer's inputs to its outputs"], 0,
        "Think of a list of numbers, then a table, then a stack of tables.",
        "A tensor is an n-dimensional grid whose elements all share one dtype (the kind of number stored). A single "
        "number, a vector, a table and a batch of colour images are tensors with 0, 1, 2 and 4 axes.",
        analogy="A spreadsheet is a 2-D grid of cells. A tensor is the same idea with any number of axes, and "
                "every cell holds the same kind of number.",
        topic="creating", level=1),
    out("""
import torch
x = torch.zeros(2, 3)
print(tuple(x.shape))
""",
        ["(2, 3)", "(3, 2)", "(2,)", "TypeError"], 0,
        "The sizes are listed axis by axis: rows first.",
        "`torch.zeros(2, 3)` makes 2 rows of 3 zeros. PyTorch accepts the sizes as separate arguments or as one "
        "tuple, `torch.zeros((2, 3))`; NumPy accepts only the tuple.",
        topic="creating", level=1),
    out("""
import torch
a = torch.tensor([1, 2, 3])
b = torch.tensor([1.0, 2, 3])
print(a.dtype, b.dtype)
""",
        ["torch.int64 torch.float32", "torch.int64 torch.float64",
         "torch.float32 torch.float32", "torch.int32 torch.float32"], 0,
        "One decimal point is enough to change the whole tensor.",
        "Whole numbers give `int64`. A single float in the list makes every element a float, and PyTorch's default "
        "float is `float32` (NumPy's is `float64`).",
        question="A dtype is the kind of number a tensor stores. What does this print?",
        topic="creating", level=1),
    tf("`torch.ones(2, 3)` creates a tensor whose dtype is `float32`, even though no dtype was given.", True,
       "What kind of number do network weights use by default?",
       "Functions that build a tensor from a shape (`zeros`, `ones`, `rand`) use the default float type, "
       "`float32`: 4 bytes per number, the type that layers expect.",
       topic="creating", level=1),
    mcq("You train a 10-class classifier with `nn.CrossEntropyLoss`, passing one class number per sample as "
        "the target. Which dtype must the target tensor have?",
        ["torch.int64 (long)", "torch.float32 (float)", "torch.bool (0 or 1)", "torch.uint8 (byte)"], 0,
        "A class number is used like an index into the row of scores.",
        "Class-index targets must be `int64`: the loss uses each one as an index to pick that class's score. A "
        "float target raises 'expected scalar type Long but found Float'. Labels that were read as floats are "
        "fixed with `.long()`.",
        topic="creating", level=2),
    fill("`torch.full((2, 3), 7)` makes a tensor of the given shape filled with one value. "
         "`torch.full((2, 3), 7).sum().item()` is ____.", "42",
         "Count the elements first.",
         "Shape (2, 3) holds 2 x 3 = 6 elements, each equal to 7, so the sum is 42. `torch.full(shape, value)` "
         "is the general form of `zeros` and `ones`.",
         topic="creating", level=2),

    out("""
import torch
img = torch.tensor([200, 250], dtype=torch.uint8)
a = (img + 10).clamp(max=255)
b = (img.float() + 10).clamp(max=255)
print(a.tolist(), b.tolist())
""",
        ["[210, 4] [210.0, 255.0]", "[210, 255] [210.0, 255.0]",
         "[210, 4] [210.0, 4.0]", "[210, 260] [210.0, 260.0]"], 0,
        "A uint8 stores 0 to 255 and nothing else. When is the limit applied in each line?",
        "Image tensors load as `uint8` (one byte per value). 250 + 10 = 260 does not fit, so the sum wraps "
        "around to 4 before `clamp` ever sees it: a bright pixel turns almost black, with no error. "
        "Converting to float first keeps 260, which `clamp` then limits to 255.",
        question="A brightness step adds 10 to every pixel and limits the result to 255 with `clamp`. "
                 "What does this print?",
        analogy="A car odometer with three digits: after 999 it rolls over to 000 without complaining.",
        topic="creating", level=3),
    mcq("`torch.tensor([1, 2], requires_grad=True)` raises an error, while `torch.tensor([1.0, 2.0], "
        "requires_grad=True)` works. Why can an integer tensor not require gradients?",
        ["A gradient describes tiny changes, and whole numbers cannot change by a tiny amount",
         "Integer tensors always stay on the CPU, where the autograd engine is switched off",
         "An int64 takes 8 bytes, which is too large for the buffer that stores gradients",
         "Autograd accepts integers only when the tensor holds exactly one element"], 0,
        "What does 'the slope at this point' mean for a value that can only be 1 or 2?",
        "A gradient says how the output changes when a value moves a little. Integers move in jumps, so the "
        "idea does not apply and PyTorch allows gradients only for floating-point (and complex) tensors. This "
        "is also why token IDs get no gradient while the embedding rows they select do.",
        topic="creating", level=3),
    out("""
import torch
ids = torch.tensor([16777216, 16777217, 16777218])   # int64
feats = ids.float()          # stored beside float features
print(feats.long().tolist())
""",
        ["[16777216, 16777216, 16777218]", "[16777216, 16777217, 16777218]",
         "[16777216, 16777218, 16777218]", "[16777216, 16777216, 16777216]"], 0,
        "float32 keeps 24 binary digits, about 7 decimal digits. 16777216 is 2**24.",
        "`float32` has 24 bits for the digits of a number, so it is exact for whole numbers only up to "
        "2**24 = 16,777,216. Above that it can hold only every second integer, so 16,777,217 comes back as "
        "16,777,216 and two different users now share one ID. IDs, counts and timestamps that pass through "
        "a float tensor collide this way, with no error; keep them `int64` in a tensor of their own.",
        question="Three user IDs are converted to float32 to sit in a feature tensor, then read back as "
                 "integers. What does this print?",
        topic="creating", level=4),
    # -------------------------------------------------------------------- shapes
    tf("`torch.tensor(3.5)` is a tensor with zero axes: its shape is empty, and `.item()` returns the plain "
       "Python number 3.5.", True,
       "How many indices do you need to reach the only number in it?",
       "A single number is a 0-dimensional tensor with shape `torch.Size([])`. A loss value is one of these; "
       "`loss.item()` gives a Python float for printing or logging.",
       topic="shapes", level=1),
    mcq("A batch of colour images has shape (32, 3, 64, 64) in PyTorch's usual layout. What does the 3 stand for?",
        ["The colour channels of one image", "The number of images in the batch",
         "The height of each image in pixels", "The number of classes to predict"], 0,
        "A colour pixel is stored as three numbers.",
        "PyTorch image batches are (N, C, H, W): N images, C channels, height, width. Here there are 32 images "
        "with 3 channels (red, green, blue), each 64 x 64 pixels.",
        diagram="""
 shape = ( 32 ,  3 ,  64 ,  64 )
 axis      0     1     2     3
""",
        topic="shapes", level=1),
    mcq("A batch of text has shape (16, 10, 32) in the usual (batch, tokens, features) layout. What does "
        "it hold?",
        ["16 sentences of 10 tokens, with 32 numbers per token",
         "16 tokens per sentence, in 10 sentences of 32 words",
         "32 sentences of 10 tokens, with 16 numbers per token",
         "16 sentences of 32 tokens, with 10 numbers per token"], 0,
        "Read the sizes in the order the layout names them.",
        "The sizes follow the layout: 16 items in the batch, 10 tokens in each, 32 features (numbers) for "
        "each token: 16 x 10 x 32 = 5,120 numbers in all. A recurrent or transformer layer reads its input "
        "in this layout when it is built batch-first.",
        topic="shapes", level=1),
    out("""
import torch
x = torch.zeros(3, 4)
print(tuple(x.unsqueeze(0).shape), tuple(x.unsqueeze(-1).shape))
""",
        ["(1, 3, 4) (3, 4, 1)", "(3, 4, 1) (1, 3, 4)", "(1, 3, 4) (3, 1, 4)", "(3, 4) (3, 4)"], 0,
        "The argument is the position the new size-1 axis takes in the result.",
        "`unsqueeze(0)` puts a new axis in front: a single sample becomes a batch of one. `unsqueeze(-1)` "
        "appends one at the end. No numbers are added; only the grouping changes.",
        topic="shapes", level=2),
    tf("With `pred` of shape (5, 1) and `y` of shape (5,), `F.mse_loss(pred, y)` does not raise: it "
       "compares every prediction with every target, 25 pairs in all, and only prints a warning.", True,
       "Line (5, 1) and (5,) up from the right. What shape does `pred - y` have?",
       "(5, 1) against (5,) broadcasts to a (5, 5) grid, so the loss averages 25 differences, 20 of them "
       "between unrelated samples. PyTorch only warns that the target size differs from the input size, "
       "and training carries on with a wrong loss. Make the shapes equal first: `pred.squeeze(-1)` or "
       "`y.unsqueeze(-1)`.",
       topic="shapes", level=2),
    mcq("An addition fails with: 'The size of tensor a (10) must match the size of tensor b (32) at "
        "non-singleton dimension 1'. Which pair of shapes produces exactly this message for `a + b`?",
        ["a is (32, 10), b is (32,)", "a is (32, 10), b is (10,)",
         "a is (32, 10), b is (32, 1)", "a is (10, 32), b is (32,)"], 0,
        "Shapes are compared from the right-hand end.",
        "Shapes line up from the right: b's only axis (32) meets a's last axis (10), which is dimension 1 of "
        "the result. 10 and 32 differ and neither is 1, so it fails. The other three pairs are all legal.",
        diagram="""
 a :  32   10
 b :       32      <- lined up from the right
           ^
        dimension 1: 10 against 32
""",
        topic="shapes", level=2),
    out("""
import torch
out1 = torch.zeros(1, 1)    # model output, batch of ONE
probs = torch.zeros(8, 3)   # 8 samples, 3 classes
print(tuple(out1.squeeze().shape), tuple(out1.squeeze(-1).shape))
print(tuple(probs.squeeze(-1).shape))
""",
        ["() (1,)\n(8, 3)", "(1,) (1,)\n(8, 3)", "() (1,)\nRuntimeError", "() ()\n(8,)"], 0,
        "Which axes of each tensor have size 1, and which of them does each call name?",
        "With no argument `squeeze()` drops all size-1 axes, so a batch of one loses its batch axis and becomes "
        "a 0-d tensor; code that indexes the batch then breaks only on a batch of one, typically the last. "
        "`squeeze(-1)` removes just the last axis. On an axis whose size is not 1, PyTorch's `squeeze(dim)` "
        "returns the tensor unchanged with no error (NumPy raises), so it will not catch a wrong shape for you.",
        topic="shapes", level=3),
    mcq("Every image is 28 x 28 (784 pixels). A training loop flattens each batch with `x.view(32, 784)`. It "
        "runs for many steps, then stops with: \"shape '[32, 784]' is invalid for input of size 23520\". "
        "What happened?",
        ["The last batch has 30 images, not 32", "The images have 735 pixels, not 784",
         "The tensor is on the wrong device", "The view needs a contiguous tensor"], 0,
        "Divide the size in the message by the pixels per image.",
        "23520 / 784 = 30: the dataset did not divide evenly, so the final batch holds 30 images. The "
        "hard-coded batch size is the bug. Write `x.view(x.size(0), -1)` or `x.flatten(1)` so the batch size "
        "is read from the tensor.",
        analogy="Like a loop written as `for i in range(32)` over a list that sometimes has 30 items: read "
                "the length, do not assume it.",
        topic="shapes", level=3),
    mcq("A conv layer raises: 'expected input[8, 32, 32, 3] to have 3 channels, but got 32 channels instead'. "
        "The batch holds 8 RGB images of 32 x 32 pixels. What is the fix?",
        ["Move the channel axis: `x.permute(0, 3, 1, 2)`",
         "Regroup the numbers: `x.view(8, 3, 32, 32)`",
         "Build the layer for 32 channels: `in_channels=32`",
         "Add a batch axis in front: `x.unsqueeze(0)`"], 0,
        "Which axis of the input holds the 3?",
        "The layer reads axis 1 as channels, but this batch is channels-last (N, H, W, C), so it sees 32. "
        "`permute(0, 3, 1, 2)` moves the channel axis to position 1. `view(8, 3, 32, 32)` gives the right "
        "shape with scrambled pixels, and 32 input channels would treat image rows as colours.",
        diagram="""
 layer expects :  N   C   H   W
 batch given   :  8  32  32   3
""",
        topic="shapes", level=3),
    out("""
import torch
feats = torch.zeros(32, 16, 5, 5)   # conv output for 32 images
flat = feats.view(-1, 16 * 4 * 4)   # author assumed 4 x 4 maps
print(tuple(flat.shape))
""",
        ["(50, 256)", "(32, 256)", "(32, 400)", "RuntimeError"], 0,
        "The -1 is worked out from the total count: it is not tied to the batch.",
        "The tensor has 32 x 400 = 12,800 numbers, and 12,800 / 256 = 50, so `view(-1, 256)` succeeds with a "
        "'batch' of 50 rows that mix pixels of different images. The error only shows later, as a batch-size "
        "mismatch at the loss. `feats.flatten(1)` keeps 32 rows and makes the next layer fail with a clear message.",
        topic="shapes", level=4),
    mcq("A tagger scores 3 classes for each of 10 tokens in 4 sentences. `F.cross_entropy(logits, labels)` "
        "raises 'Expected target size [4, 3], got [4, 10]'. Which call computes the loss over all 40 tokens?",
        ["`F.cross_entropy(logits.reshape(-1, 3), labels.reshape(-1))`",
         "`F.cross_entropy(logits.reshape(4, -1), labels.reshape(4, -1))`",
         "`F.cross_entropy(logits, labels.unsqueeze(-1))`",
         "`F.cross_entropy(logits.permute(1, 0, 2), labels)`"], 0,
        "The loss wants the class axis at position 1, or a flat table of (rows, classes).",
        "With more than two axes, cross-entropy reads axis 1 as the classes, so it saw 10 'classes' and wanted "
        "targets of shape (4, 3). Flattening to (40, 3) scores and (40,) labels treats every token as one "
        "sample. `logits.permute(0, 2, 1)` with the original labels is the other correct form.",
        code="""
import torch
logits = torch.zeros(4, 10, 3)     # (batch, time, classes)
labels = torch.zeros(4, 10, dtype=torch.long)
""",
        topic="shapes", level=4),
    # -------------------------------------------------------------- reshape-view
    mcq("`y = x.view(2, 6)` is called on a tensor `x` of shape (3, 4). What does `view` do?",
        ["Shows the same 12 stored numbers under a new shape",
         "Copies the 12 numbers into a fresh block of memory",
         "Sorts the 12 numbers and then groups them in rows",
         "Swaps the two axes so that rows turn into columns"], 0,
        "Nothing is moved or duplicated.",
        "`view` returns a tensor that reads the same memory in the same order, grouped differently. It costs "
        "nothing, and writing through `y` changes `x` too.",
        analogy="Twelve eggs can sit in a 3 x 4 tray or a 2 x 6 tray. A view is a new tray layout for the "
                "same eggs, not a second dozen.",
        topic="reshape-view", level=1),
    out("""
import torch
x = torch.zeros(2, 1, 4, 4)     # 2 tiny grey images
print(tuple(x.flatten(1).shape))
""",
        ["(2, 16)", "(32,)", "(2, 1, 16)", "(2, 4, 4)"], 0,
        "Which axis is left alone, and how many numbers do the merged ones hold?",
        "`flatten(1)` keeps axis 0 (the batch) and merges the rest: 1 x 4 x 4 = 16 numbers per image. This is "
        "the step between conv layers and a linear layer. `flatten()` with no argument would give (32,), "
        "losing the batch.",
        question="`flatten(1)` merges every axis from position 1 onwards into a single axis. What does "
                 "this print?",
        diagram="""
 (2, 1, 4, 4)
  |  \\__|__/
  |     |
 (2,    16)      batch kept, the rest merged
""",
        topic="reshape-view", level=1),

    out("""
import torch
x = torch.arange(6)
y = x.view(2, 3)
y[1, 0] = 99
print(x.tolist())
""",
        ["[0, 1, 2, 99, 4, 5]", "[0, 1, 2, 3, 4, 5]", "[0, 99, 2, 3, 4, 5]", "[99, 1, 2, 3, 4, 5]"], 0,
        "y is not a copy. Where does row 1 start in the flat order?",
        "`y` is a view: it shares x's memory. Row 1, column 0 of a (2, 3) layout is flat position 3, so that "
        "element of `x` becomes 99. Use `x.clone().view(2, 3)` when you need an independent tensor.",
        diagram="""
 memory :  [ 0  1  2  3  4  5 ]
 x reads it as 6 in a row
 y reads it as 2 rows of 3
""",
        topic="reshape-view", level=2),
    mcq("`x` has shape (2, 3, 4). What is the shape of `x.permute(2, 0, 1)`?",
        ["(4, 2, 3)", "(3, 4, 2)", "(4, 3, 2)", "(2, 4, 3)"], 0,
        "Each number names the OLD axis that moves to that position.",
        "`permute(2, 0, 1)` puts old axis 2 (size 4) first, then old axis 0 (size 2), then old axis 1 (size 3). "
        "(3, 4, 2) is the common slip of reading the numbers as destinations.",
        topic="reshape-view", level=2),
    out("""
import torch
x = torch.arange(6).reshape(2, 3).t()
print(x.is_contiguous())
try:
    x.view(6)
except RuntimeError:
    print('view failed')
print(x.reshape(6).tolist())
""",
        ["False\nview failed\n[0, 3, 1, 4, 2, 5]", "False\nview failed\n[0, 1, 2, 3, 4, 5]",
         "True\n[0, 3, 1, 4, 2, 5]", "False\n[0, 1, 2, 3, 4, 5]"], 0,
        "`.t()` changes the order in which memory is read, without moving any number.",
        "After the transpose the tensor reads memory in a jumping order, so it is not contiguous and `view`, "
        "which never copies, refuses. `reshape` copies when it must and returns the transposed reading "
        "order: 0, 3, 1, 4, 2, 5.",
        topic="reshape-view", level=3),
    out("""
import torch
out = torch.arange(6).reshape(3, 2)    # (time, batch)
a = out.transpose(0, 1)                # meant: (batch, time)
b = out.reshape(2, 3)
print(a[0].tolist(), b[0].tolist())
""",
        ["[0, 2, 4] [0, 1, 2]", "[0, 1, 2] [0, 2, 4]", "[0, 2, 4] [0, 2, 4]", "[0, 1, 2] [0, 1, 2]"], 0,
        "Both results have shape (2, 3). Which one keeps each sample's own values together?",
        "`transpose` moves axes: its row 0 is sample 0 at times 0, 1, 2, which is 0, 2, 4. `reshape` just "
        "re-cuts the flat order 0..5, so its row 0 holds both samples of time 0 and one of time 1. Same "
        "shape, different data, no error: the model then trains on sequences stitched from different "
        "samples. Only `transpose` or `permute` may swap axes.",
        question="PyTorch's recurrent layers return time-first output unless built with `batch_first=True`. "
                 "Here one number per step stands for that output. What does this print?",
        diagram="""
 out       s0  s1      (s = sample)
   t0       0   1
   t1       2   3
   t2       4   5
""",
        topic="reshape-view", level=3),
    mcq("After `y = x.permute(0, 2, 1)`, what does `y.contiguous()` do?",
        ["Copies the numbers into new memory laid out in y's order",
         "Marks y as contiguous without touching any stored number",
         "Undoes the permute so the axes return to x's old order",
         "Sorts the stored numbers so memory order is ascending"], 0,
        "permute itself moved nothing in memory.",
        "`permute` only changes how memory is read. `contiguous()` makes a real copy whose memory order matches "
        "the new shape, after which `view` works. It costs time and memory in proportion to the tensor, and "
        "the copy no longer shares storage with `x`.",
        analogy="A playlist can reorder songs without touching the files. Burning that playlist to a CD "
                "writes the songs out again in the new order.",
        topic="reshape-view", level=3),
    out("""
import torch
x = torch.arange(6).reshape(2, 3)
a = x.contiguous().view(6)
b = x.t().contiguous().view(6)
a[0] = 7
b[1] = 8
print(x.flatten().tolist())
""",
        ["[7, 1, 2, 3, 4, 5]", "[7, 1, 2, 8, 4, 5]", "[7, 8, 2, 3, 4, 5]", "[0, 1, 2, 3, 4, 5]"], 0,
        "`contiguous()` copies only when it has to. Which of the two tensors was already contiguous?",
        "`x` is already contiguous, so `x.contiguous()` returns `x` itself: `a` is a view and the 7 lands in "
        "`x`. `x.t()` is not contiguous, so there `contiguous()` makes a copy and the 8 is lost. `reshape` "
        "behaves the same way. Code that writes through either works or silently does nothing depending on "
        "what happened to the tensor earlier. Use a plain `view` when sharing must be guaranteed and "
        "`clone()` when a copy is.",
        topic="reshape-view", level=4),
    out("""
import torch
x = torch.zeros(2, 3)
print(x.stride(), x.t().stride())
""",
        ["(3, 1) (1, 3)", "(3, 1) (3, 1)", "(2, 3) (3, 2)", "(1, 3) (3, 1)"], 0,
        "Transposing swaps how memory is read; it does not move the data.",
        "Rows of 3 are stored one after another, so one step down skips 3 elements and one step across skips "
        "1: (3, 1). `.t()` returns the same memory with shape and stride swapped: (1, 3). Reading that memory "
        "row by row now jumps around, which is what 'not contiguous' means and why `view` cannot regroup it. "
        "PyTorch counts strides in elements; NumPy counts them in bytes.",
        question="A tensor's stride says how many stored elements to skip to move one step along each axis. "
                 "What does this print?",
        diagram="""
 memory :  a  b  c  d  e  f

 x      :  a  b  c        x.t() :  a  d
           d  e  f                 b  e
                                   c  f
""",
        topic="reshape-view", level=4),
    # ------------------------------------------------------------------ indexing
    out("""
import torch
ids = torch.tensor([[11, 12, 13],
                    [21, 22, 23]])   # 2 sentences, 3 tokens
print(ids[:, 0].tolist())
""",
        ["[11, 21]", "[11, 12, 13]", "[[11], [21]]", "[11]"], 0,
        "The colon means 'every sentence'.",
        "`ids[:, 0]` keeps all rows and takes position 0 of each: the first token of every sentence. The "
        "integer index removes that axis, so the result is 1-D.",
        topic="indexing", level=1),
    mcq("`x` is a batch of images with shape (8, 3, 32, 32). What is `x[0]`?",
        ["The first image, with shape (3, 32, 32)", "The first channel, with shape (8, 32, 32)",
         "The first pixel row, with shape (8, 3, 32)", "The first pixel value, with shape (1,)"], 0,
        "A single index always applies to axis 0.",
        "One integer index picks along axis 0, the batch, and removes that axis. What is left is one whole "
        "image: 3 channels of 32 x 32.",
        analogy="Taking the top sheet off a pile of 8 printed pages: you get one complete page, not the "
                "first line of every page.",
        topic="indexing", level=1),
    out("""
import torch
ids = torch.tensor([[7, 3, 9, 0, 0],
                    [4, 0, 0, 0, 0]])   # 0 = padding
mask = ids != 0
print(mask.sum().item(), mask.sum(dim=1).tolist())
""",
        ["4 [3, 1]", "4 [1, 1, 1, 0, 0]", "10 [5, 5]", "6 [2, 4]"], 0,
        "True counts as 1 in a sum.",
        "`ids != 0` is a boolean mask, True at real tokens. Summing counts the Trues: 4 real tokens in all, 3 "
        "in the first sentence and 1 in the second. This is how sequence lengths are recovered from a padded batch.",
        topic="indexing", level=2),
    out("""
import torch
h = torch.zeros(4, 10, 8)     # (batch, time, features)
print(tuple(h[:, -1].shape), tuple(h[:, -1:].shape))
""",
        ["(4, 8) (4, 1, 8)", "(4, 8) (4, 8)", "(10, 8) (1, 10, 8)", "(4, 10) (4, 10, 1)"], 0,
        "An integer index removes its axis; a slice keeps it.",
        "`h[:, -1]` takes the last time step and drops the time axis: (4, 8). `h[:, -1:]` is a slice of length "
        "1, so the time axis stays with size 1: (4, 1, 8). Pick the form that matches what the next layer expects.",
        diagram="""
 one sample of h:   t0  t1  t2  ...  t8  t9
                                         ^^
                              the last time step
""",
        topic="indexing", level=2),

    out("""
import torch
logits = torch.tensor([[1, 5, 2],
                       [7, 0, 3],
                       [4, 6, 9]])
y = torch.tensor([1, 0, 2])        # correct class per row
print(logits[torch.arange(3), y].tolist())
""",
        ["[5, 7, 9]", "[[5, 1, 2], [0, 7, 3], [6, 4, 9]]", "[[7, 0, 3], [1, 5, 2], [4, 6, 9]]", "[1, 0, 9]"], 0,
        "Two index tensors of equal length are read as pairs: (row, column).",
        "Rows 0, 1, 2 pair up with columns 1, 0, 2, giving one element per row: the score of each sample's "
        "correct class. `logits[:, y]` would instead pick whole columns and return a 3 x 3 tensor.",
        topic="indexing", level=3),
    out("""
import torch
s = torch.tensor([[1.0, 2.0, 3.0]])           # attention scores
keep = torch.tensor([[True, True, False]])  # last is padding
s = s.masked_fill(~keep, float('-inf'))
p = torch.softmax(s, dim=-1)
print(p[0, 2].item(), round(p[0].sum().item(), 4))
""",
        ["0.0 1.0", "nan nan", "0.0 0.3348", "0.6652 1.0"], 0,
        "exp(-inf) is 0.",
        "`masked_fill` writes -inf wherever its mask is True, here at the padding. Softmax turns -inf into "
        "exactly 0, and the remaining weights still add to 1. Zeroing the weights after the softmax would "
        "leave a row that sums to less than 1.",
        topic="indexing", level=3),
    tf("Indexing with a boolean mask, as in `x[x > 0]`, returns a tensor of the same shape as `x` with zeros "
       "where the mask is False.", False,
       "How many elements pass the test? Could that count fit a fixed grid?",
       "A mask keeps only the True elements and returns them as a 1-D tensor whose length depends on the data. "
       "To keep the shape and blank out values, use `torch.where(x > 0, x, 0)` or `x.masked_fill(x <= 0, 0)`.",
       analogy="A sieve does not leave holes where the small grains were: it hands you a pile of the "
               "grains that stayed.",
       topic="indexing", level=3),
    mcq("`table` has shape (5000, 64): one row of 64 numbers for each word in a vocabulary. `ids` has shape "
        "(8, 20) and holds word numbers. What is the shape of `table[ids]`?",
        ["(8, 20, 64)", "(8, 20, 5000)", "(5000, 8, 20)", "(160, 64)"], 0,
        "Each word number is replaced by its whole row.",
        "Indexing with an integer tensor picks one row per index and keeps the index tensor's shape in front: "
        "(8, 20) followed by the row size 64. This lookup is exactly what `nn.Embedding` does.",
        diagram="""
 ids   : 8 x 20 word numbers
            |  each number picks one row
            v
 table : 5000 rows, 64 numbers in each row
""",
        topic="indexing", level=3),
    out("""
import torch
h = torch.tensor([[1, 2, 3, 0],
                  [4, 5, 0, 0]])      # 0 = padding
lengths = torch.tensor([3, 2])
idx = (lengths - 1).unsqueeze(1)      # shape (2, 1)
last = h.gather(1, idx).squeeze(1)
print(last.tolist(), h[:, -1].tolist())
""",
        ["[3, 5] [0, 0]", "[3, 5] [3, 5]", "[0, 0] [0, 0]", "[1, 4] [0, 0]"], 0,
        "For dim=1, the output at [i, j] is h[i, idx[i, j]]: each row uses its own index.",
        "`gather(1, idx)` reads, in every row, the column named by that row's entry of `idx`: column 2 in row "
        "0 and column 1 in row 1, the last real items 3 and 5. `h[:, -1]` reads the last column, which is "
        "padding in both rows. Taking 'the last time step' of a padded batch this way feeds padding to the "
        "classifier with no error.",
        diagram="""
 h :   1  2  3  0      length 3
       4  5  0  0      length 2
                ^
           h[:, -1] reads this column
""",
        topic="indexing", level=4),

    # -------------------------------------------------------------- broadcasting
    mcq("`x` has shape (32, 10) and `b` has shape (10,). Why does `x + b` work?",
        ["`b` is reused for each of the 32 rows", "`b` is added to the first row only",
         "`x` is trimmed down to its first row", "Both are flattened to 1-D before adding"], 0,
        "The result has shape (32, 10).",
        "Shapes are lined up from the right: 10 matches 10, and the missing axis of `b` counts as size 1, "
        "which stretches to 32. So the same 10 numbers are added to every row. This is how one bias vector "
        "serves a whole batch.",
        analogy="A rubber stamp with one line of text, pressed once on each of 32 pages: one pattern, "
                "reused down the pile.",
        topic="broadcasting", level=1),
    mcq("`tok` has shape (2, 5, 8): a batch of 2 sentences, 5 tokens each, 8 features per token. `pos` has "
        "shape (5, 8): one row per position. What is the shape of `tok + pos`?",
        ["(2, 5, 8)", "(1, 5, 8)", "(2, 10, 16)", "(2, 2, 5, 8)"], 0,
        "Compare the shapes from the right: 8 with 8, then 5 with 5.",
        "The two right-most sizes match, and `pos` has no third axis, so it is reused for both items of the "
        "batch. The result has the larger shape, (2, 5, 8). Adding position information to token embeddings "
        "works exactly like this.",
        diagram="""
 tok :  2   5   8
 pos :      5   8      <- lined up from the right
""",
        topic="broadcasting", level=1),
    tf("`x + y` only works when the two tensors have exactly the same shape.", False,
       "Think of adding one bias vector to a whole batch.",
       "Shapes may differ as long as, compared from the right, each pair of sizes is equal or one of them is "
       "1. The size-1 (or missing) axis is then reused: this is called broadcasting.",
       topic="broadcasting", level=1),
    fill("`x` has shape (32, 10). `w` has shape (32,): one weight per sample. To multiply each row of `x` by "
         "its own weight, reshape `w` to (32, ____).", "1",
         "The new axis must be one that can stretch across the 10 columns.",
         "(32, 1) lines up with (32, 10) from the right: 1 stretches to 10 and 32 matches 32. `w.unsqueeze(1)`, "
         "`w[:, None]` or `w.view(-1, 1)` all do it. Left as (32,), `w` would be compared with the 10 columns "
         "and fail.",
         topic="broadcasting", level=2),
    out("""
import torch
x = torch.ones(1, 2, 2, 2, dtype=torch.int64)   # (N, C, H, W)
w = torch.tensor([10, 20]).view(2, 1, 1)       # one per channel
y = x * w
print(tuple(y.shape), y[0, 1, 0, 0].item())
""",
        ["(1, 2, 2, 2) 20", "(1, 2, 2, 2) 10", "(2, 2, 2, 2) 20", "RuntimeError"], 0,
        "(2, 1, 1) lines up with (C, H, W).",
        "Shaped (2, 1, 1), the vector lines up with the channel axis and stretches over height and width, so "
        "every pixel of channel 1 is multiplied by 20. This is how a per-channel mean and standard deviation "
        "are applied to image batches.",
        diagram="""
 x :  1   2   2   2      (N, C, H, W)
 w :      2   1   1
          ^   ^   ^
       match  stretch over H and W
""",
        topic="broadcasting", level=2),
    out("""
import torch
h = torch.ones(2, 3, 4)            # (batch, time, features)
w = torch.tensor([1., 2., 3.])     # one weight per time step
try:
    h * w
except RuntimeError:
    print('error')
print(tuple((h * w[:, None]).shape))
""",
        ["error\n(2, 3, 4)", "(2, 3, 4)", "error\n(2, 3, 3, 4)", "error\n(3, 3, 4)"], 0,
        "A (3,) vector is compared with the LAST axis of h.",
        "`w` has shape (3,), so it meets the last axis (4 features) and fails. `w[:, None]` has shape (3, 1): "
        "the 1 stretches over the features and the 3 lines up with time, giving (2, 3, 4).",
        topic="broadcasting", level=2),
    out("""
import torch
x = torch.ones(2, 3, 2, dtype=torch.int64)   # (batch, time, features)
scale = torch.tensor([1, 10])                # one per SAMPLE
print((x * scale)[0].tolist())
""",
        ["[[1, 10], [1, 10], [1, 10]]", "[[1, 1], [1, 1], [1, 1]]",
         "[[10, 10], [10, 10], [10, 10]]", "RuntimeError"], 0,
        "Batch size and feature size are both 2. Which axis does a (2,) vector line up with?",
        "A (2,) vector lines up with the LAST axis, so every sample's second feature is multiplied by 10. "
        "Sample 0 should have been left unchanged. There is no error only because the batch and feature "
        "sizes happen to be equal. The intended code is `x * scale[:, None, None]`.",
        diagram="""
 x     :  2   3   2      (batch, time, features)
 scale :          2      <- lined up from the right
""",
        topic="broadcasting", level=3),
    mcq("`row` has shape (1, 512). You need it 1000 times as a (1000, 512) tensor that will only be read. "
        "What is the difference between `row.expand(1000, 512)` and `row.repeat(1000, 1)`?",
        ["`expand` reuses the one stored row; `repeat` writes 1000 copies",
         "`expand` writes 1000 copies; `repeat` reuses the one stored row",
         "Both write 1000 copies; `expand` just checks the shape first",
         "Both reuse the one stored row; `repeat` also runs on a GPU"], 0,
        "One of them returns a view.",
        "`expand` returns a view in which the size-1 axis is read 1000 times: no extra memory. `repeat` "
        "allocates 1000 x 512 numbers. Use `expand` for read-only use; because its rows are the same memory, "
        "in-place writes to it are refused.",
        analogy="A mirror shows the same object again at no cost. A photocopier gives you separate sheets "
                "that each take paper.",
        topic="broadcasting", level=3),
    out("""
import torch
b = torch.zeros(3, requires_grad=True)   # a bias
x = torch.ones(4, 3)                     # batch of 4
(x + b).sum().backward()
print(b.grad.tolist())
""",
        ["[4.0, 4.0, 4.0]", "[1.0, 1.0, 1.0]", "[12.0, 12.0, 12.0]", "RuntimeError"], 0,
        "Each bias element was used once per row.",
        "Broadcasting used each element of `b` in 4 rows, and a value used in several places collects the sum "
        "of the gradients from all of them: 4 x 1. The gradient has b's own shape (3,), never the broadcast "
        "shape. This is why a summed loss gives a bias gradient that grows with the batch size.",
        topic="broadcasting", level=4),
    out("""
import torch
x = torch.zeros(1, 3).expand(2, 3)
x += 1
print(x.tolist())
""",
        ["RuntimeError", "[[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]",
         "[[2.0, 2.0, 2.0], [2.0, 2.0, 2.0]]", "[[1.0, 1.0, 1.0]]"], 0,
        "How many stored numbers does x really have?",
        "`expand` gives a view in which both rows are the same three stored numbers. An in-place write would "
        "hit each memory cell twice, so PyTorch refuses: 'more than one element of the written-to tensor "
        "refers to a single memory location'. `x = x + 1` works, and so does `.clone()` before the write.",
        topic="broadcasting", level=4),
    # ---------------------------------------------------------------- reductions
    out("""
import torch
marks = torch.tensor([[1, 2, 3],
                      [4, 5, 6]])   # 2 students, 3 tests
print(marks.sum(dim=1).tolist())
""",
        ["[6, 15]", "[5, 7, 9]", "21", "[[6], [15]]"], 0,
        "dim=1 is the axis that gets added up and disappears.",
        "Summing over dim=1 adds along each row, leaving one total per student: 6 and 15. `dim=0` would add "
        "down the columns and give one total per test, [5, 7, 9].",
        diagram="""
            test0 test1 test2
 student0     1     2     3     --> dim=1 runs along a row
 student1     4     5     6
              |
              v   dim=0 runs down a column
""",
        topic="reductions", level=1),
    fill("`x` has shape (32, 10): 32 samples, 10 features. `x.mean(dim=0)` averages over the samples and has "
         "shape (____,).", "10",
         "The axis named by dim is the one that goes away.",
         "dim=0 is the sample axis. Averaging over it leaves one mean per feature: shape (10,). These are the "
         "per-feature means used to standardise a dataset.",
         topic="reductions", level=1),

    out("""
import torch
logits = torch.tensor([[1, 9, 2],
                       [8, 3, 4]])   # 2 samples, 3 classes
print(logits.argmax(dim=1).tolist())
""",
        ["[1, 0]", "[1, 0, 1]", "[9, 8]", "1"], 0,
        "argmax returns positions, not values: one per row here.",
        "For each row, `argmax(dim=1)` gives the column of the largest score: 9 is at position 1 and 8 at "
        "position 0. Those positions are the predicted classes. `dim=0` would compare the two samples with "
        "each other, which is meaningless here.",
        topic="reductions", level=2),
    out("""
import torch
pred = torch.tensor([1, 0, 1, 1])
y = torch.tensor([1, 1, 1, 0])
hits = pred == y
print(hits.sum().item())
print(hits.mean().item())
""",
        ["2\nRuntimeError", "2\n0.5", "2\n0", "RuntimeError"], 0,
        "What dtype does a comparison produce, and can it be averaged?",
        "`pred == y` is a boolean tensor. Summing it counts the 2 matches, but in PyTorch `mean` is defined "
        "only for floating-point tensors and raises a RuntimeError (NumPy would return 0.5). Accuracy is "
        "`hits.float().mean()`, which gives 0.5.",
        topic="reductions", level=2),
    fill("`probs` has shape (32, 10): one row of 10 class probabilities per sample. To check that every row "
         "adds up to 1, compute `probs.sum(dim=____)` and expect 32 ones. (Give the non-negative index.)", "1",
         "Which axis must be added up and removed so that 32 numbers remain?",
         "The 10 classes lie along axis 1, so `probs.sum(dim=1)` adds each row and returns 32 totals. "
         "`dim=0` would add each class over the batch and return 10 numbers.",
         topic="reductions", level=2),
    out("""
import torch
x = torch.tensor([[1.0, 1.0],
                  [1.0, 3.0]])
p = x / x.sum(dim=1)        # meant: each row sums to 1
print(p.tolist())
""",
        ["[[0.5, 0.25], [0.5, 0.75]]", "[[0.5, 0.5], [0.25, 0.75]]",
         "[[0.5, 0.5], [0.5, 0.75]]", "RuntimeError"], 0,
        "The row totals have shape (2,). Which axis of x do they line up with?",
        "The totals [2, 4] have shape (2,), which lines up with the columns: column 0 is divided by 2 and "
        "column 1 by 4, so the rows do not sum to 1. `x.sum(dim=1, keepdim=True)` has shape (2, 1) and gives "
        "the intended [[0.5, 0.5], [0.25, 0.75]]. On a non-square tensor the slip raises an error; on a "
        "square one it is silent.",
        diagram="""
   x        row totals
  1  1   ->    2
  1  3   ->    4
""",
        topic="reductions", level=3),
    out("""
import torch
h = torch.tensor([[2.0, 4.0, 0.0, 0.0]])     # last two: padding
mask = torch.tensor([[1.0, 1.0, 0.0, 0.0]])  # 1 = real token
plain = h.mean(dim=1)
masked = (h * mask).sum(dim=1) / mask.sum(dim=1)
print(plain.item(), masked.item())
""",
        ["1.5 3.0", "3.0 3.0", "1.5 1.5", "3.0 1.5"], 0,
        "How many positions does each version divide by?",
        "The plain mean divides by all 4 positions, so padding drags it down to 1.5. The masked mean adds only "
        "the real tokens and divides by their count, 2, giving 3.0. Without the mask, a sentence's vector "
        "depends on how much padding its batch happened to need.",
        analogy="Averaging a student's marks over 4 tests when only 2 were held: the two empty slots "
                "count as zeros and halve the average.",
        topic="reductions", level=3),

    out("""
import numpy as np
import torch
v = [1.0, 3.0]
t_std = torch.tensor(v).std().item()
print(round(t_std, 3), float(np.array(v).std()))
""",
        ["1.414 1.0", "1.0 1.0", "1.414 1.414", "1.0 1.414"], 0,
        "One library divides by n, the other by n - 1.",
        "The mean is 2 and the squared deviations add up to 2. NumPy divides by n = 2 (std 1.0); PyTorch "
        "divides by n - 1 = 1 by default (std 1.414). Normalisation code ported between the two gives "
        "different features, and in PyTorch the std of a single element is nan. `correction=0` in PyTorch or "
        "`ddof=1` in NumPy makes them agree.",
        topic="reductions", level=4),
    mcq("A loss over a batch of 64 samples is changed from `.mean()` to `.sum()`. The learning rate is left "
        "alone. What happens to the gradient of every weight?",
        ["It becomes 64 times larger", "It becomes 64 times smaller",
         "It becomes 8 times larger", "It stays exactly the same"], 0,
        "How do the two losses compare in size for the same batch?",
        "The sum is 64 times the mean, and gradients scale with the loss. With plain SGD every step is then "
        "64 times bigger, often enough to make training diverge. With `sum`, the effective learning rate "
        "also changes whenever the batch size does, which is why `mean` is the usual choice.",
        topic="reductions", level=4),

    # ------------------------------------------------------------- matmul-einsum
    out("""
import torch
A = torch.tensor([[1, 2],
                  [3, 4]])
v = torch.tensor([1, 1])
print((A @ v).tolist())
""",
        ["[3, 7]", "[4, 6]", "[[1, 2], [3, 4]]", "10"], 0,
        "Each output is one row of A times v, multiplied pairwise and added.",
        "Row 0 gives 1*1 + 2*1 = 3 and row 1 gives 3*1 + 4*1 = 7. `@` is the matrix product: every output "
        "number is a row of the left operand combined with the right operand. [4, 6] would be the column sums.",
        diagram="""
 [ 1  2 ]     [ 1 ]      row 0 . v
 [ 3  4 ]  @  [ 1 ]  =   row 1 . v
""",
        topic="matmul-einsum", level=1),
    mcq("A batch `x` has shape (32, 784): 32 images of 784 pixels each. Which shape must `W` have so that "
        "`x @ W` has shape (32, 10)?",
        ["(784, 10)", "(10, 784)", "(32, 10)", "(784, 32)"], 0,
        "The inner sizes must be equal; the outer sizes give the result.",
        "(n, m) @ (m, p) gives (n, p). The 784 of `x` must meet a 784 in `W`, and the 10 that is left over "
        "becomes the number of outputs per image. The batch size 32 passes straight through.",
        diagram="""
 (32, 784) @ ( ? , ? )  ->  (32, 10)
       |________|
   inner sizes must match
""",
        topic="matmul-einsum", level=1),
    tf("For matrices, `A @ B` and `B @ A` can give different results, and one of the two may not even be "
       "allowed.", True,
       "Try shapes (2, 3) and (3, 4) both ways round.",
       "Matrix multiplication depends on the order. (2, 3) @ (3, 4) works and gives (2, 4), but (3, 4) @ (2, 3) "
       "fails because 4 does not match 2. Even for square matrices the two products usually differ.",
       analogy="Putting on socks and then shoes is not the same as shoes and then socks.",
       topic="matmul-einsum", level=1),
    mcq("`x` has shape (4, 10, 16): a batch of 4 sentences, 10 tokens each, 16 features per token. `W` has "
        "shape (16, 8). What is the shape of `x @ W`?",
        ["(4, 10, 8)", "(4, 10, 128)", "(40, 16, 8)", "(4, 16, 8)"], 0,
        "@ works on the last two axes; the axes in front are treated as a batch.",
        "Each sample's (10, 16) matrix is multiplied by the same (16, 8) matrix, giving (10, 8) per sample. "
        "`W` is reused across the batch, so all 40 token vectors get the same linear map.",
        diagram="""
 x :  ( 4 , 10 , 16 )
 W :            ( 16 , 8 )
                  ^ inner sizes meet
""",
        topic="matmul-einsum", level=2),

    fill("`h` has shape (B, T, D): batch, time, features. To add up over time and get shape (B, D), write "
         "`torch.einsum('btd->____', h)`.", "bd",
         "Leave out the letter of the axis you want summed.",
         "Each letter names an axis. Keeping `b` and `d` and dropping `t` sums over time, the same as "
         "`h.sum(dim=1)`. The letters make it obvious which axis went, whatever its position.",
         topic="matmul-einsum", level=2),
    mcq("`a` has shape (5, 16) and `b` has shape (7, 16); each row is one embedding vector. What does entry "
        "[i, j] of `a @ b.T` hold?",
        ["The dot product of row i of `a` with row j of `b`",
         "The dot product of row i of `a` with column j of `b`",
         "The product of element [i, j] of `a` and of `b`",
         "The distance between row i of `a` and row j of `b`"], 0,
        "`b.T` has shape (16, 7): its columns are the rows of `b`.",
        "(5, 16) @ (16, 7) gives (5, 7). Entry [i, j] combines row i of `a` with column j of `b.T`, which is "
        "row j of `b`. One matmul therefore scores every pair of vectors: the basis of retrieval and "
        "contrastive losses.",
        topic="matmul-einsum", level=2),
    out("""
import torch
w = torch.zeros(2, 5)        # (batch, time): a weight per step
h = torch.zeros(2, 5, 8)     # (batch, time, features)
print(tuple(torch.einsum('bt,btd->bd', w, h).shape))
""",
        ["(2, 8)", "(2, 5, 8)", "(2, 5)", "(5, 8)"], 0,
        "Which letter appears on the left but not after the arrow?",
        "`b` and `t` are matched between the two inputs. `t` is absent from the output, so the products are "
        "summed over time, leaving (batch, features): a weighted sum of the time steps for each sample. This "
        "is how attention pools a sequence into one vector.",
        topic="matmul-einsum", level=3),
    tf("`torch.einsum('ij,jk->ik', A, B)` and `torch.einsum('ij,ij->ij', A, B)` compute the same thing: the "
       "matrix product of `A` and `B`.", False,
       "In the second string, is any letter shared and then dropped?",
       "'ij,jk->ik' shares `j` and drops it, so it sums over `j`: the matrix product. 'ij,ij->ij' keeps every "
       "letter, so nothing is summed: it is the element-by-element product `A * B`. Summation happens only "
       "for letters missing from the output.",
       topic="matmul-einsum", level=3),
    out("""
import torch
A = torch.zeros(4, 1, 2, 3)
B = torch.zeros(5, 3, 2)
print(tuple((A @ B).shape))
try:
    A.squeeze(1) @ B
except RuntimeError:
    print('error')
""",
        ["(4, 5, 2, 2)\nerror", "(4, 1, 2, 2)\nerror", "(4, 5, 2, 2)", "(5, 4, 2, 2)\nerror"], 0,
        "The last two axes are multiplied; the axes in front follow the broadcasting rule.",
        "Matrix sizes: (2, 3) @ (3, 2) gives (2, 2). Batch axes (4, 1) and (5,) broadcast to (4, 5): every A "
        "is paired with every B. Without the size-1 axis, batch axes (4,) and (5,) clash and it fails. A "
        "stray size-1 batch axis can therefore turn a pair-by-pair product into an all-pairs one, with 5 "
        "times the memory and no error.",
        topic="matmul-einsum", level=4),
    mcq("`W` has shape (B, D, D): one matrix per sample. `x` has shape (B, D): one vector per sample. Which "
        "line computes `W[b] @ x[b]` for every sample, for any B and D?",
        ["`torch.einsum('bij,bj->bi', W, x)`", "`torch.einsum('bij,bi->bj', W, x)`",
         "`(W * x.unsqueeze(-1)).sum(dim=-1)`", "`(W @ x.unsqueeze(1)).squeeze(1)`"], 0,
        "Decide which index of `W` must meet the index of `x`, and which index is left for the output.",
        "The product is output[b, i] = sum over j of W[b, i, j] * x[b, j]. The einsum says exactly that: "
        "`j` is shared and summed, `b` is kept so samples never mix. "
        "'bij,bi->bj' multiplies by each matrix's transpose. The third option scales row i by x[b, i] instead "
        "of matching columns, and the fourth turns the vector into a row, whose sizes do not fit. Plain `W @ x` would "
        "treat `x` as one (B, D) matrix: it fails unless B equals D, and then silently returns (B, D, D).",
        topic="matmul-einsum", level=4),

    # ----------------------------------------------------------------- stack-cat
    out("""
import torch
imgs = [torch.zeros(3, 8, 8) for _ in range(4)]   # 4 images
a = torch.stack(imgs)
b = torch.cat(imgs)
print(tuple(a.shape), tuple(b.shape))
""",
        ["(4, 3, 8, 8) (12, 8, 8)", "(12, 8, 8) (4, 3, 8, 8)",
         "(4, 3, 8, 8) (4, 3, 8, 8)", "(3, 8, 8, 4) (12, 8, 8)"], 0,
        "One of them adds a new axis; the other makes an existing axis longer.",
        "`stack` puts the 4 images side by side along a new first axis: a batch of shape (4, 3, 8, 8). `cat` "
        "joins along the existing axis 0, gluing the channels of all images into (12, 8, 8), which is no "
        "longer a batch of images.",
        analogy="Stacking sheets makes a pile with a new direction, its height. Taping sheets end to end "
                "makes one longer sheet.",
        topic="stack-cat", level=1),
    tf("`torch.cat` never adds an axis: joining two tensors of shape (2, 3) along dim=0 gives shape (4, 3).",
       True,
       "The pieces are glued end to end along a direction they already have.",
       "`cat` lengthens the axis you name and leaves the number of axes alone: 2 + 2 = 4 rows of 3. To get "
       "a new axis, as when building a batch from single samples, use `torch.stack`.",
       topic="stack-cat", level=1),

    out("""
import torch
a = torch.zeros(2, 3)
b = torch.zeros(2, 5)
try:
    torch.cat([a, b], dim=0)
except RuntimeError:
    print('error')
print(tuple(torch.cat([a, b], dim=1).shape))
""",
        ["error\n(2, 8)", "(2, 8)", "error\n(4, 8)", "error\n(2, 15)"], 0,
        "Every axis except the one being joined must already agree.",
        "Joining along dim=0 would put rows of 3 above rows of 5, which is not a grid, so it fails with 'Sizes "
        "of tensors must match except in dimension 0'. Along dim=1 both have 2 rows, and the columns add: (2, 8).",
        diagram="""
 dim=1:  [ a a a | b b b b b ]     2 rows each: fits
         [ a a a | b b b b b ]

 dim=0:  [ a a a ]                 widths 3 and 5: no grid
         [ b b b b b ]
""",
        topic="stack-cat", level=2),
    out("""
import torch
steps = [torch.zeros(4, 8) for _ in range(5)]   # 5 time steps
a = torch.stack(steps)
b = torch.stack(steps, dim=1)
print(tuple(a.shape), tuple(b.shape))
""",
        ["(5, 4, 8) (4, 5, 8)", "(5, 4, 8) (5, 4, 8)", "(20, 8) (4, 40)", "(4, 5, 8) (5, 4, 8)"], 0,
        "`dim` is the position of the NEW axis in the result.",
        "Each step holds a batch of 4 vectors of 8. By default the new axis goes first: (time, batch, "
        "features). `dim=1` inserts it after the batch axis, giving the batch-first layout (4, 5, 8). "
        "Collecting per-step outputs with the wrong `dim` swaps time and batch without any error.",
        topic="stack-cat", level=2),
    out("""
import torch
x = torch.arange(10)
print([len(p) for p in x.split(3)])
print([len(p) for p in x.chunk(3)])
""",
        ["[3, 3, 3, 1]\n[4, 4, 2]", "[3, 3, 3, 1]\n[3, 3, 4]", "[4, 4, 2]\n[3, 3, 3, 1]",
         "[3, 3, 3, 1]\n[4, 3, 3]"], 0,
        "One argument is a piece SIZE, the other a piece COUNT.",
        "`split(3)` cuts pieces of size 3 and leaves a short last piece. `chunk(3)` wants 3 pieces: it uses "
        "size ceil(10 / 3) = 4 and the last piece gets what is left, 2. Neither raises when the length does "
        "not divide evenly, so check the piece sizes before assuming they are equal.",
        diagram="""
 x :  0 1 2 3 4 5 6 7 8 9      (10 elements)
 split(3) : pieces of SIZE 3
 chunk(3) : 3 pieces
""",
        topic="stack-cat", level=3),
    out("""
import torch
ids = torch.tensor([3, 7])            # int64
scores = torch.tensor([0.5, 0.25])    # float32
row = torch.cat([ids, scores])
print(row.dtype, row.tolist())
""",
        ["torch.float32 [3.0, 7.0, 0.5, 0.25]", "torch.int64 [3, 7, 0, 0]",
         "torch.float64 [3.0, 7.0, 0.5, 0.25]", "RuntimeError"], 0,
        "A tensor has ONE dtype. Which of the two can hold all four values?",
        "`cat` promotes to the dtype that can hold both inputs, `float32`, so the IDs come back as floats. "
        "Using them as indices later needs `.long()`, and large IDs lose precision in float32. Keep integer "
        "IDs and float features in separate tensors.",
        topic="stack-cat", level=3),
    mcq("An evaluation loop collects one prediction tensor per batch. The batches have 32, 32 and 7 rows, "
        "each with 10 columns. Which call joins them into one (71, 10) tensor?",
        ["`torch.cat(preds, dim=0)`", "`torch.stack(preds, dim=0)`",
         "`torch.cat(preds, dim=1)`", "`torch.stack(preds, dim=1)`"], 0,
        "Should the result have a new axis? Do all the pieces have the same shape?",
        "`cat` along dim 0 only needs the other axis to match (10 columns), so 32 + 32 + 7 = 71 rows. `stack` "
        "needs identical shapes and fails with 'stack expects each tensor to be equal size' because of the "
        "short last batch; with equal batches it would give (3, 32, 10), which is not wanted either.",
        topic="stack-cat", level=3),
    out("""
import torch
x = torch.arange(6)
a, b = x.split(3)
a += 10                      # x is a plain tensor
h = torch.ones(4, requires_grad=True) * 2
p, q = h.split(2)
try:
    p += 1                   # h is in the autograd graph
except RuntimeError:
    print('error')
print(x.tolist())
""",
        ["error\n[10, 11, 12, 3, 4, 5]", "error\n[0, 1, 2, 3, 4, 5]",
         "[10, 11, 12, 3, 4, 5]", "[0, 1, 2, 3, 4, 5]"], 0,
        "A piece from `split` is a view of the original. What does that mean for each `+=`?",
        "The pieces from `split` are views, so `a += 10` changes the first half of `x`. For a tensor in the "
        "graph, autograd refuses an in-place edit of a piece from a function that returns several views "
        "(`split`, `chunk`, `unbind`), and it does so at the `+=` line, not at `backward()`. Write "
        "`p = p + 1` there. `torch.cat` copies its inputs, so a concatenated result is always safe to edit.",
        topic="stack-cat", level=4),
    out("""
import torch
x = torch.arange(5)
parts = x.chunk(4)          # one piece for each of 4 workers?
print(len(parts), [p.tolist() for p in parts])
""",
        ["3 [[0, 1], [2, 3], [4]]", "4 [[0, 1], [2], [3], [4]]", "4 [[0], [1], [2], [3, 4]]", "RuntimeError"], 0,
        "chunk fixes the piece size first: ceil(5 / 4).",
        "`chunk(4)` picks the size ceil(5 / 4) = 2 and cuts until the data runs out, which gives 3 pieces, "
        "not 4. Code such as `a, b, c, d = x.chunk(4)`, or one piece per worker, breaks on small inputs. "
        "`torch.tensor_split(x, 4)` always returns exactly 4 pieces.",
        topic="stack-cat", level=4),

    # ---------------------------------------------------------- inplace-autograd
    out("""
import torch
x = torch.tensor([1, 2])
y = x.add(1)
x.mul_(10)
print(x.tolist(), y.tolist())
""",
        ["[10, 20] [2, 3]", "[10, 20] [20, 30]", "[1, 2] [2, 3]", "[20, 30] [2, 3]"], 0,
        "A trailing underscore means the tensor itself is overwritten.",
        "`x.add(1)` returns a new tensor and leaves `x` alone. `x.mul_(10)` overwrites x's own memory. `y` was "
        "computed before that and has its own memory, so it stays [2, 3].",
        topic="inplace-autograd", level=1),
    mcq("Why can an in-place operation break gradient calculation in PyTorch?",
        ["It overwrites values that backward will still need",
         "It moves the tensor onto a different device first",
         "It changes the tensor's dtype to an integer type",
         "It turns off requires_grad for all other tensors"], 0,
        "Gradients are computed after the forward pass, from values saved during it.",
        "To compute gradients, `backward()` reuses some tensors from the forward pass. An in-place operation "
        "destroys the old values in that memory. PyTorch notices and raises an error instead of returning "
        "wrong gradients.",
        analogy="An accountant totals a ledger, then someone rubs out an entry. The total can no longer "
                "be traced back to its figures.",
        topic="inplace-autograd", level=1),
    tf("`y = x.detach()` gives `y` its own copy of the data, so writing into `y` can never change `x`.", False,
       "What does detach promise: a cut from the graph, or new memory?",
       "`detach()` returns a tensor that is cut out of the autograd graph but still shares x's memory: "
       "`y.zero_()` zeroes `x` too. For an independent copy use `x.detach().clone()`.",
       topic="inplace-autograd", level=2),
    fill("A training step overwrites, in place, a tensor that autograd had saved. The RuntimeError does not "
         "appear at that line; it appears later, when you call `loss.____()`.", "backward",
         "When are the saved values actually read?",
         "The in-place line runs without complaint. The check happens when gradients are computed, so the "
         "traceback points at `loss.backward()`. Look upstream of it for `+=`, a method ending in `_`, or an "
         "indexed assignment.",
         topic="inplace-autograd", level=2),
    mcq("What does `nn.ReLU(inplace=True)` do differently from `nn.ReLU()`?",
        ["It writes its result over the input tensor", "It updates the layer's weights by itself",
         "It skips the gradient for all negative inputs", "It applies ReLU only while the model trains"], 0,
        "ReLU has no weights; the option is about memory.",
        "With `inplace=True` the output replaces the input in memory, saving one activation-sized tensor. The "
        "values are the same. It is safe only if nothing else needs the input's old values: not, for "
        "example, when the same tensor also feeds a skip connection.",
        topic="inplace-autograd", level=2),
    mcq("A colleague replaces `h = h + x` with `h += x` in every block of a network 'to save memory'. What "
        "is the trade?",
        ["A little less memory, but backward fails if the old `h` was saved",
         "Much faster training, at the price of slightly noisier gradients",
         "Less memory and no risk, since `+=` and `+` build the same graph",
         "The same memory, but the weights are then updated twice per step"], 0,
        "What does `+=` do to the memory that the previous layer's output lives in?",
        "`h += x` reuses h's memory, saving one tensor per block. But if an earlier operation needs the old "
        "`h` for its gradient (a sigmoid or tanh output, for example), `backward()` raises. Out-of-place code "
        "is the default; in-place is an optimisation to add only where memory is the measured bottleneck.",
        topic="inplace-autograd", level=3),
    out("""
import torch
w = torch.tensor(3.0, requires_grad=True)
buf = torch.zeros(2)
buf[0] = w * 2
buf[1] = w * w
buf.sum().backward()
print(w.grad.item(), buf.requires_grad)
""",
        ["8.0 True", "8.0 False", "2.0 True", "RuntimeError"], 0,
        "The sum is 2w + w*w. What is its slope at w = 3?",
        "Writing a tracked value into a plain tensor is allowed and recorded: `buf` joins the graph (its "
        "requires_grad becomes True) and gradients flow through the indexed assignment. The derivative of "
        "2w + w^2 at w = 3 is 2 + 6 = 8. The error case is different: overwriting a tensor whose OLD values "
        "a backward step needs.",
        topic="inplace-autograd", level=3),
    tf("`x.clone()` copies the data but stays in the autograd graph, so gradients still flow back through "
       "the clone to `x`.", True,
       "Compare with detach, which is the opposite on both counts.",
       "`clone` means new memory, same graph. `detach` means same memory, no graph. So `clone()` protects a "
       "tensor from a later in-place edit without cutting gradients, and `x.detach().clone()` gives a fully "
       "independent snapshot.",
       analogy="A clone is a photocopy that still carries the original's file reference; a detached "
               "tensor is the original sheet with the reference torn off.",
       topic="inplace-autograd", level=3),
    out("""
import torch
x = torch.tensor([1.0, 2.0], requires_grad=True)
y = x * 2
y.add_(1)
y.sum().backward()
print(x.grad.tolist())
""",
        ["[2.0, 2.0]", "RuntimeError", "[3.0, 3.0]", "[1.0, 1.0]"], 0,
        "Which values does the gradient of `x * 2` need: its input, its output, or neither?",
        "The derivative of `x * 2` is the constant 2. Autograd did not save `y` for it, so overwriting `y` is "
        "harmless and the gradient is [2.0, 2.0]. With `y = x.exp()` or `torch.sigmoid(x)` the same `add_` "
        "fails, because those derivatives are computed from the output that was overwritten. In-place is "
        "unsafe exactly when some operation saved that tensor.",
        question="Does the in-place add break backward? What does this print?",
        diagram="""
 x --( * 2 )--> y --( add_ 1 )--> y --( sum )--> loss
                ^ overwritten here
""",
        topic="inplace-autograd", level=4),
    mcq("`backward()` fails with: '...has been modified by an inplace operation: [torch.FloatTensor [64, 128]], "
        "which is output 0 of SigmoidBackward0, is at version 1; expected version 0'. What does it tell you?",
        ["A sigmoid output of shape (64, 128) was overwritten once after it was computed",
         "A sigmoid layer received a (64, 128) input in a newer format than it expected",
         "A sigmoid output of shape (64, 128) was used twice in the same forward pass",
         "A sigmoid's weights of shape (64, 128) were updated before the gradient ran"], 0,
        "Each in-place change raises a tensor's version counter by one.",
        "Every tensor carries a version counter that in-place operations increase. Sigmoid saved its output "
        "at version 0 for its gradient; at backward time the tensor is at version 1, so one in-place edit "
        "happened in between. Search for `+=`, underscore methods or indexed writes on that (64, 128) "
        "activation and make them out-of-place.",
        topic="inplace-autograd", level=4),

    # -------------------------------------------------------------- numpy-device

    tf("If one tensor is on the CPU and the other is on a GPU, PyTorch moves the CPU tensor across "
       "automatically when you add them.", False,
       "A device is a separate memory; moving data between devices costs time.",
       "PyTorch never moves data between devices by itself: the addition raises 'Expected all tensors to be "
       "on the same device'. Move the data explicitly, as in `x = x.to(device)`, usually once per batch.",
       analogy="Two kitchens in different buildings: a cook cannot mix ingredients that are sitting in "
               "the other kitchen until someone carries them over.",
       topic="numpy-device", level=1),
    mcq("PyTorch reports that a tensor's device is `cuda:0`. What does that mean?",
        ["Its numbers are stored in the first GPU's memory",
         "Its gradient is taken with respect to input 0",
         "Its dtype is a number type only GPUs can read",
         "Its numbers are saved on the machine's disk"], 0,
        "A device is a place where the numbers live and where the maths on them runs.",
        "Every tensor lives on one device: main memory (`cpu`) or the memory of a graphics card (`cuda:0` is "
        "the first one). Operations run where the data is, which is why model and data must be on the same device.",
        diagram="""
 +-------------+        +--------------+
 |    cpu      |        |   cuda:0     |
 | main memory |        | GPU 0 memory |
 +-------------+        +--------------+
""",
        topic="numpy-device", level=1),
    out("""
import numpy as np
import torch
a = np.array([1, 2, 3])
shared = torch.from_numpy(a)
copied = torch.tensor(a)
a[0] = 99
print(shared[0].item(), copied[0].item())
""",
        ["99 1", "1 1", "99 99", "1 99"], 0,
        "One of the two calls copies the data.",
        "`torch.from_numpy` wraps the array's own memory, so the later write to `a` shows through. "
        "`torch.tensor` copies. A common bug: an augmentation edits the NumPy image in place after the tensor "
        "was made, and the 'saved' tensor changes with it.",
        topic="numpy-device", level=2),
    out("""
import torch
i = torch.tensor([1, 2])                    # int64
f = torch.tensor([0.5, 0.5])                # float32
d = torch.tensor([0.5, 0.5], dtype=torch.float64)
print((i + f).dtype, (f + d).dtype)
""",
        ["torch.float32 torch.float64", "torch.int64 torch.float32",
         "torch.float32 torch.float32", "torch.float64 torch.float64"], 0,
        "The result takes the dtype that can hold both operands.",
        "Mixing int with float gives float; mixing two float sizes gives the larger. One stray float64 "
        "tensor, typically from NumPy, therefore turns everything computed from it into float64: twice the "
        "memory, and a dtype error at the first float32 layer.",
        topic="numpy-device", level=2),

    mcq("On a machine with a GPU, this code fails at the last line with a device error. Why?",
        ["`x.to(...)` returns a moved copy that was never assigned",
         "`model.to(...)` returns a moved copy that was never assigned",
         "`x` has to be moved after the model is called, not before",
         "`x` needs `requires_grad=True` before it can be moved"], 0,
        "Compare what `.to` does when called on a tensor and when called on a module.",
        "`tensor.to(device)` returns a new tensor and leaves `x` on the CPU: write `x = x.to(device)`. "
        "`model.to(device)` is different: a module moves its own parameters in place, so that line was fine.",
        code="""
x = torch.zeros(4)          # on the CPU
model = nn.Linear(4, 2)
x.to("cuda")
model.to("cuda")
y = model(x)                # fails here
""",
        lang="text",
        analogy="Like `s.upper()` on a Python string: it returns a new string and leaves `s` as it was "
                "unless you assign the result.",
        topic="numpy-device", level=3),
    mcq("Why do deep-learning frameworks store weights as float32 by default, not float64?",
        ["Half the memory and faster maths, with enough precision for training",
         "float64 cannot represent the small gradients that training produces",
         "float32 is exact for decimals such as 0.1, while float64 rounds them",
         "GPUs are unable to compute with float64 values, only with float32"], 0,
        "Training already tolerates noise from random batches.",
        "float32 uses 4 bytes per number, so a model and its activations need half the memory, and GPUs "
        "compute with it faster. About 7 significant digits is plenty, because the noise from "
        "mini-batches is far larger than the rounding error. GPUs can do float64; it is just slower.",
        analogy="A tailor measures cloth to the millimetre, not the micrometre: finer marks cost more and "
                "change nothing in the finished shirt.",
        topic="numpy-device", level=3),

    mcq("`pred` is on the GPU and is part of the autograd graph. Which chain turns it into a NumPy array "
        "for plotting?",
        ["`pred.detach().cpu().numpy()`", "`pred.numpy().detach().cpu()`",
         "`pred.cpu().numpy().detach()`", "`pred.detach().numpy().cpu()`"], 0,
        "NumPy knows nothing about graphs or GPUs, so both must be dealt with first.",
        "`numpy()` refuses a tensor that requires grad ('Can't call numpy() on Tensor that requires grad') "
        "and a tensor that is not on the CPU. So: `detach()` to leave the graph, `cpu()` to copy into main "
        "memory, then `numpy()`.",
        topic="numpy-device", level=3),
    out("""
import numpy as np
import torch
a = np.zeros(2)                               # float64
t1 = torch.as_tensor(a)
t2 = torch.as_tensor(a, dtype=torch.float32)
a[0] = 5
print(t1[0].item(), t2[0].item())
""",
        ["5.0 0.0", "5.0 5.0", "0.0 0.0", "0.0 5.0"], 0,
        "Can 8-byte numbers and 4-byte numbers be the same bytes in memory?",
        "`as_tensor` shares memory only when nothing has to change. `t1` keeps float64 and shares, so it sees "
        "the 5. `t2` needs float32, which cannot be another reading of float64 bytes, so it is a copy made "
        "before the write. The same holds for `.float()`, `.to(dtype)` and `.to(device)`: any real "
        "conversion breaks the sharing, and code that relied on the link silently stops updating.",
        topic="numpy-device", level=4),
    mcq("This model's `forward` works on the CPU. After `model.to('cuda')`, with `x` on the GPU, it fails with "
        "a device error. What is the cause, and the usual fix?",
        ["`start` is created on the CPU; build it with `device=x.device`",
         "`x[:, 0]` moves its result to the CPU; add `.cuda()` after it",
         "`model.to` skipped this class; call `self.to('cuda')` inside",
         "`start` has the wrong dtype; build it with `dtype=x.dtype`"], 0,
        "Where does a freshly created tensor live unless told otherwise?",
        "`torch.zeros(...)` creates its tensor on the CPU whatever device the model is on; `model.to` moves "
        "only parameters and registered buffers. Create helpers from the input: `torch.zeros(..., "
        "device=x.device)`, `x.new_zeros(...)` or `torch.zeros_like(...)`. Hard-coding `.cuda()` would break "
        "CPU runs.",
        code="""
class Net(nn.Module):
    def forward(self, x):                 # x: (B, T, D)
        start = torch.zeros(x.size(0), x.size(2))
        return x[:, 0] + start
""",
        lang="text",
        topic="numpy-device", level=4),
]
