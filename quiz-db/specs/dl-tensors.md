# Tensors & Shapes in PyTorch: coverage spec

**Ladder:** Stage 2 · Deep Learning Fundamentals › Architectures in Depth   ·   **Prerequisites:** np-arrays and np-operations (shape, broadcasting, axis and views in NumPy), dl-neuron (a layer as a matrix product), dl-training (what autograd and `backward()` do)
**Why it matters for AI/ML:** Every model is a chain of tensor operations, and most bugs in deep-learning code are shape, dtype or device bugs rather than maths bugs. Reading a shape error, knowing which operations share memory, and knowing where a silent broadcast can go wrong is what lets a beginner debug a CNN, an RNN or a transformer without guessing.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `creating` | Creating tensors and dtypes | what a tensor is; `zeros`/`ones`/`tensor`; int64 and float32 defaults | labels must be int64; `full` | uint8 wrap-around on pixels; only float tensors can require gradients | float32 is exact for integers only up to 2**24 |
| 2 | `shapes` | Shape, dim and reading a shape error | a 0-d tensor and `.item()`; (N, C, H, W); (batch, tokens, features) | `unsqueeze`; (5, 1) against (5,) in a loss; reading a broadcasting error message | `squeeze()` on a batch of one; a hard-coded batch size in `view`; a channels-last batch at a conv layer | `view(-1, k)` that silently changes the batch size; cross-entropy with a time axis |
| 3 | `reshape-view` | reshape, view, permute and contiguity | a view regroups without copying; `flatten(1)` | a view shares memory; reading a `permute` | `view` fails after a transpose; reshape is not transpose; what `contiguous()` does | `contiguous()` and reshape as view or copy; strides after a transpose |
| 4 | `indexing` | Indexing, slicing and boolean masks | first token of every row; `x[0]` of an image batch | a padding mask and counting; integer index vs slice of length 1 | paired row/column indices; `masked_fill` before softmax; a mask returns 1-D; an embedding lookup | `gather` for the last real item of a padded batch |
| 5 | `broadcasting` | Broadcasting rules | a bias reused for every row; adding positions to tokens; shapes need not be equal | adding a size-1 axis for per-sample weights; per-channel scaling; a per-time-step vector | a vector lining up with the wrong axis when sizes are equal; `expand` vs `repeat` | the gradient of a broadcast value is a sum; in-place write to an expanded tensor |
| 6 | `reductions` | Reductions and the `dim` argument | `sum(dim=1)` on a table; the shape after `mean(dim=0)`; `dim` is the axis that disappears | `argmax(dim=1)` as the prediction; `mean` on a boolean tensor; which `dim` gives row totals | dividing by a sum without `keepdim`; masked mean over padding | PyTorch `std` divides by n - 1; `sum` vs `mean` loss and the size of the gradient |
| 7 | `matmul-einsum` | matmul, batched products and einsum | matrix times vector; the inner sizes must match; order matters | a 3-D batch times one matrix; einsum letters that are summed; `a @ b.T` as all-pairs dot products | a weighted sum over time in einsum; matrix product vs element-wise product in einsum | broadcast batch axes in `@`; one matrix per sample |
| 8 | `stack-cat` | Stacking, concatenating and splitting | `stack` makes a batch, `cat` lengthens an axis; lengths add | `cat` along features; sizes must match on the other axes; the `dim` of `stack` | `split` size vs `chunk` count; dtype promotion in `cat`; `cat` for a short last batch | `split` gives views, which autograd will not let you edit in place, and `cat` copies; `chunk` may return fewer pieces |
| 9 | `inplace-autograd` | In-place operations and autograd | the trailing underscore; why autograd cares | `detach` shares memory; the error surfaces at `backward()`; `ReLU(inplace=True)` | the memory vs safety trade; indexed writes that are tracked; `clone` keeps the graph | when an in-place edit is harmless; reading the version-counter error |
| 10 | `numpy-device` | Moving between NumPy, devices and dtypes | devices are never mixed automatically; what `cuda:0` means | `from_numpy` shares, `torch.tensor` copies; dtype promotion | `x.to(device)` is not in place; why float32 is the default; `detach().cpu().numpy()` | `as_tensor` with a dtype change copies; tensors created inside `forward` land on the CPU |

