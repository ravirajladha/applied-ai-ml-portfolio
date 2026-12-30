# Network Design: coverage spec

**Ladder:** Stage 2 · Deep Learning Fundamentals › Architectures in Depth   ·   **Prerequisites:** dl-neuron (layers, counting the parameters of `nn.Linear`, output layer per task), dl-training (BatchNorm and LayerNorm, vanishing gradients, the training loop), dl-tensors (shapes and broadcasting)
**Why it matters for AI/ML:** Every model you will read or build is the same few design choices put together: how deep and how wide, where the skip connections go, where the normalisation sits, how categories enter and how answers leave. Knowing what each choice buys and what it costs in parameters, compute and memory lets you read a new architecture in minutes, estimate whether it fits your GPU before training, and find the layer where a design breaks.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `depth-width` | Depth vs width | what depth and width are; hidden-to-hidden weights on tiny numbers; depth builds features in steps | pricing a wide and a deep MLP; making layers k times wider multiplies those weights by k squared; cost of one extra layer | doubling depth vs doubling width in numbers; why depth suits hierarchical patterns | equal parameters, different activation memory and latency |
| 2 | `residual` | The degradation problem and residual connections | `y = x + F(x)`: the layers learn only the change; adding on easy numbers | higher training error is not overfitting; extra layers could copy their input; the identity mapping | where the ReLU sits decides whether the copy is exact; why "do nothing" is easy for a residual block | zero-initialised branches make a deep stack start as an identity; what is observed when a block is deleted from a trained network |
| 3 | `skip-paths` | Skip connections, gradient flow and shape matching | the slope-1 path; concatenation adds feature counts | a mismatched addition raises an error; projection shortcut; concatenation changes the width | gradient with and without the skip in numbers; silent broadcasting in a skip; what U-Net's long skips carry | why a projection on every shortcut defeats the purpose |
| 4 | `norm-placement` | Where normalisation sits in a block | what post-norm normalises; naming pre-norm | the pre-norm shortcut is untouched; the final norm after a pre-norm stack; placement does not change the size | zeroed branch: pre-norm is an identity, post-norm is not; a bias before BatchNorm is cancelled | normalising the shortcut removes the clean path |
| 5 | `bottleneck` | Bottlenecks and parameter efficiency | what a bottleneck is; squeeze-and-expand arithmetic on tiny numbers | `d * d` vs `2 * d * r`; the break-even width; the information limit | convolutional bottleneck arithmetic; why the 3x3 layer sits on the narrow part | a linear bottleneck is a low-rank matrix; the design argument that a non-linearity in a narrow space loses information |
| 6 | `inductive-bias` | Inductive bias across network families | an MLP assumes no structure; a table suits an MLP; what a recurrent network is | weight sharing makes a convolution independent of image size; graphs for molecules; averaging loses order | an RNN's parameters do not depend on length; shuffled pixels; the recency bias of an RNN in numbers; a wrong bias is a handicap (a convolution over table columns) | choosing a family for a small image dataset trained from scratch |
| 7 | `embeddings` | Embeddings for categorical and ID inputs | an embedding is a learned lookup table; its size; output shape | an index outside the table; the unknown row; close IDs are not close vectors; choosing a dimension | lookup equals one-hot times the table; `padding_idx` and gradients; serving unseen IDs | an unknown row that was never trained |
| 8 | `heads` | Output heads and multi-task design | trunk and heads; the trunk runs once | head output shapes; parameters saved by sharing; the weighted sum of losses | a large loss dominates; the trunk receives the sum of the heads' gradients; a head that does not match its loss | negative transfer and sharing fewer layers; a target's unit changes the loss scale by its square |
| 9 | `cost-arith` | Capacity, compute and memory arithmetic | parameters times bytes; activation bytes for one layer; what FLOPs count | multiply-adds of a linear layer; batch size scales activations, not weights | activations vs weights for a convolution; training keeps every layer's output, in numbers | few parameters but high compute; fixing an out-of-memory design |
| 10 | `reading-debug` | Reading and debugging an architecture | printing shapes through a model; the first step on a shape error | finding the layer that breaks; reading the error message; no error is not proof | a reshape that changes the batch size; what `print(model)` hides | finding a layer that `forward` never uses; which faults still pass the overfit-one-batch check |

