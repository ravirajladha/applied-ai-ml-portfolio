# Convolutional Networks: coverage spec

**Ladder:** Stage 2 · Deep Learning Fundamentals › Architectures in Depth   ·   **Prerequisites:** dl-neuron (weights, bias, layers, counting parameters in `nn.Linear`), dl-training (batch norm, dropout, train vs eval mode), dl-tensors (shapes such as `(N, C, H, W)`)
**Why it matters for AI/ML:** Convolution is the idea that made deep learning work on images, and it is still the cheapest strong model for vision, audio spectrograms and on-device inference. Its arithmetic (output sizes, parameter counts, receptive fields) is asked in almost every deep learning interview and is the first thing to check when a vision model crashes on a shape or refuses to learn.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `why-conv` | Why convolution: weight sharing, locality, equivariance | what a kernel is; the same weights at every position; the weight count does not grow with the image | a dense layer on pixels against a conv layer, in parameters; a dense layer cannot reuse a pattern elsewhere; a shifted input gives a shifted feature map | equivariance shown on a tiny signal; which part of a classifier gives rough invariance | a flatten + dense head ties features to positions |
| 2 | `conv-sum` | The convolution sum by hand | one output value = multiply matching cells and add; a zero-sum kernel on a flat region | a full small feature map; a vertical-edge kernel on a step image; an averaging (blur) kernel; libraries do not flip the kernel | cross-correlation against a flipped kernel on numbers | a hand-made kernel from a signal-processing library changes sign |
| 3 | `output-size` | Output size: kernel, stride, padding, dilation | a 3x3 kernel with no padding loses 2; what padding is | the formula with stride and padding; "same" padding for an odd kernel; rounding down; border pixels are used less with "valid" | dilation and the effective kernel size; pixels skipped by a stride; a size through two layers | a size-dependent dense head breaking on a new image size; a map that shrinks to nothing |
| 4 | `channels-params` | Channels and parameter counts | filters = output channels; the weight tensor's shape; a filter spans all input channels | `out x in x k x k + out`; one output value sums over all input channels; the count does not depend on the image size | weights against output values in an early and a late layer; conv layers against the dense head; reading a channel-mismatch error | adding layers against widening them |
| 5 | `pooling` | Pooling and global average pooling | max pooling by hand; it halves height and width and keeps channels; no weights | global average pooling shapes and values by hand; why it replaces a big dense head | tolerance to a one-pixel shift and its limit; where the gradient goes in max and average pooling | why stride-2 downsampling still breaks shift invariance |
| 6 | `receptive-field` | Receptive field | what a receptive field is; two stacked 3x3 layers see 5 | adding `k - 1` per layer; three 3x3 layers against one 7x7; the effect of an earlier pooling layer | strides and the jump; measuring the field with a gradient; dilation | the effective receptive field is concentrated in the centre |
| 7 | `efficient-convs` | 1x1, bottleneck and depthwise-separable convolutions | a 1x1 convolution mixes channels and keeps height and width | parameters of a 1x1 layer; a depthwise layer's weight shape; depthwise then pointwise | depthwise-separable against a full convolution; a bottleneck against one wide 3x3; depthwise alone cannot mix channels | a 1x1 convolution equals a dense layer per pixel; operation counts are not run time |
| 8 | `classic-nets` | LeNet, AlexNet, VGG, ResNet as ideas | LeNet's conv-pool-dense pattern; maps shrink while channels grow | what each of AlexNet's additions was for; VGG's uniform 3x3 rule; ResNet's skip connection; the trend to smaller kernels and more depth | two 3x3 layers against one 5x5 in weights; where VGG-style networks keep their weights | reusing an ImageNet stem on tiny images |
| 9 | `norm-dropout` | Batch norm and dropout in CNNs | which number `BatchNorm2d` takes | parameters independent of height and width; how many values feed one channel's mean; why statistics are per channel | the per-channel mean by hand; a batch of one image; dropping the conv bias; `Dropout2d` drops whole channels; why element-wise dropout is weak on feature maps | group norm for tiny batches; folding batch norm into the convolution |
| 10 | `beyond-classification` | Detection and segmentation in outline | what segmentation outputs; a box is 4 numbers | IoU on easy numbers; boxes that do not overlap; the shape of a segmentation output | a transposed convolution by hand and its output size; why decoders reuse encoder features | pixel accuracy on unbalanced masks; uneven overlap in a transposed convolution |