(Each cell says what is tested at that level, or "—" if that level doesn't apply.)

## Must-know facts
- A tensor is an n-dimensional grid of numbers of one dtype. Whole numbers give `int64`; a decimal point gives `float32`, which is also what `zeros`, `ones` and layers use.
- Class-index targets for a classification loss are `int64`. Only floating-point tensors can require gradients.
- `float32` holds integers exactly only up to 2**24 (16,777,216). `uint8` wraps around past 255.
- `x.shape` lists the size per axis; a single number has shape `()`. Image batches are (N, C, H, W); text batches are (batch, tokens, features).
- `unsqueeze(i)` adds a size-1 axis at `i`; `squeeze()` with no argument removes every size-1 axis, including a batch of one.
- `view`/`reshape` keep the row-by-row reading order and regroup; `permute`/`transpose` move axes. Using the first to do the second scrambles data without an error.
- A view shares memory. After `permute` a tensor is not contiguous: `view` fails, `reshape` copies, `contiguous()` copies explicitly.
- An integer index removes its axis, a slice keeps it, and a boolean mask returns a 1-D tensor of the selected elements.
- Broadcasting: line shapes up from the right; each pair of sizes must be equal or one must be 1. The result takes the larger size.
- A broadcast that "works" can still be wrong when two axes have the same size. A vector lines up with the last axis unless you add size-1 axes.
- `dim=k` in a reduction is the axis that disappears. `keepdim=True` leaves it with size 1 so the result broadcasts back.
- `mean` needs a float tensor. `argmax()` without `dim` returns a position in the flattened tensor.
- (n, m) @ (m, p) gives (n, p). With more axes, the leading ones are a batch and follow the broadcasting rule.
- In `einsum`, a letter missing from the output is summed over; letters kept are not.
- `cat` joins along an existing axis; `stack` adds a new one and needs identical shapes. Both copy; `split` and `chunk` return views.
- In-place operations (`+=`, trailing underscore, indexed assignment) overwrite memory. If autograd saved that tensor, `backward()` raises.
- `detach()` shares memory and leaves the graph; `clone()` copies and stays in the graph.
- `torch.from_numpy` shares memory with the array; `torch.tensor` copies. A dtype or device conversion always copies.
- Mixed dtypes promote to the wider one. On integers `/` gives floats and `//` rounds down.
- A tensor lives on one device; operands must share it. `tensor.to(device)` returns a new tensor; `module.to(device)` moves in place.

## Common traps (each one must have at least one question)
- Adding 10 to a `uint8` pixel of 250 -> it wraps to 4; there is no error.
- Storing a large ID in a `float32` tensor -> above 2**24 neighbouring integers become the same value.
- Float labels passed to cross-entropy -> "expected scalar type Long but found Float".
- `squeeze()` on a batch of one -> the batch axis disappears too.
- `x.view(32, 784)` with a hard-coded batch size -> fails on the smaller last batch.
- `view(-1, k)` with the wrong `k` -> no error if the total divides; the batch size silently changes.
- Feeding a channels-last batch to a conv layer and "fixing" it with `view` -> right shape, scrambled pixels; `permute` is needed.
- `reshape` to swap axes -> same shape as `transpose`, different numbers.
- `view` after `transpose` or `permute` -> RuntimeError; `reshape` works but copies.
- Writing through a `reshape` result -> reaches the original only when no copy was made.
- "A mask keeps the shape" -> `x[mask]` is 1-D.
- `h[:, -1]` on a padded batch -> reads padding for short sequences.
- Zeroing attention weights after softmax -> the row no longer sums to 1; fill scores with -inf before it.
- A per-sample vector multiplied into (batch, time, features) when batch size equals feature size -> it scales features, silently.
- In-place write to an `expand`ed tensor -> RuntimeError, because the rows are one memory.
- `x / x.sum(dim=1)` -> divides along the wrong axis on a square tensor; needs `keepdim=True`.
- `(pred == y).mean()` -> RuntimeError on a boolean tensor; use `.float()`.
- Mean over a padded sequence -> padding pulls the average down; divide by the count of real tokens.
- Porting `std` from NumPy -> PyTorch divides by n - 1 by default.
- Switching a loss from `mean` to `sum` -> gradients grow by the batch size.
- A stray size-1 batch axis in `@` -> an all-pairs product instead of a pair-by-pair one.
- `stack` on batches of unequal size -> "stack expects each tensor to be equal size"; use `cat`.
- `chunk(k)` -> can return fewer than `k` pieces.
- `cat` of integer IDs with float scores -> everything becomes float.
- `y = x.detach()` then editing `y` -> `x` changes as well.
- The in-place error -> appears at `backward()`, not at the line that did the overwrite.
- `x.to("cuda")` without assignment -> `x` stays on the CPU.
- `torch.zeros(...)` inside `forward` -> created on the CPU even when the module is on a GPU.
- `torch.from_numpy(a)` then changing `a` -> the tensor changes too.
- `.numpy()` on a GPU tensor in the graph -> needs `detach().cpu()` first.

## Interview angle
- **"What is the difference between `view`, `reshape` and `permute`?"** `view` and `reshape` regroup the same numbers in the same order; `view` never copies and needs contiguous memory, `reshape` copies when it must. `permute` moves axes, which changes the order the numbers are read in. Swapping axes with `reshape` gives the right shape and wrong data.
- **"Explain broadcasting and one bug it causes."** Shapes are compared from the right; sizes must match or be 1, and size-1 axes are reused. The classic bug is a (N, 1) tensor against a (N,) tensor producing (N, N), or a per-sample vector lining up with the feature axis because the two sizes happen to be equal.
- **"Why did my in-place operation break `backward()`?"** Autograd saves some forward values to compute gradients. An in-place operation bumps the tensor's version counter; at backward time the saved version no longer matches and PyTorch raises. Replace the edit with an out-of-place one or `clone()` first.
- **"How do you debug a shape error?"** Read the two shapes in the message, compare with the expected (batch, ..., features) layout, print shapes just before the failing line, and never hard-code the batch size: use `x.size(0)` or `flatten(1)`.
- **"`from_numpy` vs `torch.tensor`?"** `from_numpy` shares memory and keeps the dtype (often float64); `torch.tensor` copies. Convert to float32 once at load time, and remember that any dtype or device conversion breaks the sharing.

## Source material
To be added.
