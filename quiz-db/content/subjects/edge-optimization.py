from helpers import mcq, tf, out, fill

# Machine Learning on the Edge (AIMLCZG535), Module 6, Sessions 11-12:
# Model Optimization Techniques. Built from the handout sub-topics, lab Exp 6 and the
# past papers (Jun 2026 midsem Set 2 Q1(d) pruning trap); the rest is standard practice
# (T1 and primary sources) because the sessions are "Instructor Supplied Material".

SUBJECT = "edge-optimization"

TOPICS = [
    ("compression-why", "Why optimize for the edge: the compression toolbox"),
    ("quant-ptq-qat", "Quantization: PTQ vs QAT and the TFLite modes"),
    ("quant-math", "INT8 scale and zero-point arithmetic"),
    ("pruning", "Pruning and sparsity"),
    ("distillation", "Knowledge distillation for compact models"),
    ("nas", "Neural Architecture Search for edge networks"),
    ("mobilenet", "MobileNet: depthwise-separable convolutions"),
    ("efficientnet-shufflenet", "EfficientNet compound scaling and ShuffleNet"),
    ("slm", "Small language models on the edge (DistilBERT, TinyBERT)"),
    ("compilers", "Compiler-level optimization: TVM, TensorRT INT8, XLA"),
    ("opt-metrics", "Evaluation metrics for optimized models"),
]