(Each cell says what is tested at that level, or "—" if that level doesn't apply.)

## Must-know facts
- A convolution slides one small kernel over the input and computes a weighted sum at each position. The same weights are used everywhere (weight sharing) and each output reads only a small patch (locality).
- Convolution is translation equivariant: shift the input and the feature map shifts. Invariance of the final answer is only approximate and comes from pooling and from the training data.
- One output value = sum over the kernel window, and over all input channels, of weight times input, plus a bias.
- Deep-learning libraries compute cross-correlation (no kernel flip). With learned weights this makes no difference; with a hand-made antisymmetric kernel the sign changes.
- Output size along one side: `floor((n + 2p - k_eff) / s) + 1` with `k_eff = d * (k - 1) + 1`.
- "Valid" = no padding, the map shrinks by `k - 1`. "Same" = padding `(k - 1) / 2` for an odd kernel at stride 1.
- A conv weight has shape `(out_channels, in_channels, k, k)`; parameters = `out x in x k x k + out`. The image's height and width do not appear.
- Weights grow with the product of input and output channels, so doubling the width of a stage quadruples its weights. Activation memory, not weights, is what is large in the early layers.
- Pooling has no parameters, works per channel and (2x2, stride 2) halves height and width. Max pooling passes the gradient only to the maximum; average pooling spreads it evenly.
- Global average pooling turns `(C, H, W)` into `C` numbers, which removes the huge flatten + dense layer and lets the network take any image size.
- Receptive field: start at 1; each layer adds `(k - 1) x jump`; the jump is multiplied by each layer's stride. Stacked 3x3 layers give 3, 5, 7.
- Dilation enlarges the receptive field with no extra weights.
- A 1x1 convolution mixes channels at each pixel: a dense layer applied per position. It is the cheap way to change the channel count.
- Depthwise (one filter per channel, `groups = channels`) plus pointwise (1x1) replaces `k*k*C_in*C_out` weights by `k*k*C_in + C_in*C_out`.
- A bottleneck is 1x1 down, 3x3, 1x1 up: the expensive 3x3 runs on few channels.
- LeNet: conv, pool, dense. AlexNet: the same, scaled up with ReLU, dropout, augmentation and GPUs. VGG: uniform 3x3 stacks, channels doubling as the map halves. ResNet: skip connections `F(x) + x`.
- `BatchNorm2d(C)` has one mean, variance, scale and shift per channel, averaged over batch, height and width. In eval mode it is a fixed scale and shift and can be folded into the previous convolution.
- Ordinary dropout belongs mostly in the dense head; on feature maps, `Dropout2d` drops whole channels because neighbouring values are correlated.
- IoU = overlap area / union area = overlap / (area A + area B - overlap).
- Segmentation outputs `(N, classes, H, W)`; decoders upsample with interpolation or transposed convolutions, whose output size is `(n - 1) * s + k` without padding.

## Common traps (each one must have at least one question)
- "A 3x3 filter has 9 weights" -> it has 9 per input channel: 27 on an RGB image.
- Forgetting the bias, or adding one bias per weight -> one bias per output channel.
- "A bigger image needs a bigger conv layer" -> the parameter count is the same; only the computation and the activations grow.
- "CNNs are translation invariant" -> convolution is equivariant; a flatten + dense head is tied to positions, and stride-2 layers break exact shift invariance.
- "The output has the same size as the input" -> only with "same" padding; with none, a 3x3 kernel loses 2 per side length.
- Off-by-one in the size formula -> forgetting the `+ 1`, or adding the padding once instead of twice.
- A stride that does not divide evenly -> the result is rounded down and the last rows or columns are never read.
- Dilation -> the kernel covers `d * (k - 1) + 1` pixels, not `k * d`.
- "Pooling halves the channels" or "pooling has weights" -> it touches only height and width and learns nothing.
- "Receptive field = kernel size" -> stacked layers add up, and strides multiply the growth of later layers.
- "A 1x1 convolution does nothing" -> it mixes channels at every pixel.
- "Depthwise convolution alone is a cheap convolution" -> without the 1x1 layer the channels never exchange information.
- "Fewer weights means proportionally faster" -> run time depends on memory traffic and on how well the layer type is optimised.
- Passing the batch size or image width to `BatchNorm2d` -> it takes the channel count.
- "BatchNorm2d fails on one image like BatchNorm1d" -> each channel still has `H x W` values, so it runs.
- A fixed-size `nn.Linear` after `flatten` -> a new image size changes the flattened length and the layer crashes.
- "IoU = overlap / area of the predicted box" -> the denominator is the union.
- "99% pixel accuracy means a good segmentation" -> with 1% foreground, predicting all background scores 99%.
- Transposed convolution with a kernel not divisible by the stride -> output positions are covered an unequal number of times (checkerboard patterns).

## Interview angle
- **"Why convolution instead of a dense layer on pixels?"** Images have local structure, and a pattern means the same thing wherever it appears. A small kernel shared over all positions encodes both facts, so the layer needs a few hundred weights instead of millions and a feature learned in one place works in every place.
- **"Work out the output shape and the parameters of this layer."** Size: `floor((n + 2p - k) / s) + 1` per side. Parameters: `out x in x k x k + out`, independent of the image size. Say the numbers out loud for the `in` channels: that is the factor people forget.
- **"What is the receptive field and why does it matter?"** The patch of the input that can influence one unit. It grows by `(k - 1) x jump` per layer, where the jump is the product of earlier strides. If it is smaller than the object, the network cannot see the object as a whole; stride, pooling, depth and dilation enlarge it.
- **"What are 1x1 and depthwise-separable convolutions for?"** A 1x1 convolution mixes channels per pixel and changes the channel count cheaply, which makes bottlenecks possible. Depthwise-separable splits a convolution into a per-channel spatial filter and a 1x1 mixer, cutting the weights by roughly a factor of `k x k`.
- **"What did LeNet, AlexNet, VGG and ResNet each contribute?"** The conv-pool-dense pattern; proof that it scales with ReLU, dropout, augmentation and GPUs; uniform stacks of small 3x3 kernels; skip connections that make very deep networks trainable.

## Source material
To be added.