(Each cell says what is tested at that level, or "—" if that level doesn't apply.)

## Must-know facts
- Depth is the number of layers, width the number of units in a layer. Depth lets later layers reuse features built by earlier ones.
- Two hidden layers of width `w` are joined by `w * w` weights: doubling width multiplies them by 4, adding a layer adds `w * w`.
- Equal parameter counts do not mean equal memory or speed: a deeper, narrower network keeps more activations and runs more steps in sequence.
- The degradation problem: a deeper plain network can have a higher training error. That is an optimisation failure, not overfitting.
- A residual block computes `y = x + F(x)`. With `F = 0` it is the identity, so "do nothing" is the easy default.
- The slope of `y = x + F(x)` is `1 + F'(x)`: the 1 gives the gradient a direct path through every block.
- Addition needs equal shapes. When a block changes the feature count, the shortcut gets a projection; an identity shortcut is used everywhere else.
- A concatenation skip keeps both inputs side by side, so the feature count is the sum.
- Post-norm is `norm(x + F(x))`; pre-norm is `x + F(norm(x))`. Pre-norm keeps the shortcut clean and needs one final norm after the last block.
- A bias directly before BatchNorm is cancelled by the mean subtraction.
- A bottleneck of width `r` between layers of width `d` costs `2 * d * r` weights instead of `d * d`, and can pass only `r` independent numbers.
- In a convolutional bottleneck the 3x3 layer runs on the squeezed channels because it costs 9 times a 1x1 layer per channel pair.
- MLP: no structural assumption. CNN: locality and the same pattern anywhere. RNN: order, with a memory that favours recent steps. Transformer: few assumptions, so more data when trained from scratch. Graph network: nodes and edges, numbering does not matter.
- A matching inductive bias replaces data; a wrong one is a handicap.
- An embedding is a trainable lookup table of `n * d` numbers, equal to a one-hot vector times a matrix. A row is trained only when it is looked up.
- Unseen categories need a planned row (a trained "unknown" row or hashing); an index outside the table raises an error.
- A multi-task model has one trunk and one head per task; its loss is a weighted sum, and the trunk receives the sum of all heads' gradients.
- Weight memory = parameters x bytes per number. Activation memory = batch x output size x bytes, kept for every layer during training.
- A layer that reuses its weights at many positions has few parameters but high compute and large activations.
- Print shapes layer by layer to find where a design breaks, and overfit one batch before any long run.

## Common traps (each one must have at least one question)
- "Twice as wide costs twice as much" -> the hidden-to-hidden weights grow 4 times.
- "Same parameter count, same cost" -> depth changes activation memory and latency; weight sharing changes compute.
- "The deeper network is worse, so it overfits" -> its training error is higher too; it is an optimisation problem.
- "A residual block with a ReLU after the addition is an identity when F is zero" -> negatives on the shortcut are clipped.
- "A mismatched skip always raises an error" -> a dimension of size 1 is broadcast silently.
- "Put a projection on every shortcut to be safe" -> the gradient's direct path becomes a product of matrices again.
- "Concatenation keeps the width" -> the feature counts add.
- "Pre-norm and post-norm are the same block" -> with a zero branch, pre-norm returns `x` and post-norm returns `norm(x)`.
- Normalising the shortcut in a pre-norm block -> the clean identity path is gone.
- Keeping a bias in a layer directly before BatchNorm -> it is cancelled and wasted.
- "The narrower the bottleneck the better" -> the rank, and the information that crosses, is limited to its width.
- "The family with the fewest assumptions is the safest" -> on small data it must learn structure it could have been given.
- Running a convolution over table columns -> neighbouring columns mean nothing.
- Feeding an ID as a number, or expecting close IDs to have close vectors -> rows are independent.
- Numbering categories as they arrive -> an unseen category indexes outside the table.
- An "unknown" row that no training example used -> it is untrained noise at serving time.
- Adding raw task losses -> the task with the largest numbers trains the trunk alone.
- Changing a regression target's unit -> the squared-error loss changes by the square of the factor.
- One output with `CrossEntropyLoss` for a yes/no task -> the loss sees a single class.
- "Few parameters, so it fits in memory" -> feature maps, not weights, fill the GPU.
- `x.view(-1, k)` with the wrong `k` -> the batch size changes without an error.
- "It runs, so it is wired correctly" -> an unused layer or a broadcast skip runs without complaint.
- "It overfits one batch, so it generalises" -> the check proves the plumbing only; even wrongly paired labels can be memorised.

## Interview angle
- **"Why do very deep networks need residual connections?"** A deeper plain network should be at least as good, since extra layers could copy their input, but in practice its training error rises: the optimiser cannot find that solution. `y = x + F(x)` makes the copy the default (F = 0) and gives the gradient a path with slope 1 through every block.
- **"Pre-norm or post-norm?"** Post-norm normalises after the addition, so the main path is rescaled in every block. Pre-norm normalises only the branch input, leaving the shortcut a clean identity, which trains more stably at depth; it needs one final norm before the head.
- **"How would you make this layer cheaper?"** Squeeze, work, expand: a bottleneck of width `r` costs `2 * d * r` instead of `d * d`, and in a CNN the 3x3 layer runs on the squeezed channels. The limit is that only `r` independent numbers cross it.
- **"Which architecture for this data?"** Match the inductive bias to the structure: grids to CNNs, ordered sequences to RNNs or transformers, tables to MLPs or trees, graphs to graph networks. With little data, a strong matching bias beats a flexible model.
- **"Will this model fit on the GPU?"** Weights are parameters times bytes. Training also keeps every layer's activations, batch x output size x bytes per layer, and that usually dominates; reduce batch size or resolution, or downsample earlier.

## Source material
To be added.