QUESTIONS = [
    # ------------------------------------------------------------------ L1
    mcq("A model trained in the cloud is 90 MB in FP32 and must run on a ₹900 microcontroller board with 1 MB of Flash. Which of these is NOT one of the Module 6 levers for making it fit?",
        ["Adding more training data to the same architecture",
         "Quantization: storing each number in fewer bits",
         "Pruning: removing weights that contribute little",
         "Distillation or a lighter architecture: training a smaller model"], 0,
        "Three levers change the model's size; one only changes what it learned.",
        "Module 6's toolbox is quantization, pruning, distillation and efficient architectures / NAS, followed by a compiler for the target. More data can improve accuracy, but the model is exactly as big as before.",
        topic="compression-why", level=1,
        analogy="Like shrinking a web bundle: minify (quantize), tree-shake dead code (prune), or rewrite with a lighter library (distil / new architecture). Adding more tests does not make the bundle smaller."),
    tf("Converting a model's weights from FP32 to INT8 makes the stored weights about 4 times smaller.", True,
       "Count the bytes per number.",
       "FP32 uses 4 bytes per weight and INT8 uses 1, so the weights shrink ~4x. The file shrinks slightly less because of metadata and the scales and zero points.",
       topic="quant-ptq-qat", level=1),
    mcq("What does Post-Training Quantization (PTQ) mean?",
        ["Quantizing a model that has already been trained, without retraining it",
         "Training the model from scratch in 8-bit integers",
         "Quantizing the training data before training",
         "Pruning a model after training"], 0,
        "The name says when it happens.",
        "PTQ converts a finished float model to lower precision (often with a small calibration set). Quantization-Aware Training (QAT) instead simulates quantization during training or fine-tuning so the weights adapt to it.",
        analogy="Like minifying a finished JS bundle after the build (PTQ), versus writing the code with the minifier's limits in mind from the start (QAT).",
        diagram="""
PTQ: train FP32 --> convert (+ calib data) --> INT8
QAT: train FP32 --> fine-tune with fake-quant --> INT8
""",
        topic="quant-ptq-qat", level=1),
    fill("In affine quantization, real_value = scale × (q − ____). (two words, with an underscore)", "zero_point",
         "The integer that stands for 0.0.",
         "real = scale × (q − zero_point). The scale is the size of one integer step; the zero point is the integer that maps exactly to 0.0.",
         diagram="""
real: -1.0        0.0                  3.0
       |-----------|--------------------|
int8: -128        -64                  127
       (scale = 4.0 / 255, zero_point = -64)
""",
         topic="quant-math", level=1),
    mcq("What is magnitude-based pruning?",
        ["Setting the weights with the smallest absolute values to zero",
         "Removing the largest weights because they dominate",
         "Lowering every weight to 8 bits",
         "Deleting the last layer of the network"], 0,
        "Small in size, small in effect.",
        "Weights near zero contribute little to the output, so magnitude pruning zeroes the smallest |w|. The model is usually fine-tuned afterwards to recover accuracy.",
        analogy="Like deleting unused CSS rules: the rules that never change the page go first, and the site looks the same.",
        topic="pruning", level=1,
        diagram="""
weights:  0.82  -0.03   0.41   0.01  -0.67   0.02
prune 50% smallest |w|:
          0.82   0       0.41   0     -0.67   0
"""),
    mcq("In knowledge distillation, what does the student model learn from?",
        ["The outputs (soft probabilities) of a larger, already-trained teacher model",
         "Only the raw sensor data, with no other model involved",
         "The teacher's weights, copied into a smaller file",
         "The test set labels"], 0,
        "One model teaches the other.",
        "The large teacher is trained first and frozen. The small student is trained to match the teacher's output distribution (plus the true labels), so it inherits much of the teacher's skill at a fraction of the size.",
        analogy="Like a junior developer learning from a senior's code reviews, which explain why an answer is nearly right, instead of only from pass/fail CI results.",
        topic="distillation", level=1),
    mcq("What does Neural Architecture Search (NAS) automate?",
        ["Choosing the network's layers and their sizes, by searching over many candidate designs",
         "Searching the internet for a pre-trained model",
         "Tuning only the learning rate",
         "Finding the fastest edge device to buy"], 0,
        "Architecture = the design of the network.",
        "NAS searches a space of possible architectures (layer types, kernel sizes, widths, depths) with a search strategy and scores each candidate. MobileNetV3 and EfficientNet-B0 were found this way.",
        analogy="Like a load-test-driven autotuner, but it tunes the shape of the network instead of config values.",
        topic="nas", level=1),
    mcq("A MobileNet depthwise-separable convolution splits one standard convolution into which two steps?",
        ["A depthwise convolution (one filter per input channel) followed by a 1×1 pointwise convolution",
         "Two standard 3×3 convolutions in a row",
         "A pooling layer followed by a dense layer",
         "A 1×1 convolution followed by dropout"], 0,
        "Filter space and mix channels separately.",
        "Depthwise: each input channel gets its own K×K filter (spatial filtering only). Pointwise: a 1×1 convolution mixes channels. Together they replace one K×K×M×N convolution at a fraction of the cost.",
        topic="mobilenet", level=1,
        diagram="""
standard:  [H×W×M] --K×K×M×N conv--> [H×W×N]
separable: [H×W×M] --K×K depthwise--> [H×W×M]
                   --1×1×M×N pointwise--> [H×W×N]
"""),
    mcq("EfficientNet's main idea, compound scaling, means:",
        ["Scaling the network's depth, width and input resolution together with fixed ratios",
         "Making the network deeper only",
         "Doubling the input image size only",
         "Compressing the network with zip"], 0,
        "Three dimensions, one knob.",
        "Earlier models were scaled one way (ResNet-50 -> 152 by depth). EfficientNet uses one coefficient φ to grow depth, width and resolution together, which gives better accuracy per FLOP.",
        diagram="""
depth       d = 1.2^phi    (more layers)
width       w = 1.1^phi    (more channels)
resolution  r = 1.15^phi   (bigger input)
FLOPs ~ d x w^2 x r^2 ~ 2^phi
""",
        topic="efficientnet-shufflenet", level=1),
    mcq("Why are DistilBERT and TinyBERT called small language models in Session 12?",
        ["They are compressed versions of BERT with far fewer layers and parameters, small enough to run on phones and edge devices",
         "They only understand short words",
         "They are trained on less than 1 MB of text",
         "They run only in the cloud"], 0,
        "Think about BERT-base's 110M parameters.",
        "DistilBERT (6 layers, ~66M parameters) and TinyBERT-4 (4 layers, ~14.5M) are distilled from BERT-base (12 layers, ~110M). They keep most of its accuracy while fitting the memory and latency of a phone or gateway.",
        topic="slm", level=1),
    mcq("What does a model compiler such as TVM, TensorRT or XLA do?",
        ["Turns a model graph into optimized code for one specific target (fusing operations and tuning kernels)",
         "Trains the model faster in the cloud",
         "Translates Python into Java",
         "Labels the training data automatically"], 0,
        "Like gcc, but for neural network graphs.",
        "A model compiler takes the network graph, rewrites it (fusing layers, folding constants, choosing precisions) and generates fast kernels for a particular CPU, GPU or accelerator. The weights and accuracy stay (almost) the same; the runtime gets faster.",
        diagram="""
TFLite / ONNX / PyTorch graph
   --> IR: fuse ops, fold constants, pick precision
   --> tune kernels for ONE target
   --> ARM CPU | Jetson GPU | MCU binary
""",
        topic="compilers", level=1,
        analogy="Like a production build: the same React app, but bundled, minified and tuned for the browser it ships to."),
    mcq("Session 12 lists the evaluation metrics for an optimized model. Which list matches?",
        ["Accuracy, latency, throughput, energy, memory footprint",
         "Accuracy only",
         "Training loss, learning rate, epochs",
         "Lines of code, number of files, commit count"], 0,
        "One quality metric and four cost metrics.",
        "An edge model has to stay accurate AND fit the device's time, power and memory budgets. Reporting only accuracy, or only file size, hides whether the optimization actually helped.",
        topic="opt-metrics", level=1),
    tf("Latency is the time one inference takes, while throughput is how many inferences the device completes per second.", True,
       "One is per request, one is per second.",
       "Latency (ms per inference) is what a single user or control loop feels. Throughput (inferences/s) is the capacity. Batching can raise throughput while making each request wait longer.",
       topic="opt-metrics", level=1),
    tf("Edge devices often need optimized models because they have far less memory, compute and power than a cloud GPU server.", True,
       "Compare a 1 MB-RAM microcontroller with an 80 GB GPU.",
       "An MCU may have 256 KB-1 MB of SRAM and run on a coin cell; a phone has a few GB of RAM and a battery. A cloud GPU has tens of GB and a wall socket. The same model rarely fits both without optimization.",
       topic="compression-why", level=1),
    fill("The fraction of weights that are exactly zero after pruning is called the model's ____.", "sparsity",
         "80% pruned = 80% ____.",
         "Sparsity = zero weights / total weights. A model pruned to 80% sparsity keeps only 20% of its weights non-zero.",
         topic="pruning", level=1),
    fill("In distillation the teacher's logits are divided by a ____ T > 1 before the softmax, to soften the probabilities. (one word)", "temperature",
         "Borrowed from physics: higher means more spread out.",
         "softmax(z / T): with T = 1 you get the usual sharp probabilities; with T = 4 the wrong classes get visibly non-zero probabilities, which is the extra information the student learns from.",
         topic="distillation", level=1),
    tf("Hardware-aware NAS can use the latency measured on the actual target device, not just the FLOP count, when scoring candidate networks.", True,
       "MnasNet ran candidates on real phones.",
       "MnasNet measured latency on a Pixel phone and put it in the reward; others use per-layer latency lookup tables built on the device. FLOPs are a poor proxy for real speed on edge hardware.",
       topic="nas", level=1),
    out("std = 3 * 3 * 16 * 32          # K*K*M*N weights, standard conv\n"
        "dw = 3 * 3 * 16 + 16 * 32      # depthwise + pointwise weights\n"
        "print(std, dw)",
        ["4608 656", "4608 144", "656 4608", "4608 512"], 0,
        "Depthwise: one 3×3 filter per input channel. Pointwise: M × N 1×1 weights.",
        "Standard: 3·3·16·32 = 4,608 weights. Separable: 3·3·16 = 144 depthwise + 16·32 = 512 pointwise = 656, about 7x fewer. '4608 512' forgets the depthwise part; '4608 144' forgets the pointwise part.",
        question="Weights in a standard 3×3 conv (16 -> 32 channels) vs a depthwise-separable one. What does this print?",
        topic="mobilenet", level=1),
    fill("ShuffleNet adds a channel ____ operation after group convolutions so information can flow between groups. (one word)", "shuffle",
         "It is in the name.",
         "Group convolutions only connect channels inside each group. Reordering (shuffling) channels between layers lets the next group see outputs from every group, at almost no compute cost.",
         topic="efficientnet-shufflenet", level=1),
    tf("TensorRT INT8 mode needs a calibration step, in which representative input data is run through the network to choose activation ranges.", True,
       "INT8 needs to know the range of every activation.",
       "TensorRT runs a calibration dataset (typically a few hundred representative images) through the FP32 network, records activation histograms and picks a range per tensor. The result can be saved as a calibration cache for later builds.",
       diagram="""
FP32 network + ~500 images
   --> activation histograms per tensor
   --> range per tensor (entropy / min-max / pct)
   --> INT8 engine  (+ calibration cache)
""",
       topic="compilers", level=1),
    # ------------------------------------------------------------------ L2
    mcq("The TFLite converter offers three post-training quantization modes. Which description is right?",
        ["Dynamic-range: weights INT8, activations float (quantized on the fly). Full-integer: weights and activations INT8, needs a representative dataset. Float16: weights FP16, ~2x smaller, suits GPUs",
         "Dynamic-range: weights and activations INT8. Full-integer: weights INT8 only. Float16: INT16 integers",
         "All three modes need a representative dataset and give the same 4x size reduction",
         "Full-integer quantizes only the input and output tensors; everything inside stays float"], 0,
        "Ask of each mode: what is INT8, and does it need data?",
        "Dynamic-range is the no-data default (~4x smaller, CPU speed-up). Full-integer also quantizes activations, so it needs sample inputs to measure their ranges; it is what integer-only hardware needs. Float16 halves size and keeps GPU delegates happy.",
        topic="quant-ptq-qat", level=2,
        code="converter = tf.lite.TFLiteConverter.from_saved_model(path)\n"
             "converter.optimizations = [tf.lite.Optimize.DEFAULT]\n"
             "converter.representative_dataset = rep_data   # full-integer only\n"
             "converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]",
        lang="text"),
    tf("Post-training quantization never needs any data: you only need the trained model.", False,
       "Weights are known; activations depend on inputs.",
       "Dynamic-range PTQ needs no data. Full-integer PTQ must know each activation's range, which depends on real inputs, so it needs a representative dataset (typically 100-500 samples). Common exam slip: saying 'PTQ is data-free' without the mode.",
       topic="quant-ptq-qat", level=2),
    mcq("A dairy cooperative in Anand wants its milk-adulteration image model on a Google Coral Edge TPU. Which quantization is required?",
        ["Full-integer INT8 (weights and activations), then compiled with the Edge TPU compiler",
         "Dynamic-range quantization only",
         "Float16 quantization",
         "No quantization; the Edge TPU runs FP32 natively"], 0,
        "The Edge TPU has integer hardware only.",
        "The Edge TPU executes only 8-bit integer ops, so the model must be fully integer-quantized (PTQ with a representative dataset, or QAT) and then compiled. Any op it cannot map falls back to the slower host CPU.",
        topic="quant-ptq-qat", level=2),
    out("lo, hi = -1.0, 3.0               # observed activation range\n"
        "qmin, qmax = -128, 127            # int8\n"
        "scale = (hi - lo) / (qmax - qmin)\n"
        "zero_point = qmin - round(lo / scale)\n"
        "print(round(scale, 5), zero_point)",
        ["0.01569 -64", "0.01569 64", "0.01176 -128", "0.01569 0"], 0,
        "scale = range / 255; then find the integer that sits on 0.0.",
        "scale = 4.0 / 255 = 0.01569. lo / scale = -63.75 -> round -64; zero_point = -128 - (-64) = -64. Check: q = -64 dequantizes to 0.0 exactly. '0' is the symmetric-quantization answer, which this skewed range does not use.",
        question="Asymmetric INT8 parameters for an activation in [-1.0, 3.0]. What does this print?",
        topic="quant-math", level=2),
    out("import numpy as np\n"
        "x = np.array([-1.0, 0.0, 0.5, 3.0])\n"
        "scale, zp = 4 / 255, -64\n"
        "q = np.clip(np.round(x / scale) + zp, -128, 127).astype(np.int8)\n"
        "print(q.tolist())\n"
        "print((scale * (q.astype(int) - zp)).round(3).tolist())",
        ["[-128, -64, -32, 127]\n[-1.004, 0.0, 0.502, 2.996]",
         "[-128, -64, -32, 127]\n[-1.0, 0.0, 0.5, 3.0]",
         "[-64, 0, 32, 191]\n[-1.004, 0.0, 0.502, 2.996]",
         "[0, 64, 96, 255]\n[-1.0, 0.0, 0.5, 3.0]"], 0,
        "Quantize, clip to int8, then dequantize: the round trip is not exact.",
        "x / scale + zp gives -127.75 -> -128, -64, -32.1 -> -32, 127. 191 would overflow int8; that is why the clip is there. Dequantizing returns values close to, but not equal to, the originals: that gap is the quantization error, except 0.0, which is exact by construction.",
        topic="quant-math", level=2),
    out("import numpy as np\n"
        "rng = np.random.default_rng(0)\n"
        "w = rng.normal(size=(64, 64))\n"
        "t = np.quantile(np.abs(w), 0.8)     # magnitude threshold\n"
        "mask = np.abs(w) >= t\n"
        "print(round(1 - mask.mean(), 2), int(mask.sum()))",
        ["0.8 820", "0.2 3276", "0.8 3276", "0.2 820"], 0,
        "The threshold is the 80th percentile of |w|; keep only weights above it.",
        "Weights below the 80th-percentile magnitude are zeroed, so sparsity = 0.8 and 4,096 × 0.2 ≈ 820 weights survive. Mixing up 'pruned fraction' and 'kept fraction' gives the 0.2 / 3276 answers.",
        question="80% magnitude pruning of a 64×64 layer. What does this print?",
        topic="pruning", level=2),
    mcq("Why does the standard pruning recipe prune gradually (a little at a time, with fine-tuning in between) instead of zeroing 80% of the weights in one shot?",
        ["The remaining weights get to adapt after each step, so accuracy recovers; one big cut can drop accuracy too far to recover",
         "Gradual pruning makes the final file smaller than one-shot pruning to the same sparsity",
         "One-shot pruning is not supported by any framework",
         "Fine-tuning is only needed for quantization, not pruning"], 0,
        "Think of healing between cuts.",
        "Iterative prune -> fine-tune -> prune (TF-MOT's PolynomialDecay schedule ramps sparsity up during training) lets the network redistribute what the removed weights did. At the same final sparsity the file size is the same; the accuracy is better.",
        topic="pruning", level=2),
    tf("Structured pruning removes whole filters or channels, so the remaining weight tensors are smaller dense tensors that ordinary CPU kernels run faster.", True,
       "Compare a matrix with zeros in it to a matrix with fewer rows.",
       "Dropping 50% of a conv layer's filters turns a 64-filter layer into a 32-filter one: fewer multiply-adds for any dense kernel. Unstructured pruning keeps the shape and just fills it with zeros, which dense kernels still multiply.",
       topic="pruning", level=2),
    out("import numpy as np\n"
        "teacher = np.array([0.6, 0.3, 0.1])      # soft target: cow, buffalo, goat\n"
        "for s in ([0.7, 0.25, 0.05], [0.7, 0.05, 0.25]):   # two students\n"
        "    s = np.array(s)\n"
        "    hard = -np.log(s[0])                 # CE with the one-hot label 'cow'\n"
        "    soft = -np.sum(teacher * np.log(s))  # CE with the teacher\n"
        "    print(round(float(hard), 3), round(float(soft), 3))",
        ["0.357 0.929\n0.357 1.251", "0.357 0.929\n0.357 0.929",
         "0.357 1.251\n0.357 0.929", "0.929 0.357\n1.251 0.357"], 0,
        "Both students give 'cow' 0.7. Which one also gets the wrong classes right?",
        "The hard label cannot tell the two students apart (0.357 each). The teacher's soft target can: the student who thinks a buffalo is likelier than a goat scores 0.929, the other 1.251. That extra signal about the wrong classes is the dark knowledge distillation transfers to a small edge model.",
        question="Hard-label vs soft-target loss for two livestock-classifier students. What does this print?",
        topic="distillation", level=2),
    mcq("What is the 'dark knowledge' that distillation transfers?",
        ["The relative probabilities the teacher gives to the wrong classes, which show how similar the classes are",
         "Hidden backdoors in the teacher's weights",
         "The teacher's training data, recovered from its outputs",
         "The labels of the test set"], 0,
        "A hard label says 'cow'; a soft label says more.",
        "A one-hot label says only 'this is a cow'. The teacher's soft output says 'cow, a bit like a buffalo, nothing like a tractor'. That similarity structure is a richer training signal, which is why small students learn faster and generalize better from a teacher.",
        topic="distillation", level=2),
    mcq("A NAS method is described by three components. Which set is it?",
        ["Search space, search strategy, performance estimation strategy",
         "Training set, validation set, test set",
         "Encoder, decoder, attention",
         "Quantization, pruning, distillation"], 0,
        "What can be built, how to explore it, how to score a candidate.",
        "The search space defines the allowed layers and connections; the strategy (reinforcement learning, evolution, gradient-based DARTS) picks candidates; performance estimation scores them (full training, early stopping, or shared supernet weights). Most cost lives in the third part.",
        topic="nas", level=2,
        diagram="""
+-------------+  candidate  +-------------+
| search      |------------>| performance |
| strategy    |<------------| estimation  |
+-------------+   score     +-------------+
      ^ picks from
+-------------+
| search space|
+-------------+
"""),
    tf("The first reinforcement-learning NAS (Zoph & Le, 2017) trained every candidate from scratch and needed hundreds of GPUs for weeks; weight-sharing methods later cut the cost to a few GPU-days.", True,
       "Training thousands of networks fully is expensive.",
       "The 2017 search used ~800 GPUs for about four weeks. ENAS, DARTS and one-shot supernets share weights between candidates, so each candidate is scored without full training. That is what made NAS practical for edge models.",
       topic="nas", level=2),
    mcq("For a K×K depthwise-separable convolution with N output channels, compute relative to a standard convolution is:",
        ["1/N + 1/K²",
         "1/K²",
         "1/N",
         "K² / N"], 0,
        "Divide (depthwise + pointwise) by the standard cost.",
        "Standard = K²·M·N·H·W. Separable = K²·M·H·W + M·N·H·W. Dividing gives 1/N + 1/K². With K = 3 and N = 64 that is 1/64 + 1/9 ≈ 0.127, about 8x cheaper. Writing only 1/K² overstates the saving.",
        topic="mobilenet", level=2),
    out("def sep(K, M, N, H, W):            # depthwise-separable multiply-adds\n"
        "    return K * K * M * H * W + M * N * H * W\n"
        "full = sep(3, 128, 128, 28, 28)\n"
        "half = sep(3, 64, 64, 28, 28)       # width multiplier alpha = 0.5\n"
        "print(round(half / full, 3))",
        ["0.266", "0.5", "0.25", "0.133"], 0,
        "α thins both input and output channels.",
        "The pointwise term scales with αM·αN = α², the depthwise term with α. Pointwise dominates, so the cost is ~α² = 0.25, plus a little from the depthwise term: 0.266. The common wrong answer is 0.5: halving width does not halve compute.",
        question="MobileNet width multiplier α = 0.5 on one layer. What does this print?",
        topic="mobilenet", level=2),
    mcq("What is an inverted residual block in MobileNetV2?",
        ["Expand channels with a 1×1 conv (×6), filter with a 3×3 depthwise conv, project back down with a linear 1×1 conv, with a skip connection between the thin ends",
         "A ResNet block with the skip connection removed",
         "A block that halves the channels and then halves them again",
         "A block that runs the layers in reverse order at inference"], 0,
        "Thin -> wide -> thin, the opposite of a ResNet bottleneck.",
        "ResNet bottlenecks go wide -> thin -> wide. MobileNetV2 inverts that: the skip connects the thin bottleneck tensors (cheap to store), the depthwise conv works in the wide space, and the projection has no ReLU (a 'linear bottleneck') because ReLU in low dimensions destroys information.",
        topic="mobilenet", level=2,
        diagram="""
x (24 ch) --1x1 expand--> 144 ch --3x3 dw--> 144 ch
                                              |
          <---1x1 project (no ReLU)-----------+
   y = x + projected (24 ch)
"""),
    fill("EfficientNet compound scaling picks α, β, γ so that α · β² · γ² ≈ ____ (a number), meaning each step of φ roughly doubles FLOPs.", "2",
         "FLOPs grow with depth, width² and resolution².",
         "FLOPs scale with d · w² · r². With α = 1.2, β = 1.1, γ = 1.15: 1.2 × 1.21 × 1.3225 ≈ 1.92 ≈ 2, so EfficientNet-B(φ) costs ~2^φ times B0.",
         topic="efficientnet-shufflenet", level=2),
    out("M, N, H, W = 240, 240, 28, 28\n"
        "for g in (1, 3):                    # g = number of groups\n"
        "    print(g, (M // g) * N * H * W)  # 1x1 conv multiply-adds",
        ["1 45158400\n3 15052800", "1 45158400\n3 5017600", "1 45158400\n3 45158400", "1 15052800\n3 45158400"], 0,
        "Each output channel only sees M/g input channels.",
        "A group convolution with g groups divides a 1×1 conv's cost by g: 45.2M -> 15.1M multiply-adds for g = 3. Dividing by g² (5.0M) is the common slip. The catch: channels never mix across groups, which is why ShuffleNet shuffles.",
        question="ShuffleNet-style pointwise group convolution. What does this print?",
        analogy="Like teams that only talk inside their own channel: cheap, but nothing crosses teams until someone routes messages between them (the shuffle).",
        topic="efficientnet-shufflenet", level=2),
    mcq("Which comparison of the two Session 12 small language models is right (relative to BERT-base, ~110M parameters)?",
        ["DistilBERT: 6 layers, ~66M params, ~60% faster, ~97% of the score. TinyBERT-4: 4 layers, ~14.5M params, ~9x faster, ~96% of the score",
         "DistilBERT: 2 layers, ~5M params. TinyBERT: 12 layers, ~110M params",
         "Both are larger than BERT-base but faster because of better hardware",
         "DistilBERT is quantized BERT; TinyBERT is pruned BERT"], 0,
        "Tiny is the smaller one.",
        "Both are distilled students of BERT-base. DistilBERT halves the depth; TinyBERT-4 also narrows the hidden size (312) and is distilled layer by layer (embeddings, hidden states, attention). TinyBERT is the better fit for a tight phone budget; neither is merely quantized or pruned.",
        topic="slm", level=2),
    out("params = 66e6                    # DistilBERT total\n"
        "emb = 30522 * 768                # word-embedding table\n"
        "rest = params - emb              # Linear layers etc.\n"
        "# dynamic INT8 quantizes Linear layers only; embeddings stay FP32\n"
        "print(round(emb / 1e6, 1), round((emb * 4 + rest * 1) / 1e6, 1))",
        ["23.4 136.3", "23.4 66.0", "23.4 264.0", "42.6 136.3"], 0,
        "Price each part at its own bytes per parameter.",
        "The embedding table is 23.4M parameters and stays at 4 bytes (93.8 MB); the other 42.6M become 1 byte (42.6 MB): ~136 MB, not the 66 MB that 'INT8 = 1 byte per parameter' predicts. On a phone app the fix is to quantize the embedding too or shrink the vocabulary.",
        question="Size of DistilBERT after dynamic INT8 quantization of its Linear layers, in M params and MB. What does this print?",
        topic="slm", level=3),
    mcq("What is operator (layer) fusion, the optimization TensorRT, TVM and XLA all perform?",
        ["Merging consecutive ops (e.g. Conv + BatchNorm + ReLU) into one kernel so intermediate results are not written to and read back from memory",
         "Averaging the weights of two models",
         "Running two different models on the same input",
         "Splitting one layer across two devices"], 0,
        "Fewer kernel launches, fewer memory round-trips.",
        "Unfused, Conv writes its output to memory, BatchNorm reads and writes it, ReLU reads and writes again. Fused, the data stays in registers or cache. On edge devices memory traffic often costs more time and energy than the arithmetic, so fusion gives real speed-ups.",
        analogy="Like replacing three API calls that each write to the database with one call that keeps the data in memory and writes once.",
        topic="compilers", level=2,
        diagram="""
before: Conv -> [mem] -> BN -> [mem] -> ReLU -> [mem]
after:  [Conv+BN+ReLU] -------------------------> [mem]
"""),
    mcq("Match the compilers to their home ground.",
        ["TVM: open-source, many frameworks in, many targets out (incl. microTVM for MCUs). TensorRT: NVIDIA GPUs and Jetson. XLA: TensorFlow and JAX graphs",
         "TVM: NVIDIA only. TensorRT: any CPU. XLA: PyTorch only",
         "All three are the same tool under different brand names",
         "TVM and XLA only run in the cloud; only TensorRT targets edge devices"], 0,
        "One is vendor-specific, one is framework-attached, one is general.",
        "TVM imports TFLite, ONNX, PyTorch etc. and compiles for ARM, x86, GPUs, accelerators and microcontrollers. TensorRT is NVIDIA's optimizer for its own GPUs (including Jetson). XLA is the compiler inside TensorFlow (jit_compile=True) and JAX.",
        topic="compilers", level=2),
    mcq("A textile mill in Tiruppur quantizes its defect detector to dynamic-range INT8: the file drops from 12 MB to 3.2 MB. Peak RAM during inference barely changes. Why?",
        ["Dynamic-range quantization stores weights in INT8 but keeps activations in float, and the activation buffers dominate peak RAM",
         "The converter silently failed and the model is still FP32",
         "INT8 weights need 4x more RAM than FP32 weights at runtime",
         "Peak RAM depends only on the input image size, never on the model"], 0,
        "Weights live in the file; activations are created at run time.",
        "Model size counts weights; peak RAM counts the activation (tensor arena) buffers plus the runtime. Dynamic-range keeps activations float, so those buffers stay the same size. Full-integer quantization makes activations INT8 too and cuts their memory ~4x.",
        diagram="""
Flash: [ weights INT8 3.2 MB ]
RAM:   [ input ][ act1 FP32 ][ act2 FP32 ]  <- peak
dynamic-range INT8 shrinks Flash, not the RAM row
""",
        topic="opt-metrics", level=2),
    out("orig_mb, new_mb = 14.2, 3.9\n"
        "print(f\"{orig_mb / new_mb:.2f}x\", f\"{100 * (1 - new_mb / orig_mb):.1f}%\")",
        ["3.64x 72.5%", "3.64x 27.5%", "0.27x 72.5%", "4.00x 75.0%"], 0,
        "Compression ratio = old / new; reduction = 1 - new / old.",
        "14.2 / 3.9 = 3.64x smaller, a 72.5% size reduction. Not a clean 4x because some tensors (biases, scales, metadata) stay larger than 1 byte per number. 27.5% is the fraction that remains.",
        question="Compression ratio and size reduction after INT8 + pruning. What does this print?",
        topic="opt-metrics", level=2),
    mcq("A toll-plaza ANPR model on a Raspberry Pi is accurate but too slow. Which lever is MOST likely to cut CPU latency on its own?",
        ["Full-integer INT8 quantization, so the CPU runs 8-bit integer kernels",
         "80% unstructured magnitude pruning",
         "Zipping the model file",
         "Adding more training data"], 0,
        "Which one actually reduces the work each multiply-add costs?",
        "INT8 kernels (XNNPACK, Ruy) process more values per SIMD instruction and move 4x fewer bytes, typically 2-3x faster on ARM. Unstructured pruning and zipping only shrink storage; dense kernels still do every multiply. More data does not change speed.",
        topic="compression-why", level=2),
    tf("The compression techniques stack: a common recipe is distil a smaller student, prune it, then quantize it to INT8.", True,
       "Each lever works on a different property.",
       "Distillation changes the architecture, pruning removes weights, quantization lowers precision. Applied in that order (checking accuracy after each step) the savings multiply. Quantization usually comes last, because training after it is awkward unless you use QAT.",
       topic="compression-why", level=2),
    mcq("Why do quantization schemes stretch the [min, max] range so that it always contains 0.0, and make 0.0 map to an exact integer (the zero point)?",
        ["Zero padding and ReLU outputs are extremely common; if 0.0 were not exact, every padded pixel and every zero activation would carry an error",
         "So that the scale is always 1.0",
         "Because negative numbers cannot be stored in INT8",
         "To make the model file smaller"], 0,
        "Where do exact zeros appear in a CNN?",
        "Convolutions pad borders with zeros and ReLU outputs many exact zeros. If 0.0 were represented as, say, 0.007, those errors would add up across the network. So the range is widened to include 0 and the zero point is an integer.",
        topic="quant-math", level=2),
    # ------------------------------------------------------------------ L3
    mcq("A smart-meter company in Pune applies 75% unstructured magnitude pruning to its INT8 TFLite load-forecasting model on a Raspberry Pi 5 (ARM Cortex-A76). The compressed model drops from 4.8 MB to 1.2 MB, but latency stays at 60 ms. What explains this, and what would cut latency?",
        ["The zeros are still stored and multiplied by dense ARM kernels, so only storage shrank; structured (channel/filter) pruning that removes whole channels would cut latency",
         "The Pi's cache is too small; buying a Pi with more RAM would make the pruned model faster",
         "Pruning needs more fine-tuning epochs; after that the latency will drop by 75%",
         "INT8 and pruning cannot be combined; going back to FP32 would let the pruning take effect"], 0,
        "What does a dense matrix multiply do with a zero?",
        "Unstructured sparsity keeps every tensor's shape. XNNPACK's dense kernels multiply 0 × x just as fast as any other value, so the work is unchanged; only compressed storage benefits. Structured pruning shrinks the tensor shapes, so every kernel does less work. Common wrong answer: 'fine-tune longer'.",
        analogy="Like setting half the cells of a SQL table to NULL: the backup compresses better, but a full scan still reads every row. Dropping columns (structured pruning) makes every query cheaper.",
        diagram="""
unstructured (same shape)   structured (filters gone)
[0 a 0 b]                   [a b c d]
[c 0 0 d]                   [e f g h]
[0 0 e 0]   dense kernel    smaller dense tensor:
[f 0 0 g]   still does 16   kernel does 8
""",
        topic="pruning", level=3),
    out("def conv(K, M, N, H, W):          # multiply-adds of a KxK conv\n"
        "    return K * K * M * N * H * W\n"
        "before = conv(3, 64, 128, 56, 56) + conv(3, 128, 128, 56, 56)\n"
        "# keep 50% of the filters in BOTH layers (layer 2 also loses inputs)\n"
        "after = conv(3, 64, 64, 56, 56) + conv(3, 64, 64, 56, 56)\n"
        "print(round(after / before, 3))",
        ["0.333", "0.5", "0.25", "0.667"], 0,
        "Removing a filter in layer 1 removes an input channel of layer 2 as well.",
        "Layer 1 keeps half its outputs (×0.5). Layer 2 keeps half its outputs AND has half the inputs (×0.25). Layer 2 was twice as expensive, so the total is (0.5 + 0.25 × 2) / 3 = 0.333. The common answer 0.5 forgets that structured pruning compounds across consecutive layers.",
        question="Structured filter pruning of two consecutive conv layers. What fraction of the compute remains?",
        topic="pruning", level=3),
    out("import numpy as np\n"
        "w = np.array([[0.02, -0.01, 0.015],   # channel 0: tiny weights\n"
        "              [1.6, -2.0, 0.9]])       # channel 1: large weights\n"
        "def err(s):\n"
        "    q = np.clip(np.round(w / s), -127, 127)\n"
        "    return np.abs(q * s - w)[0].round(4).tolist()\n"
        "print(err(np.abs(w).max() / 127))                        # per-tensor\n"
        "print(err(np.abs(w).max(axis=1, keepdims=True) / 127))   # per-channel",
        ["[0.0043, 0.0057, 0.0007]\n[0.0, 0.0001, 0.0]",
         "[0.0, 0.0001, 0.0]\n[0.0043, 0.0057, 0.0007]",
         "[0.0, 0.0, 0.0]\n[0.0, 0.0, 0.0]",
         "[0.0043, 0.0057, 0.0007]\n[0.0043, 0.0057, 0.0007]"], 0,
        "With one scale, how many integer steps does channel 0 get?",
        "Per-tensor, the scale is set by -2.0 (0.0157 per step), so channel 0's weights fall on 0 or ±1 step: errors of 20-60% of each weight. Per-channel, channel 0 gets its own scale (0.02/127) and is nearly exact. Depthwise layers have exactly this spread of channel ranges, which is why TFLite quantizes weights per-channel.",
        question="Quantization error on channel 0, per-tensor vs per-channel scales. What does this print?",
        analogy="Like storing a paise column and a crore column with one shared unit of 'lakhs': the small column rounds to zero.",
        topic="quant-math", level=3),
    mcq("A weight tensor's channel has values in [-0.5, 0.4]. Using TFLite's symmetric INT8 weight scheme (range −127..127, zero_point = 0), what is its scale?",
        ["0.5 / 127 ≈ 0.003937",
         "0.9 / 255 ≈ 0.003529",
         "0.4 / 127 ≈ 0.00315",
         "0.5 / 128 ≈ 0.003906"], 0,
        "Symmetric: use the largest absolute value.",
        "Symmetric scale = max|w| / 127 = 0.5 / 127. The (max - min)/255 formula is the asymmetric one used for activations. Using 0.4 would clip -0.5. TFLite uses −127..127 for weights (not −128) so the range is exactly symmetric.",
        topic="quant-math", level=3),
    mcq("A Bengaluru agritech startup quantizes a MobileNetV2 leaf-disease classifier with full-integer PTQ. Accuracy falls from 91% to 79%. Per-channel weights are already on. What is the standard next step?",
        ["Quantization-aware training: fine-tune with fake-quantization ops for a few epochs, then convert to INT8 again",
         "Ship it: a 12-point drop is normal and cannot be fixed",
         "Switch to dynamic-range quantization to make the Edge TPU run it",
         "Prune 80% of the weights to make up for the lost accuracy"], 0,
        "When post-training is not enough, train with the rounding in the loop.",
        "QAT simulates INT8 rounding and clipping in the forward pass while keeping float weights, so training finds weights that are robust to quantization. It usually recovers most of the drop for depthwise-heavy nets. Dynamic-range is not integer-only (no Edge TPU), and pruning adds error.",
        topic="quant-ptq-qat", level=3),
    tf("Quantization-aware training runs the training itself in INT8 arithmetic.", False,
       "What happens to the gradients?",
       "QAT trains in float. Fake-quantization ops round and clip values to the INT8 grid in the forward pass; the backward pass treats rounding as identity (straight-through estimator). Real INT8 tensors appear only when the model is converted.",
       topic="quant-ptq-qat", level=3,
       diagram="""
forward:  w_float --fake_quant--> w_q (INT8 grid) --> conv
backward: dL/dw_float = dL/dw_q  (straight-through)
convert:  w_q stored as int8 + scale, zero_point
"""),
    mcq("For full-integer PTQ of a poultry-farm camera model that runs 24×7, the engineer passes 10 daytime images as the representative dataset. In deployment, night-time accuracy is poor. Most likely cause?",
        ["The calibrated activation ranges came from bright daytime images only, so night inputs fall in a poorly covered part of the INT8 range (or get clipped)",
         "The representative dataset changes the model's weights, and 10 images overfit them",
         "Night images need FP16, which INT8 models cannot accept",
         "The representative dataset only affects the input tensor, not internal layers"], 0,
        "What does the converter use those images for?",
        "The representative dataset is only used to measure activation ranges; it does not retrain anything. If it does not cover the deployment conditions (night, IR, rain), the scales fit the wrong distribution. Use a few hundred samples that span real operating conditions.",
        topic="quant-ptq-qat", level=3),
    out("import numpy as np\n"
        "def sm(z, T=1.0):\n"
        "    e = np.exp(z / T)\n"
        "    return e / e.sum()\n"
        "zt, zs = np.array([5.0, 2.0, 0.0]), np.array([3.0, 2.5, 0.5])\n"
        "T, alpha, y = 2.0, 0.5, 0\n"
        "pt, ps = sm(zt, T), sm(zs, T)\n"
        "kl = float(np.sum(pt * np.log(pt / ps)))\n"
        "ce = float(-np.log(sm(zs)[y]))\n"
        "print(round(ce, 3), round(kl, 3), round(alpha * ce + (1 - alpha) * T * T * kl, 3))",
        ["0.524 0.167 0.595", "0.524 0.167 0.346", "0.167 0.524 0.595", "0.524 0.167 0.69"], 0,
        "Remember the T² factor on the soft term.",
        "Hard term CE = -ln(softmax(zs)[0]) = 0.524. Soft term KL(teacher_T ‖ student_T) = 0.167. Loss = 0.5 × 0.524 + 0.5 × 4 × 0.167 = 0.595. Leaving out T² gives 0.346: the soft signal would then be four times too weak.",
        question="Hinton-style distillation loss (α on the hard-label term). What does this print?",
        diagram="""
teacher: softmax(z_t/T) = p_t --+
                                +-- KL(p_t||p_s)
student: softmax(z_s/T) = p_s --+
student: softmax(z_s) vs label ---- CE
loss = a x CE + (1-a) x T^2 x KL
""",
        topic="distillation", level=3),
    mcq("Why is the soft-target term of the distillation loss multiplied by T²?",
        ["The gradients of the softened term shrink by about 1/T², so multiplying by T² keeps the soft and hard terms on a comparable scale when T changes",
         "To make the loss always positive",
         "Because the teacher has T² more layers than the student",
         "To square the error so large mistakes count more"], 0,
        "What does dividing the logits by T do to their gradients?",
        "Softening by T makes the soft-target gradients roughly 1/T² as large (Hinton et al. 2015). Scaling by T² means you can change T without retuning α. Convention note: some write α on the soft term instead; the T² factor is the same either way.",
        topic="distillation", level=3),
    mcq("A Hyderabad logistics firm has a ResNet-50 parcel-damage classifier (25M parameters) and wants a model for a Jetson Nano. Which distillation plan is sound?",
        ["Use the ResNet-50 as teacher and train a MobileNetV3 student on the same images with soft + hard targets, then quantize the student",
         "Copy every other ResNet-50 layer into the student; distillation requires the same architecture family",
         "Distil without any images: the teacher's weights are enough",
         "Train the student only on hard labels, then call it distilled"], 0,
        "Does the student have to look like the teacher?",
        "Response-based distillation only needs the teacher's outputs on training images, so the student can be any architecture that suits the device. Copying layers (DistilBERT-style initialisation) is an option for same-family students, not a requirement. Hard labels only is ordinary training.",
        topic="distillation", level=3),
    out("acc_lat = [(0.75, 80), (0.76, 120), (0.73, 60)]   # (accuracy, ms on phone)\n"
        "T, w = 80, -0.07                                  # target latency, exponent\n"
        "for acc, lat in acc_lat:\n"
        "    print(lat, round(acc * (lat / T) ** w, 4))",
        ["80 0.75\n120 0.7387\n60 0.7448", "80 0.75\n120 0.76\n60 0.73",
         "80 0.75\n120 0.7813\n60 0.7148", "80 0.7387\n120 0.75\n60 0.7448"], 0,
        "w is negative: being slower than T is penalised, being faster is rewarded a little.",
        "MnasNet's reward is ACC × (LAT / T)^w. The 120 ms model has the best accuracy but (1.5)^-0.07 = 0.972 pulls it to 0.7387; the 60 ms model gets a small bonus (0.7448); the on-target 80 ms model wins at 0.75. The search therefore trades accuracy for measured latency instead of FLOPs.",
        question="MnasNet-style hardware-aware NAS reward for three candidates. What does this print?",
        topic="nas", level=3),
    out("lut = {\"conv3x3_s2\": 1.8, \"mbconv_e6_k3\": 2.4,      # ms, measured on\n"
        "       \"mbconv_e3_k5\": 3.1, \"pool_fc\": 0.6}         # the target phone\n"
        "arch = [\"conv3x3_s2\"] + [\"mbconv_e6_k3\"] * 4 + [\"mbconv_e3_k5\"] * 3 + [\"pool_fc\"]\n"
        "print(round(sum(lut[op] for op in arch), 1))",
        ["21.3", "7.9", "18.5", "9"], 0,
        "Predicted latency = sum of the measured latency of each block used.",
        "1.8 + 4 × 2.4 + 3 × 3.1 + 0.6 = 21.3 ms. A latency lookup table lets NAS predict a candidate's on-device latency in microseconds instead of deploying every candidate. 7.9 adds each block type once and ignores repeats.",
        question="Predicting a candidate's latency from a per-block lookup table. What does this print?",
        topic="nas", level=3),
    mcq("A team ranks NAS candidates by FLOPs to save time. On their ARM phone, the lowest-FLOP model is slower than one with 30% more FLOPs. What is the best explanation?",
        ["FLOPs ignore memory access, parallelism and how well each op is implemented on that chip; depthwise and fragmented ops can be memory-bound, so real latency must be measured or looked up",
         "The phone's clock was throttled during the second test, so the result is noise",
         "FLOPs count only additions; multiplications are free",
         "Lower FLOPs always means lower latency; the measurement must be wrong"], 0,
        "ShuffleNet V2 and MnasNet made exactly this point.",
        "FLOPs are an indirect proxy. Memory access cost, number of kernel launches, element-wise ops and kernel quality all change real speed. That is why hardware-aware NAS uses measured latency or latency tables per target device.",
        topic="nas", level=3),
    out("K, M, N, H, W = 3, 64, 128, 56, 56\n"
        "std = K * K * M * N * H * W\n"
        "sep = K * K * M * H * W + M * N * H * W\n"
        "print(round(std / 1e6, 1), round(sep / 1e6, 1), round(std / sep, 2))",
        ["231.2 27.5 8.41", "231.2 1.8 128.0", "231.2 25.7 9.0", "28.9 27.5 1.05"], 0,
        "Compute both costs in millions of multiply-adds.",
        "Standard: 9·64·128·56·56 = 231.2M MACs. Depthwise 9·64·3136 = 1.8M + pointwise 64·128·3136 = 25.7M = 27.5M. Ratio 8.41 = 1 / (1/128 + 1/9). The 9.0 answer uses only 1/K²; 128 forgets the pointwise conv.",
        question="By-hand FLOP saving of one MobileNet layer (56×56, 64 -> 128 channels). What does this print?",
        topic="mobilenet", level=3),
    mcq("A MobileNetV1 layer cuts MACs 8x compared with a standard conv, but on the target CPU the layer only runs ~3x faster. Why?",
        ["The depthwise part has very little arithmetic per byte loaded, so it is limited by memory bandwidth rather than compute, and kernels for it are less efficient",
         "MAC counts for depthwise layers are always wrong by a factor of 3",
         "The pointwise 1×1 conv is slower than a 3×3 conv",
         "CPUs cannot run depthwise convolutions at all and fall back to emulation"], 0,
        "Arithmetic intensity: operations per byte moved.",
        "A depthwise filter touches each input value only K² times and never reuses it across output channels, so the time goes to moving data, not multiplying it. FLOP savings therefore overstate speed-ups. Measure on the device.",
        topic="mobilenet", level=3),
    out("a, b, g = 1.2, 1.1, 1.15        # depth, width, resolution bases\n"
        "phi = 2\n"
        "print(round(a ** phi, 2), round(b ** phi, 2), round(224 * g ** phi),\n"
        "      round((a * b * b * g * g) ** phi, 2))",
        ["1.44 1.21 296 3.69", "1.44 1.21 258 4.0", "2.4 2.2 515 3.69", "1.44 1.21 296 1.92"], 0,
        "Each multiplier is base^φ; FLOPs follow (α·β²·γ²)^φ.",
        "φ = 2: depth ×1.44, width ×1.21, resolution 224 × 1.3225 ≈ 296 px, FLOPs × 1.92² ≈ 3.69 (≈ 2^φ = 4). 2.4/2.2 multiply instead of raising to a power; 1.92 is one φ step only.",
        question="EfficientNet compound scaling from B0 with φ = 2. What does this print?",
        topic="efficientnet-shufflenet", level=3),
    mcq("What goes wrong if you stack several pointwise group convolutions (g groups each) without a channel shuffle in between?",
        ["Each output group only ever sees the channels of its own group, so the groups become independent sub-networks and accuracy drops",
         "The compute goes up by a factor of g",
         "The layers produce an error because the shapes do not match",
         "Nothing; the shuffle exists only to make training faster"], 0,
        "Trace one channel through two grouped layers.",
        "Group 1's outputs feed only group 1 of the next layer, forever. The channel shuffle (reshape to g×n, transpose, flatten) sends each group's outputs to every group in the next layer, restoring cross-channel information at almost no cost.",
        topic="efficientnet-shufflenet", level=3,
        diagram="""
no shuffle:   G1 -> G1 -> G1     G2 -> G2 -> G2  (isolated)
with shuffle: G1 --\\  /--> G1
                    \\/
              G2 ---/\\---> G2   (groups mix)
"""),
    tf("ShuffleNet V2's authors argue that FLOPs alone are not a reliable measure of speed, and give guidelines such as keeping input and output channel widths equal to minimise memory access cost.", True,
       "The paper is subtitled 'Practical Guidelines for Efficient CNN Architecture Design'.",
       "Ma et al. (2018): (1) equal channel widths minimise memory access, (2) too many groups raise it, (3) network fragmentation hurts parallelism, (4) element-wise ops are not free. They benchmarked on real GPU and ARM hardware.",
       topic="efficientnet-shufflenet", level=3),
    mcq("A bank's on-device cheque-text classifier must fit in 80 MB of RAM and answer in under 40 ms on a mid-range Android phone. Measured options: BERT-base INT8 (110 MB, 120 ms), DistilBERT INT8 (66 MB, 75 ms), TinyBERT-4 INT8 (15 MB, 14 ms), DistilBERT FP32 (264 MB, 150 ms). Which meets both budgets?",
        ["TinyBERT-4 INT8",
         "DistilBERT INT8",
         "BERT-base INT8",
         "DistilBERT FP32"], 0,
        "Check memory AND latency for each.",
        "DistilBERT INT8 fits the 80 MB budget but misses 40 ms; BERT-base and FP32 DistilBERT fail both. Only TinyBERT-4 INT8 passes both. Then check its accuracy on the bank's own data; ~96% of BERT on GLUE does not guarantee 96% on cheques.",
        diagram="""
model             RAM<=80MB  p<40ms
BERT-base INT8      110 x     120 x
DistilBERT INT8      66 ok     75 x
TinyBERT-4 INT8      15 ok     14 ok
DistilBERT FP32     264 x     150 x
""",
        topic="slm", level=3),
    out("bert_ms = 120\n"
        "# DistilBERT paper: '60% faster' means 1.6x the speed\n"
        "print(round(bert_ms / 1.6, 1), round(bert_ms * (1 - 0.6), 1))",
        ["75.0 48.0", "48.0 75.0", "75.0 75.0", "72.0 48.0"], 0,
        "'60% faster' is a speed ratio, not a 60% time cut.",
        "60% faster = 1.6x throughput, so time = 120 / 1.6 = 75 ms (that is the DistilBERT paper's meaning: inference time is ~62% of BERT's). Cutting time by 60% (48 ms) would be 2.5x faster. Exam answers should state the convention used.",
        question="BERT-base takes 120 ms per query on a phone. What does this print?",
        topic="slm", level=3),
    mcq("A traffic camera's activations are mostly in [0, 3] but a rare glare frame produces a value of 60. Why does TensorRT's entropy (KL-divergence) calibrator usually beat plain min-max calibration here?",
        ["Min-max sets the INT8 range to [0, 60], so the bulk of values in [0, 3] get only ~6 of the 127 levels; the entropy calibrator clips the rare outlier and keeps fine resolution where the data actually is",
         "Min-max calibration cannot handle positive-only activations",
         "The entropy calibrator keeps every activation in FP32",
         "Entropy calibration needs no calibration images, so it cannot overfit"], 0,
        "Count how many integer levels cover [0, 3] under each range.",
        "Range [0, 60] makes one step 0.47, so values 0-3 map to integers 0-6: huge rounding error for the common case. The entropy calibrator picks the clipping threshold that keeps the INT8 distribution closest (in KL divergence) to the FP32 one: a few outliers saturate, everything else is precise.",
        analogy="Like a chart whose y-axis is set by one spike: every normal value collapses into a flat line at the bottom.",
        topic="compilers", level=3),
    tf("TVM's auto-tuners (AutoTVM, Ansor/MetaSchedule) choose loop tiling and other kernel schedules by compiling candidates and timing them on the target device.", True,
       "It searches, then measures.",
       "For each operator TVM generates many candidate schedules (tile sizes, unrolling, vectorisation), runs them on the real board (or via an RPC tracker) and keeps the fastest. The tuning log is device-specific: a schedule tuned for a Cortex-A72 is not optimal for a Jetson GPU.",
       topic="compilers", level=3),
    out("p_fp32_w, t_fp32_ms = 2.4, 45     # board power (W), latency (ms)\n"
        "p_int8_w, t_int8_ms = 2.6, 18\n"
        "e32 = p_fp32_w * t_fp32_ms           # W x ms = mJ\n"
        "e8 = p_int8_w * t_int8_ms\n"
        "print(round(e32, 1), round(e8, 1), round(e32 / e8, 2))",
        ["108.0 46.8 2.31", "108.0 46.8 2.5", "2.4 2.6 0.92", "47.4 20.6 2.3"], 0,
        "Energy per inference = power × time.",
        "FP32: 2.4 W × 45 ms = 108 mJ. INT8: 2.6 W × 18 ms = 46.8 mJ, 2.31x less energy. The INT8 run draws slightly more power, but for much less time. 2.5 is the latency ratio alone; comparing power alone (0.92) wrongly suggests INT8 costs more.",
        question="Energy per inference before and after INT8 on a Raspberry Pi. What does this print?",
        topic="opt-metrics", level=3),
    mcq("A people-counting model for a Kolkata metro gate fits in Flash after INT8 quantization, but its peak activation RAM is 2.6x too large for the MCU's SRAM. Which change targets activation memory most directly?",
        ["Reduce the input resolution (e.g. 160×160 -> 96×96) or thin the early high-resolution layers, since activation size scales with H × W × channels",
         "Prune 90% of the weights unstructured",
         "Distil a student with the same input size and layer widths",
         "Switch the weights from per-tensor to per-channel quantization"], 0,
        "Which tensors are biggest at run time?",
        "Peak RAM is set by the largest activation tensors, which live in the early, high-resolution layers. Going from 160² to 96² cuts them to (96/160)² = 0.36x. Weight pruning and per-channel scales change the weights, not the activation buffers.",
        topic="opt-metrics", level=3),
    mcq("Why does keeping a model small enough to stay in on-chip SRAM save so much energy on an edge accelerator?",
        ["Reading a value from off-chip DRAM costs on the order of 100x the energy of an on-chip SRAM read, and far more than the multiply itself",
         "SRAM runs at a lower voltage only when the model is INT8",
         "DRAM cannot store INT8 values",
         "SRAM reads are free"], 0,
        "Horowitz (2014): a 32-bit DRAM read ~640 pJ, an 8 KB SRAM read ~5 pJ.",
        "At 45 nm a 32-bit float multiply is ~3.7 pJ and an 8-bit integer multiply ~0.2 pJ, but a DRAM access is ~640 pJ. Data movement dominates, so quantization (fewer bytes) and small models (stay on-chip) save more energy than the arithmetic savings alone suggest.",
        topic="compression-why", level=3,
        diagram="""
energy per op (pJ, 45 nm, approx.)
INT8 multiply   | 0.2
FP32 multiply   |# 3.7
SRAM 32b read   |# 5
DRAM 32b read   |######################## 640
"""),
    fill("In the TFLite converter, full-integer PTQ is enabled by setting converter.____ to a generator that yields sample inputs.", "representative_dataset",
         "The calibration data's attribute name.",
         "converter.representative_dataset = gen, where gen yields ~100-500 real input samples. Without it the converter cannot size the activation ranges, so only dynamic-range quantization is possible.",
         topic="quant-ptq-qat", level=3),
    # ------------------------------------------------------------------ L4
    mcq("A warehouse robot company uses both a Jetson Orin (Ampere GPU) and a Raspberry Pi 4. They apply 2:4 semi-structured sparsity (2 zeros in every block of 4 weights) and fine-tune. What speed-up should they expect?",
        ["Up to ~2x on the matrix-multiply layers on the Orin's Sparse Tensor Cores via TensorRT; roughly none on the Pi 4, whose dense kernels do not exploit the pattern",
         "Exactly 2x on both devices, because half the weights are zero",
         "None on either device, because any sparsity is unstructured",
         "4x on the Pi 4 and 2x on the Orin"], 0,
        "Sparsity speeds things up only where hardware or kernels skip the zeros.",
        "2:4 is a fixed pattern that Ampere and later Tensor Cores can skip in hardware, giving up to ~2x math throughput (end-to-end gains are smaller). The Pi's ARM CPU has no such support, so the zeros are multiplied as usual. The same sparse model is fast on one device and not the other.",
        topic="pruning", level=4),
    mcq("An engineer applies one global magnitude threshold across a whole MobileNet to reach 70% sparsity. Accuracy collapses, and the first conv and several depthwise layers are almost entirely zero. Why, and what is the fix?",
        ["Those layers have few weights with small magnitudes, so a single global threshold wipes them out; use layer-wise sparsity targets and keep small sensitive layers (first conv, depthwise) dense or lightly pruned",
         "Global pruning always prunes the largest weights first",
         "Depthwise layers cannot be pruned at all, so the converter deleted them",
         "70% sparsity is impossible for any CNN"], 0,
        "Compare weight scales and counts across layers.",
        "Global thresholds compare magnitudes across layers that have different scales. Tiny layers like depthwise filters (9 weights per channel) carry critical information with small values and get erased. Practice: per-layer targets from a sensitivity scan, skip first/last and depthwise layers.",
        topic="pruning", level=4),
    tf("After pruning, running standard quantization-aware training can re-introduce non-zero values into pruned weights, which is why TF-MOT offers pruning-preserving QAT.", True,
       "QAT updates every float weight unless told not to.",
       "Standard QAT fine-tunes all weights, so zeros can drift away from zero and the sparsity is lost. Pruning-preserving QAT (and sparsity-preserving clustering) keep the mask fixed while learning quantization-robust values. The order and the mask both matter in a combined pipeline.",
       topic="pruning", level=4),
    out("s_in, s_w, s_out, z_out = 0.02, 0.005, 0.05, -10\n"
        "acc = 1234                       # int32 accumulator of int8 x int8 products\n"
        "M = s_in * s_w / s_out           # requantization multiplier\n"
        "print(round(M, 4), int(round(acc * M)) + z_out)",
        ["0.002 -8", "0.002 2", "0.002 -10", "2.0 2458"], 0,
        "acc is in units of s_in × s_w; convert to units of s_out and add the zero point.",
        "Integer-only inference accumulates int8 × int8 products in int32, whose unit is s_in·s_w. Re-expressing it in the output scale needs M = s_in·s_w/s_out = 0.002: 1234 × 0.002 = 2.47 -> 2, plus zero_point -10 = -8. On an MCU M is stored as a fixed-point int32 multiplier plus a shift, so no float math runs.",
        question="Requantizing a conv's int32 accumulator to an INT8 output. What does this print?",
        analogy="Like integer money code that stores paise and converts with a fixed multiplier and rounding, never touching floats.",
        topic="quant-math", level=4),
    mcq("Why are BatchNorm layers folded into the preceding convolution's weights and bias before (or during) quantization for edge deployment?",
        ["Folding turns Conv + BN into one conv with adjusted weights, so there is one op and one set of ranges to quantize; quantizing them separately adds rounding error and an extra float op that integer-only hardware cannot run",
         "BatchNorm only works in FP64",
         "BatchNorm stores the training data, which must be removed for privacy",
         "Folding doubles the number of parameters, which improves accuracy"], 0,
        "At inference BN is just a fixed scale and shift.",
        "At inference BN computes γ(x − μ)/σ + β with frozen statistics: a per-channel affine map. Merging it into W and b removes an op, a memory round-trip and a separately-quantized tensor. QAT simulates the folded weights so training sees the same rounding as deployment.",
        topic="quant-ptq-qat", level=4),
    fill("QAT passes gradients through the non-differentiable rounding step by treating it as identity in the backward pass. This trick is called the ____ estimator. (hyphenated word)", "straight-through",
         "Gradients go straight through.",
         "round() has zero gradient almost everywhere, which would stop learning. The straight-through estimator (STE) uses dL/dx ≈ dL/dq (often zeroed outside the clipping range), so float weights can still learn to sit well on the INT8 grid.",
         topic="quant-ptq-qat", level=4),
    mcq("A team distils a crop-classifier teacher into a tiny student and sets T = 50 to 'transfer as much dark knowledge as possible'. The student learns poorly. Why?",
        ["At very high T the teacher's softened distribution is almost uniform, so it carries almost no information about which classes are similar; moderate T (about 2-5) is usually best, tuned on validation data",
         "High T makes the teacher's outputs one-hot",
         "T only affects the student, not the teacher",
         "Distillation only works with T below 1"], 0,
        "What does softmax(z / T) look like as T grows without bound?",
        "As T -> ∞, softmax(z / T) -> 1/C for every class: no signal. As T -> 1 it is nearly one-hot: little dark knowledge. The sweet spot is in between, and smaller students often prefer lower T because they cannot match fine detail anyway.",
        topic="distillation", level=4),
    mcq("You want a small student to also match a teacher's intermediate feature maps (feature distillation), but the student's layer has 64 channels and the teacher's has 256. What is the standard approach?",
        ["Add a small learned projection (e.g. a 1×1 conv from 64 to 256 channels) on the student side during training, and drop it at deployment",
         "Delete 192 of the teacher's channels at random",
         "Feature distillation is impossible unless the widths match",
         "Pad the student's features with 192 channels of zeros"], 0,
        "FitNets used a 'regressor'.",
        "FitNets-style hint training adds a regressor that maps student features into the teacher's space, and the loss compares them there. The projection is a training-only scaffold, so the deployed student keeps its small size. Zero padding cannot match the teacher's information.",
        topic="distillation", level=4),
    mcq("A company ships the same vision feature on 12 phone models and 3 Jetson variants. Why is Once-for-All (OFA) attractive compared with running hardware-aware NAS once per device?",
        ["OFA trains one large supernet once; a specialised subnet (depth, width, kernel size, resolution) is then picked per device with a latency predictor, without retraining from scratch",
         "OFA produces one fixed network that is optimal on all 15 devices",
         "OFA needs no training at all",
         "OFA only works for language models"], 0,
        "Train once, specialise many times.",
        "Per-device NAS repeats an expensive search and training for every target. OFA decouples training from search: the supernet's weights are shared, and picking a subnet for a new device is a cheap search over the latency table, plus optional brief fine-tuning. The cost grows with devices only at the cheap step.",
        analogy="Like one responsive web app that serves the right layout per screen size, instead of a separate app built for every device.",
        topic="nas", level=4),
    tf("In weight-sharing (one-shot) NAS, the ranking of candidates by their accuracy inside the supernet can differ from their ranking when each is trained alone, so the final pick should be retrained and re-measured.", True,
       "Shared weights are a compromise across many subnets.",
       "Supernet accuracy is a cheap proxy. Studies found its correlation with stand-alone accuracy can be weak, so finalists are trained from scratch (or fine-tuned) and measured on the device before deployment. The same 'proxy vs reality' issue as FLOPs vs latency.",
       topic="nas", level=4),
    mcq("Why does MobileNetV2 leave out the ReLU after the 1×1 projection layer (the 'linear bottleneck')?",
        ["In the thin bottleneck there are few channels, and ReLU zeroes every negative value, destroying information that cannot be recovered; keeping it linear preserves it",
         "ReLU is too slow on mobile CPUs",
         "The projection layer has no weights, so an activation would do nothing",
         "To make the network non-differentiable"], 0,
        "ReLU is safe in wide spaces, lossy in narrow ones.",
        "Sandler et al. show that ReLU on a low-dimensional manifold collapses parts of it, while in the expanded (×6) space the information survives. So non-linearity is applied in the wide layers and the thin bottleneck stays linear. Adding ReLU there measurably lowers accuracy.",
        topic="mobilenet", level=4),
    out("import numpy as np\n"
        "x = np.array([-4.0, -1.0, 0.0, 1.0, 4.0])\n"
        "hswish = x * np.clip(x + 3, 0, 6) / 6 + 0.0   # MobileNetV3\n"
        "print(hswish.round(3).tolist())",
        ["[0.0, -0.333, 0.0, 0.667, 4.0]", "[0.0, 0.0, 0.0, 1.0, 4.0]",
         "[-0.072, -0.269, 0.0, 0.731, 3.928]", "[0.0, -0.333, 0.0, 0.667, 6.0]"], 0,
        "h-swish(x) = x · ReLU6(x + 3) / 6.",
        "-4 -> 0; -1 -> -1 × 2/6 = -0.333; 1 -> 4/6 = 0.667; 4 -> 4 × 6/6 = 4. The third option is real swish (x·sigmoid(x)). h-swish approximates it with ReLU6 pieces, which are cheap on phones and quantize well because there is no exponential.",
        question="MobileNetV3's hard-swish on five inputs. What does this print?",
        topic="mobilenet", level=4),
    mcq("EfficientNet-Lite (the edge variant) removes squeeze-and-excitation blocks and replaces swish with ReLU6. Why?",
        ["Both changes make the model friendlier to INT8 quantization and to edge accelerators: SE adds poorly supported ops and swish's unbounded smooth output is harder to quantize than ReLU6's fixed [0, 6] range",
         "To make the model larger and more accurate",
         "Because swish cannot be trained on GPUs",
         "SE blocks are only used in language models"], 0,
        "Think about the Edge TPU and an INT8 range.",
        "SE blocks need global pooling plus small FC layers and element-wise multiplies, which some accelerators run poorly. ReLU6 bounds activations, so their INT8 scale is stable. The Lite models lose a little float accuracy but keep much more after INT8 PTQ.",
        topic="efficientnet-shufflenet", level=4),
    out("vocab, hidden = 30522, 312          # TinyBERT-4\n"
        "emb = vocab * hidden\n"
        "print(emb, round(emb / 14.5e6, 2))  # share of its ~14.5M parameters",
        ["9522864 0.66", "9522864 0.34", "97344 0.01", "9522864 1.52"], 0,
        "The word-embedding table is vocab × hidden.",
        "30,522 × 312 = 9.5M parameters: about two-thirds of TinyBERT-4. The 4 transformer layers are the small part. So on-device you shrink the vocabulary (domain vocabulary pruning) or quantize the embedding table too; quantizing only the Linear layers (typical dynamic INT8) leaves the biggest tensor in FP32.",
        question="How much of TinyBERT-4 is the embedding table? What does this print?",
        topic="slm", level=4),
    mcq("A hospital in Chennai wants an offline triage-note classifier on nurses' ₹12,000 Android phones. Which plan is the strongest?",
        ["Distil BERT into a TinyBERT-sized student on in-domain notes, quantize to INT8 (embeddings included), then benchmark latency, RAM and accuracy on the actual phone",
         "Use BERT-base FP32 and ask nurses to wait",
         "Quantize BERT-base to INT8 and skip validation, since INT8 never changes predictions",
         "Prune BERT-base 90% unstructured; the file gets small enough"], 0,
        "Stack the levers, then measure on the real device.",
        "Distillation cuts layers (latency), INT8 cuts memory and speeds integer kernels, and in-domain data keeps accuracy on clinical text. Unstructured pruning would only shrink storage; skipping on-device benchmarking hides RAM and thermal problems.",
        topic="slm", level=4),
    mcq("A model compiled with XLA (jit_compile=True) runs fast in tests but very slowly in production, where each request has a different sequence length. What is happening?",
        ["XLA specialises the compiled program to the input shapes; each new shape triggers a recompile. Pad or bucket inputs into a few fixed shapes",
         "XLA only works on GPUs, so production fell back to an interpreter",
         "XLA disables operator fusion for text models",
         "Production servers have slower clocks"], 0,
        "Compilers love static shapes.",
        "XLA (like TensorRT engines with fixed profiles) generates code for specific tensor shapes. Variable shapes mean compile time is paid again and again. Bucketing to a few padded lengths keeps the cache hits high. On edge devices, static shapes are the norm for exactly this reason.",
        analogy="Like a query planner that caches one plan per query shape: send a new shape every time and you pay for planning on every request.",
        topic="compilers", level=4),
    out("import numpy as np\n"
        "rng = np.random.default_rng(0)\n"
        "a = np.abs(rng.normal(0, 1, 10000)); a[0] = 60.0   # one glare outlier\n"
        "bulk = a < 3\n"
        "for name, hi in [(\"minmax\", a.max()), (\"p99.99\", np.quantile(a, 0.9999))]:\n"
        "    s = hi / 127\n"
        "    q = np.clip(np.round(a / s), 0, 127) * s\n"
        "    rms = np.sqrt(np.mean((q[bulk] - a[bulk]) ** 2))\n"
        "    print(name, round(float(s), 4), round(float(rms), 4))",
        ["minmax 0.4724 0.137\np99.99 0.0307 0.0089", "minmax 0.0307 0.0089\np99.99 0.4724 0.137",
         "minmax 0.4724 0.0089\np99.99 0.0307 0.137", "minmax 0.4724 0.137\np99.99 0.4724 0.137"], 0,
        "A tighter range means a smaller step for the common values.",
        "Min-max lets one outlier set the step to 0.47, so typical values (0-3) have ~0.14 RMS error. Clipping at the 99.99th percentile gives a step of 0.03 and ~15x less error on the bulk, at the price of saturating the outlier. This is the idea behind TensorRT's percentile and entropy calibrators.",
        question="Calibrating one activation's INT8 range: min-max vs percentile clipping. What does this print?",
        topic="compilers", level=4),
    mcq("A vendor's report for a quantized model says: 'FP32: 40 ms latency. INT8: 1,600 inferences/s throughput, so 0.6 ms per inference: 66x faster!' What is wrong?",
        ["The INT8 throughput was measured with a large batch, so 1/throughput is not single-request latency; compare batch-1 latency with batch-1 latency",
         "Nothing; 1/throughput always equals latency",
         "INT8 throughput can never exceed FP32 throughput",
         "Latency should be reported in seconds, not ms"], 0,
        "Batch 32 at 20 ms also gives 1,600/s.",
        "Throughput with batching hides the per-request wait: 32 inputs in 20 ms is 1,600/s, yet each user waits 20 ms. A fair before/after table fixes batch size, threads, warm-up and the device, and reports latency, throughput, energy and RAM separately.",
        analogy="Like quoting a server's requests per second under full load as if it were the page-load time one user sees.",
        topic="opt-metrics", level=4),
    out("inf_mj, radio_mj, sleep_mj = 5, 120, 30   # energy per minute, per source\n"
        "total = inf_mj + radio_mj + sleep_mj\n"
        "after = inf_mj / 4 + radio_mj + sleep_mj   # INT8 makes inference 4x cheaper\n"
        "print(round(inf_mj / total, 3), round(1 - after / total, 3))",
        ["0.032 0.024", "0.032 0.75", "0.25 0.024", "0.968 0.75"], 0,
        "Amdahl's law, for energy.",
        "Inference is only 3.2% of the energy budget; the radio dominates. Making inference 4x cheaper saves just 2.4% of battery. Optimizing the model would not move the needle; sending fewer, smaller messages (features, not raw data) would. Always find the real bottleneck before compressing.",
        question="A battery LoRa soil sensor in a Nashik vineyard. What does this print?",
        analogy="Like optimizing a function that takes 3% of request time while the database call takes 80%: profile before you optimize.",
        topic="compression-why", level=4),
    # ------------------------------------------------------------------ extra fills
    fill("MobileNet's ____ multiplier α thins the channels of every layer; compute then scales by about α².", "width",
         "The other one is the resolution multiplier.",
         "Width multiplier α (e.g. 0.75, 0.5, 0.35) scales input and output channels, so the dominant pointwise cost scales by α². The resolution multiplier ρ shrinks the input image and scales cost by ρ². Both trade accuracy for a smaller, faster model.",
         topic="mobilenet", level=2),
    fill("Hardware-aware NAS often predicts a candidate's on-device latency by summing per-block timings stored in a latency ____ table.", "lookup",
         "Measure each block once, reuse many times.",
         "Each candidate block (e.g. MBConv, expansion 6, kernel 3) is timed once on the target device. A network's latency is then estimated as the sum of its blocks' entries, so thousands of candidates can be scored without deploying them.",
         topic="nas", level=2),
    fill("In TVM, the hardware you compile for is given as the ____, e.g. \"llvm -mtriple=aarch64-linux-gnu\" for a 64-bit ARM board. (one word)", "target",
         "The thing you aim the compiler at.",
         "The build step (relay.build(mod, target=...) in older tutorials; current TVM uses the Relax IR, which the M6 slides note replaced Relay) produces a library for exactly that target. Another device (a Jetson GPU via 'cuda') needs its own build, and auto-tuning logs are per target too.",
         topic="compilers", level=2),
    fill("Asymmetric 8-bit quantization maps [min, max] onto qmax − qmin = ____ integer steps (a number).", "255",
         "int8 runs from -128 to 127.",
         "127 − (−128) = 255 steps (256 levels), so scale = (max − min) / 255. Symmetric INT8 weights in TFLite use −127..127, i.e. 254 steps, so the range is exactly balanced around zero.",
         topic="quant-math", level=2),
    # ---- top-up 19-Nov-2026: Webinar Experiment 1 (edge vs cloud)
    mcq("In the webinar, the converter is given `converter.optimizations = [tf.lite.Optimize.DEFAULT]` and no representative dataset. What kind of quantization does that produce?",
        ["Dynamic-range quantization: weights stored as int8, activations kept in float",
         "Full-integer quantization: weights and activations int8",
         "Float16 quantization of all weights",
         "No quantization; DEFAULT only removes unused ops"], 0,
        "Without sample inputs, the converter cannot learn activation ranges.",
        "Optimize.DEFAULT on its own quantizes the weights, whose ranges are known from the weights themselves. Activation ranges depend on real inputs, so full int8 needs a representative_dataset as well. Float16 needs target_spec.supported_types = [tf.float16].",
        topic="quant-ptq-qat", level=1),
    tf("Dynamic-range quantization, as used in the webinar, needs no calibration data: the converter only needs the trained model.", True,
       "Which tensors does it quantize ahead of time?",
       "Only weights are quantized at conversion time, and their min/max are read straight from the weights. That makes it the easiest PTQ mode to try first, which is why the notebook uses it. Full-integer PTQ is the mode that needs calibration samples.",
       topic="quant-ptq-qat", level=1),
    fill("The webinar's first layer is Conv2D with 8 filters of 3x3 on a 1-channel image. Its parameter count, (3·3·1 + 1)·8, is ____.", "80",
         "Each filter has 9 weights plus 1 bias.",
         "3 x 3 x 1 = 9 weights + 1 bias = 10 per filter, x 8 filters = 80, matching model.summary(). Forgetting the bias gives 72, a common exam slip.",
         topic="opt-metrics", level=1),
    mcq("Where do about 99% of the webinar CNN's 50,618 parameters sit?",
        ["In the first Dense layer: Flatten turns the 14x14x8 feature map into 1,568 inputs, each connected to 32 units (50,208 params)",
         "In the Conv2D layer, because convolutions are the expensive part",
         "In the MaxPooling layer",
         "In the final Dense(10) softmax layer"], 0,
        "Count inputs x outputs for each Dense layer.",
        "Conv2D shares a 3x3 kernel across the image (80 params); pooling and Flatten have none; Dense(10) has 330. Flatten -> Dense multiplies the whole feature map by the layer width. So to shrink a small CNN, shrink what reaches Flatten (more pooling, global average pooling) instead of trimming conv filters.",
        diagram="""
Conv2D 8x3x3      80     |
MaxPool             0     |
Flatten (1568)      0     |
Dense 32       50,208     ################## 99.2%
Dense 10          330     |
""",
        topic="compression-why", level=1),
    out("params = 50_618\nprint(round(params * 4 / 1024, 2), round(params / 1024, 2))   # KB at FP32, at INT8",
        ["197.73 49.43", "202.47 50.62", "197.73 24.72", "49.43 197.73"], 0,
        "FP32 = 4 bytes per weight, INT8 = 1 byte; 1 KB = 1024 bytes here.",
        "50,618 x 4 B = 197.73 KB, the figure model.summary() printed. At 1 byte per weight the weights need 49.43 KB, so int8 alone is a 4x cut. The real .tflite was 54.65 KB: the extra ~5 KB is graph structure, quantization scales and float biases. Dividing by 1000 instead of 1024 gives the 202.47 option.",
        question="The webinar model's weights at FP32 and at INT8. What does this print?",
        topic="opt-metrics", level=1),
    out("conv = (3 * 3 * 1 + 1) * 8        # 'same' padding keeps 28x28x8\nflat = 14 * 14 * 8                # after MaxPool(2)\nd1 = flat * 32 + 32\nd2 = 32 * 10 + 10\nprint(conv, flat, d1, d2, conv + d1 + d2)",
        ["80 1568 50208 330 50618", "72 1568 50176 320 50568", "80 6272 200736 330 201146", "80 1568 50208 330 50618.0"], 0,
        "Each Dense layer: inputs x units + one bias per unit.",
        "These are the exact numbers in the webinar's model.summary(). The trap option without biases gives 50,568; forgetting the MaxPool (28 x 28 x 8 = 6,272 inputs) quadruples the Dense layer to ~200k parameters. One pooling layer cut the model 4x before any quantization.",
        question="Parameter count of the webinar CNN, layer by layer. What does this print?",
        topic="opt-metrics", level=2),
    mcq("What does 'dynamic' mean in the webinar's dynamic-range quantization?",
        ["Activation ranges are not fixed at conversion; where a kernel supports it, activations are quantized on the fly from their range in each inference, while the int8 weights are fixed in the file",
         "The weights are re-quantized every time the model is loaded",
         "The model switches between FP32 and INT8 depending on the battery level",
         "The quantization scale is learned during training"], 0,
        "What is known at conversion time and what is only known at run time?",
        "Weights are fixed, so their int8 scales are computed once. Activations depend on the input, so the runtime either computes in float (dequantizing weights) or measures each activation's range during the inference and quantizes it then. No calibration is needed, but this per-inference work is why full int8 is usually faster on integer hardware.",
        topic="quant-math", level=2),
    tf("The webinar's '11.39x compression ratio' (622.59 KB .keras -> 54.65 KB .tflite) is the size reduction produced by int8 quantization.", False,
       "What is the most that 32-bit -> 8-bit can give?",
       "Going from 4 bytes to 1 byte per weight is at most 4x. The rest is a file-format effect: the .keras file also stores the Adam optimizer's two moment tensors per weight plus metadata, and the .tflite drops them. Quoting 11x as 'what quantization does' is the slip to avoid in an exam answer.",
       topic="compression-why", level=2),
    mcq("The webinar's .keras file is 622.59 KB, while the FP32 weights are only 197.73 KB. What fills the rest?",
        ["The optimizer state saved with the model (Adam keeps two moment tensors the size of the weights) plus the model config and metadata",
         "The MNIST training images",
         "A second copy of the model in float64",
         "The training history (loss and accuracy curves)"], 0,
        "model.save() keeps what you need to resume training.",
        "3 x 197.73 = 593.2 KB covers weights + Adam's m and v; the remaining ~29 KB is the architecture JSON and archive metadata. model.save(..., include_optimizer=False) or exporting to TFLite drops the optimizer slots, which nobody needs for inference.",
        diagram="""
.keras 622.59 KB
  weights (fp32)   197.7 |#####
  Adam m           197.7 |#####
  Adam v           197.7 |#####
  config, meta     ~29   |#
""",
        topic="compression-why", level=2),
    fill("The webinar enables quantization with `converter.optimizations = [tf.lite.Optimize.____]`.", "DEFAULT",
         "The only non-deprecated member of tf.lite.Optimize.",
         "Optimize.DEFAULT turns on the converter's size and latency optimizations, which means weight quantization. Older members (OPTIMIZE_FOR_SIZE, OPTIMIZE_FOR_LATENCY) are deprecated aliases. What you add next decides the mode: a representative_dataset for full int8, or supported_types=[tf.float16] for FP16.",
         topic="quant-ptq-qat", level=2),
    mcq("Decompose the webinar's 11.39x (622.59 KB .keras -> 54.65 KB .tflite), using the FP32 weight size of 197.73 KB as the midpoint.",
        ["About 3.15x from dropping the .keras extras (optimizer state, metadata: 622.59 -> 197.73) times about 3.62x from int8 weights plus TFLite overhead (197.73 -> 54.65)",
         "About 4x from int8 times about 2.85x from pruning",
         "All 11.39x comes from int8 quantization",
         "About 8x from int8 (32 bits -> 4 bits) times about 1.4x from metadata"], 0,
        "Two ratios that multiply to 11.39.",
        "622.59 / 197.73 = 3.15 and 197.73 / 54.65 = 3.62; 3.15 x 3.62 = 11.39. Only the second factor is quantization, and it is below the ideal 4x because the .tflite also holds the graph, scales and float biases. No pruning was done, and int8 is 8 bits, not 4.",
        diagram="""
.keras 622.59 --/3.15 (drop Adam + meta)--> 197.73 fp32
fp32   197.73 --/3.62 (int8 + tflite)----->  54.65 .tflite
              total 3.15 x 3.62 = 11.39
""",
        topic="compression-why", level=3),
    mcq("The webinar suggests trying full-integer quantization next. Which converter set-up does that need, on top of Optimize.DEFAULT?",
        ["A representative_dataset generator yielding ~100-500 real training images shaped [1, 28, 28, 1] float32, supported_ops = [TFLITE_BUILTINS_INT8], and optionally inference_input_type / inference_output_type = tf.int8",
         "Nothing more: Optimize.DEFAULT already gives full int8",
         "A representative dataset of the 10,000 test images with their labels",
         "Set target_spec.supported_types = [tf.float16]"], 0,
        "Calibration needs inputs, not labels, and not the test set.",
        "The generator lets the converter observe activation ranges; TFLITE_BUILTINS_INT8 makes conversion fail loudly if an op cannot be int8. Using the test set for calibration leaks it into the model-building process, and labels are never used. Float16 is a different mode that halves size and keeps float maths.",
        code="def rep_data():\n    for img in x_train[:200]:\n        yield [img[None].astype('float32')]\nconverter.optimizations = [tf.lite.Optimize.DEFAULT]\nconverter.representative_dataset = rep_data\nconverter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]",
        lang="text",
        topic="quant-ptq-qat", level=3),
    tf("Since the .tflite model predicted 7 with confidence 0.99985 on the saved test image, its test accuracy can be reported as the Keras model's 98.05%.", False,
       "One image or 10,000?",
       "One confident correct prediction is a smoke test, not an accuracy measurement. The webinar never ran the .tflite on the test set, so the quantized accuracy is unknown. The fix is a loop over all 10,000 x_test images through the interpreter, comparing argmax with y_test, and reporting the drop next to the size gain.",
       topic="opt-metrics", level=3),
    out("def total(side, filters):        # side = feature-map width after pooling\n    conv = (3 * 3 * 1 + 1) * filters\n    dense1 = side * side * filters * 32 + 32\n    return conv + dense1 + (32 * 10 + 10)\nprint(total(14, 8), total(7, 8), total(14, 16))",
        ["50618 12986 100874", "50618 25298 100874", "50618 12986 50778", "50618 12986 101168"], 0,
        "Dense1's input is side x side x filters.",
        "The webinar's model is total(14, 8). Adding a second MaxPool (7x7) quarters the Flatten size and cuts the model to ~13k parameters, a 3.9x shrink before any quantization. Doubling the conv filters doubles the Dense layer instead. Architecture changes at the Flatten boundary beat trimming the conv layer.",
        question="How the webinar CNN's size reacts to two design changes. What does this print?",
        topic="compression-why", level=3),
    fill("TFLite's int8 scheme quantizes Conv2D weights per output channel. The webinar's Conv2D (8 filters, 3x3) therefore gets ____ weight scales (a number).", "8",
         "One scale per filter.",
         "Per-channel (per-axis) quantization gives each output channel its own scale (and zero point 0 for weights), so a filter with small weights is not crushed by a neighbour with large ones. 8 filters -> 8 scales; per-tensor would use 1 for the whole layer.",
         topic="quant-math", level=3),
    out("keras_kb, tflite_kb, params = 622.59, 54.65, 50_618\nfp32_kb = params * 4 / 1024\nint8_kb = params / 1024\nprint(round(keras_kb - 3 * fp32_kb, 1), round(tflite_kb - int8_kb, 1))",
        ["29.4 5.2", "424.9 5.2", "29.4 -143.1", "227.1 5.2"], 0,
        "Adam: weights + m + v = 3 copies.",
        "Taking weights and both Adam slots out of the .keras leaves ~29 KB of config and archive overhead; taking the int8 weights out of the .tflite leaves ~5 KB of FlatBuffer graph, per-channel scales and float biases. So both files are explained by their tensors. Subtracting only one FP32 copy (424.9) is the mistake that makes '11x from quantization' look plausible.",
        question="What is left in each file after the tensors are accounted for (KB)? What does this print?",
        topic="compression-why", level=4),
    mcq("You want a ratio that isolates what dynamic-range quantization did to the webinar's model. Which baseline should the 54.65 KB .tflite be compared with?",
        ["A float32 .tflite of the same model converted without optimizations (roughly 200 KB), giving about 3.6x",
         "The .keras file saved after training, as the notebook did",
         "The 'Total params' count x 1 byte",
         "The dynamic-range .tflite compressed with gzip"], 0,
        "Change one thing at a time: same format, different precision.",
        "Same converter, same format, only the precision differs, so the ratio is purely quantization. The .keras baseline mixes in the optimizer state; params x 1 byte is the int8 size itself, not a baseline; gzip measures a different thing again. The same rule applies to latency: compare float .tflite vs int8 .tflite on the same device.",
        analogy="Like measuring a code change's speed-up: you compare the same build with and without the change, not a debug build against a release build.",
        topic="opt-metrics", level=4),
    tf("Switching the webinar's model from dynamic-range to full-integer quantization would make the .tflite file about 4x smaller again.", False,
       "What is still 32-bit in the dynamic-range file?",
       "Weights are already int8 in the dynamic-range file. Full int8 adds activation scales and zero points, and makes biases int32, so the file stays roughly the same size. Its gains are at run time: integer-only kernels, int8 activations (less RAM traffic), and compatibility with integer-only accelerators such as the Edge TPU and many NPUs.",
       topic="quant-ptq-qat", level=4),
    out("import numpy as np\nw = np.array([0.31, -0.12, 0.05, -0.27, 0.0])      # one weight row\ns = np.abs(w).max() / 127                           # symmetric int8\nq = np.round(w / s).astype(np.int8)\nerr = np.abs(q * s - w).max()\nprint(q.tolist(), round(float(s), 5), round(float(err), 5), bool(err <= s / 2))",
        ["[127, -49, 20, -111, 0] 0.00244 0.00118 True", "[127, -49, 21, -111, 0] 0.00244 0.00118 True", "[127, -49, 20, -111, 0] 0.00122 0.00118 True", "[255, -98, 41, -221, 0] 0.00122 0.00059 True"], 0,
        "scale = max|w| / 127; rounding error is at most half a step.",
        "This is how the webinar's int8 weights are stored: zero point 0, one scale per tensor or channel. The largest weight maps to 127, 0.0 stays exactly 0, and every weight is off by at most scale/2 (here 0.00118 for 0.05). The 255 option uses an unsigned range that symmetric int8 cannot hold.",
        question="Symmetric int8 quantization of one weight row. What does this print?",
        topic="quant-math", level=4),
    mcq("A project report says: 'After quantizing to TFLite, inference became 67x faster (5.30 ms -> 0.079 ms).' What is wrong with that claim?",
        ["Both numbers come from the same .tflite file: 5.30 ms is the HTTP + JSON round trip to a local server, 0.079 ms is the in-process call, so the 67x measures transport, not quantization",
         "Nothing: quantization usually gives a 67x speed-up",
         "The numbers are swapped: the cloud was faster",
         "The 67x is right but should be 11.39x, the compression ratio"], 0,
        "Which model did each path run?",
        "To measure what quantization did to latency, time a float32 .tflite and the int8 .tflite with the same in-process loop on the target device. Size, speed and transport are three different ratios; mixing them up gives headline numbers that do not survive review.",
        topic="opt-metrics", level=4),
    # ---- top-up Dec-2026: Lab 1 (EC-1) measured numbers, Extensions A and C
    fill("In Lab 1's CNN, the MaxPooling2D and Flatten layers each have ____ trainable parameters (a number).", "0",
         "They pick or rearrange values; do they learn anything?",
         "Pooling keeps the max of each 2x2 patch and Flatten reshapes 14x14x8 into 1,568 values; neither has weights. Yet together they decide the input size of the next Dense layer, which holds 99.2% of the model's 50,618 parameters.",
         topic="compression-why", level=1),
    mcq("In Lab 1 Extension A, the converter is given a `representative_dataset` of 200 training images. What does it do with them?",
        ["Runs them through the float model, records the range (min/max) of every activation tensor, and picks each tensor's int8 scale and zero point from it",
         "Retrains the model on those 200 images in int8",
         "Uses their labels to check accuracy after conversion",
         "Stores them inside the .tflite file as test data"], 0,
        "Weights have known ranges; activations only exist when data flows through.",
        "Calibration only observes: no weight changes, no labels are read, nothing is stored in the file. The ranges it sees become the activations' scales and zero points, so the images should look like real deployment inputs. Step 2's dynamic-range model skipped this because it never fixes activation ranges ahead of time.",
        analogy="Like a load test that records peak values so you can size your buffers: you watch real traffic, you do not change the code.",
        diagram="""
200 images -> float model -> watch every activation
   conv out  range [0, 5.1]  -> scale, zero_point
   dense out range [0, 8.7]  -> scale, zero_point
weights: untouched (already quantized from their own range)
""",
        topic="quant-ptq-qat", level=1),
    tf("Many small microcontrollers (for example a Cortex-M0+) have no floating-point unit, so float32 maths runs in slow software emulation; that is one reason TinyML models are quantized to full int8.", True,
       "No FPU means no float instructions in hardware.",
       "Without an FPU, every float multiply becomes a library routine of many instructions, while int8 maths runs natively (and with SIMD on Cortex-M4/M7). Full int8 also cuts activation RAM 4x, which matters as much on a chip with 256 KB of SRAM. This is the integer-only hardware Lab 1 Extension A's model is built for.",
       topic="compression-why", level=1),
    tf("In Lab 1, converting the .keras model (622.7 KB) to a float32 .tflite with no optimization at all already gave a file about 3x smaller (201.2 KB), even though every weight was still 4 bytes.", True,
       "What does the .keras file keep besides the weights?",
       "The .keras file also stores Adam's two moment tensors per weight plus the config, roughly three copies of the 197.7 KB of weights; the .tflite keeps only what inference needs. Quantization then took 201.2 -> 54.6 KB (3.7x). Reporting the 11.4x total as 'what quantization did' merges two separate effects.",
       topic="compression-why", level=1),
    out("def params(side):                 # side = feature-map width after the conv\n"
        "    conv = (3 * 3 * 1 + 1) * 8\n"
        "    flat = (side // 2) ** 2 * 8       # after MaxPool(2)\n"
        "    return conv + (flat * 32 + 32) + (32 * 10 + 10)\n"
        "print(params(28), params(26))       # 'same' keeps 28, 'valid' gives 26",
        ["50618 43706", "50618 50618", "43706 50618", "50618 173498"], 0,
        "Padding changes no conv weights, but it changes what reaches Flatten.",
        "'same' keeps the 28x28 map, MaxPool gives 14x14x8 = 1,568 inputs to Dense(32): 50,618 in total, Lab 1's model.summary(). 'valid' trims a 1-pixel border (26x26), pooling gives 13x13x8 = 1,352 and the total drops to 43,706. The conv layer is 80 either way, which makes '50618 50618' tempting. Forgetting the pool gives 173,498. None of these is near the brief's '~5,900'.",
        question="Lab 1's CNN with padding='same' vs padding='valid'. What does this print?",
        diagram="""
same : 28x28x8 -pool-> 14x14x8 = 1,568 -> Dense 50,208
valid: 26x26x8 -pool-> 13x13x8 = 1,352 -> Dense 43,296
conv layer: 80 params in both cases
""",
        topic="compression-why", level=2),
    mcq("The Lab 1 brief says the CNN has 'approximately 5,900' parameters, but model.summary() prints 50,618. What is the right conclusion?",
        ["The brief's figure is a slip: Flatten (1,568) x Dense(32) alone is 50,176 weights, and even 'valid' padding gives 43,706, so ~5,900 cannot match this architecture",
         "Keras counts every weight twice (forward and backward pass), so the real number is about 25,000",
         "5,900 is the count after dynamic-range quantization removes the small weights",
         "5,900 counts only trainable parameters; the rest are non-trainable optimizer slots"], 0,
        "Recount the biggest layer by hand.",
        "Quantization changes the bytes per weight, not the number of weights, and Adam's slots never appear in model.summary(). Trust the summary and check it: 80 + 50,208 + 330. A memory estimate built on 5,900 would be 8.6x too small (23.6 KB instead of 197.7 KB at FP32), so flag a source's wrong number and show the arithmetic, as the Lab 1 report did.",
        topic="opt-metrics", level=2),
    fill("Lab 1 Extension A forces an integer-only model with `converter.target_spec.supported_ops = [tf.lite.OpsSet.____]`.", "TFLITE_BUILTINS_INT8",
         "Built-in ops, 8-bit only.",
         "TFLITE_BUILTINS_INT8 restricts the converter to int8 kernels, so the graph has no float compute ops. The default set, TFLITE_BUILTINS, allows float fallbacks. inference_input_type / inference_output_type then decide whether the model's own input and output are float or (u)int8.",
         topic="quant-ptq-qat", level=2),
    mcq("Extension A measured: dynamic-range 54.6 KB, 0.0210 ms; full INT8 54.9 KB, 0.0111 ms. Which explanation fits both numbers?",
        ["The weights were int8 in both files and activations are created at run time, so the file cannot shrink; full INT8 is faster because every kernel runs integer maths with no per-call float conversion",
         "Full INT8 stores the activations in the file, which makes it larger, and they are pre-computed, which makes it faster",
         "The 200 calibration images are stored in the full-INT8 file (+0.3 KB), and caching them speeds up inference",
         "Full INT8 uses 4-bit weights, so it should be smaller; the size result is a measurement error"], 0,
        "Which tensors live in the file, and which exist only while the model runs?",
        "Activations are produced from each input, so no mode can store them; the extra 0.3 KB is activation scales and zero points. Dynamic-range kernels quantize activations on the fly or dequantize weights to float on every call; full INT8 skips that, about 1.9x faster here. Its real wins are speed, 4x smaller activation RAM and integer-only hardware, not file size.",
        diagram="""
in the file (both) : int8 weights + scales + graph
in RAM at run time : activations
  dynamic-range    : float32 activations, convert per call
  full INT8        : int8 activations, integer kernels only
""",
        topic="quant-ptq-qat", level=2),
    out("import numpy as np\n"
        "scale, zp = 1 / 255, 0               # model_int8 input: uint8, range [0, 1]\n"
        "x = np.array([0, 84, 255]) / 255     # three normalised MNIST pixels\n"
        "q = np.clip(np.round(x / scale + zp), 0, 255).astype(np.uint8)\n"
        "print(q.tolist(), q.nbytes)",
        ["[0, 84, 255] 3", "[0, 0, 1] 3", "[0, 84, 255] 12", "[-128, -44, 127] 3"], 0,
        "With scale 1/255 and zero point 0, dividing by the scale undoes the /255 of training.",
        "x / (1/255) = x × 255, so the quantized input is exactly the original pixel byte, one byte each (784 B per image instead of 3,136 B as float32). Casting x straight to uint8 (the '[0, 0, 1]' option) skips the scale and wipes out the image. '[-128, -44, 127]' is what an int8 input with zero point -128 would hold for the same range.",
        question="Extension A's runner quantizes the input for the uint8 model with q = x / scale + zero_point. What does this print?",
        topic="quant-math", level=2),
    fill("Extension C on the 10,000-image test set: full INT8 97.63% vs FP32 97.61%. The 0.02-point gain is ____ images (a number).", "2",
         "0.02% of 10,000.",
         "0.0002 × 10,000 = 2 images: noise, not proof that int8 is 'more accurate'. Rounding nudges a few borderline predictions either way. The right reading is 'no measurable accuracy cost'; a different calibration set could flip the sign.",
         topic="opt-metrics", level=2),
    mcq("You convert with Optimize.DEFAULT plus a representative dataset but WITHOUT `supported_ops = [TFLITE_BUILTINS_INT8]`, and the model contains an op that has no int8 kernel. What happens, compared with setting it?",
        ["Without it, the converter quietly keeps that op in float (with quantize/dequantize around it) and succeeds; with TFLITE_BUILTINS_INT8 the conversion fails with an error, so you find out before shipping to integer-only hardware",
         "Both conversions fail with the same error",
         "Without it every op stays float32; with it the unsupported op is deleted from the graph",
         "Both succeed and produce identical, fully integer models"], 0,
        "One setting is a preference, the other a requirement.",
        "A representative dataset alone gives 'integer with float fallback': fine on a phone CPU, a problem on a Coral Edge TPU or an FPU-less MCU, where the float op runs on the host CPU or not at all. TFLITE_BUILTINS_INT8 turns the silent fallback into a loud failure. Lab 1's tiny CNN converts cleanly either way, because all its ops have int8 kernels.",
        analogy="Like compiling with -Werror: the same warning that scrolled past unnoticed now stops the build before it ships.",
        topic="quant-ptq-qat", level=3),
    mcq("A team gives Lab 1's dynamic-range `model.tflite` (int8 weights, float activations) to a Coral Edge TPU and to a phone NPU. Why do both disappoint?",
        ["Integer-only accelerators need int8 activations as well as int8 weights; ops with float activations are not mapped to the accelerator and run on the host CPU (or compilation fails), so the model must be full-integer quantized",
         "Dynamic-range models are too large for an accelerator's memory",
         "Accelerators require float16 weights",
         "Edge TPUs and NPUs only run models trained with QAT"], 0,
        "Which number format do those chips' multiply units accept?",
        "The Edge TPU compiler maps only fully int8 ops and leaves the rest on the CPU; many NPU delegates behave the same way. Dynamic-range works well on a CPU, which is why Step 2 looks fine on a laptop. For integer hardware use Extension A's recipe: representative dataset + TFLITE_BUILTINS_INT8. QAT is one way to get a good int8 model, not a hardware requirement.",
        topic="quant-ptq-qat", level=3),
    out("import numpy as np\n"
        "q = np.zeros(10, dtype=np.uint8); q[7] = 255; q[1] = 1   # uint8 softmax output\n"
        "scale, zp = 1 / 256, 0\n"
        "p = (q.astype(np.float32) - zp) * scale\n"
        "print(int(np.argmax(p)), float(p.max()), float(p.sum()))",
        ["7 0.99609375 1.0", "7 1.0 1.0", "7 255.0 256.0", "1 0.99609375 1.0"], 0,
        "real = (q - zero_point) × scale, and q tops out at 255.",
        "q = 255 becomes 255/256 = 0.996, the highest confidence a uint8 softmax can express: it can never print 1.0 or the float model's 0.9999. The scores still sum to 1. Skipping the dequantize step gives the raw 255 and 256.",
        question="Dequantizing the full-int8 model's uint8 softmax output (scale 1/256, zero point 0, the usual quantized-softmax parameters). What does this print?",
        topic="quant-math", level=3),
    out("import numpy as np\n"
        "y = np.array([0] * 90 + [1] * 10)                  # 1 = pedestrian (rare)\n"
        "fp32 = y.copy(); fp32[[0, 1, 2]] = 1               # 3 false alarms\n"
        "int8 = y.copy(); int8[[95, 96, 97]] = 0            # 3 missed pedestrians\n"
        "for name, p in [('fp32', fp32), ('int8', int8)]:\n"
        "    acc = (p == y).mean()\n"
        "    recall = (p[y == 1] == 1).mean()\n"
        "    print(name, float(acc), float(recall))",
        ["fp32 0.97 1.0\nint8 0.97 0.7", "fp32 0.97 1.0\nint8 0.97 1.0", "fp32 0.97 0.97\nint8 0.97 0.97", "fp32 1.0 0.97\nint8 0.7 0.97"], 0,
        "Recall looks only at the rows where y == 1.",
        "Both models get 97 of 100 right, but FP32's errors are false alarms while INT8 misses 3 of the 10 pedestrians: recall 0.7. Overall accuracy hides it because pedestrians are only 10% of the data. That is the Lab 1 Extension C answer to 'when is INT8 unacceptable?': for a safety class, compare per-class recall (false negatives), not the headline accuracy.",
        question="Two models with the same overall accuracy on a pedestrian test set. What does this print?",
        topic="opt-metrics", level=3),
    mcq("Extension C asks: 'At what accuracy threshold would INT8 quantization become unacceptable for a given application?' Which answer is strongest?",
        ["There is no universal number; the application sets it. A digit reader can accept a 1-2 point drop for 4x less memory; a pedestrian or arrhythmia detector should accept no measurable drop in recall on the critical class, checked per class before deployment",
         "Any drop above 1 percentage point is unacceptable for every application",
         "INT8 is acceptable as long as overall test accuracy stays above 90%",
         "INT8 is never acceptable for safety systems, so they must run FP32"], 0,
        "Who pays for a mistake, and for which kind of mistake?",
        "Thresholds come from the cost of errors, not a rule of thumb. A fixed 1-point rule rejects harmless drops and can accept harmful ones when overall accuracy hides a collapse in one class. 'Never INT8 for safety' is also wrong: many safety products run int8 after per-class validation, QAT or mixed precision.",
        topic="opt-metrics", level=3),
    mcq("The Lab 1 brief says a .tflite file is 'typically 4-15x smaller than the original SavedModel'. Which reading is correct?",
        ["Only about 4x can come from FP32 -> INT8 precision (3.7x measured); anything beyond depends on extras the source file carries, such as optimizer state, so the range describes the source format, not TFLite",
         "TFLite's FlatBuffer format compresses the weights like zip, giving up to 15x",
         "Dynamic-range INT8 gives 4x and full INT8 adds another 3.75x by quantizing the activations, up to 15x",
         "The ratio grows with model size, so large models reach 15x from quantization alone"], 0,
        "4 bytes -> 1 byte is the ceiling for precision alone.",
        "Lab 1's measured chain: .keras 622.7 KB -> FP32 .tflite 201.2 KB (3.1x, no quantization) -> INT8 .tflite 54.6 KB (3.7x). A model saved without optimizer state would show only about 4x. FlatBuffers are not compressed, and full INT8 does not shrink the file further (Extension A: 54.9 KB).",
        diagram="""
.keras     622.7 KB  (weights + Adam m, v + config)
  | /3.1   drop optimizer state, no quantization
FP32 .tflite 201.2 KB
  | /3.7   int8 weights  (ceiling 4x)
INT8 .tflite  54.6 KB    total 11.4x
""",
        topic="compression-why", level=3),
    tf("In a full-INT8 TFLite model the biases are stored as int32, with scale = input scale × weight scale, which is one reason the file is not smaller than the dynamic-range version.", True,
       "What does the bias get added to?",
       "A bias is added to the int32 accumulator of int8 × int8 products, so it must be in the same units: int32 with scale s_in × s_w and zero point 0. That is 4 bytes per bias, the same as the float32 bias in the dynamic-range file. In Lab 1 there are only 50 biases (8 + 32 + 10), so most of Extension A's extra 0.3 KB is activation scales and zero points.",
       topic="quant-math", level=3),
    tf("If you forget to dequantize the uint8 output of Lab 1's full-int8 model, the predicted class (argmax) changes.", False,
       "Is (q - zero_point) × scale order-preserving when scale > 0?",
       "Dequantization is monotonic, so the largest q is still the largest probability and an accuracy test still passes; that is why this bug survives testing. What breaks is anything that reads the value: a 'confidence > 0.9' rule sees 255, logs show integers, and averaging scores with a float model mixes scales. Dequantize at the edge of your inference wrapper, as the lab's Runner class does.",
       topic="quant-math", level=4),
    mcq("For the full-int8 model, a teammate skips the runner's quantize step and writes the raw MNIST bytes (0-255, uint8) straight into the input tensor. Predictions are identical. What is the right verdict?",
        ["It works only because this model's input scale is exactly 1/255 with zero point 0, so x / scale + zp equals the raw byte; read scale and zero point from get_input_details() instead, because recalibration or different normalisation changes them and the shortcut then breaks silently",
         "It is the correct general method: uint8 inputs always take raw sensor bytes",
         "It cannot work; uint8 models reject raw bytes with a ValueError",
         "It works because TFLite rescales any uint8 input to [0, 1] internally"], 0,
        "Compute x / scale + zero_point for x = byte / 255.",
        "Calibration saw inputs spanning exactly [0, 1], so scale = 1/255 and zero point 0 make q = byte; the same coincidence made Extension E's 784-byte uint8 body an exact input. Normalise with a mean and std, or calibrate on images that never reach 1.0, and the parameters change; hard-coded raw bytes then feed the wrong scale with no error. Treat quantization parameters as part of the model's interface.",
        analogy="Like hard-coding a timezone offset that happens to be zero on the dev server: correct until the first deploy somewhere else.",
        topic="quant-math", level=4),
    mcq("Full INT8 keeps overall accuracy, but recall on a rare 'crack' class of a factory defect model drops from 0.96 to 0.81. Which pair of fixes targets the cause?",
        ["Quantization-aware training (fine-tune with fake-quant so the weights adapt to rounding) or mixed precision (keep the most sensitive layers, often the first and last, in float or with 16-bit activations), then re-check per-class recall",
         "Add more calibration images of the majority 'no defect' class only",
         "Lower the confidence threshold until overall accuracy matches FP32 again",
         "Switch from per-channel to per-tensor weight quantization to reduce the number of scales"], 0,
        "Make the model robust to rounding, or stop rounding where it hurts.",
        "QAT lets training see the INT8 rounding; mixed precision keeps sensitive layers precise (TFLite's 16x8 mode keeps activations in int16). A calibration set helps only if it covers the rare class, so adding 'no defect' images goes the wrong way. A lower threshold trades misses for false alarms without fixing the model, and per-tensor scales add error. Measure each layer's sensitivity first to choose what stays in higher precision.",
        topic="quant-ptq-qat", level=4),
    # ---- top-up Dec-2026: Model Optimization Techniques I and II slides (deck pages 404-499)
    mcq("The Session 11 deck opens with 'a model has four budgets, and edge devices cap all of them'. Which of these is NOT one of the four?",
        ["The number of training epochs",
         "Memory: flash for the weights, RAM for the activations",
         "Latency",
         "Energy"], 0,
        "Which one only matters before the model reaches the device?",
        "The four budgets are memory (ROM/flash and RAM/activations), latency, energy and accuracy (a task-defined minimum). Every M6 technique trades something (accuracy, training time, portability) for one of them. Epochs are a training cost the device never sees.",
        diagram="""
budget     edge limit           knob that helps
flash/RAM  256 KB-2 MB (MCU)    INT8, prune, smaller arch
latency    10-100 ms            INT8 kernels, fusion
energy     months on a battery  fewer bits, MACs, DRAM reads
accuracy   task minimum         distil, QAT, fine-tune
""",
        topic="compression-why", level=1),
    mcq("The M6 taxonomy lists quantization, pruning, distillation, NAS and compact blocks, and puts operator fusion, constant folding and memory planning in a separate box. Why?",
        ["They are lossless rewrites done by the compiler or runtime: the model computes the same function, only faster",
         "They are lossy and cost more accuracy than quantization",
         "They are only used during training",
         "They remove parameters, like pruning"], 0,
        "Does fusing Conv + BN + ReLU change the answer the model gives?",
        "Fusion and folding change how a graph is executed, not what it computes; the deck measured outputs equal within 1e-4 after ONNX Runtime's passes. That is why they belong to Session 12's compiler section, while the M6 levers change the model itself and must be re-validated for accuracy.",
        analogy="Like minifying a bundle versus refactoring a module: minifying keeps behaviour identical, a refactor needs the test suite run again.",
        topic="compilers", level=1),
    fill("The deck's number-format table: INT4 weights use 4 bits, so they are ____ times smaller than FP32 (a number).", "8",
         "32 / 4.",
         "bytes = parameters × bits / 8. FP32 -> INT8 is 4x, -> INT4 is 8x, -> binary 32x. INT4 is used weight-only (LLMs, packed GPU/NPU kernels), and its per-group scales add a little, which is why the deck counts block-quantized INT4 as about 4.5 bits per weight.",
         topic="quant-math", level=1),
    tf("In knowledge distillation the temperature T > 1 is used only during training; the deployed student runs its softmax at T = 1.", True,
       "Is the teacher even present at inference?",
       "T softens the teacher's and the student's outputs so the student can learn which classes are similar. At inference the teacher is gone and the student is an ordinary network; the deck: 'inference always T = 1 -- temperature is a training-time device'. Shipping a softmax with T baked in would flatten its confidences.",
       topic="distillation", level=1),
    mcq("What does the lottery ticket hypothesis (Frankle & Carbin, 2019) claim?",
        ["A dense network contains a sparse subnetwork that, trained alone from its original initialisation, can match the dense network's accuracy",
         "Randomly initialised weights work as well as trained ones",
         "Pruning always speeds up inference by the sparsity ratio",
         "Only one trained model in a thousand is worth deploying"], 0,
        "A small 'winning ticket' hidden inside a big network.",
        "It is found by iterative magnitude pruning that rewinds the surviving weights to their initial values (ResNet-18 subnets at 10-20% of the size reach 93.2% vs 94.1% on CIFAR-10). The deck's practical reading: tickets are expensive to find and rarely bring hardware speed-ups, so for edge projects prune and fine-tune a trained network.",
        topic="pruning", level=1),
    fill("Since September 2024 TensorFlow Lite is called ____ (one word); the .tflite format and the converter call are unchanged.", "LiteRT",
         "Lite RunTime.",
         "Google renamed TFLite to LiteRT: the package is ai-edge-litert and tf.lite.Interpreter is deprecated in favour of the LiteRT interpreter. Old names survive in commands and binaries (benchmark_model, org.tensorflow.lite), so say 'LiteRT (formerly TFLite)'.",
         topic="quant-ptq-qat", level=1),
    mcq("The deck splits on-device small language models into encoders (BERT family) and generative decoders. Which job needs a generative SLM?",
        ["Summarising a long chat into three lines",
         "Classifying a support ticket into one of 12 intents",
         "Tagging names and places in a sentence",
         "Turning a sentence into an embedding vector for search"], 0,
        "Which job writes new text?",
        "Classify, tag, rank and embed are one forward pass of an encoder such as TinyBERT or DistilBERT. Writing text needs a decoder that runs one pass per new token, keeps a growing KV cache and is limited by memory bandwidth. The deck: 'encoders are shrunk for compute; generators are shrunk for bytes'.",
        topic="slm", level=1),
    fill("Computing every part of a graph that depends only on constants once, at compile time, is called constant ____. (one word)", "folding",
         "The same word as in BatchNorm ____.",
         "Constant folding, BN folding into the preceding conv, operator fusion, layout changes and dead-code removal are the standard graph passes. The deck measured ONNX Runtime cutting MobileNetV2 from 209 to 56 graph nodes (3.7x) with outputs equal within 1e-4.",
         topic="compilers", level=1),
    out("import numpy as np\n"
        "w = np.array([-0.62, -0.18, 0.05, 0.31, 0.97])\n"
        "S = (w.max() - w.min()) / 255\n"
        "Z = int(round(-128 - w.min() / S))\n"
        "q = np.clip(np.round(w / S) + Z, -128, 127).astype(int)\n"
        "print(round(float(S), 6), Z, q.tolist())",
        ["0.006235 -29 [-128, -58, -21, 21, 127]",
         "0.006235 29 [-70, 0, 37, 79, 127]",
         "0.007638 0 [-81, -24, 7, 41, 127]",
         "0.006235 -29 [-99, -29, 8, 50, 156]"], 0,
        "Z = round(q_min − x_min / S); then q = round(x / S) + Z, clipped.",
        "S = 1.59 / 255 = 0.006235. −0.62 / S = −99.4, so Z = round(−128 + 99.4) = −29, the minimum lands exactly on −128 and the maximum on 127. Every round-trip error stays below S/2 = 0.0031 because nothing was clipped. The symmetric option (Z = 0, S = 0.97/127) leaves the codes below −81 unused; the last option forgot to add Z and to clip.",
        question="The deck's worked example: asymmetric INT8 for five weights. What does this print?",
        diagram="""
x   : -0.62  -0.18   0.05   0.31   0.97
x/S : -99.4  -28.9    8.0   49.7  155.6
+ Z (-29), round, clip to [-128, 127]
q   : -128    -58    -21     21    127
""",
        topic="quant-math", level=2),
    mcq("INT4 weight-only schemes for on-device LLMs (e.g. torchao with group_size=32) use which granularity, and why?",
        ["Per-group: one scale per 32-128 consecutive weights, because 16 levels per scale are too coarse for a whole channel with outliers; the extra metadata buys much lower error at 4 bits",
         "Per-tensor: one scale for the whole matrix is the most accurate choice at 4 bits",
         "Per-token: the scales are computed at run time from each input token",
         "No scale: the 4-bit integers are used directly as the weights"], 0,
        "How many integer levels does 4 bits give one scale to work with?",
        "Granularity trades metadata for error: per-tensor (one pair), per-channel (standard for INT8 weights), per-group (a pair every 32-128 weights), per-token/dynamic (activations, computed at run time). With 16 levels, one outlier in a long channel ruins the grid. The deck's own experiment: at INT2, per-channel PTQ kept 74% where per-tensor kept 34%.",
        topic="quant-math", level=2),
    mcq("The deck lists three PTQ flavours: dynamic range, weight-only, and static (full integer). A team runs an LLM decoder on a phone CPU, where decoding is memory-bound. Which flavour fits first, and why?",
        ["Weight-only (INT8/INT4 weights, compute in float after dequantizing): no calibration data, and it cuts the bytes streamed per token, which is what limits decode",
         "Static full-integer, because integer arithmetic is the bottleneck in decode",
         "Dynamic range, because an LLM's weights are too small to be worth quantizing",
         "None: LLMs cannot be post-training quantized"], 0,
        "What does each new token have to read from memory?",
        "Decode reads every weight once per token, so fewer bytes per weight is the win; the arithmetic is not the bottleneck. Static full-integer suits integer-only targets (MCUs, NPUs, Edge TPU) and needs a calibration set; dynamic range quantizes activations on the fly, a quick CPU/GPU win for compute-heavy layers. The deck lists weight-only for 'memory-bound models: LLM decoding, large embeddings'.",
        topic="quant-ptq-qat", level=2),
    tf("The deck's order of operations puts pruning before quantization, because pruning decisions use FP32 magnitudes and quantizing first wastes bits on weights that are then deleted.", True,
       "Which step should see the most precise weights?",
       "Typical order: pick or search the architecture, train FP32, distil, prune + fine-tune, quantize (PTQ or QAT), compile for the target, validate on the device. Pruned + quantized networks lose accuracy super-additively, so the deck recommends fine-tuning with both active (QAT with the pruning mask fixed).",
       analogy="Like deleting dead code before minifying the bundle: minifying first spends effort on code you are about to throw away.",
       topic="compression-why", level=2),
    out("steps, target, kept = 5, 0.80, 1.0\n"
        "wants, amounts = [], []\n"
        "for k in range(1, steps + 1):\n"
        "    want = 1 - (1 - target) ** (k / steps)   # cumulative sparsity\n"
        "    amounts.append(round((want - (1 - kept)) / kept, 3))\n"
        "    wants.append(round(want, 3))\n"
        "    kept = 1 - want\n"
        "print(wants)\n"
        "print(amounts)",
        ["[0.275, 0.475, 0.619, 0.724, 0.8]\n[0.275, 0.275, 0.275, 0.275, 0.275]",
         "[0.16, 0.32, 0.48, 0.64, 0.8]\n[0.16, 0.16, 0.16, 0.16, 0.16]",
         "[0.275, 0.475, 0.619, 0.724, 0.8]\n[0.275, 0.2, 0.144, 0.105, 0.076]",
         "[0.16, 0.32, 0.48, 0.64, 0.8]\n[0.16, 0.19, 0.235, 0.308, 0.444]"], 0,
        "PyTorch's prune 'amount' is a fraction of the weights still remaining.",
        "The kept fraction shrinks geometrically, 0.2^(k/5), so each step prunes the same 27.5% of what is left and the cumulative sparsity reaches 0.8 at step 5. Passing 0.16 (80% / 5) every step would prune 16% of the remainder each time and end at 1 − 0.84^5 = 58%. The deck's starter code fine-tunes for 3 epochs between steps with the mask applied.",
        question="The deck's iterative global pruning loop: cumulative sparsity and per-step amount. What does this print?",
        diagram="""
kept  1.00 -> 0.72 -> 0.53 -> 0.38 -> 0.28 -> 0.20
step     prune 27.5% of what is left, fine-tune
""",
        topic="pruning", level=2),
    mcq("The M6 slides write the distillation loss as L = α·T²·KL(q_teacher ‖ p_student) + (1 − α)·CE(y, p) with α = 0.7, while some papers put α on the hard-label term. What should you do before reusing a published α?",
        ["Check which term α multiplies: α = 0.7 in the slides' convention puts 70% of the weight on the teacher; in the other convention the same number puts 70% on the hard labels",
         "Nothing: α means the same thing in every paper",
         "Drop the T² factor, since that is what differs between the conventions",
         "Apply α only at inference time"], 0,
        "Read the formula, not the symbol.",
        "Both conventions keep T² on the soft term; only the weight's label flips. The slides' starter code returns alpha * soft + (1 − alpha) * hard with alpha = 0.7, and the deck suggests 0.5-0.9 for the teacher weight, lowered if the teacher is often wrong. This bank's older Hinton-style items put α on the CE term.",
        analogy="Like a config key called 'ratio' in two libraries, one meaning reads/writes and the other writes/reads: check the docs before copying the value.",
        topic="distillation", level=2),
    mcq("The deck's MobileNetV2 table: width 1.0 at 224 px -> 3.50 M params, 301 M MACs, 1.51 M-element peak activation; width 1.0 at 96 px -> 3.50 M, 56 M, 0.28 M; width 0.5 at 224 px -> 1.97 M, 97 M, 0.75 M. Your MCU build fails because the tensor arena (RAM) is too big, while flash is fine. Which knob do you turn first?",
        ["Lower the input resolution: it shrinks activations (RAM) and MACs and leaves the weights unchanged",
         "Lower only the width multiplier, because RAM is set by the parameter count",
         "Switch the weights from per-tensor to per-channel quantization",
         "Shrink the 1000-class classifier head"], 0,
        "Which knob moves the activation column the most without touching flash?",
        "Resolution ρ scales MACs and activations by about ρ² but leaves parameters alone; width α scales MACs and inner weights by about α² (and activations too). For a RAM problem resolution is the direct knob (224 -> 96 cut the worst layer from 1.51 M to 0.28 M elements); for flash, use α and the head. Per-channel scales and the head do not touch the arena.",
        diagram="""
knob        params    MACs     activations
width a     ~a^2      ~a^2     smaller
resolution  same      ~r^2     ~r^2
head size   big cut   tiny     none
""",
        topic="mobilenet", level=2),
    fill("At width 0.35, MobileNetV2's 1280 x 1000 classifier head (1.28 M weights) is about ____% of the model's 1.68 M parameters (whole number).", "76",
         "1.28 / 1.68.",
         "1,281,000 / 1,680,000 ≈ 76%. Small backbones are dominated by the ImageNet head, so replacing it for your own classes is the biggest parameter cut: Edge Impulse puts a 16-neuron final layer on MobileNetV2 96x96 0.35 for this reason. Shrinking α further barely helps flash while the 1000-class head remains.",
         topic="mobilenet", level=2),
    tf("In compound scaling, doubling a network's width or its input resolution costs about 4x the FLOPs, while doubling its depth costs about 2x.", True,
       "FLOPs ∝ depth × width² × resolution².",
       "That is why EfficientNet's constants satisfy α·β²·γ² ≈ 2 (1.2 × 1.1² × 1.15² = 1.92) and each φ step roughly doubles compute. The deck adds a measured caution: B1 and B2 at their native 240 and 260 px ran 35.2 and 38.6 ms against 16.8 ms for B0 on its CPU, so the predicted budget still has to be timed.",
       topic="efficientnet-shufflenet", level=2),
    mcq("A slide says the first RL-based NAS controller used '22,400 GPU-hours on 800 GPUs'. The original search ran on 800 GPUs for about four weeks. Which reading is consistent?",
        ["22,400 GPU-days (800 GPUs × 28 days); '22,400 GPU-hours' would mean the 800 GPUs finished in 28 hours",
         "22,400 GPU-hours is right: 800 GPUs × 28 days = 22,400 hours",
         "It means 22,400 GPUs ran for one hour",
         "The unit does not matter when comparing with DARTS"], 0,
        "800 × 28 = 22,400. Twenty-eight what?",
        "The product is GPU-days, since the duration was 28 days. That puts the first RL NAS three to four orders of magnitude above DARTS (1-4 GPU-days), which is the slide's real point: modern edge NAS is one-shot or hardware-aware, and you should rarely run NAS from scratch. The 82.7% ImageNet figure beside it belongs to NASNet, a later and cheaper search.",
        topic="nas", level=2),
    fill("The KV-cache size per token is 2 × L × n_kv × d_head × bytes per element. The factor 2 is there because each layer caches keys and ____. (one word)", "values",
         "Attention needs K and ...",
         "Every layer keeps one key and one value vector per KV head for each past token, so the cache grows linearly with context. Grouped-query attention cuts n_kv (Llama 3.2 uses 8 KV heads instead of 32, a 4x saving); quantizing the cache cuts the bytes per element.",
         topic="slm", level=2),
    fill("Llama 3.2 1B has L = 16, n_kv = 8, d_head = 64. In FP16 its KV cache costs 2 × 16 × 8 × 64 × 2 = ____ bytes per token.", "32768",
         "Multiply it out.",
         "32 KiB per token: 128 MiB at 4,096 tokens and 1 GiB at 32,768, more than the ~0.68 GB of INT4 weights. Quantizing the weights does not shrink this term; the deck's RAM budget is weights + KV + activations + runtime + the rest of the app, and the OS kills apps that exceed it.",
         topic="slm", level=2),
    out("import numpy as np\n"
        "w = np.array([-0.62, -0.18, 0.05, 0.31, 0.97])\n"
        "w2 = np.append(w, 8.0)                       # one outlier weight\n"
        "asym = (w2.max() - w2.min()) / (w.max() - w.min())\n"
        "sym = np.abs(w2).max() / np.abs(w).max()\n"
        "print(round(float(asym), 2), round(float(sym), 2), round(float(np.log2(asym)), 1))",
        ["5.42 8.25 2.4", "8.25 5.42 3.0", "5.42 8.25 3.0", "8.25 8.25 3.0"], 0,
        "Asymmetric S follows max − min; symmetric S follows max|x|.",
        "Asymmetric: the range grows from 1.59 to 8.62, so S grows 5.4x and each weight loses log2(5.4) ≈ 2.4 bits of resolution. The slide's 'S grows 8x, 3 bits' is the symmetric figure (max|x| 0.97 -> 8.0), not the asymmetric scheme its own example uses. The lesson stands either way: one outlier stretches the grid for every value, so range selection matters more than bit width.",
        question="The deck adds one outlier (8.0) to its five-weight example and says the scale 'grows 8x, so every weight loses 3 bits'. Check it. What does this print?",
        diagram="""
before: [-0.62 ..... 0.97]                 step S
after : [-0.62 ..... 0.97 ............ 8.0] step 5.4 S
the five real weights now share ~47 of 256 codes
""",
        topic="quant-math", level=3),
    mcq("The deck's bit-width experiment (64-128-10 MLP on sklearn digits, weight-only fake-quant, activations FP32, 5 seeds, FP32 = 97.1%) found: INT8 and INT6 = 97.1%; INT4 per-tensor −0.7 pt, per-channel −0.3 pt; INT3 per-tensor 94.2%, per-channel 96.5%, QAT 97.1%; INT2 PTQ 33.9% / 74.2%, QAT 93.1%. Which conclusion does this data NOT support?",
        ["A MobileNet with depthwise layers would show the same small per-channel vs per-tensor gap at INT4",
         "Below 4 bits, QAT is the reliable route",
         "Per-channel scales matter more as the bit width drops",
         "INT8 weights cost this model no measurable accuracy"], 0,
        "What kind of network and which tensors were quantized?",
        "The setup is a tiny MLP with float activations, and the deck itself warns that CNNs with depthwise layers show larger per-channel gaps. The other three are read straight off the table. Note also that the error bars grew exactly where PTQ failed: a single run at INT2 or INT3 would tell you little.",
        diagram="""
bits  per-tensor  per-channel  QAT
8     97.1        97.1         -
4     96.4        96.8         -
3     94.2        96.5         97.1
2     33.9        74.2         93.1
""",
        topic="quant-ptq-qat", level=3),
    out("n = 1_000_000                       # INT8 weights in a layer\n"
        "dense = n * 1                       # bytes, zeros stored\n"
        "for s in (0.5, 0.67, 0.9):          # sparsity\n"
        "    csr = (1 - s) * n * 3           # 1 B value + 2 B column index per non-zero\n"
        "    print(s, round(csr / dense, 2))",
        ["0.5 1.5\n0.67 0.99\n0.9 0.3", "0.5 0.5\n0.67 0.33\n0.9 0.1",
         "0.5 0.75\n0.67 0.5\n0.9 0.15", "0.5 1.5\n0.67 1.0\n0.9 0.9"], 0,
        "Each surviving weight now costs 3 bytes.",
        "(1 − s) × 3 = 1 puts the break-even near 67% sparsity: below it the 'compressed' INT8 layer is LARGER than the dense one (1.5x at 50%). Only at 90% does it shrink to 0.3x. Bit-packed indices or block formats lower the threshold, but the deck's lesson holds: sparsity must be high before it saves memory, and latency gains need kernels that exploit it.",
        question="Storing an unstructured-sparse INT8 layer in a CSR-style format, relative to dense INT8. What does this print?",
        analogy="Like a database index on a column where half the rows match: the index plus the lookups cost more than scanning the table.",
        topic="pruning", level=3),
    mcq("The deck's distillation experiment: hard labels only 90.4%; KD at T = 1 90.7%; T = 2 93.2%; T = 4 94.8%; T = 8 95.1% (teacher 97.1%; a 64-16-10 student trained on 150 labelled samples, the teacher on ~1,257). Which conclusion is NOT supported?",
        ["Distillation would add about 4.7 points even if the student had the same ~1,257 labelled samples as the teacher",
         "At T = 1 the soft targets add almost nothing because they are close to one-hot",
         "The gain flattens above T ≈ 4, so T should be picked on a validation set",
         "An 8x narrower student can recover most of the gap to the teacher when labels are scarce"], 0,
        "Read the set-up line, not just the accuracy column.",
        "The deck's own caveat: the teacher saw far more labelled data than the student, which is exactly the setting where KD helps most; with equal labels the gain is usually smaller. The saturation (94.8 -> 95.1 from T = 4 to 8) is why the slide says to pick T, typically 3-6, on validation data.",
        topic="distillation", level=3),
    out("p = 10e6                                  # parameters\n"
        "fp32 = p * 4 / 1e6                         # MB\n"
        "int8 = p * 1 / 1e6\n"
        "pruned = p * 0.5 * 0.5 * 1 / 1e6           # keep 50% of channels in every layer\n"
        "student_int4 = 3e6 * 4 / 8 / 1e6           # 3 M student, 4-bit weights\n"
        "print(fp32, int8, pruned, student_int4, round(fp32 / student_int4, 1))",
        ["40.0 10.0 2.5 1.5 26.7", "40.0 10.0 5.0 1.5 26.7", "40.0 10.0 2.5 3.0 13.3", "40.0 4.0 2.5 1.5 26.7"], 0,
        "Keeping half the channels in every layer halves both the inputs and the outputs of each conv.",
        "FP32 40 MB -> INT8 10 MB (4x). Keeping half the channels everywhere keeps about a quarter of the conv weights: 2.5 MB (16x). The alternative, a 3 M student with QAT INT4, is 1.5 MB (26.7x). 5.0 MB is the slip of halving only one side of each layer. The deck stresses this is arithmetic only: accuracy must be measured at every row, and it suggests pruning 25-35% of channels for safety.",
        question="The deck's worked size budget for a 10 M-parameter vision model, in MB. What does this print?",
        topic="compression-why", level=3),
    tf("On the deck's 2-vCPU test machine, MobileNetV3-Small has about 72x fewer MACs than ResNet-50 (57 M vs 4,089 M), so it ran about 72x faster.", False,
       "Measured p50: 9.4 ms vs 52.7 ms.",
       "52.7 / 9.4 = 5.6x, not 72x. Latency per GMAC ranged from ~13 ms (the ResNets) to ~165-170 ms (MobileNetV3-Small, ShuffleNetV2 0.5): dense 3x3 convs keep vector units busy, while depthwise, thin pointwise and squeeze-excite layers move as much data for far less work, and each small layer pays a fixed dispatch overhead. Use MACs to shortlist and latency on the target to decide.",
       topic="opt-metrics", level=3),
    out("H = W = 56; C = 128                    # 56x56x128 in, 128 out\n"
        "moved = 2 * H * W * C                   # input + output activations\n"
        "for name, macs in [('std3x3', 9 * C * C * H * W), ('pw1x1', C * C * H * W),\n"
        "                   ('dw3x3', 9 * C * H * W)]:\n"
        "    print(name, round(macs / 1e6, 1), round(macs / moved, 1))",
        ["std3x3 462.4 576.0\npw1x1 51.4 64.0\ndw3x3 3.6 4.5",
         "std3x3 462.4 4.5\npw1x1 51.4 64.0\ndw3x3 3.6 576.0",
         "std3x3 462.4 576.0\npw1x1 51.4 64.0\ndw3x3 3.6 576.0",
         "std3x3 3.6 576.0\npw1x1 51.4 64.0\ndw3x3 462.4 4.5"], 0,
        "All three layers read and write the same activation tensors.",
        "Depthwise does 128x less arithmetic than the standard conv but moves exactly the same activations, so its intensity is only 4.5 MACs per element. Below the device's MACs-per-byte balance point a layer is memory-bound: time ≈ bytes / bandwidth, not MACs / peak. That is why MobileNets save far less time than MACs on CPUs.",
        question="The deck's cost model for one 56x56x128 -> 128 layer: millions of MACs and MACs per activation element moved. What does this print?",
        diagram="""
time ~ max(MACs / peak_rate, bytes / bandwidth)
layer   MACs/element  usually limited by
std3x3  576           compute
pw1x1   64            compute
dw3x3   4.5           memory bandwidth
""",
        topic="mobilenet", level=3),
    mcq("On the deck's 2-vCPU Xeon VM, ONNX Runtime static INT8 (QDQ) models were 3.5-4x smaller but slower than the optimized FP32 graphs: MobileNetV2 3.7 -> 7.9 ms, EfficientNet-B0 6.4 -> 27.8 ms, ResNet-50 30.7 -> 54.6 ms. Which conclusion is justified?",
        ["On this CPU and graph format INT8 did not pay off; likely causes are unfused quantize/dequantize nodes and no VNNI-class INT8 instructions, so INT8 must be re-measured on a target with INT8 kernels before deciding",
         "INT8 quantization makes models slower in general",
         "The random calibration data explains the slowdown",
         "INT8 is slower because smaller files load more slowly"], 0,
        "What does calibration data affect: speed or accuracy?",
        "Random calibration data ruins accuracy, not speed; the deck used it only for a timing test. The usual 2-4x INT8 gains appear where fused integer kernels exist (NPUs, DSPs, CPUs with dot-product or VNNI instructions, Tensor Cores). EfficientNet suffered most because swish and squeeze-excite sit between quantize/dequantize pairs. The deck labels its causes as hypotheses because it did not profile per op.",
        topic="compilers", level=3),
    tf("Moving a 1.2 B-parameter SLM from FP16 (2.40 GB) to block-quantized INT4 (about 4.5 bits, 0.68 GB) raises its decode tokens/s ceiling on the same phone by roughly 3.5x.", True,
       "What does each new token have to stream from memory?",
       "tokens/s ≲ bandwidth / bytes per token: 21-38 tok/s at FP16 and 74-133 tok/s at INT4 on a 50-90 GB/s phone. The gain holds only if the kernel dequantizes on the fly, and the ceiling ignores compute, caches, the KV cache and thermal limits. The deck's own matrix-vector test: half the bytes (BF16 vs FP32) ran 2.5x faster.",
       topic="slm", level=3),
    mcq("The deck's xla_demo.py jits a block y = x @ w + b, ReLU, × g, then tanh(y) + x, on a 256x512 float32 tensor. XLA turns 12 StableHLO ops into 2 kernels and the estimated traffic falls from 5.5 MiB to 1.5 MiB. What are the two kernels, and why does it help?",
        ["The matrix multiply, plus one loop fusion of the five element-wise ops; the intermediate tensors never go to memory, so the memory-bound element-wise work nearly disappears while the matmul's MACs are unchanged",
         "Two matrix multiplies, because XLA splits the matmul for parallelism",
         "One kernel per layer of the original model",
         "XLA removes tanh because its output is constant"], 0,
        "Which ops are element-wise?",
        "Each 256x512 float32 tensor is 0.5 MiB. Unfused, every element-wise op reads and writes a whole tensor; fused, the inputs are read once and the result written once (3.7x less traffic by the deck's arithmetic). Fusion helps memory-bound layers most and compute-bound ones little; XLA compiles for static shapes, so a new shape triggers a recompile.",
        diagram="""
before: matmul ->[mem]-> +b ->[mem]-> relu ->[mem]-> *g
        ->[mem]-> tanh ->[mem]-> +x ->[mem]
after : [matmul] -> [loop fusion: +b relu *g tanh +x]
""",
        topic="compilers", level=3),
    mcq("Breakout card A: a Nordic nRF52840-class board (Cortex-M4F, 1 MB flash, 256 KB RAM, BLE stack running) must run a 400 k-parameter FP32 keyword-spotting DS-CNN whose peak activations are 120 KB in FP32. Budgets: model ≤ 300 KB flash, tensor arena ≤ 80 KB, accuracy ≥ 90%. After full-INT8 quantization, what is still wrong and what is the next move?",
        ["Activations now fit (~30 KB) but the weights are ~400 KB against 300 KB: cut parameters (structured channel pruning, a thinner DS-CNN or a distilled student), then re-check accuracy",
         "Activations are still 120 KB, so lower the audio feature resolution",
         "Nothing: INT8 makes everything 4x smaller, so it fits",
         "Switch to per-tensor quantization to save the space used by scales"], 0,
        "Divide both numbers by 4, then compare each with its own budget.",
        "INT8 divides both terms by 4: weights 400 KB, activations 30 KB. RAM passes; flash fails by 100 KB plus room for code. Only a parameter cut fixes flash: structured pruning of roughly a third of the parameters, a narrower model, or distillation; INT4 weights would work only if the MCU's kernels support them. The deck's decision guide: find the binding constraint, then turn the knob that moves it.",
        diagram="""
             FP32     INT8     budget
weights      1.6 MB   400 KB   300 KB   fails
activations  120 KB   30 KB    80 KB    ok
""",
        topic="compression-why", level=3),
    mcq("A report says: 'Static INT8 MobileNetV2 runs in 7.9 ms versus 16.5 ms for FP32, so INT8 gives a 2.1x speed-up.' The deck's five-runtime table shows FP32 MobileNetV2 at 16.5 ms in PyTorch eager, 13.6 ms TorchScript + freeze, 8.1 ms torch.compile and 3.7 ms ONNX Runtime with all optimizations. What is wrong with the claim?",
        ["It compares INT8 on a tuned runtime with FP32 in eager mode; against the best FP32 on the same runtime (3.7 ms) the INT8 model is 2.1x slower",
         "Nothing: 16.5 / 7.9 = 2.1",
         "It should compare file sizes, not latency",
         "INT8 may only be compared with torch.compile"], 0,
        "Change one thing at a time.",
        "Same weights, same outputs within 1e-4, yet the runtime alone moved FP32 latency 1.8-4.4x. A quantization claim must hold the runtime and graph passes fixed and change only the precision. The deck's rule: compare INT8 against the best FP32 on the same runtime, not against eager.",
        analogy="Like timing your optimised release build against a debug build of the old code and crediting the whole gap to your one change.",
        topic="opt-metrics", level=3),
    out("def tok_s(bw_gbs, n_params, bits, L, n_kv, d_head, ctx):\n"
        "    weights = n_params * bits / 8\n"
        "    kv = ctx * 2 * L * n_kv * d_head * 2         # FP16 keys and values\n"
        "    return round(bw_gbs * 1e9 / (weights + kv), 1)\n"
        "print(tok_s(50, 1.2e9, 4.5, 16, 8, 64, 0), tok_s(50, 1.2e9, 4.5, 16, 8, 64, 4096),\n"
        "      tok_s(50, 1.2e9, 4.5, 16, 8, 64, 32768))",
        ["74.1 61.8 28.6", "74.1 74.1 74.1", "74.1 67.4 41.3", "20.8 19.7 14.4"], 0,
        "Bytes per token = every weight + the whole KV cache read so far.",
        "Weights are 0.675 GB; the KV cache adds 32 KiB per token: 0.13 GB at 4K and 1.07 GB at 32K, more than the weights. The ceiling falls from 74 to 62 to 29 tok/s, so long-context decode is set by the cache, not the weights; that is why GQA and KV-cache quantization are the next levers. 67.4 / 41.3 forgets the factor 2 (keys and values); 20.8 prices the weights at FP16.",
        question="The deck's decode ceiling for a Llama-3.2-1B-like model (INT4 at 4.5 bits, FP16 KV, 50 GB/s) at 0, 4,096 and 32,768 tokens of context. What does this print?",
        topic="slm", level=4),
    out("d = 768                                   # BERT-base width\n"
        "for T in (128, 512, 4096):\n"
        "    ratio = T / (6 * d)                    # attention MACs / (proj + FFN) MACs\n"
        "    share = T / (6 * d + T)                # attention share of all MACs\n"
        "    print(T, round(100 * ratio, 1), round(100 * share, 1))",
        ["128 2.8 2.7\n512 11.1 10.0\n4096 88.9 47.1",
         "128 2.8 2.8\n512 11.1 11.1\n4096 88.9 88.9",
         "128 2.7 2.8\n512 10.0 11.1\n4096 47.1 88.9",
         "128 2.8 2.7\n512 11.1 10.0\n4096 88.9 100.0"], 0,
        "Attention costs 2T²d MACs, projections + FFN 12Td². A share divides by the sum of both.",
        "T / (6d) is attention divided by the rest, a ratio; the share of all MACs is T / (6d + T). They agree for short inputs, but at 4,096 tokens attention is 47% of the work, not the slide's 89% (it is 89% OF the other part). The slide's conclusion survives: at long context attention dominates, so shrinking width alone will not help; use windowed or grouped attention.",
        question="The deck says BERT-base's attention share ≈ T / (6d): 2.8%, 11% and 89% at T = 128, 512 and 4,096. Compare it with the exact share. What does this print?",
        topic="slm", level=4),
    mcq("A deck table (quoted from mlsysbook) compares BERT-base and DistilBERT: parameters 110 M vs 66 M, SQuAD F1 88.5 vs 86.9, memory 1.35 GB vs 0.54 GB, latency 85 ms vs 34 ms, captioned '40% fewer parameters, 60% faster'. What is the sound reading?",
        ["The rows are not one consistent measurement: at equal precision weight memory scales with parameters (a ~40% cut, not 60%), and 85 -> 34 ms is 2.5x (60% less time) whereas the DistilBERT paper's '60% faster' means about 1.6x; re-measure on your device before quoting",
         "It is consistent: memory falls 60% because DistilBERT is 60% smaller",
         "The latency row proves DistilBERT is 1.6x faster",
         "Memory and latency always fall by the same percentage as the parameter count"], 0,
        "Check each column against the parameter ratio, 66 / 110 = 0.6.",
        "110 M FP32 weights are 0.44 GB, not 1.35 GB, so the memory column includes something else (activations, runtime, a batch) that changed between runs. In Sanh et al. '60% faster' is a speed ratio (time ÷ 1.6); 85 -> 34 ms would be '150% faster'. Mixed-source tables are common in slides: check that every column follows from the others before using one in a design.",
        diagram="""
           BERT    Distil   ratio
params     110 M   66 M     0.60
memory     1.35    0.54 GB  0.40  <- not 0.60
latency    85      34 ms    0.40  <- 2.5x, not 1.6x
""",
        topic="slm", level=4),
    mcq("TensorRT's documentation, as quoted in the deck, recommends the entropy calibrator for CNNs (and requires it for DLA) but suggests MinMax for NLP and outlier-heavy models. Why would clipping outliers, which helps a camera CNN, hurt a transformer?",
        ["In transformers a few hidden channels carry systematic large-magnitude activations that the model relies on; entropy calibration clips them as 'rare', destroying information, while MinMax keeps them at the cost of coarser steps",
         "Transformers have no outliers, so the choice does not matter",
         "MinMax is faster to compute, which matters more for NLP",
         "Entropy calibration only works on images because it needs pixel histograms"], 0,
        "Is the outlier noise, or part of how the model computes?",
        "In a CNN a glare outlier is noise, and clipping it buys resolution for the bulk. In transformers the outliers are structural (the same few dimensions, on every input), so clipping changes the function. The deck also flags that implicit calibration is deprecated in TensorRT: insert explicit Q/DQ nodes (e.g. with TensorRT Model Optimizer) so the range choice is visible and measured in your own eval pipeline.",
        topic="compilers", level=4),
    tf("A mixture-of-experts SLM such as Qwen3-30B-A3B activates only about 3 B parameters per token, so it needs only about as much RAM as a dense 3 B model.", False,
       "Which experts might the next token need?",
       "About 3 B parameters are read per token, so per-token compute and bandwidth resemble a 3 B model, but all 30 B must be stored because any token can route to any expert: about 15 GB at 4 bits, far beyond a phone whose usable RAM is often under 4 GB. The deck: MoE models 'activate 3 B but still STORE 30 B'.",
       analogy="Like a platform where each request touches 3 of 30 microservices: each request is cheap, but all 30 services still have to be deployed and running.",
       topic="slm", level=4),
    tf("Per-channel scales along a layer's output channels are free in integer-only inference, but per-channel scales along the input (summed) axis are not, because the int32 accumulator would then add products that have different scales.", True,
       "Where can a scale be factored out of Σ w·x?",
       "q_y = Z_y + M·Σ(q_w − Z_w)(q_x − Z_x) works only if every term in the sum shares S_w·S_x, so it can leave the sum as one multiplier M. Each output channel has its own sum, so it can have its own M at no cost (the deck: 'per-channel on the output axis is free'). Scales that vary along the summed axis would need a float rescale per term, which is why TFLite uses per-output-channel weights and per-tensor activations.",
       topic="quant-math", level=4),
    mcq("Breakout card C: a 25 M-parameter defect detector runs at 28 ms in FP16 on a Jetson Orin-class module with 2:4 Sparse Tensor Cores; the budget is ≤ 15 ms with ≤ 1 pt accuracy loss. A teammate says '2:4 doubles speed, 28 / 2 = 14 ms, done'. What is the best response?",
        ["2x is peak math throughput on the sparse matmul/conv layers only; the vendor's own post reports up to ~20% end-to-end (about 23 ms here). Do INT8 with fused kernels first, then add 2:4 with fine-tuning, and measure end-to-end",
         "Agreed: half the weights are zero, so the latency halves",
         "2:4 does nothing on Ampere, so use 90% unstructured sparsity instead",
         "Use a 1:4 pattern to get a 4x speed-up"], 0,
        "Which parts of the 28 ms does 2:4 actually touch?",
        "The A100's 312 dense vs 624 sparse FP16 figures are peaks (the slide writes 'TOPS'; they are TFLOPS). Real networks also spend time in element-wise ops, memory traffic and layers that 2:4 does not accelerate. The deck's guide for 'GPU with 2:4 support': FP16/INT8 first, then 2:4 + fine-tune, expect less than 2x, and never assume peak TOPS = speed-up.",
        diagram="""
28 ms = sparse-able GEMM/conv  +  everything else
         x 1/2 at best             unchanged
=> end-to-end gain well under 2x
""",
        topic="pruning", level=4),
    mcq("A DARTS search for a keyword-spotting cell ends with the α softmax favouring skip-connections on most edges; the discretised cell has almost no convolutions and loses accuracy. What is happening, and what helps?",
        ["A known DARTS failure: parameter-free ops such as skip are easy to fit early in the bilevel search and win the softmax, so the search collapses; early stopping, regularising α or capping skips per cell, and retraining the discrete cell help",
         "Skip-connections are the best op for audio, so accept the cell",
         "DARTS needs more compute: run it on 800 GPUs",
         "Replace the softmax over ops with an argmax during the search"], 0,
        "Which op lowers the training loss fastest without learning anything?",
        "DARTS relaxes each edge's op choice to a softmax over α and alternates gradient steps on w (training batches) and α (validation batches), costing 1-4 GPU-days instead of hundreds. The final cell keeps the op with the largest α, so if skip wins everywhere the cell is nearly empty, and the supernet's ranking can differ from stand-alone training. The deck: treat DARTS as a teaching example of cheap search, not a drop-in tool.",
        topic="nas", level=4),
]
