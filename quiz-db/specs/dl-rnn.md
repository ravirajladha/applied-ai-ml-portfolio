# Sequence Models: RNN, LSTM, GRU: coverage spec

**Ladder:** Stage 2 · Deep Learning Fundamentals › Architectures in Depth   ·   **Prerequisites:** dl-neuron (weighted sum, tanh, sigmoid), dl-loss-gd and dl-training (backpropagation, exploding and vanishing gradients in general, clipping), dl-tensors (shapes)
**Why it matters for AI/ML:** Text, speech, sensor readings and prices are sequences: the order of the items carries the meaning. Recurrent networks are the first models built for that, and the ideas they introduce (a state carried through time, weights shared across steps, gates, teacher forcing, padding and masking) are all reused by transformers. They are still the practical choice for streaming and on-device work, and "why do LSTMs help with vanishing gradients?" is a standard interview question.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `sequences` | Sequences and why order matters | what sequence data is; what a bag of words keeps and loses | a running summary ends differently for different orders; why a fixed-size MLP does not fit; token ids to a (batch, time, features) tensor | a fixed window misses a long-range dependency | — |
| 2 | `recurrence` | The recurrence and shared weights | `h_t` from `h_{t-1}` and `x_t`; a recurrence run by hand; the same weights at every step | the number entering tanh; the parameter count from the formula; time grows with length though weights do not | why sharing generalises across positions; state leaking between unrelated sequences; where the weights of a small language model sit | a cell created inside the loop is never trained |
| 3 | `shapes` | Shapes in nn.RNN and nn.LSTM | `batch_first=True` input shape; the output has one vector of size H per step | output vs final hidden state; the default (time, batch, features) layout; the LSTM's `(h, c)`; what `out` holds | `out` is the top layer only; the shape an initial state must have | `out[-1]` vs `out[:, -1]` as a silent bug |
| 4 | `bptt` | Backpropagation through time and truncation | BPTT is backprop on the unrolled network; hidden states are kept for the backward pass | a shared weight's gradient is a sum over steps | `detach()` cuts the gradient, not the state; what truncation cannot learn; the forward pass is unchanged | the "backward through the graph a second time" error |
| 5 | `grad-time` | Vanishing and exploding gradients in time | repeated multiplication shrinks or grows fast; early steps get no signal | the slope of tanh when saturated; why length matters for exploding; a product of factors | clipping by norm leaves small gradients alone; the update is dominated by recent steps; ReLU in a plain RNN | a large weight still vanishes through a saturated tanh; the largest singular value of the recurrent matrix |
| 6 | `lstm` | The LSTM cell and its gates | cell state beside the hidden state; the forget gate; a cell that keeps its value | the cell update by hand; the parameter count with four blocks and two biases; the output gate | the gradient along the cell path is a product of forget gates; why the additive path helps; clipping is still needed | forget-gate bias initialisation; a leaky cell path over hundreds of steps |
| 7 | `gru` | The GRU | two gates, one state; the update gate; built for the same problem as the LSTM | no cell state to unpack; 3x and 4x the plain RNN's weights; the blend by hand | an update gate near 1 copies the state; when the GRU is the one to ship | counting needs an unsquashed cell state |
| 8 | `bi-stacked` | Bidirectional and stacked RNNs | two directions concatenated; a stacked layer reads the layer below | `h_n` with layers and directions; the classifier's input size; no left-to-right generation | the parameter count of a second layer; layer 2's input size when bidirectional | where the backward direction's final state sits in `out`; a bidirectional language model leaks the answer |
| 9 | `task-shapes` | Task shapes: many-to-one, many-to-many, encoder-decoder | naming the shape of a task (sentiment, captioning) | the two heads in code; shifted next-token targets; why translation needs an encoder-decoder; teacher forcing in training and what changes at inference | errors compounding in free-running generation (exposure bias) | last state vs pooling on long inputs |
| 10 | `padding` | Padding, packing and masking | why a batch is padded; `pad_sequence` | lengths from a mask; a masked mean; what packing buys | the layout of a packed sequence; the backward direction reads pads first | the final state with and without packing; a prediction that changes with its batch |
| 11 | `vs-transformers` | Where RNNs still fit against transformers | streaming with a small state; transformers are the default for large language tasks | the state does not grow with the history; the fixed-size summary of any input length | step-by-step equals whole-sequence; small data and tight memory; what attention on an RNN did not fix | streaming latency and the backward direction |

