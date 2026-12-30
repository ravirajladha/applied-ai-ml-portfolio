from helpers import mcq, tf, out, fill, lesson

SUBJECT = "dl-cnn"

TOPICS = [
    ("why-conv", "Why convolution: weight sharing, locality, equivariance"),
    ("conv-sum", "The convolution sum by hand"),
    ("output-size", "Output size: kernel, stride, padding, dilation"),
    ("channels-params", "Channels and parameter counts"),
    ("pooling", "Pooling and global average pooling"),
    ("receptive-field", "Receptive field"),
    ("efficient-convs", "1x1, bottleneck and depthwise-separable convolutions"),
    ("classic-nets", "LeNet, AlexNet, VGG, ResNet as ideas"),
    ("norm-dropout", "Batch norm and dropout in CNNs"),
    ("beyond-classification", "Detection and segmentation in outline"),
]

LESSONS = {
    "why-conv": lesson(
        "In an image, nearby pixels belong together and the same pattern can show up anywhere. A convolutional "
        "layer is built around those two facts, which is why it needs far fewer weights than a fully connected layer.",
        ["A convolution slides a small grid of weights, called a kernel or filter, over the image and computes one number at each position.",
         "Locality: each output looks only at a small patch, because edges and corners are made of neighbouring pixels.",
         "Weight sharing: the same kernel is used at every position, so the number of weights does not depend on the image size.",
         "Translation equivariance: shift the input and the feature map (the grid of outputs) shifts with it, so a detector learned in one corner works in every corner.",
         "Invariance means the final answer does not change when the object moves. A CNN gets it only roughly, mostly from pooling and from varied training data."],
        example="""
import torch.nn as nn

def count(m):
    return sum(p.numel() for p in m.parameters())

fc = nn.Linear(32 * 32, 32 * 32)   # all pixels to all
conv = nn.Conv2d(1, 1, kernel_size=3)
print(count(fc))     # 1049600
print(count(conv))   # 10
""",
        trap="Calling a convolution translation invariant. It is equivariant: the feature map moves with the "
             "object. The class score stays roughly the same only after pooling, and even then not exactly."),
    "conv-sum": lesson(
        "One output value of a convolution is a weighted sum: lay the kernel on a patch, multiply the matching "
        "cells, add up. Doing a few by hand makes every later formula obvious.",
        ["Place the kernel on the top-left patch, multiply each kernel weight by the pixel under it and add: that is one output value.",
         "Slide the kernel one step to the right and repeat; at the end of a row, move one step down. The grid of results is the feature map.",
         "A kernel with negative weights on one side and positive weights on the other gives a large value where brightness changes: an edge detector.",
         "A kernel whose weights add up to 0 gives exactly 0 on any flat, single-colour region.",
         "Deep-learning libraries slide the kernel as it is (cross-correlation). A textbook convolution flips it first; with learned weights the difference does not matter."],
        example="""
import torch
import torch.nn.functional as F

img = torch.tensor([[[[1., 1., 5., 5.]]]])   # one row
k = torch.tensor([[[[-1., 1.]]]])            # right - left
print(F.conv2d(img, k)[0, 0].tolist())
# [[0.0, 4.0, 0.0]]
""",
        trap="Expecting the output to be as large as the input. Without padding, a kernel 3 wide fits in only "
             "`W - 2` positions along a row of `W` pixels, so every side of the map shrinks."),
    "output-size": lesson(
        "Every CNN bug report starts with a shape. One formula gives the size of a convolution's or pooling "
        "layer's output from four settings: kernel, stride, padding and dilation.",
        ["Along one side: `out = floor((n + 2p - k) / s) + 1`, with input size `n`, kernel `k`, padding `p` (zeros added on each side) and stride `s` (the step size).",
         "\"Valid\" means no padding: the output shrinks by `k - 1`. \"Same\" means enough padding that a stride-1 output keeps the input size.",
         "For an odd kernel, \"same\" padding is `(k - 1) / 2`, half of what the kernel removes on each side: 1 for a 3x3 kernel, 2 for 5x5.",
         "A stride of `s` divides the size by about `s`; when the division is not exact, the result is rounded down and the last pixels are skipped.",
         "Dilation `d` puts gaps between kernel cells. Use the effective kernel size `d * (k - 1) + 1` in the formula."],
        example="""
def out_size(n, k, s=1, p=0, d=1):
    k_eff = d * (k - 1) + 1
    return (n + 2 * p - k_eff) // s + 1

print(out_size(28, 5))             # 24   valid
print(out_size(28, 5, p=2))        # 28   same
print(out_size(28, 5, s=2, p=2))   # 14
print(out_size(28, 3, d=2))        # 24
""",
        trap="Forgetting that padding is added on both sides (the `2p`), or dropping the `+ 1`. Count kernel "
             "positions, not gaps: a kernel 5 wide on a row of 28 has 24 positions, not 23."),
    "channels-params": lesson(
        "Real feature maps are stacks of channels, and the channel counts decide how many weights a "
        "convolution has. Counting them is a standard interview and debugging skill.",
        ["A colour image has 3 channels (red, green, blue). Inside a network a feature map has one channel per filter of the layer that made it.",
         "Each filter spans all the input channels: its shape is `in_channels x k x k`, and it produces one output channel.",
         "Weights = `out_channels x in_channels x k x k`, plus one bias per output channel.",
         "The count does not depend on the height and width of the image, only the amount of computation does.",
         "Doubling the channels on both sides of a layer multiplies its weights by 4, so wide layers are where the parameters are."],
        example="""
import torch.nn as nn

conv = nn.Conv2d(3, 8, kernel_size=5)
print(tuple(conv.weight.shape))   # (8, 3, 5, 5)
print(conv.weight.numel())        # 600
print(conv.bias.numel())          # 8
""",
        trap="Counting `k x k` weights per filter and forgetting the input channels. A 5x5 filter that reads a "
             "3-channel image has 5 x 5 x 3 = 75 weights, not 25."),
    "pooling": lesson(
        "Pooling shrinks a feature map by summarising small windows. It cuts computation, widens what later "
        "layers see, and makes the network care less about exactly where a feature sits.",
        ["Max pooling keeps the largest value in each window; average pooling keeps the mean.",
         "The usual 2x2 window with stride 2 halves the height and the width, so three quarters of the values are dropped.",
         "Pooling works on every channel separately, so the number of channels stays the same, and it has no weights to learn.",
         "A feature that moves by a pixel inside one window gives the same max, which makes the output tolerant of small shifts.",
         "Global average pooling averages each whole channel to one number: a `(C, H, W)` map becomes a vector of length `C`, whatever `H` and `W` are."],
        example="""
import torch
import torch.nn.functional as F

x = torch.tensor([[[[1., 7., 2., 0.],
                    [3., 5., 4., 6.]]]])
print(F.max_pool2d(x, 2)[0, 0].tolist())   # [[7.0, 6.0]]
print(F.avg_pool2d(x, 2)[0, 0].tolist())   # [[4.0, 3.0]]
print(x.mean(dim=(2, 3)).tolist())         # [[3.5]]
""",
        trap="Thinking pooling mixes channels or has weights. It summarises each channel on its own and learns "
             "nothing; only the height and width change."),
    "receptive-field": lesson(
        "A unit deep in a CNN is computed from a patch of the original image. The size of that patch, its "
        "receptive field, tells you whether the network can even see the thing you want it to recognise.",
        ["The receptive field of an output value is the region of the input image that can change it.",
         "One 3x3 layer sees a 3x3 patch. Each further stride-1 layer with kernel `k` makes the patch `k - 1` pixels wider and taller, because its outermost cells reach that much further out.",
         "General rule: a layer adds `(k - 1) x jump`, where `jump` is the product of the strides of all the layers before it.",
         "A stride-2 convolution or pooling layer doubles the jump, so every later layer grows the receptive field twice as fast.",
         "Dilation widens the field without extra weights: a 3x3 kernel with dilation 2 covers a 5x5 area."],
        example="""
layer       k  s   jump   field
input              1       1
conv 3x3    3  1   1       3    (+2 x 1)
pool 2x2    2  2   1       4    (+1 x 1)
conv 3x3    3  1   2       8    (+2 x 2)
conv 3x3    3  1   2      12    (+2 x 2)

jump = product of the strides BEFORE the layer
""",
        lang="text",
        trap="Confusing the receptive field with the kernel size. Every layer may use a 3x3 kernel while a deep "
             "unit still sees a large part of the image, because the fields of stacked layers add up."),
    "efficient-convs": lesson(
        "A plain 3x3 convolution between wide layers is expensive. Three tricks, the 1x1 convolution, the "
        "bottleneck and the depthwise-separable convolution, do nearly the same job with a fraction of the weights.",
        ["A 1x1 convolution looks at one pixel position at a time and mixes its channels, like a tiny fully connected layer run at every pixel.",
         "It changes the number of channels cheaply (`in x out` weights) and leaves the height and width alone.",
         "A bottleneck shrinks the channels with a 1x1 layer, runs the costly 3x3 on the few channels, then expands again with another 1x1.",
         "A depthwise convolution gives every channel its own `k x k` filter and never mixes channels; a 1x1 (pointwise) layer after it does the mixing.",
         "That pair, a depthwise-separable convolution, costs about `k*k*C_in + C_in*C_out` weights instead of `k*k*C_in*C_out`."],
        example="""
import torch.nn as nn

def count(m):
    return sum(p.numel() for p in m.parameters())

c = 32
full = nn.Conv2d(c, c, 3, bias=False)
dw = nn.Conv2d(c, c, 3, groups=c, bias=False)   # depthwise
pw = nn.Conv2d(c, c, 1, bias=False)             # pointwise
print(count(full))            # 9216
print(count(dw), count(pw))   # 288 1024
""",
        trap="Thinking a 1x1 convolution does nothing because it sees a single pixel. It still combines all the "
             "channels at that pixel, and that mixing is exactly its job."),
    "classic-nets": lesson(
        "Four classic networks are worth knowing for the idea each one added, because those ideas are the "
        "building blocks of almost every CNN you will read or design.",
        ["LeNet set the pattern: convolution and pooling layers extract features, then fully connected layers classify them.",
         "AlexNet showed the pattern scales to large photo datasets: ReLU and GPUs made a deeper network fast enough to train, while dropout and data augmentation kept it from overfitting.",
         "VGG made the design uniform: stacks of 3x3 convolutions, with the channels doubled each time pooling halves the map.",
         "ResNet added skip connections, where a block outputs `F(x) + x`, which made very deep networks trainable.",
         "In all four, the height and width shrink with depth while the number of channels grows."],
        example="""
LeNet    conv -> pool -> conv -> pool -> dense
AlexNet  same idea, bigger: ReLU, dropout, GPUs
VGG      only 3x3 convs in blocks, pool between
ResNet   block output = F(x) + x

shape trend in all four
  H x W shrinks :  224 -> 112 -> 56 -> 28 ...
  channels grow :   64 -> 128 -> 256 ...
""",
        lang="text",
        trap="Memorising layer counts and years. What carries over to your own designs is the idea each "
             "network added, not that one of them has 16 or 50 layers."),
    "norm-dropout": lesson(
        "Batch norm and dropout behave a little differently on feature maps than on plain vectors. Knowing "
        "where each goes, and what it averages over, avoids the most common CNN wiring mistakes.",
        ["`nn.BatchNorm2d(C)` keeps one mean and one variance per channel, computed over the whole batch and over every pixel position.",
         "Per channel, because a channel is one filter's response at every position, so all of its values should be rescaled the same way.",
         "It learns 2 numbers per channel (a scale and a shift), so its size does not depend on the height and width.",
         "A common block is convolution, batch norm, ReLU. The convolution's bias can be dropped, since batch norm's shift does the same job.",
         "Dropout mostly goes in the fully connected head. In feature maps, neighbours carry nearly the same value, so `nn.Dropout2d` drops whole channels instead."],
        example="""
import torch
import torch.nn as nn

bn = nn.BatchNorm2d(3)
x = torch.ones(4, 3, 5, 5)
print(tuple(bn(x).shape))             # (4, 3, 5, 5)
print(tuple(bn.running_mean.shape))   # (3,)
print(sum(p.numel() for p in bn.parameters()))   # 6
""",
        trap="Passing the wrong number to `BatchNorm2d`. Its argument is the channel count of the incoming "
             "feature map, not the batch size and not the image width."),
    "beyond-classification": lesson(
        "The same convolutional features power more than \"cat or dog\". Detection and segmentation change "
        "what the network outputs, and each brings one new measuring tool or layer.",
        ["Classification gives one label per image. Detection gives a box and a label per object. Segmentation gives a label per pixel.",
         "A box is 4 numbers, for example the corners `(x1, y1, x2, y2)`.",
         "IoU (intersection over union) scores how well two boxes match: the overlap area divided by the area covered by either box, from 0 to 1.",
         "A segmentation network outputs one channel per class at the image's height and width, so it must upsample its small feature maps again.",
         "A transposed convolution is a learned upsampling layer: with stride 2 it roughly doubles the height and width."],
        example="""
def iou(a, b):              # boxes as (x1, y1, x2, y2)
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    inter = max(w, 0) * max(h, 0)
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (area_a + area_b - inter)

print(iou((0, 0, 3, 2), (1, 0, 4, 2)))   # 0.5
print(iou((0, 0, 3, 2), (5, 5, 6, 6)))   # 0.0
""",
        trap="Dividing the overlap by the area of one box. The denominator is the union (area A + area B - "
             "overlap), so a small box lying inside a large one still has a low IoU."),
}

