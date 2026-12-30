# Transfer Learning in Practice: coverage spec

**Ladder:** Stage 2 · Deep Learning Fundamentals › Architectures in Depth   ·   **Prerequisites:** dl-training (the training loop, train vs eval mode, BatchNorm, optimizers), ml-types (what transfer learning is), ml-overfitting (overfitting, early stopping, augmentation in outline), dl-cnn (what a convolutional backbone computes)
**Why it matters for AI/ML:** Almost no real project trains a deep network from random weights. The everyday job is to take a pretrained backbone, attach a head, and decide what to freeze, what learning rate to use and how to prepare the inputs. The failures are quiet ones (a BatchNorm layer left in train mode, an optimizer that never received the new head, the wrong normalisation), so knowing the craft and a debugging order is what separates a working fine-tune from a week of confusion.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `why-transfer` | Why pretrained features transfer | early layers learn edges and textures; a pretrained model helps on classes it never saw; the backbone | which part is least reusable; copying a pretrained layer into a new model | why the advantage shrinks with a very large labelled set; reuse across task types (classes to a number) | middle-layer features beating last-layer features on a distant task |
| 2 | `extract-vs-finetune` | Feature extraction vs fine-tuning | what each one is; fine-tuning is not always the stronger choice | caching features from a frozen backbone; cost per step of each | lots of data in a different domain; why cached features and random augmentation do not mix | little data in a different domain: what to try next |
| 3 | `freezing` | Freezing layers: requires_grad, BatchNorm and the optimizer | reading which parameters are frozen; why freeze | frozen layers still run forward; `.grad` is `None`; passing only trainable parameters | weight decay and momentum cannot move a frozen weight; BatchNorm running statistics still update in train mode | a gradient computed before the freeze still moves the weight; where freezing saves backward work |
| 4 | `head` | Replacing the head and counting parameters | what the head is; output shape after a swap; outputs = your classes | parameters of a linear head; a new layer is trainable by default; reading the feature size | freezing after the swap leaves nothing to train; pooled vs flattened features | `strict=False` does not excuse a shape mismatch |
| 5 | `lr` | Learning rates for fine-tuning | step size on easy numbers; why smaller than from scratch; the head gets the larger rate | two parameter groups in one update; gradual unfreezing; warm-up with a new head | layer-wise decay; one tiny rate leaves the head stuck | a finished schedule leaves stage two with a rate near zero |
| 6 | `forgetting` | Catastrophic forgetting | why it happens; a small rate keeps weights near the start | replay arithmetic; training on a mix of old and new | a frozen backbone with the old head kept cannot forget; why forgetting hurts the new task too | weight decay pulls to zero, not to the pretrained weights |
| 7 | `augmentation` | Data augmentation for images | a flip on a tiny tensor; a new version every epoch; label-preserving | a crop on a tiny tensor; colour as the label; left/right findings; counting crop positions | flipping a bounding box with its image; augmentation left on in validation | training accuracy below validation accuracy under heavy augmentation |
| 8 | `small-data` | Small-data recipes and honest validation | fewer trainable weights overfit less; augmentation as a remedy | size of a small vs a large head; picking a checkpoint on the test set; what one validation image is worth | augmenting before splitting leaks; a one-image difference is not evidence | splitting by patient, not by image |
| 9 | `preprocessing` | Input preprocessing must match the pretrained model | `(x - mean) / std` on easy numbers; why it must match; same preparation at use time | forgetting to scale 0-255 to 0-1; whose mean and std; undoing a normalisation | per-channel normalisation by broadcasting; swapped channel order; a tokenizer from another model | small images through a model pretrained at a larger size |
| 10 | `domain-shift` | Domain shift and negative transfer | what domain shift is; which target is closest to photos | negative transfer vs forgetting; grey images into a 3-channel model; how to detect negative transfer | pretraining on your own unlabelled data; augmentations that break on spectrograms | adapting the first convolution to one channel |
| 11 | `recipe` | A practical recipe and debugging order | the order of the steps; chance level | a baseline at chance level; what a tiny-batch pass does not prove | everything frozen makes `backward()` fail; BatchNorm on tiny batches | an optimizer built before the head was swapped; isolating learning rate from code-path bugs |

(Each cell says what is tested at that level.)

## Must-know facts
- A network trained on a large dataset learns general features in its early layers (edges, colours, textures) and increasingly task-specific ones later. The last layer is tied to the original classes.
- The reusable body is the backbone; the task-specific end is the head. Transfer keeps the backbone and replaces the head.
- Feature extraction: backbone frozen, train only the head. Fine-tuning: keep training the pretrained weights, with a small learning rate.
- Little data and a similar task: freeze. Lots of data or a different domain: fine-tune more layers. Little data and a different domain is the hard case: try earlier-layer features or a closer pretrained model.
- `requires_grad = False` means no gradient is computed; `.grad` stays `None`; the optimizer skips a parameter whose `.grad` is `None`, so learning rate, momentum and weight decay cannot move it.
- A gradient computed before a parameter was frozen is still in `.grad`, and the next `optimizer.step()` uses it. Freeze before training, or pass only trainable parameters to the optimizer.
- An optimizer only updates the parameters it was given when it was built. A head swapped in later, or layers unfrozen later, must be added (a new optimizer or `add_param_group`).
- BatchNorm's running mean and variance are buffers, not parameters. They update in train mode whatever `requires_grad` says. Frozen BatchNorm layers go in eval mode, again after every `model.train()`.
- A frozen layer still runs forward and still passes gradients back to earlier trainable layers. Backward work is saved only for the layers before the first trainable one.
- The new head's input size is the backbone's feature size; its output size is the number of classes. `Linear(a, b)` has `a * b + b` parameters. A new layer is trainable by default.
- `load_state_dict(..., strict=False)` ignores missing and unexpected names but still fails on a shape mismatch.
- Fine-tuning uses a learning rate about 10 to 100 times smaller than training from scratch; the new head can take a larger one. Layer-wise rates shrink towards the input. Warm-up protects the backbone from the first noisy gradients of a random head.
- Catastrophic forgetting: training on new data only overwrites the old skill. Small rates, frozen layers and replay of old data reduce it. Weight decay pulls towards zero, not towards the pretrained weights.
- Augmentation is random, train-time only and must be label-preserving for the task at hand. Geometric changes to an image must also be applied to geometric labels such as boxes.
- Under heavy augmentation, training accuracy can sit below validation accuracy without any bug.
- Split before augmenting and keep related images in one split. A validation set of `n` images moves in steps of `100 / n` percentage points.
- Inputs must be prepared as in pretraining: the same pixel range, mean and standard deviation, channel order and roughly the same image size. For text: the model's own tokenizer.
- A wrong preparation raises no error. It only lowers accuracy.
- Negative transfer: the pretrained start is worse on the new task than no pretraining. Detect it with a from-scratch baseline on the same validation set.
- Work order: frozen baseline, tiny-batch check, unfreeze with a small rate, compare. A fine-tune path with the backbone rate set to zero should reproduce the frozen baseline.