(Each cell says what is tested at that level, or "—" if that level doesn't apply.)

## Must-know facts
- A sequence is data whose order carries meaning. A bag of words keeps the counts of the words and throws the order away.
- The recurrence: `h_t = tanh(W_x x_t + W_h h_{t-1} + b)`. The hidden state is a running summary of everything read so far.
- The same weights are used at every time step. The number of parameters does not depend on the sequence length; the running time does.
- `nn.RNN(I, H)` has `H*I + H*H + 2H` parameters (PyTorch keeps two bias vectors). A GRU has 3 times that, an LSTM 4 times.
- `nn.RNN` returns `(out, h_n)`: `out` holds the top layer's hidden state at every step, `h_n` the final hidden state of every layer and direction.
- `out` is `(batch, time, directions * H)` with `batch_first=True`. `h_n` is always `(layers * directions, batch, H)`; `batch_first` does not change it.
- The default layout is `(time, batch, features)`. A wrong layout with matching sizes raises no error.
- Backpropagation through time is ordinary backpropagation on the unrolled network. The gradient of a shared weight is the sum of its gradients at every step.
- Truncated BPTT carries the state forward and cuts the gradient with `detach()` every k steps: memory stays bounded, links longer than k get no gradient.
- Backward through time multiplies one factor per step. Factors below 1 vanish, above 1 explode. The slope of tanh is at most 1 and near 0 when saturated.
- Clipping handles exploding gradients. Vanishing ones need a different cell: LSTM or GRU.
- LSTM: `c_t = f * c_{t-1} + i * g`, `h_t = o * tanh(c_t)`. Forget, input and output gates are sigmoids (0 to 1); the candidate `g` is a tanh.
- Along the cell state the backward factor is the forget gate alone, so a gate near 1 lets the gradient through for many steps.
- A GRU has two gates (update, reset) and one state. It usually matches the LSTM with a quarter fewer weights.
- A bidirectional layer runs one pass in each direction and concatenates them: the output size is `2H`. It needs the whole sequence, so it cannot generate left to right or stream.
- A stacked layer reads the hidden states of the layer below at every step.
- Task shapes: many-to-one (classify a sequence), many-to-many aligned (tag each step), encoder-decoder (lengths differ).
- Teacher forcing feeds the decoder the true previous token in training. At inference it feeds on its own output, so one mistake can lead to more (exposure bias).
- Sequences in a batch are padded to one length. Packing or masking keeps the pads out of the state, the pooling and the loss.
- An RNN keeps a fixed-size state per step: cheap for streaming and small devices, but a lossy summary, which is the bottleneck attention removed.

## Common traps (each one must have at least one question)
- "A longer sequence needs more weights" -> the same weights are reused; only time and stored activations grow.
- Reading `h_n` as `(batch, layers, H)` because `batch_first=True` -> the batch is always the second axis of `h_n`.
- Forgetting `batch_first=True` -> a (batch, time, features) tensor is read as (time, batch, features) with no error.
- `out[-1]` on a batch-first output -> the last sequence of the batch, not the last time step.
- "`out` and `h_n` are the same thing" -> `out` is every step of the top layer; `h_n` is the last step of every layer.
- Swapping an LSTM for a GRU and keeping `out, (h, c) = ...` -> the GRU returns one tensor, not a tuple.
- "The LSTM count is 4 x (H*I + H*H + H)" -> PyTorch has two bias vectors per block: `4 * (H*I + H*H + 2H)`.
- "Truncated BPTT resets the hidden state" -> the state is carried; only the gradient is cut.
- Carrying a hidden state into the next batch without `detach()` -> "Trying to backward through the graph a second time".
- "A recurrent weight above 1 means exploding gradients" -> a saturated tanh has a slope near 0, so the gradient can still vanish.
- "Clipping fixes long-range learning" -> it only caps large gradients.
- "An LSTM cannot have exploding gradients" -> it can; clipping stays in the training loop.
- Mixing up the gates -> forget scales the old cell state, input scales what is written, output scales what is shown.
- Feeding a bidirectional output to `nn.Linear(H, ...)` -> the feature size is `2H`.
- Taking `out[:, -1]` of a bidirectional layer as "the final state of both directions" -> the backward direction finishes at position 0.
- Training a next-word model with a bidirectional RNN -> the backward pass has already read the word to be predicted.
- "Teacher forcing is used at inference too" -> there is no true previous token at inference.
- Taking the last time step of a padded batch -> for short sequences it is the state after reading pads.
- Averaging over padded positions -> the mean is pulled towards the pad value.
- "An RNN step costs more as the history grows" -> the state has a fixed size, so every step costs the same.

## Interview angle
- **"Why do plain RNNs struggle with long sequences?"** The gradient that links step 100 to step 1 is a product of about 100 factors, each the recurrent weight times the slope of tanh. The product goes to 0 (or, less often, blows up), so the weights learn only short-range patterns. Clipping fixes the blow-up; the vanishing needs gates.
- **"How does an LSTM help?"** It adds a cell state updated by addition: `c_t = f * c_{t-1} + i * g`. Along that path the backward factor is only the forget gate, which the network can hold near 1, so a gradient can survive hundreds of steps. Three gates decide what to forget, what to write and what to show.
- **"LSTM or GRU?"** The GRU merges the two states into one and uses two gates, so it has three quarters of the weights and is a little faster. Accuracy is usually close; try the GRU first on small data or a tight budget, the LSTM when the task needs counting or very long memory, and let validation decide.
- **"What is teacher forcing and what is wrong with it?"** In training the decoder is fed the true previous token, which makes training fast and stable. At inference it is fed its own output, a situation it never saw in training, so early mistakes compound (exposure bias).
- **"When would you still pick an RNN over a transformer?"** Streaming input with a strict latency or memory budget, small devices, and small datasets: the state has a fixed size, each step costs the same, and the model has few weights. For large-scale language work the transformer wins because it trains in parallel and can look at any earlier token directly.

## Source material
To be added.