QUESTIONS = [
    # ------------------------------------------------------------ why-conv
    mcq("In a convolutional layer, what is a kernel (also called a filter)?",
        ["A small grid of weights that slides over the image",
         "A smaller copy of the image at a lower resolution",
         "A list of the class labels the network can output",
         "A single weight tied to one fixed pixel of the image"], 0,
        "Think of something small that is moved across something large.",
        "A kernel is a small grid of learnable weights, often 3x3. It is laid on one patch of the image after "
        "another, and at each position it produces one number.",
        topic="why-conv", level=1,
        diagram="""
image (5x5)          kernel (3x3)
. . . . .            w w w
. # # # .            w w w
. # # # .   <----    w w w
. # # # .   laid on one patch at a time
. . . . .
"""),
    tf("A convolutional layer uses the same kernel weights at every position of the image.", True,
       "Is there one kernel, or one kernel per position?",
       "This is weight sharing. One kernel is slid over the whole image, so an edge detector learned from the "
       "left side of some photos also works on the right side of others.",
       topic="why-conv", level=1),
    fill("A single 3x3 kernel slides over a 1000x1000 grayscale image. Ignoring the bias, the layer learns _____ weights (a number).",
         "9",
         "The image size is a distraction here.",
         "The kernel has 3 x 3 = 9 weights and is reused at every position, so the count does not depend on "
         "the image size. A fully connected layer would need a weight for each of the million pixels, per output.",
         topic="why-conv", level=1,
         analogy="A rubber stamp has one design. Stamping a postcard or a full newspaper page uses the same stamp; "
                 "only the number of times you press it changes."),
    mcq("Convolutional layers are said to use 'weight sharing'. What is shared, and between what?",
        ["One kernel's weights are reused at each image position",
         "One kernel's weights are copied into every other layer",
         "Each pixel's weight is split among the output classes",
         "Each image's weights are passed on to the next image"], 0,
        "Think of what stays the same while the kernel slides.",
        "Weight sharing: every position of the image is read with the same kernel. It is the reason a convolutional "
        "layer has few parameters and the reason a pattern learned in one place is recognised in another.",
        topic="why-conv", level=1),
    out("""
import torch.nn as nn

def count(m):
    return sum(p.numel() for p in m.parameters())

fc = nn.Linear(28 * 28, 100)             # pixels -> 100 units
conv = nn.Conv2d(1, 100, kernel_size=3)  # 100 filters
print(count(fc), count(conv))
""",
        ["78500 1000", "78400 900", "78500 900", "78400 1000"], 0,
        "Dense: every pixel to every unit. Conv: 9 weights per filter. Each unit and each filter also has a bias.",
        "Dense: 784 x 100 + 100 = 78500. Conv: 100 filters x (1 x 3 x 3) + 100 biases = 1000. Both give 100 "
        "feature detectors, but the convolution needs about 80 times fewer weights. 78400 and 900 forget the biases.",
        topic="why-conv", level=2),
    mcq("A stride-1 convolutional layer responds strongly to a cat's ear. In a second photo the same ear sits 10 pixels further right. "
        "Ignoring the image borders, what happens to the layer's feature map?",
        ["The strong response moves 10 pixels to the right",
         "The strong response stays exactly where it was",
         "The strong response vanishes from the feature map",
         "The strong response moves 10 pixels to the left"], 0,
        "The same kernel is applied at every position.",
        "Convolution is translation equivariant: shift the input and the output shifts by the same amount. "
        "The response does not stay put (that would be invariance) and it does not disappear.",
        topic="why-conv", level=2,
        analogy="A metal detector swept over a beach beeps wherever the coin lies. Bury the coin two metres "
                "further along and the beep comes two metres further along.",
        diagram="""
input A:   . . E . . . .      feature map:  . . ^ . . . .
input B:   . . . . E . .      feature map:  . . . . ^ . .
               (E = ear, ^ = strong response)
"""),
    tf("A fully connected layer on raw pixels that has learned a pattern in the top-left corner will automatically "
       "recognise the same pattern in the bottom-right corner.", False,
       "Which weights read the top-left pixels, and which read the bottom-right ones?",
       "In a fully connected layer every pixel has its own weights, so what is learned at one position says "
       "nothing about another. The pattern must be learned again for each place it can appear. Weight sharing in "
       "a convolution removes that waste.",
       topic="why-conv", level=2),
    out("""
import torch
import torch.nn.functional as F

k = torch.tensor([[[[1., 2.]]]])
a = torch.tensor([[[[0., 3., 0., 0., 0.]]]])
b = torch.roll(a, 2, dims=3)        # same row, shifted right by 2
print(F.conv2d(a, k)[0, 0, 0].tolist())
print(F.conv2d(b, k)[0, 0, 0].tolist())
""",
        ["[6.0, 3.0, 0.0, 0.0]\n[0.0, 0.0, 6.0, 3.0]",
         "[6.0, 3.0, 0.0, 0.0]\n[6.0, 3.0, 0.0, 0.0]",
         "[3.0, 6.0, 0.0, 0.0]\n[0.0, 0.0, 3.0, 6.0]",
         "[6.0, 3.0, 0.0, 0.0]\n[0.0, 0.0, 0.0, 6.0]"], 0,
        "Work out the first line by hand: each output is 1 * left + 2 * right. Then ask what a shift of the input does.",
        "Row a gives 0*1 + 3*2 = 6, then 3*1 + 0*2 = 3, then zeros. Row b is the same row moved 2 to the right, and the "
        "output is the same output moved 2 to the right: equivariance. Identical lines would be invariance, which a "
        "convolution does not have. [3.0, 6.0, ...] applies the kernel flipped.",
        topic="why-conv", level=3),
    mcq("A CNN classifier should give the same label when the object moves a little. Convolution alone only moves the "
        "feature map along with the object. Which part of the network mainly turns that into a label that stays the same?",
        ["Pooling, above all global pooling at the end",
         "Weight sharing inside each convolution layer",
         "The ReLU that follows each convolution layer",
         "The bias that is added to each filter's output"], 0,
        "Which operation throws away where in the map a value was?",
        "Pooling summarises a region and forgets the exact position, and global pooling forgets it completely. "
        "Weight sharing gives equivariance (the map moves), not invariance. ReLU and the bias act on each value "
        "where it is.",
        topic="why-conv", level=3),
    mcq("A CNN is trained on digits that are always centred. Its head is `flatten` followed by `nn.Linear`. On test digits "
        "pushed into a corner, accuracy collapses, although convolution is translation equivariant. What is the most likely cause?",
        ["The flatten + linear head gives each map position its own weights",
         "Shared kernels can only detect patterns near the image centre",
         "The kernels hold different weights for each position they visit",
         "ReLU sets to zero the features that are found near the borders"], 0,
        "Follow a strong activation from the feature map into the head. Which weights does it meet when it has moved?",
        "The convolutions do find the shifted digit: the feature map shifts. But after flatten, each position of the "
        "map feeds its own weights of the linear layer, and those were trained only for centred digits. Fixes: "
        "augment with shifts, or use global pooling before the head.",
        topic="why-conv", level=4),
    # ------------------------------------------------------------ conv-sum
    out("""
import torch

patch = torch.tensor([[1, 2],
                      [3, 4]])
kernel = torch.tensor([[1, 0],
                       [0, 1]])
print((patch * kernel).sum().item())
""",
        ["5", "10", "2", "4"], 0,
        "Multiply each cell of the patch by the kernel cell lying on top of it, then add the four products.",
        "1*1 + 2*0 + 3*0 + 4*1 = 5. That is one output value of a convolution. 10 adds the patch and ignores the "
        "kernel, 2 adds the kernel weights, 4 keeps only the last product.",
        topic="conv-sum", level=1),
    mcq("A 3x3 kernel is laid on a 3x3 patch of an image. What single number does the convolution output for this position?",
        ["7", "10", "3", "12"], 0,
        "Only the cells under a kernel weight of 1 count. Multiply cell by cell, then add.",
        "Multiply matching cells and add: 2*1 + 3*1 + 2*1 = 7, and every other product is 0. 10 is the sum of the "
        "whole patch, 3 is the sum of the kernel, 12 multiplies the three numbers instead of adding them.",
        topic="conv-sum", level=1,
        diagram="""
patch        kernel
2 0 1        1 0 0
1 3 0        0 1 0
0 1 2        0 0 1
"""),
    tf("A kernel whose weights add up to zero, such as an edge detector, gives a large output on a flat region "
       "where every pixel has the same bright value.", False,
       "Take the value v out of the sum as a common factor.",
       "On a flat region every pixel equals some value v, so the output is v times the sum of the weights, "
       "which is v * 0 = 0. An edge detector stays silent on flat areas and fires only where brightness changes.",
       topic="conv-sum", level=1),
    out("""
import torch
import torch.nn.functional as F

img = torch.tensor([[[[1., 2., 3.],
                      [4., 5., 6.],
                      [7., 8., 9.]]]])
k = torch.tensor([[[[1., 0.],
                    [0., -1.]]]])
print(F.conv2d(img, k)[0, 0].tolist())
""",
        ["[[-4.0, -4.0], [-4.0, -4.0]]",
         "[[4.0, 4.0], [4.0, 4.0]]",
         "[[6.0, 8.0], [12.0, 14.0]]",
         "[[-4.0, -4.0, -4.0], [-4.0, -4.0, -4.0], [-4.0, -4.0, -4.0]]"], 0,
        "Each output is (top-left cell) minus (bottom-right cell) of a 2x2 window. How many windows fit in a 3x3 image?",
        "A 2x2 kernel fits in 2 x 2 positions. Each output is top-left minus bottom-right: 1-5, 2-6, 4-8, 5-9, all -4. "
        "Positive 4 subtracts the wrong way round, [[6, 8], [12, 14]] ignores the minus sign, and a 3x3 result "
        "assumes the output keeps the input's size.",
        topic="conv-sum", level=2),
    out("""
import torch
import torch.nn.functional as F

row = [0., 0., 0., 9., 9.]                     # dark, then bright
img = torch.tensor([[[row, row, row]]])        # 3 x 5 image
k = torch.tensor([[[[-1., 0., 1.]] * 3]])      # 3 x 3 kernel
print(F.conv2d(img, k)[0, 0].tolist())
""",
        ["[[0.0, 27.0, 27.0]]",
         "[[0.0, 9.0, 9.0]]",
         "[[0.0, -27.0, -27.0]]",
         "[[0.0, 0.0, 27.0]]"], 0,
        "In each window the kernel computes (right column) minus (left column), over three rows.",
        "Each kernel row gives right minus left, and the three rows add up. Window 1 covers columns 0-2: 0 - 0 = 0. "
        "Windows 2 and 3 have a bright right column and a dark left column: 3 * (9 - 0) = 27. The kernel is a "
        "vertical-edge detector. 9 counts one row only; -27 subtracts the wrong way.",
        topic="conv-sum", level=2,
        diagram="""
image            kernel         windows (columns)
0 0 0 9 9        -1 0 1         0-2: flat    -> 0
0 0 0 9 9        -1 0 1         1-3: edge    -> ?
0 0 0 9 9        -1 0 1         2-4: edge    -> ?
"""),
    mcq("What does a 3x3 kernel in which every weight is 1/9 do to an image?",
        ["Blurs it: each output is the average of a 3x3 patch",
         "Sharpens it: each output boosts the centre of a patch",
         "Finds edges: each output is zero on a flat 3x3 patch",
         "Shifts it: each output copies the pixel to its left"], 0,
        "Nine products of (pixel times 1/9), added up.",
        "Summing nine pixels each multiplied by 1/9 gives their mean, so every output is a local average and fine "
        "detail is smoothed out. An edge detector needs weights of both signs that sum to 0; these sum to 1.",
        topic="conv-sum", level=2,
        analogy="Like a moving average on a share-price chart: each point is replaced by the mean of its "
                "neighbours, so the spikes flatten."),
    tf("`nn.Conv2d` in PyTorch slides the kernel over the input without flipping it, which in strict mathematical "
       "terms is called cross-correlation.", True,
       "A textbook convolution reverses the kernel before sliding it.",
       "The mathematical convolution flips the kernel (left-right and up-down) first. Deep-learning libraries skip "
       "the flip. Because the kernel weights are learned, the network simply learns the weights in whichever "
       "orientation is needed, so the name 'convolution' stuck.",
       topic="conv-sum", level=2),
    out("""
import torch
import torch.nn.functional as F

x = torch.tensor([[[1., 2., 4.]]])
k = torch.tensor([[[1., 0.]]])
print(F.conv1d(x, k)[0, 0].tolist())
print(F.conv1d(x, k.flip(2))[0, 0].tolist())
""",
        ["[1.0, 2.0]\n[2.0, 4.0]",
         "[2.0, 4.0]\n[1.0, 2.0]",
         "[1.0, 2.0]\n[1.0, 2.0]",
         "[1.0, 2.0, 4.0]\n[2.0, 4.0, 0.0]"], 0,
        "PyTorch lays the kernel down exactly as written. The second call reverses the kernel to [0, 1] first.",
        "Kernel [1, 0] keeps the left value of each pair: [1, 2]. Flipped to [0, 1] it keeps the right value: [2, 4]. "
        "The second line is what a textbook (flipping) convolution with [1, 0] gives. The two differ whenever the "
        "kernel is not symmetric.",
        topic="conv-sum", level=3),
    mcq("An engineer copies a hand-designed 'bright on the right' edge kernel from a signal-processing library, where "
        "convolution flips the kernel, into `F.conv2d`. The edges are still found, but every response has the "
        "opposite sign. Why?",
        ["conv2d does not flip, and this kernel is antisymmetric",
         "conv2d rescales every kernel so its weights sum to one",
         "conv2d visits only every second pixel with the kernel",
         "conv2d adds a bias term that cancels the edge response"], 0,
        "What does the kernel [-1, 0, 1] look like when reversed?",
        "A flipped [-1, 0, 1] is [1, 0, -1], which is the same kernel times -1. The library flipped it and PyTorch "
        "does not, so every output changes sign. For symmetric kernels (a blur) nothing changes, and for learned "
        "kernels it never matters. F.conv2d does not normalise and adds no bias unless you pass one.",
        topic="conv-sum", level=4),
    # ------------------------------------------------------------ output-size
    mcq("A 3x3 kernel slides over a 5x5 image one pixel at a time, with no padding (it must stay fully inside the image). "
        "What is the size of the output?",
        ["3x3", "5x5", "2x2", "4x4"], 0,
        "Count how many positions the kernel's left edge can take along one row.",
        "Along a side of 5, a kernel 3 wide can start at column 0, 1 or 2: three positions, so the output is 3x3 "
        "(5 - 3 + 1). 5x5 would need padding, 2x2 forgets the + 1, and 4x4 subtracts only 1.",
        topic="output-size", level=1,
        diagram="""
start col 0     start col 1     start col 2
[# # #] . .     . [# # #] .     . . [# # #]

3 positions across, and likewise 3 down
"""),
    out("""
import torch
import torch.nn as nn

conv = nn.Conv2d(1, 1, kernel_size=3)   # no padding, stride 1
x = torch.zeros(1, 1, 8, 8)             # one 8x8 image
print(tuple(conv(x).shape))
""",
        ["(1, 1, 6, 6)", "(1, 1, 8, 8)", "(1, 1, 5, 5)", "(1, 1, 7, 7)"], 0,
        "The first two numbers are batch and channels. For each side: size - kernel + 1.",
        "8 - 3 + 1 = 6 on each side, so the result is (1, 1, 6, 6). A 3x3 kernel without padding always removes "
        "2 from the height and the width. (1, 1, 5, 5) forgets the + 1 and (1, 1, 7, 7) subtracts only 1.",
        topic="output-size", level=1),
    mcq("A convolution is created with `padding=1`. What does the padding do?",
        ["Adds a border of zeros, 1 pixel wide, around the input",
         "Moves the kernel 1 extra pixel between two positions",
         "Leaves a gap of 1 pixel between the kernel's own cells",
         "Cuts a border, 1 pixel wide, off the finished output"], 0,
        "It is the same word used for the soft filling packed around something in a parcel.",
        "Padding adds extra rows and columns (normally zeros) around the input. With a padding of 1, a 3x3 kernel "
        "can be centred on the border pixels too, and the output keeps the input's size. The step between "
        "positions is the stride, and gaps inside the kernel are dilation.",
        topic="output-size", level=1,
         analogy="Like the blank margin around a printed page: it gives the printer room to reach the words "
                 "nearest the edge."),
    out("""
import torch
import torch.nn as nn

conv = nn.Conv2d(3, 16, kernel_size=3, stride=2, padding=1)
x = torch.zeros(2, 3, 32, 32)
print(tuple(conv(x).shape))
""",
        ["(2, 16, 16, 16)", "(2, 16, 32, 32)", "(2, 16, 15, 15)", "(2, 3, 16, 16)"], 0,
        "Side: floor((n + 2p - k) / s) + 1. The channel count comes from the number of filters.",
        "floor((32 + 2 - 3) / 2) + 1 = floor(15.5) + 1 = 16 per side, and 16 filters give 16 channels: "
        "(2, 16, 16, 16). 32 ignores the stride, 15 drops the + 1, and (2, 3, ...) keeps the input's channels.",
        topic="output-size", level=2),
    fill("A 7x7 convolution with stride 1 leaves the height and width unchanged when the padding on each side is _____ (a number).",
         "3",
         "The kernel removes k - 1 pixels in total; padding has to give them back, half on each side.",
         "A 7x7 kernel removes 7 - 1 = 6 pixels from each side length. A padding of 3 on each side adds 6 back: "
         "n + 2*3 - 7 + 1 = n. In general 'same' padding for an odd kernel is (k - 1) / 2.",
         topic="output-size", level=2),
    out("""
def out_size(n, k, s):
    return (n - k) // s + 1

print(out_size(8, 3, 2), out_size(7, 3, 2))
""",
        ["3 3", "4 3", "2 2", "3.5 3.0"], 0,
        "`//` rounds down. Do the division first, then add 1.",
        "(8 - 3) // 2 + 1 = 2 + 1 = 3 and (7 - 3) // 2 + 1 = 2 + 1 = 3. A stride that does not divide evenly is "
        "rounded down, so sizes 7 and 8 give the same output. '4 3' rounds 2.5 up, '2 2' forgets the + 1, and "
        "'3.5 3.0' uses true division.",
        topic="output-size", level=2),
    tf("In a 3x3 convolution with stride 1 and no padding, a pixel in the corner of the image is used in fewer output values than "
       "a pixel in the middle.", True,
       "How many 3x3 windows contain the top-left pixel?",
       "With a 3x3 kernel and no padding, the corner pixel lies in exactly one window while a central pixel lies "
       "in nine. Border information is under-used, which is one reason padding is added.",
       topic="output-size", level=2,
       diagram="""
C . . . .      C: in 1 window (top-left one only)
. . . . .
. . M . .      M: in 9 windows (any of 3 x 3 offsets)
. . . . .
. . . . .
"""),
    out("""
import torch
import torch.nn as nn

conv = nn.Conv2d(1, 1, kernel_size=3, dilation=2)
x = torch.zeros(1, 1, 9, 9)
print(tuple(conv(x).shape))
""",
        ["(1, 1, 5, 5)", "(1, 1, 7, 7)", "(1, 1, 4, 4)", "(1, 1, 9, 9)"], 0,
        "Dilation 2 leaves one empty cell between kernel cells. How many pixels does the kernel span now?",
        "With dilation 2 the three kernel cells sit at offsets 0, 2 and 4, so the kernel spans 2 * (3 - 1) + 1 = 5 "
        "pixels. Output: 9 - 5 + 1 = 5. (1, 1, 7, 7) ignores the dilation; (1, 1, 4, 4) uses 3 * 2 = 6 as the span.",
        topic="output-size", level=3,
        diagram="""
dilation 1:   w w w          spans 3
dilation 2:   w . w . w      spans 5
"""),
    out("""
import torch
import torch.nn.functional as F

x = torch.tensor([[[1., 2., 3., 4., 100.]]])
k = torch.tensor([[[1., 1.]]])
print(F.conv1d(x, k, stride=2)[0, 0].tolist())
""",
        ["[3.0, 7.0]", "[3.0, 7.0, 100.0]", "[3.0, 5.0, 7.0, 104.0]", "[3.0, 104.0]"], 0,
        "floor((5 - 2) / 2) + 1 windows. Where does each one start?",
        "floor(3 / 2) + 1 = 2 windows, starting at index 0 and 2: 1 + 2 = 3 and 3 + 4 = 7. A third window would need "
        "a sixth value, so the 100 is never read. When the stride does not fit evenly, the tail of the input is "
        "silently dropped. [3, 5, 7, 104] is the stride-1 result.",
        topic="output-size", level=3,
        diagram="""
[1  2]  3   4   100      window 1
 1  2  [3   4]  100      window 2
 1  2   3   4  [100  ?]  window 3 does not fit
"""),
    mcq("A 224x224 image goes through a 7x7 convolution with stride 2 and padding 3, then a 3x3 max pool with "
        "stride 2 and padding 1. What is the height (and width) of the result?",
        ["56", "112", "55", "54"], 0,
        "Apply floor((n + 2p - k) / s) + 1 twice.",
        "Conv: floor((224 + 6 - 7) / 2) + 1 = 111 + 1 = 112. Pool: floor((112 + 2 - 3) / 2) + 1 = 55 + 1 = 56. "
        "112 stops after the convolution, 55 drops the + 1 in the pool, and 54 leaves out both paddings.",
        topic="output-size", level=3),
    mcq("A CNN built for 32x32 images ends in `flatten` and `nn.Linear(64 * 4 * 4, 10)`. Fed 64x64 images it fails at "
        "the linear layer with 'mat1 and mat2 shapes cannot be multiplied'. What happened, and what is the cleanest fix?",
        ["The flattened size grew 4 times; pool globally before the head",
         "The kernels no longer fit the image; add padding to each conv",
         "The channel count doubled; halve the filters in every layer",
         "The batch grew 4 times; cut the batch size to a quarter"], 0,
        "Convolutions accept any image size. Which layer has its input size fixed when it is created?",
        "Convolution and pooling layers work on any size, so the final map is now 8x8 instead of 4x4 and the flatten "
        "gives 64 * 8 * 8 values, 4 times what the linear layer was built for. Global average pooling before the "
        "head always yields 64 values. The channel count and the batch size did not change.",
        topic="output-size", level=4),
    out("""
import torch
import torch.nn as nn

x = torch.zeros(1, 1, 28, 28)
pool = nn.MaxPool2d(2)
conv = nn.Conv2d(1, 1, kernel_size=3)
for _ in range(4):
    x = pool(x)
print(tuple(x.shape))
y = conv(x)
print(tuple(y.shape))
""",
        ["(1, 1, 1, 1)\nRuntimeError",
         "(1, 1, 1, 1)\n(1, 1, 1, 1)",
         "(1, 1, 2, 2)\nRuntimeError",
         "(1, 1, 3, 3)\n(1, 1, 1, 1)"], 0,
        "Halve four times, rounding down each time. Then ask whether a 3x3 kernel fits.",
        "28 -> 14 -> 7 -> 3 -> 1 (7 / 2 rounds down to 3). A 3x3 kernel cannot fit inside a 1x1 map without padding, "
        "so PyTorch raises RuntimeError (kernel size can't be greater than actual input size). Tracking sizes layer "
        "by layer catches a network that downsamples too often for its input.",
        topic="output-size", level=4),
    # ------------------------------------------------------------ channels-params
    fill("A convolutional layer with 32 filters produces a feature map with _____ channels (a number).",
         "32",
         "Each filter slides over the input and writes its results into its own output grid.",
         "Every filter produces one output channel, so 32 filters give 32 channels. The number of filters is the "
         "layer's `out_channels`.",
         topic="channels-params", level=1,
         analogy="Thirty-two inspectors walk through the same factory, each looking for one kind of fault. "
                 "You get thirty-two separate reports, one per inspector."),
    out("""
import torch.nn as nn

conv = nn.Conv2d(4, 6, kernel_size=3)   # 4 channels in, 6 out
print(tuple(conv.weight.shape))
""",
        ["(6, 4, 3, 3)", "(4, 6, 3, 3)", "(6, 3, 3)", "(6, 4, 3)"], 0,
        "One filter per output channel, and each filter reaches through every input channel.",
        "The weight is stored as (out_channels, in_channels, k, k) = (6, 4, 3, 3): 6 filters, each a 4 x 3 x 3 block. "
        "(4, 6, 3, 3) swaps the two channel counts, and (6, 3, 3) forgets that a filter spans all 4 input channels.",
        topic="channels-params", level=1,
        diagram="""
input: 4 channels           one filter: 4 x 3 x 3
  [ch0][ch1][ch2][ch3]        [3x3][3x3][3x3][3x3]
                              -> 1 output channel
6 filters -> 6 output channels
"""),
    tf("A single 3x3 filter applied to a 3-channel RGB image has 9 weights (ignoring the bias).", False,
       "Does the filter look at the red channel only?",
       "A filter spans every input channel, so it is a 3 x 3 x 3 block with 27 weights. Forgetting the input "
       "channels is the most common mistake when counting a convolution's parameters.",
       topic="channels-params", level=1),
    out("""
import torch.nn as nn

conv = nn.Conv2d(3, 16, kernel_size=3)
print(sum(p.numel() for p in conv.parameters()))
""",
        ["448", "432", "160", "435"], 0,
        "Weights: out x in x k x k. Then one bias for every filter.",
        "16 x 3 x 3 x 3 = 432 weights plus 16 biases = 448. 432 forgets the biases, 160 forgets the 3 input channels "
        "(16 x 9 + 16), and 435 adds a bias per input channel instead of per filter.",
        topic="channels-params", level=2),
    out("""
import torch
import torch.nn.functional as F

x = torch.ones(1, 2, 3, 3)      # 2 input channels
x[0, 1] = 2.0                   # channel 1 is all 2s
w = torch.ones(1, 2, 3, 3)      # 1 filter, all weights 1
print(F.conv2d(x, w).item())
""",
        ["27.0", "9.0", "18.0", "3.0"], 0,
        "The filter has a 3x3 slice for each input channel. What happens to the two slices' results?",
        "One output value sums over the window and over all input channels: 9 * 1 (channel 0) + 9 * 2 (channel 1) = 27. "
        "The channels are not kept apart. 9 and 18 count one channel only; 3 adds one pixel from each channel.",
        topic="channels-params", level=2,
        diagram="""
channel 0        channel 1
 1 1 1            2 2 2
 1 1 1            2 2 2
 1 1 1            2 2 2
   \\__ one filter covers both __/  -> one number
"""),
    mcq("The same `nn.Conv2d(3, 8, 3)` layer is used on 64x64 images and later on 512x512 images. How do its number "
        "of parameters and its amount of computation change?",
        ["Parameters stay the same; computation grows about 64 times",
         "Parameters grow about 64 times; computation grows about 64 times",
         "Parameters grow about 64 times; computation stays the same",
         "Parameters stay the same; computation stays the same"], 0,
        "What is stored in the layer, and how many positions does the kernel visit?",
        "The layer stores only its filters (8 x 3 x 3 x 3 weights + 8 biases), whatever the image size. The kernel "
        "visits about 64 times more positions on an image with 8 times the side, so the multiplications and the "
        "size of the output grow about 64 times.",
        topic="channels-params", level=2,
        analogy="A roller that paints a wall: the roller is the same for a small room and a hall, only the time "
                "spent rolling grows with the wall."),
    mcq("In one CNN, an early layer is `nn.Conv2d(3, 64, 3, padding=1)` working on a 224x224 map, and a late layer is "
        "`nn.Conv2d(512, 512, 3, padding=1)` working on a 14x14 map. Which layer holds more weights, and which "
        "produces more output values per image?",
        ["The late layer has more weights; the early layer has more outputs",
         "The early layer has more weights; the late layer has more outputs",
         "The late layer has more weights and it also has more outputs",
         "The early layer has more weights and it also has more outputs"], 0,
        "Weights: out x in x k x k. Outputs: channels x height x width.",
        "Early: 64 x 3 x 9 = 1,728 weights but 64 x 224 x 224, about 3.2 million, outputs. Late: 512 x 512 x 9, about "
        "2.4 million, weights but only 512 x 14 x 14, about 100 thousand, outputs. Weights follow the channel "
        "counts, outputs follow the map size, so the two budgets peak at opposite ends of the network.",
        topic="channels-params", level=3),
    out("""
import torch.nn as nn

def count(m):
    return sum(p.numel() for p in m.parameters())

conv = nn.Conv2d(16, 32, kernel_size=3, padding=1)
fc = nn.Linear(32 * 7 * 7, 10)       # head after a 7x7 map
print(count(conv), count(fc))
""",
        ["4640 15690", "4608 15680", "320 15690", "4640 330"], 0,
        "Conv: out x in x k x k + out. Linear: inputs x outputs + outputs, and its inputs are the whole flattened map.",
        "Conv: 32 x 16 x 9 + 32 = 4640. Linear: 1568 x 10 + 10 = 15690. A small dense head on a flattened map already "
        "outweighs a convolution, because it has a weight for every position of every channel. '4608 15680' forgets "
        "the biases, 320 forgets the 16 input channels and 330 forgets the 7 x 7 positions.",
        topic="channels-params", level=3),
    mcq("A model crashes inside a convolution. The error message says, in effect, that the layer's weight has size "
        "[64, 3, 3, 3] and that the input, of size [8, 32, 28, 28], was expected to have 3 channels but has 32. "
        "What has to change?",
        ["This layer's in_channels: 32, as the layer before outputs",
         "This layer's out_channels: 32, as the layer before outputs",
         "The batch size: 3, to match the weight's second number",
         "The image size: 3x3, to match the weight's last numbers"], 0,
        "Read the weight as (out, in, k, k) and the input as (batch, channels, height, width).",
        "The weight [64, 3, 3, 3] belongs to a layer built with in_channels = 3, but the tensor reaching it has 32 "
        "channels, the number of filters of the layer before. Each layer's in_channels must equal the previous "
        "layer's out_channels. The 8 is the batch size and the 28s are the map size; neither is the problem.",
        topic="channels-params", level=3),
    mcq("A stage of a CNN has two 3x3 convolutions with 64 channels in and out. To add capacity you can (A) go deeper: "
        "four such layers instead of two, or (B) go wider: keep two layers but with 128 channels in and out. "
        "Which adds more weights, and why?",
        ["B: weights grow with in x out, so doubling the width gives 4 times",
         "A: weights grow with depth squared, so doubling the depth gives 4 times",
         "A: each extra layer must store a weight for every pixel of its map",
         "Neither: doubling the depth or the width both give 2 times the weights"], 0,
        "Write k x k x in x out for one layer in each design and add up.",
        "One 64-to-64 layer has 9 x 64 x 64 = 36,864 weights. A: four layers = 147,456 (2 times the original 73,728). "
        "B: two layers of 9 x 128 x 128 = 147,456 each = 294,912 (4 times). Depth adds weights linearly; width "
        "multiplies them through both the input and the output channels.",
        topic="channels-params", level=4),
    # ------------------------------------------------------------ pooling
    mcq("A 2x2 max pool with stride 2 is applied to this 4x4 feature map (the lines mark the four windows). What is the output?",
        ["5 3 / 7 8", "2.75 1.5 / 2 4.25", "1 0 / 0 2", "1 2 / 0 4"], 0,
        "Max pooling keeps one number from each window. Which one?",
        "Take the largest value in each 2x2 window: 5 and 3 on top, 7 and 8 below. '2.75 1.5 / 2 4.25' is average "
        "pooling, '1 0 / 0 2' takes the minimum, and '1 2 / 0 4' just copies the top-left cell of each window.",
        topic="pooling", level=1,
        analogy="Like describing each street of a town by its tallest building: one number per street, and "
                "the smaller buildings are forgotten.",
        lang="text", code="""
1 3 | 2 0
5 2 | 1 3
----+----
0 0 | 4 8
7 1 | 2 3
"""),
    out("""
import torch
import torch.nn as nn

pool = nn.MaxPool2d(2)              # 2x2 window, stride 2
x = torch.zeros(1, 8, 12, 12)       # 8 channels of 12x12
print(tuple(pool(x).shape))
""",
        ["(1, 8, 6, 6)", "(1, 4, 6, 6)", "(1, 8, 11, 11)", "(1, 8, 12, 12)"], 0,
        "Pooling works on each channel on its own.",
        "Height and width are halved to 6, and the 8 channels are untouched: (1, 8, 6, 6). (1, 4, 6, 6) wrongly "
        "halves the channels too, and (1, 8, 11, 11) would be a stride of 1.",
        topic="pooling", level=1),
    tf("A max-pooling layer has no weights to learn.", True,
       "What does it compute, and does that need any numbers of its own?",
       "Pooling applies a fixed rule (take the largest, or the mean, of each window), so it has zero parameters. "
       "It changes the height and width of a feature map but adds nothing to the model's size.",
       topic="pooling", level=1),
    out("""
import torch
import torch.nn as nn

x = torch.zeros(2, 16, 7, 7)            # (batch, C, H, W)
gap = nn.AdaptiveAvgPool2d(1)           # global average pooling
y = gap(x)
print(tuple(y.shape), tuple(y.flatten(1).shape))
""",
        ["(2, 16, 1, 1) (2, 16)", "(2, 1, 7, 7) (2, 49)", "(2, 16, 1, 1) (32,)", "(2, 16, 7, 7) (2, 784)"], 0,
        "Each channel is averaged over all of its positions. flatten(1) keeps the batch axis and merges the rest.",
        "Global average pooling reduces every 7x7 channel to one number: (2, 16, 1, 1). Flattening from axis 1 gives "
        "one vector of 16 numbers per image: (2, 16). (2, 1, 7, 7) averages over the channels instead of over the "
        "positions.",
        topic="pooling", level=2),
    mcq("Many CNNs end with global average pooling followed by one small linear layer, instead of flattening the "
        "last feature map into a large linear layer. What does that buy?",
        ["Far fewer weights, and the network accepts any image size",
         "Far more weights, but the network trains in fewer epochs",
         "The same weights, but exact positions of features are kept",
         "Far fewer weights, but the network needs one fixed image size"], 0,
        "Compare the length of the vector after each choice: C numbers, or C x H x W numbers.",
        "After global average pooling the head sees C numbers instead of C x H x W, so its weight count drops by a "
        "factor of H x W and no longer depends on the image size. The price is that the exact position of a "
        "feature is averaged away.",
        topic="pooling", level=2,
        diagram="""
flatten:  (512, 7, 7) -> 25088 numbers -> big linear layer
GAP:      (512, 7, 7) ->   512 numbers -> small linear layer
"""),
    fill("A feature map has 2 channels of 2x2. Channel A holds 2, 4, 6, 8 and channel B holds 0, 0, 0, 40. Global average "
         "pooling gives the vector (5, _____). Fill in the second value (a whole number).",
         "10",
         "One average per channel, over all of that channel's positions.",
         "Each channel is averaged on its own: A gives (2 + 4 + 6 + 8) / 4 = 5 and B gives 40 / 4 = 10. The result "
         "has one number per channel, however large the map is, and a single strong response is diluted by the "
         "positions around it.",
         topic="pooling", level=2,
         analogy="A school report that gives one average mark per subject: the number of subjects fixes its "
                 "length, not the number of students."),
    out("""
import torch
import torch.nn.functional as F

def pooled(row):
    x = torch.tensor([[row]])
    return F.max_pool1d(x, 2)[0, 0].tolist()

print(pooled([1., 9., 1., 1.]))
print(pooled([9., 1., 1., 1.]))   # peak moved 1 left
print(pooled([1., 1., 9., 1.]))   # peak moved 1 right
""",
        ["[9.0, 1.0]\n[9.0, 1.0]\n[1.0, 9.0]",
         "[9.0, 1.0]\n[9.0, 1.0]\n[9.0, 1.0]",
         "[9.0, 9.0, 1.0]\n[9.0, 1.0, 1.0]\n[1.0, 9.0, 9.0]",
         "[5.0, 1.0]\n[5.0, 1.0]\n[1.0, 5.0]"], 0,
        "The windows are fixed: positions (0, 1) and (2, 3). Which window holds the peak each time?",
        "Moving the peak one step left keeps it inside the first window, so the output does not change. Moving it one "
        "step right carries it into the second window, and the output changes. Max pooling tolerates small shifts "
        "only while the feature stays inside the same window; it is not fully shift invariant.",
        topic="pooling", level=3),
    out("""
import torch
import torch.nn.functional as F

x = torch.tensor([[[[1., 5.], [3., 2.]]]], requires_grad=True)
F.max_pool2d(x, 2).sum().backward()
print(x.grad[0, 0].tolist())
x.grad = None
F.avg_pool2d(x, 2).sum().backward()
print(x.grad[0, 0].tolist())
""",
        ["[[0.0, 1.0], [0.0, 0.0]]\n[[0.25, 0.25], [0.25, 0.25]]",
         "[[0.25, 0.25], [0.25, 0.25]]\n[[0.0, 1.0], [0.0, 0.0]]",
         "[[1.0, 1.0], [1.0, 1.0]]\n[[0.25, 0.25], [0.25, 0.25]]",
         "[[0.0, 5.0], [0.0, 0.0]]\n[[0.25, 0.25], [0.25, 0.25]]"], 0,
        "Nudge one input a little and ask whether the pooled value moves, and by how much.",
        "The max is 5, so only a change to that cell changes the output: it gets gradient 1 and the others get 0. "
        "The average is (sum) / 4, so each cell gets 1/4. Max pooling routes the gradient to the winner; average "
        "pooling shares it out. The gradient is a rate of change, not the value 5 itself.",
        topic="pooling", level=3),
    mcq("A CNN with max pooling and stride-2 layers is tested on an image and on the same image shifted by one pixel. "
        "The predicted probability changes noticeably. What is the root cause?",
        ["Stride-2 windows sit on a fixed grid, so a shift regroups pixels",
         "Max pooling has weights that overfit to particular positions",
         "Convolution kernels are flipped whenever the input is shifted",
         "Batch norm recomputes its statistics for each shifted input"], 0,
        "A 2x2 pool pairs up columns (0, 1), (2, 3), ... Which columns are paired after a 1-pixel shift?",
        "A stride-2 layer computes its windows only at every second position. After a shift of one pixel, pixels "
        "that shared a window are split between two windows, so the new output is not a shifted copy of the old "
        "one (an output cell cannot move by half a cell). This is aliasing. A stride-1 convolution is equivariant; "
        "downsampling breaks it. Blurring before downsampling, or shift augmentation, reduces the effect.",
        topic="pooling", level=4),
    # ------------------------------------------------------------ receptive-field
    mcq("What is the receptive field of one value in a CNN's feature map?",
        ["The region of the input image that can affect that value",
         "The number of weights in the kernel that produced that value",
         "The region of the next layer's map that this value feeds into",
         "The number of channels in the layer that produced that value"], 0,
        "'Field' as in field of view.",
        "The receptive field is the patch of the original input that the value depends on. Pixels outside it "
        "cannot change the value, however they are set. It is measured on the input, not in weights or channels.",
        topic="receptive-field", level=1,
        analogy="Looking through a cardboard tube: the receptive field is the part of the scene you can see "
                "through it. Anything outside the circle cannot affect what you see."),
    fill("Two 3x3 convolutions (stride 1) are stacked. One output value of the second layer depends on a patch of the "
         "original input that is _____ pixels wide (a number).",
         "5",
         "The second layer reads 3 neighbouring values of the first, and each of those reads 3 neighbouring inputs that overlap.",
         "The first layer's values each see 3 inputs. Three neighbouring ones together cover 3 + 1 + 1 = 5 inputs, so "
         "the second layer's receptive field is 5 wide (5x5 in 2D). Each extra 3x3 layer adds 2.",
         topic="receptive-field", level=1,
         diagram="""
input :   x x x x x      <- 5 pixels
layer1:     a a a        <- each a sees 3 inputs
layer2:       b          <- b sees the 3 a's
"""),
    out("""
r = 1                      # one input pixel sees itself
for k in [5, 3, 3]:        # kernel sizes, all stride 1
    r += k - 1
print(r)
""",
        ["9", "11", "45", "8"], 0,
        "Each stride-1 layer widens the field by its kernel size minus 1.",
        "Start at 1, then add k - 1 for each layer: 1 + 4 + 2 + 2 = 9, so the third layer sees a 9x9 patch. "
        "11 adds the kernel sizes, 45 multiplies them, and 8 forgets to start from 1.",
        topic="receptive-field", level=2),
    tf("Three stacked 3x3 convolutions (stride 1) give one output value the same 7x7 receptive field as a single "
       "7x7 convolution.", True,
       "Add 2 for each 3x3 layer, starting from 1.",
       "1 + 2 + 2 + 2 = 7. The stack sees the same 7x7 area as one large kernel, but with three non-linearities in "
       "between and 3 x 9 = 27 weights per channel pair instead of 49. That is why modern CNNs prefer stacks of "
       "small kernels.",
       topic="receptive-field", level=2),
    fill("After one 2x2 max pool with stride 2, neighbouring values of the map are 2 input pixels apart. A 3x3 "
         "convolution placed after it therefore widens the receptive field by _____ input pixels, not by 2 (a number).",
         "4",
         "The kernel still reaches 1 cell to each side, but how many input pixels is one cell now?",
         "A layer adds (k - 1) x jump, where the jump is the spacing of its input cells measured in input pixels. "
         "After a stride-2 pool the jump is 2, so a 3x3 layer adds 2 x 2 = 4. Downsampling makes later layers grow "
         "the receptive field faster.",
         topic="receptive-field", level=2),
    out("""
r, jump = 1, 1
for k, s in [(3, 1), (3, 2), (3, 1)]:   # (kernel, stride)
    r = r + (k - 1) * jump
    jump = jump * s
print(r, jump)
""",
        ["9 2", "7 2", "11 2", "9 1"], 0,
        "A layer's own stride changes the jump only for the layers after it.",
        "Layer 1: r = 1 + 2*1 = 3. Layer 2: r = 3 + 2*1 = 5, and its stride makes the jump 2. Layer 3: r = 5 + 2*2 = 9. "
        "7 ignores the stride. 11 applies the stride to its own layer too early (3 + 2*2 = 7, then 7 + 2*2 = 11).",
        topic="receptive-field", level=3),
    out("""
import torch
import torch.nn.functional as F

x = torch.zeros(1, 1, 9, 9, requires_grad=True)
w = torch.ones(1, 1, 3, 3)
y = F.conv2d(F.conv2d(x, w), w)      # two 3x3 layers
y[0, 0, 2, 2].backward()             # one output value
print(int((x.grad != 0).sum()))
""",
        ["25", "9", "18", "81"], 0,
        "The gradient is non-zero exactly at the input pixels that can change this one output value.",
        "The gradient of one output with respect to the input is non-zero only inside its receptive field. Two "
        "stacked 3x3 layers see 5x5 = 25 pixels. 9 is one layer's field, 18 adds the two kernels' weights, and 81 "
        "is the whole image. This gradient trick measures the receptive field of any network.",
        topic="receptive-field", level=3),
    mcq("A 3x3 kernel is used with dilation 2. How many weights does it have, and how large an area of its input does it cover?",
        ["9 weights, covering a 5x5 area",
         "25 weights, covering a 5x5 area",
         "9 weights, covering a 6x6 area",
         "9 weights, covering a 3x3 area"], 0,
        "Dilation spreads the kernel's cells apart; it does not add cells.",
        "Dilation 2 leaves a gap of one pixel between kernel cells, so 3 cells span 5 pixels: a 5x5 area read with "
        "only 9 weights. The skipped pixels are not used by this kernel. Dilation is a cheap way to enlarge the "
        "receptive field without pooling.",
        topic="receptive-field", level=3,
        diagram="""
dilation 1        dilation 2
w w w             w . w . w
w w w             . . . . .
w w w             w . w . w
                  . . . . .
                  w . w . w
"""),
    mcq("A CNN must classify lesions about 200 pixels wide in 512x512 scans. Its last convolution has a receptive field "
        "of 67 pixels, and it is followed by global average pooling. The model does well on small lesions and badly "
        "on large ones. What is the most direct fix?",
        ["Enlarge the receptive field: more stride, depth or dilation",
         "Shrink the receptive field: fewer layers and less pooling",
         "Enlarge the classifier head: more units in the linear layer",
         "Shrink the batch: fewer scans in each training step"], 0,
        "Can any single unit see a whole 200-pixel lesion?",
        "Each unit sees a 67-pixel window, so no unit ever views a large lesion as a whole; it only sees pieces of "
        "texture. Adding downsampling, more layers or dilated convolutions widens the field. A bigger head cannot "
        "recover what the features never saw.",
        topic="receptive-field", level=4),
    mcq("A unit deep in a stack of many small-kernel convolutions has a theoretical receptive field of 200x200 pixels. "
        "How is the influence of the pixels inside that field on the unit typically distributed?",
        ["Central pixels count most; influence fades towards the edge",
         "All pixels count equally; influence is flat across the field",
         "Edge pixels count most; influence fades towards the centre",
         "Corner pixels count most; influence is zero everywhere else"], 0,
        "Count the paths through the layers from a central pixel to the unit, and from a pixel at the very corner.",
        "A central pixel reaches the unit through many overlapping kernel positions in every layer; a pixel in the "
        "corner of the field has a single path. Measured gradients show the same picture: the influence falls off "
        "from the centre roughly like a bell curve, so the 'effective' receptive field is clearly smaller than the "
        "theoretical one. Plan for a theoretical field well larger than the object.",
        topic="receptive-field", level=4),
    # ------------------------------------------------------------ efficient-convs
    mcq("A 1x1 convolution has a kernel that covers a single pixel position. What does it do?",
        ["Mixes the channels at each pixel position",
         "Mixes each pixel with its eight neighbours",
         "Copies its input through without any change",
         "Halves the height and width of the map"], 0,
        "A feature map has many channels stacked at every pixel position.",
        "At each position the 1x1 kernel takes a weighted sum over all the input channels, so every output channel "
        "is a new combination of the input channels. It sees no neighbours, and it leaves the height and width as "
        "they are.",
        topic="efficient-convs", level=1,
        diagram="""
one pixel position, 4 input channels
  [c0]
  [c1]   --- w0*c0 + w1*c1 + w2*c2 + w3*c3 --->  one output
  [c2]                                           value
  [c3]
"""),
    out("""
import torch
import torch.nn as nn

conv = nn.Conv2d(64, 16, kernel_size=1)
x = torch.zeros(1, 64, 10, 10)
print(tuple(conv(x).shape))
""",
        ["(1, 16, 10, 10)", "(1, 64, 10, 10)", "(1, 16, 8, 8)", "(1, 16, 1, 1)"], 0,
        "Use size - kernel + 1 with a kernel of 1, and remember what sets the channel count.",
        "A 1x1 kernel fits at every position (10 - 1 + 1 = 10), so the height and width stay 10. The 16 filters give "
        "16 channels. This is the standard way to cut the channel count. (1, 16, 8, 8) would be a 3x3 kernel.",
        topic="efficient-convs", level=1),
    out("""
import torch.nn as nn

conv = nn.Conv2d(256, 64, kernel_size=1)
print(sum(p.numel() for p in conv.parameters()))
""",
        ["16448", "16384", "147520", "320"], 0,
        "out x in x 1 x 1, plus one bias per output channel.",
        "64 x 256 x 1 x 1 = 16384 weights plus 64 biases = 16448. A 3x3 layer between the same channel counts "
        "would need 147520, nine times the weights. 16384 forgets the biases; 320 adds the channel counts "
        "instead of multiplying them.",
        topic="efficient-convs", level=2),
    out("""
import torch.nn as nn

dw = nn.Conv2d(16, 16, kernel_size=3, groups=16, bias=False)
print(tuple(dw.weight.shape), dw.weight.numel())
""",
        ["(16, 1, 3, 3) 144", "(16, 16, 3, 3) 2304", "(1, 16, 3, 3) 144", "(16, 1, 3, 3) 2304"], 0,
        "With groups equal to the channel count, each filter reads only one input channel.",
        "This is a depthwise convolution: 16 filters, each seeing just its own single channel, so the weight is "
        "(16, 1, 3, 3) with 16 x 9 = 144 values. An ordinary 16-to-16 convolution has (16, 16, 3, 3) = 2304.",
        topic="efficient-convs", level=2),
    fill("A depthwise-separable convolution is a depthwise convolution followed by a pointwise convolution, whose "
         "square kernel is _____ pixel(s) wide (a number).",
         "1",
         "'Pointwise' means it looks at one point at a time.",
         "The depthwise step filters each channel spatially but never mixes channels. The pointwise 1x1 convolution "
         "then mixes the channels and sets the output channel count.",
         topic="efficient-convs", level=2,
         analogy="Two specialists instead of one generalist: the first cleans each ingredient separately, the "
                 "second only mixes them. Neither does the other's job."),
    out("""
import torch.nn as nn

def count(m):
    return sum(p.numel() for p in m.parameters())

full = nn.Conv2d(64, 128, 3, bias=False)
dw = nn.Conv2d(64, 64, 3, groups=64, bias=False)   # depthwise
pw = nn.Conv2d(64, 128, 1, bias=False)             # pointwise
sep = count(dw) + count(pw)
print(count(full), sep, count(full) // sep)
""",
        ["73728 8768 8", "73728 45056 1", "73728 704 104", "73728 8192 9"], 0,
        "Full: k*k*in*out. Depthwise: k*k per channel. Pointwise: in*out.",
        "Full: 9 x 64 x 128 = 73728. Depthwise: 9 x 64 = 576. Pointwise: 64 x 128 = 8192. Together 8768, about 8 "
        "times fewer. 45056 counts the depthwise layer as a full 64-to-64 convolution, 704 counts the pointwise "
        "layer as 128 weights, and 8192 leaves the depthwise layer out.",
        topic="efficient-convs", level=3),
    mcq("A plain 3x3 convolution from `C` to `C` channels has `9 x C x C` weights. A bottleneck replaces it by a 1x1 layer "
        "from `C` to `C/4` channels, a 3x3 layer on `C/4` channels and a 1x1 layer back to `C` (no biases). "
        "About how many weights does the bottleneck have?",
        ["1.06 x C x C, over 8 times fewer",
         "0.56 x C x C, exactly 16 times fewer",
         "2.25 x C x C, exactly 4 times fewer",
         "9.5 x C x C, slightly more than before"], 0,
        "Write each of the three layers as k x k x in x out with in and out in terms of C, then add.",
        "Squeeze: C x C/4 = 0.25 C^2. The 3x3 layer: 9 x C/4 x C/4 = 0.5625 C^2, because both its input and its "
        "output are 4 times narrower. Expand: 0.25 C^2. Total 1.0625 C^2 against 9 C^2, about 8.5 times fewer. "
        "0.56 forgets the two 1x1 layers, 2.25 narrows only one side of the 3x3 layer, and 9.5 keeps the 3x3 "
        "layer at full width.",
        topic="efficient-convs", level=3,
        analogy="Zipping a folder before a slow upload and unzipping it afterwards: the costly step handles "
                "far less data.",
        diagram="""
plain:       C --[3x3]--> C
bottleneck:  C --[1x1]--> C/4 --[3x3]--> C/4 --[1x1]--> C
                squeeze        cheap 3x3        expand
"""),
    mcq("A network is built only from depthwise 3x3 convolutions (`groups` equal to the channel count), with no 1x1 "
        "layers in between. What can it not do?",
        ["Combine information from different channels",
         "Combine information from neighbouring pixels",
         "Reduce the height and width of the feature map",
         "Apply a non-linearity after each of its layers"], 0,
        "Follow channel 0 through the network. Which channels can ever influence it?",
        "A depthwise filter reads only its own channel, so channel 0 of the output depends on channel 0 of the input "
        "alone, layer after layer. An edge map and a colour map could never be combined into 'red edge'. The "
        "pointwise 1x1 layer exists to do that mixing.",
        topic="efficient-convs", level=3),
    out("""
import torch
import torch.nn as nn
conv = nn.Conv2d(3, 2, kernel_size=1)
lin = nn.Linear(3, 2)
with torch.no_grad():                         # same weights
    lin.weight.copy_(conv.weight.view(2, 3))
    lin.bias.copy_(conv.bias)
x = torch.arange(12.).view(1, 3, 2, 2)
a = conv(x)
b = lin(x.permute(0, 2, 3, 1)).permute(0, 3, 1, 2)
print(torch.allclose(a, b, atol=1e-5), tuple(a.shape))
""",
        ["True (1, 2, 2, 2)", "False (1, 2, 2, 2)", "True (1, 3, 2, 2)", "False (1, 2, 1, 1)"], 0,
        "The permute moves the channels to the last axis, so the linear layer is applied to each pixel's channel vector.",
        "With the same weights, a 1x1 convolution and a linear layer applied to every pixel's channel vector give "
        "the same numbers: a 1x1 convolution is a small fully connected layer shared across positions. The output "
        "has 2 channels and the 2x2 size is unchanged.",
        topic="efficient-convs", level=4),
    mcq("A team replaces every 3x3 convolution with a depthwise-separable one. The weights and the multiply-add count "
        "fall about 8 times, but the measured time per image falls much less than 8 times. Which explanation holds "
        "in general?",
        ["Run time also depends on memory traffic and how well a layer runs in parallel",
         "Run time follows the multiply-add count exactly, so the timer must be at fault",
         "Run time follows the weight count only, and the 1x1 layers added more weights",
         "Run time of depthwise layers is fixed, as every framework runs them on the CPU"], 0,
        "The block now has two layers where there was one, and each does very little arithmetic per value it reads and writes.",
        "Multiply-adds are a proxy for speed, not a measurement. Time is also spent reading and writing feature "
        "maps (the separable block writes an extra one), on per-layer overhead, and it depends on how well the "
        "hardware and its libraries parallelise each layer type. How much of the 8 times survives differs from "
        "device to device, so time the model on the hardware it will run on.",
        topic="efficient-convs", level=4),
    # ------------------------------------------------------------ classic-nets
    mcq("LeNet, an early CNN that read handwritten digits, set a layout that image classifiers still follow. Which one?",
        ["Convolution and pooling layers first, dense layers last",
         "Dense layers first, convolution and pooling layers last",
         "Dense layers only, with one layer for each image row",
         "Pooling layers only, with no learned weights anywhere"], 0,
        "Features have to be found before they can be combined into a decision.",
        "LeNet alternates convolution and pooling to turn pixels into features, then uses fully connected (dense) "
        "layers to turn the features into a class. Later networks changed the size and the details, not this order.",
        topic="classic-nets", level=1,
        analogy="An assembly line: the stations that shape the parts come first, and the inspection desk "
                "that passes the verdict comes last.",
        diagram="""
image -> conv -> pool -> conv -> pool -> dense -> class
         \\_____ find features _____/     \\decide/
"""),
    fill("In a typical classification CNN, each time the feature map's height and width are halved, the number of "
         "channels is usually made _____ (type one of these two words: larger, smaller).",
         "larger",
         "Deeper layers look for many more kinds of pattern than 'edge' or 'blob'.",
         "As the map shrinks, the channel count grows (for example 64, 128, 256). Deeper layers describe richer "
         "patterns, which needs more channels, and the smaller map keeps the computation affordable.",
         topic="classic-nets", level=1,
         diagram="""
(3, 224, 224) -> (64, 112, 112) -> (128, 56, 56)
 channels:  3        64                128
 H x W:   224       112                 56
"""),
    mcq("AlexNet scaled the LeNet pattern up to a large photo dataset using ReLU, dropout, data augmentation and GPU "
        "training. Most of its weights sat in big dense layers that could simply memorise the training photos. "
        "Which two ingredients were there to stop that?",
        ["Dropout and augmentation",
         "ReLU and GPU training",
         "ReLU and augmentation",
         "Dropout and GPU training"], 0,
        "Sort the four into 'makes training fast enough' and 'makes memorising harder'.",
        "Dropout switches off random units so the dense layers cannot rely on memorised detail, and augmentation "
        "(crops, flips) shows every photo in many versions. ReLU and GPUs solved a different problem: ReLU does "
        "not saturate, so a deep network trains quickly, and GPUs made the computation feasible at all.",
        topic="classic-nets", level=2),
    mcq("What is the design rule that VGG made popular?",
        ["Stack small 3x3 convs; double the channels when the map halves",
         "Use one very large kernel per stage; keep the channels fixed",
         "Run 1x1, 3x3 and 5x5 kernels side by side inside one layer",
         "Replace the convolutions by attention over image patches"], 0,
        "It is the most uniform of the classic designs: one kernel size everywhere.",
        "VGG uses only 3x3 convolutions, stacked in blocks, with a pooling layer between blocks and the channel "
        "count doubling after each pool. Several small kernels see as much as one large kernel, with fewer weights "
        "and more non-linearities. Kernels side by side is the Inception idea.",
        topic="classic-nets", level=2),
    mcq("Plain networks became harder to train as they grew past a few dozen layers. What did ResNet add that made "
        "networks with a hundred layers or more trainable?",
        ["Skip connections: a block outputs F(x) + x",
         "Larger kernels: a block uses 11x11 filters",
         "Extra pooling: a block halves the map twice",
         "No activations: a block is purely linear"], 0,
        "Think about the gradient on its way back through a hundred layers.",
        "A residual block adds its input to its output, so the layers only have to learn a correction F(x), and "
        "gradients can flow straight through the '+ x' path to early layers.",
        topic="classic-nets", level=2,
        analogy="Like editing a document with tracked changes: each reviewer adds corrections to the existing "
                "text instead of rewriting the whole page."),
    tf("From AlexNet to VGG to ResNet, the main trend was towards larger convolution kernels in fewer layers.", False,
       "Compare a first layer with an 11x11 kernel to a network made almost entirely of 3x3 kernels.",
       "The trend went the other way: smaller kernels (mostly 3x3) and many more layers. Stacked small kernels reach "
       "the same receptive field with fewer weights and more non-linearities.",
       topic="classic-nets", level=2),
    out("""
import torch.nn as nn

def count(m):
    return sum(p.numel() for p in m.parameters())

two_small = nn.Sequential(nn.Conv2d(64, 64, 3, bias=False),
                          nn.Conv2d(64, 64, 3, bias=False))
one_big = nn.Conv2d(64, 64, 5, bias=False)
print(count(two_small), count(one_big))
""",
        ["73728 102400", "36864 102400", "73728 20480", "1152 1600"], 0,
        "Both see a 5x5 area. Count k x k x 64 x 64 for each layer.",
        "Two 3x3 layers: 2 x 9 x 64 x 64 = 73728. One 5x5 layer: 25 x 64 x 64 = 102400. The stack covers the same "
        "5x5 area with about 28% fewer weights and an extra non-linearity between the layers. 36864 counts one "
        "layer only, 20480 multiplies by 5 instead of 25, and '1152 1600' forgets the 64 input channels.",
        topic="classic-nets", level=3),
    mcq("A VGG-style network ends its convolutions with a (512, 7, 7) feature map, flattens it and feeds a dense layer "
        "of 4096 units. Where do most of the network's weights sit?",
        ["In the first dense layer after the flatten",
         "In the first convolution on the RGB image",
         "In the last 3x3 convolution before the flatten",
         "In the pooling layers between the conv blocks"], 0,
        "Work out inputs x outputs for the dense layer and 9 x in x out for a 512-channel convolution.",
        "The dense layer has 512 x 7 x 7 x 4096, about 103 million weights. A 512-to-512 3x3 convolution has about "
        "2.4 million, and pooling has none. Later designs remove this cost with global average pooling before a "
        "single small dense layer.",
        topic="classic-nets", level=3),
    mcq("The opening layers of ResNet for 224x224 photos are a 7x7 convolution with stride 2 and padding 3, then a "
        "pooling layer with stride 2. Someone reuses the network unchanged on 32x32 images and gets poor accuracy. Why?",
        ["Those layers leave only 8x8, discarding detail too early",
         "Those layers leave 32x32, so nothing is ever downsampled",
         "The 7x7 kernel is larger than the image, so it reads zeros",
         "Those layers need 224 channels, and small images have 3"], 0,
        "Divide the side by each stride and see what the rest of the network receives.",
        "Stride 2 twice turns 32 into 8 before any real feature extraction, and the later stages shrink it to 1x1 "
        "almost immediately. On 224x224 the same layers sensibly cut the cost of huge early maps. For small images, "
        "use a 3x3 stride-1 first layer and no pooling there: match the downsampling to the input size.",
        topic="classic-nets", level=4),
    # ------------------------------------------------------------ norm-dropout
    mcq("A model has `nn.Conv2d(3, 32, kernel_size=3)` and you want batch normalisation right after it, on batches of "
        "64 images. Which layer fits?",
        ["nn.BatchNorm2d(32)", "nn.BatchNorm2d(3)", "nn.BatchNorm2d(64)", "nn.BatchNorm2d(9)"], 0,
        "Batch norm keeps one set of statistics per channel of the tensor it receives.",
        "The convolution outputs 32 channels, and BatchNorm2d takes the number of channels of its input: 32. "
        "3 is the convolution's input channels, 64 is the batch size and 9 is the kernel's area; none of them is "
        "what batch norm needs.",
        topic="norm-dropout", level=1),
    out("""
import torch
import torch.nn as nn

bn = nn.BatchNorm2d(16)
x = torch.zeros(8, 16, 20, 20)
n_params = sum(p.numel() for p in bn.parameters())
print(tuple(bn(x).shape), n_params)
""",
        ["(8, 16, 20, 20) 32", "(8, 16, 20, 20) 12800", "(8, 16, 20, 20) 16", "(8, 16, 1, 1) 32"], 0,
        "One learnable scale and one learnable shift per channel, whatever the map size.",
        "Batch norm keeps the shape and learns 2 numbers per channel: 16 scales + 16 shifts = 32. The 20x20 size "
        "plays no part, so 12800 (2 per channel per pixel) is wrong. 16 counts only the scales.",
        topic="norm-dropout", level=2),
    mcq("Why does `BatchNorm2d` keep one mean and variance per channel, and not one per pixel position of each channel?",
        ["A channel is one filter's response everywhere, so it shares one scale",
         "A channel holds one image of the batch, so it must be scaled alone",
         "Statistics per pixel position cannot be computed without the labels",
         "Statistics per pixel position would make the layer's output smaller"], 0,
        "What produced all the values of one channel?",
        "Every value in a channel comes from the same filter applied at a different position, so the values are the "
        "same kind of measurement and should be normalised alike. Per-position statistics would treat positions "
        "differently and break the 'same detector everywhere' property of convolution, with far noisier estimates.",
        topic="norm-dropout", level=2,
        analogy="One thermometer carried through many rooms is calibrated once, as an instrument, not "
                "separately for every room it visits."),
    fill("`nn.BatchNorm2d` receives a batch of shape (N, C, H, W) = (16, 64, 8, 8) in training mode. Each channel's mean "
         "is an average over _____ values (a number).",
         "1024",
         "For one channel, count the images and the positions inside each image.",
         "A channel's mean is taken over the batch and over every position: 16 x 8 x 8 = 1024 values. That is many "
         "more than the 16 a fully connected layer's batch norm would see, so the statistics of a CNN are steadier.",
         topic="norm-dropout", level=2),
    out("""
import torch

x = torch.arange(16.).view(2, 2, 2, 2)    # (N, C, H, W)
print(x.mean(dim=(0, 2, 3)).tolist())     # batch norm's means
""",
        ["[5.5, 9.5]", "[3.5, 11.5]", "[7.5]", "[1.5, 5.5, 9.5, 13.5]"], 0,
        "Channel 0 holds the values 0 to 3 (first image) and 8 to 11 (second image).",
        "Averaging over the batch, height and width leaves one mean per channel. Channel 0: mean of 0-3 and 8-11 = 5.5. "
        "Channel 1: mean of 4-7 and 12-15 = 9.5. [3.5, 11.5] is one mean per image, [7.5] is one mean for "
        "everything, and four values is one per image and channel.",
        topic="norm-dropout", level=3,
        diagram="""
           channel 0     channel 1
image 0    0 1 2 3       4 5 6 7
image 1    8 9 10 11     12 13 14 15
           \\__ one mean __/  \\__ one mean __/
"""),
    tf("In training mode, `nn.BatchNorm2d` raises an error when the batch holds a single image, even if the feature "
       "map is 8x8.", False,
       "How many values does one channel contain when N = 1 and the map is 8x8?",
       "Each channel still has 1 x 8 x 8 = 64 values, enough for a mean and a variance, so the layer runs. "
       "(The statistics are noisy, and the error does appear for a 1x1 map with one image, where a channel has "
       "a single value.)",
       topic="norm-dropout", level=3),
    tf("When a convolution is followed directly by batch norm, creating the convolution with `bias=False` loses "
       "nothing.", True,
       "What does batch norm do to any constant added to a whole channel?",
       "Batch norm subtracts each channel's mean, which removes any constant the bias added, and then applies its "
       "own learnable shift. The convolution's bias would be a wasted parameter, so conv-BN blocks are normally "
       "built with bias=False.",
       topic="norm-dropout", level=3),
    out("""
import torch
import torch.nn as nn

torch.manual_seed(0)
x = torch.ones(1, 8, 4, 4)
drop = nn.Dropout2d(p=0.5)          # a new module is in train mode
y = drop(x)
sums = y.sum(dim=(2, 3))[0].tolist()   # one sum per channel
print(sorted(set(sums)))
""",
        ["[0.0, 32.0]", "[0.0, 16.0]", "[16.0]", "[0.0, 2.0]"], 0,
        "Dropout2d decides once per channel, and the survivors are scaled by 1 / (1 - p).",
        "Dropout2d zeroes whole channels. A dropped channel sums to 0; a kept one has 16 values, each scaled to "
        "1 / 0.5 = 2, so it sums to 32. No channel is partly dropped, which is why only two sums appear. "
        "[0.0, 16.0] forgets the rescaling and [16.0] is what eval mode would give.",
        topic="norm-dropout", level=3,
        diagram="""
Dropout   (single values)     Dropout2d (whole channels)
 ch0: 2 0 2 2                  ch0: 2 2 2 2   kept
 ch1: 0 2 0 2                  ch1: 0 0 0 0   dropped
 ch2: 2 2 0 0                  ch2: 2 2 2 2   kept
"""),
    mcq("Ordinary dropout, which zeroes single values, regularises the dense head of a CNN well but has little effect "
        "when applied to convolutional feature maps. Why?",
        ["Neighbouring values are correlated, so little information is lost",
         "Feature maps are too small for any of their values to be dropped",
         "Convolution layers have too few weights to overfit in the first place",
         "Dropped values change the size of the map that the next layer sees"], 0,
        "If one value of a smooth map is erased, how well can its neighbours stand in for it?",
        "Nearby positions of a feature map carry almost the same information, so when one value is zeroed the next "
        "layer can read it off the neighbours and the network is hardly disturbed. Dropping a whole channel "
        "(Dropout2d) or a block of positions removes information for real.",
        topic="norm-dropout", level=3,
        analogy="Blacking out single letters in a sentence barely stops you reading it. Blacking out whole words does."),
    mcq("A segmentation CNN on large images fits only 2 images per GPU. It uses batch norm, and two things are observed: "
        "the training loss jumps around from step to step, and the model scores worse in eval mode than in train mode "
        "on the same images. Which change targets the cause?",
        ["Replace batch norm with group norm, which ignores the batch size",
         "Replace batch norm with dropout, which also normalises the values",
         "Double the learning rate to average out the noisy statistics",
         "Remove every bias term so that the batch statistics settle down"], 0,
        "Where does batch norm get its mean and variance in train mode, and where in eval mode?",
        "With 2 images the batch statistics are noisy and differ from the running averages used in eval mode. Group "
        "norm normalises each image over groups of its own channels, so it behaves the same for any batch size and "
        "in both modes. Dropout does not normalise, and a higher learning rate amplifies the noise.",
        topic="norm-dropout", level=4),
    tf("In eval mode a `BatchNorm2d` layer is a fixed scale and shift per channel, so it can be merged ('folded') "
       "into the weights and bias of the convolution before it, leaving one layer at inference time.", True,
       "In eval mode, do the mean and variance used depend on the input?",
       "In eval mode batch norm computes y = gamma * (x - running_mean) / sqrt(running_var + eps) + beta with all "
       "five quantities fixed, which is a per-channel a * x + b. Scaling each filter by a and adjusting its bias "
       "gives the same output from the convolution alone, a standard deployment optimisation.",
       topic="norm-dropout", level=4),
    # ------------------------------------------------------------ beyond-classification
    mcq("A self-driving system needs to know exactly which pixels of a camera frame are road. This task is semantic "
        "segmentation. What does such a network output?",
        ["One class label for every pixel of the image",
         "One class label for the image as a whole",
         "One box and one label for every object found",
         "One sentence that describes the whole scene"], 0,
        "'Segment' means cutting the image into regions.",
        "Segmentation classifies every pixel (road, car, sky, ...), so the output has the image's height and width. "
        "One label for the image is classification, and boxes with labels is object detection.",
        topic="beyond-classification", level=1,
        diagram="""
classification    detection          segmentation
  "street"        +-----+ car        r r r c c s s
                  |     |            r r r c c s s
                  +-----+            r r r r r s s
 one label        boxes + labels     a label per pixel
"""),
    fill("An object detector marks each object with a rectangle called a bounding box. Written as two opposite corners "
         "(x1, y1, x2, y2), one box takes _____ numbers (a number, in digits).",
         "4",
         "Count the coordinates in the brackets.",
         "A box is 4 numbers: two corners, or equivalently a centre plus a width and a height. A detector predicts "
         "these 4 numbers together with a class score for every object.",
         topic="beyond-classification", level=1),
    out("""
# box A is 2 x 2 and lies completely inside box B, which is 4 x 4
inter = 2 * 2
area_a = 2 * 2
area_b = 4 * 4
union = area_a + area_b - inter
print(inter / union)
""",
        ["0.25", "1.0", "0.2", "0.5"], 0,
        "IoU = overlap area / area covered by either box. The overlap is counted once in the union.",
        "Overlap = 4. Union = 4 + 16 - 4 = 16. IoU = 4 / 16 = 0.25. Even though A lies entirely inside B, the IoU is "
        "low because B covers a lot that A does not. 1.0 divides by A's area, 0.2 forgets to subtract the overlap, "
        "and 0.5 compares the side lengths instead of the areas.",
        topic="beyond-classification", level=2,
        diagram="""
+-----------+
| B         |
|   +---+   |
|   | A |   |
|   +---+   |
+-----------+
"""),
    mcq("Two boxes are 2x2 squares. Box B is box A moved 1 unit to the right, so they share a strip 1 wide and 2 high. "
        "What is their IoU (intersection over union)?",
        ["1/3", "1/2", "1/4", "2/3"], 0,
        "Find the overlap area, then the area covered by at least one of the boxes.",
        "Overlap = 1 x 2 = 2. Union = 4 + 4 - 2 = 6. IoU = 2/6 = 1/3. Half of each box overlaps, but IoU is not 1/2: "
        "that divides by one box instead of the union. 1/4 divides by the sum of the areas without removing the "
        "double-counted overlap.",
        topic="beyond-classification", level=2,
        analogy="Two neighbours each claim a plot of land. IoU is the disputed strip divided by all the "
                "land that either of them claims.",
        diagram="""
+---+---+---+
| A |A+B| B |     each box: 2 wide, 2 high
|   |   |   |     shared strip: 1 wide, 2 high
+---+---+---+
"""),
    out("""
import torch
import torch.nn as nn

head = nn.Conv2d(16, 5, kernel_size=1)    # 5 classes
feats = torch.zeros(2, 16, 32, 32)
scores = head(feats)
labels = scores.argmax(dim=1)             # best class per pixel
print(tuple(scores.shape), tuple(labels.shape))
""",
        ["(2, 5, 32, 32) (2, 32, 32)", "(2, 5) (2,)", "(2, 5, 32, 32) (2, 5)", "(2, 1, 32, 32) (2, 32, 32)"], 0,
        "A segmentation head gives a score for each class at each pixel. argmax over dim 1 removes that axis.",
        "The 1x1 convolution outputs one channel per class at every position: (2, 5, 32, 32). Taking the argmax over "
        "the class axis gives one label per pixel: (2, 32, 32). '(2, 5) (2,)' is the shape of an image classifier's "
        "output.",
        topic="beyond-classification", level=2),
    tf("Two boxes that do not overlap at all still get an IoU above 0 if they lie close to each other.", False,
       "What is the numerator of IoU when the boxes share no area?",
       "IoU = overlap / union. With no overlap the numerator is 0, so the IoU is exactly 0 whether the boxes are 1 "
       "pixel or 500 pixels apart. That is a known weakness of IoU as a training signal: it cannot tell a near "
       "miss from a far one.",
       topic="beyond-classification", level=2),
    out("""
import torch
import torch.nn.functional as F

x = torch.tensor([[[1., 2., 3.]]])
k = torch.ones(1, 1, 2)
print(F.conv_transpose1d(x, k, stride=2)[0, 0].tolist())
print(F.conv_transpose1d(x, k, stride=1)[0, 0].tolist())
""",
        ["[1.0, 1.0, 2.0, 2.0, 3.0, 3.0]\n[1.0, 3.0, 5.0, 3.0]",
         "[3.0]\n[3.0, 5.0]",
         "[1.0, 1.0, 2.0, 2.0, 3.0, 3.0]\n[1.0, 2.0, 3.0]",
         "[1.0, 0.0, 2.0, 0.0, 3.0, 0.0]\n[1.0, 3.0, 5.0, 3.0]"], 0,
        "Each input value writes (value x kernel) into the output, `stride` cells after the previous one. Overlaps add.",
        "A transposed convolution stamps a scaled copy of the kernel for every input value. Stride 2 with a kernel "
        "of 2: the stamps [1, 1], [2, 2], [3, 3] sit side by side. Stride 1: they overlap by one cell and the "
        "overlaps add: [1, 1+2, 2+3, 3]. '[3.0] / [3.0, 5.0]' is what an ordinary convolution would give.",
        topic="beyond-classification", level=3,
        analogy="A rubber stamp pressed once per input value, moving `stride` cells each time; where two prints "
                "overlap, the ink adds up."),
    fill("A transposed convolution with kernel size 4 and stride 2 (no padding) is applied to a feature map whose side "
         "is 5. The output side is _____ (a number).",
         "12",
         "The 5 stamps start 2 cells apart; the last one still needs room for its whole kernel.",
         "Output side = (n - 1) x stride + kernel = 4 x 2 + 4 = 12. The first four stamps each advance 2 cells and "
         "the last one occupies 4. It is the ordinary size formula read backwards: a 4-wide, stride-2 convolution "
         "turns 12 into 5.",
         topic="beyond-classification", level=3),
    mcq("Segmentation networks shaped like an encoder followed by a decoder often pass the encoder's early, "
        "high-resolution feature maps across to the decoder. What is that for?",
        ["To bring back fine detail that was lost by downsampling",
         "To bring down the number of classes that are predicted",
         "To make the output map smaller than the input image",
         "To remove the need for a loss value at every pixel"], 0,
        "After several stride-2 steps, what does a small feature map no longer know about an object's outline?",
        "Downsampling keeps what is in the image but blurs where exactly it is. Upsampling alone cannot invent the "
        "lost outlines, so the decoder is given the encoder's high-resolution maps, which still hold sharp edges, "
        "and combines them with the deep, semantic features.",
        topic="beyond-classification", level=3,
        diagram="""
encoder                      decoder
64x64 ---------------------> 64x64   (sharp edges passed on)
   32x32 ---------------> 32x32
      16x16 --------> 16x16
          8x8 (knows WHAT, vague on WHERE)
"""),
    mcq("A tumour segmentation model reports 99% pixel accuracy. Tumour pixels make up about 1% of the data. "
        "What should you check before trusting it?",
        ["Tumour-class IoU: predicting all background also scores 99%",
         "Training loss: 99% accuracy means the model has converged",
         "Background IoU: the larger class decides the model's quality",
         "Pixel accuracy on more scans: a bigger sample removes the doubt"], 0,
        "What accuracy does a model get that never marks a single tumour pixel?",
        "A model that labels everything as background is right on 99% of pixels and useless. Per-class IoU (or the "
        "Dice score) for the tumour class is 0 for that model and only rises when tumour pixels are really found. "
        "More scans with the same imbalance give the same misleading 99%.",
        topic="beyond-classification", level=4),
    out("""
import torch
import torch.nn.functional as F

x = torch.ones(1, 1, 3)
k = torch.ones(1, 1, 3)
print(F.conv_transpose1d(x, k, stride=2)[0, 0].tolist())
""",
        ["[1.0, 1.0, 2.0, 1.0, 2.0, 1.0, 1.0]",
         "[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]",
         "[1.0, 2.0, 3.0, 2.0, 1.0]",
         "[1.0, 1.0, 2.0, 1.0, 2.0, 1.0]"], 0,
        "Three stamps, each 3 cells wide, start at cells 0, 2 and 4. Which cells are hit twice?",
        "The stamps cover cells 0-2, 2-4 and 4-6, so cells 2 and 4 receive two contributions and the rest one: "
        "length (3 - 1) x 2 + 3 = 7. A constant input gives an uneven output because the kernel size is not a "
        "multiple of the stride. In images this shows up as checkerboard patterns; a kernel of 4 with stride 2, or "
        "resize-then-convolve, avoids it.",
        topic="beyond-classification", level=4,
        diagram="""
cell:     0 1 2 3 4 5 6
stamp 1:  # # #
stamp 2:      # # #
stamp 3:          # # #
"""),
]