## Common traps (each one must have at least one question)
- "A pretrained model only helps on its own classes" -> the backbone's features are general; only the head is class-specific.
- "Fine-tuning everything is always stronger" -> on a few hundred examples it often loses to the frozen backbone.
- Caching features while using random augmentation -> the cached features are of one fixed version of each image; the augmentation does nothing.
- Giving the optimizer frozen parameters and assuming they train -> they are skipped; nothing moves them.
- Freezing a parameter after a `backward()` -> the gradient is still stored and the next step moves the "frozen" weight.
- `requires_grad = False` on BatchNorm -> the running statistics still update in train mode.
- Freezing the last layers to save time while training the first -> gradients must still flow through the frozen layers; almost nothing is saved.
- Replacing the head, then freezing all parameters -> the head is frozen too; the optimizer gets an empty list or `backward()` fails.
- Swapping the head after building the optimizer -> the optimizer holds the old head; the new one gets gradients but never moves.
- Hard-coding the head's input size -> a shape error on the first forward pass when the backbone's feature size differs.
- `strict=False` to load a checkpoint with a different head -> still a size-mismatch error; drop the head's entries first.
- A learning rate copied from a from-scratch recipe -> pretrained features are overwritten in the first steps.
- One tiny learning rate for everything -> the random head hardly moves and the loss stays at chance level.
- Reusing a finished schedule for the second stage -> the rate is already near zero and the unfrozen backbone does not change. (A group added with `add_param_group` is different: it gets the optimizer's default rate, and an existing scheduler does not manage it.)
- Expecting weight decay to protect pretrained knowledge -> it pulls towards zero.
- Flipping when left and right matter, or shifting colour when colour is the label -> wrongly labelled training data.
- Flipping the image but not its bounding box -> the box points at the wrong place.
- Random augmentation left on for validation -> the same checkpoint scores differently on each evaluation.
- "Training accuracy below validation accuracy means a bug" -> with heavy augmentation the training images are simply harder.
- Augmenting first and splitting afterwards -> copies of one photo sit on both sides and validation is inflated.
- Splitting by image when several images come from one patient -> the validation score does not predict new patients.
- Choosing the checkpoint on the test set -> the test score is no longer an honest estimate.
- Feeding 0-255 pixels where 0-1 was expected, -> inputs far outside what the model saw. Under a frozen backbone the pretraining mean and std are the safe default; other statistics are a change to measure.
- BGR images into an RGB model -> runs fine, loses accuracy on colour-dependent classes.
- A tokenizer from a different model -> the same words map to other ids and the model reads different words.
- Small images into a model pretrained at a larger size -> no error, poor features; upsample first.
- Confusing negative transfer with forgetting -> one is about the new task, the other about the old one.
- A frozen baseline at chance level -> a pipeline bug, not a reason to unfreeze.
- A tiny-batch pass read as proof of generalisation -> it only shows the code can learn.

## Interview angle
- **"Feature extraction or fine-tuning?"** Look at two things: how much labelled data and how close the task is to the pretraining data. Little and close: freeze the backbone and train a head. Lots, or far: fine-tune, with a small learning rate, top layers first. Little and far is the hard corner: earlier-layer features, a closer pretrained model, or pretraining on unlabelled data of your own.
- **"How do you freeze layers in PyTorch, and what goes wrong?"** Set `requires_grad = False` and give the optimizer only trainable parameters. Three things bite: BatchNorm running statistics keep updating in train mode, so those layers go in eval mode; a new head created after the optimizer is not in the optimizer; and a gradient computed before the freeze is still applied by the next step.
- **"Why a smaller learning rate when fine-tuning?"** The pretrained weights are near a good solution and a large step overwrites them. The head is random and can take a larger rate, so use parameter groups, often with rates shrinking towards the input and a warm-up so the head's first gradients do not shake the backbone.
- **"Your fine-tuned model is worse than the frozen baseline. What do you check?"** Run the fine-tune path with the backbone rate at zero: it should reproduce the baseline. If not, the code path differs (BatchNorm mode, augmentation, preprocessing). If it does, the rate is too high or the data too small: lower the rate, unfreeze fewer layers, add regularisation.
- **"What is negative transfer and how do you detect it?"** The pretrained start gives a worse result on the target than training without it, usually because the source domain is too different. Detect it by training the same model from random weights and comparing on the same validation set.

## Source material
To be added.
