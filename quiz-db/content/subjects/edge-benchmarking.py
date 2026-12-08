from helpers import mcq, tf, out, fill

# Machine Learning on the Edge (AIMLCZG535), Module 8, Sessions 15-16:
# Benchmarking and Future Directions. Built from the handout sub-topics and the
# Sep 2026 end-sem Q3 (Pareto frontier under a strict p95 SLA); the rest is standard
# practice (T1, TFLite and MLPerf Tiny docs) because the sessions are "Instructor Supplied Material".

SUBJECT = "edge-benchmarking"

TOPICS = [
    ("bench-metrics", "Benchmarking metrics: latency, throughput, power, memory"),
    ("latency-stats", "Latency distributions: p50, p95, p99 and jitter"),
    ("methodology", "Benchmark methodology"),
    ("bench-tools", "Profiling tools: TFLite benchmark tool, MLPerf Tiny"),
    ("energy-kpis", "Industry KPIs for edge energy efficiency"),
    ("reports", "Visualizing and interpreting benchmark reports"),
    ("pareto", "Pareto dominance and the frontier"),
    ("sla-selection", "Selecting a model under an SLA"),
    ("tinyml", "TinyML on microcontrollers"),
    ("edge-genai", "Edge generative AI: tiny LLMs and compressed diffusion"),
    ("collab-trends", "Multimodal fusion, swarm edge AI, federated analytics and split learning"),
    ("green-ai", "Energy-aware scheduling and Green AI"),
]

QUESTIONS = [
    # ------------------------------------------------------------------ L1
    mcq("Session 15 names four benchmarking metrics. Which list is it?",
        ["Latency, throughput, power, memory usage",
         "Accuracy, recall, precision, F1",
         "Epochs, batch size, learning rate, loss",
         "Price, weight, colour, brand"], 0,
        "Three are about time and energy, one about space.",
        "Latency (ms per inference), throughput (inferences/s), power (W, which with latency gives energy) and memory usage (Flash/storage and peak RAM) describe whether a model fits the device. Accuracy is checked too, but it is a quality metric, not a benchmarking one.",
        topic="bench-metrics", level=1),
    tf("An edge model should be benchmarked on the target device (or a faithful simulator of it), because the same model can be several times faster or slower on different hardware.", True,
       "A laptop is not a Raspberry Pi.",
       "CPU type, clock, memory bandwidth, accelerators and the runtime's kernels all change latency, power and memory. A number from a development laptop says little about a Cortex-A72 or an MCU, so the course's lab benchmarks run on the device or an edge simulator.",
       topic="bench-metrics", level=1),
    mcq("A benchmark report says 'p95 latency = 18 ms'. What does that mean?",
        ["95% of the measured inferences took 18 ms or less",
         "The average inference took 18 ms",
         "The slowest inference took 18 ms",
         "18 ms is 95% faster than the cloud"], 0,
        "p = percentile.",
        "The 95th percentile is the value below which 95% of measurements fall; 5% were slower. SLAs are usually written on p95 or p99 because users and control loops feel the slow cases, which the average hides.",
        analogy="Like 'pages load in under 2 s for 95% of visitors' in a web-performance report: the slowest 5% are the users who complain.",
        topic="latency-stats", level=1,
        diagram="""
sorted latencies (100 runs)
|....................................|...|
fast                               p95  max
95 runs at or below p95 | 5 slower
"""),
    fill("The 50th-percentile latency, p50, is also called the ____. (one word)", "median",
         "Half the runs are faster, half slower.",
         "p50 = median. Unlike the mean, one very slow run barely moves it, so p50 shows the typical case and p95/p99 show the tail.",
         topic="latency-stats", level=1),
    mcq("Why do benchmark tools run a few warm-up inferences before timing?",
        ["The first runs pay one-off costs (memory allocation, delegate set-up, cold caches) that do not happen in steady operation",
         "To heat the processor so it runs faster",
         "To download the model from the cloud",
         "To train the model a little before measuring"], 0,
        "What is different about the very first inference?",
        "The first inference often takes many times longer: buffers are allocated, the GPU/NPU delegate compiles or prepares kernels, caches are cold. Steady-state latency is what users see after start-up, so warm-up runs are discarded (start-up time is reported separately).",
        topic="methodology", level=1,
        analogy="Like load-testing a web server: you ignore the first requests that hit cold caches and JIT compilation, then measure."),
    tf("A fair benchmark repeats the inference many times and reports statistics, instead of timing a single run.", True,
       "One run can be unlucky.",
       "Single timings vary with background tasks, interrupts and caches. Tens to hundreds of runs give a stable average and let you compute percentiles.",
       topic="methodology", level=1),
    mcq("What is the TensorFlow Lite benchmark tool (benchmark_model)?",
        ["A command-line tool that loads a .tflite model on the device and reports its initialisation time, inference latency and memory use",
         "A website that ranks phones by price",
         "A training script that tunes hyperparameters",
         "A converter from PyTorch to TFLite"], 0,
        "It runs the model; it does not change it.",
        "benchmark_model (also packaged as an Android app) runs a model with random or given inputs for a set number of runs and prints timings and memory. Flags choose threads, warm-up runs, number of runs and delegates (GPU, NNAPI, XNNPACK).",
        topic="bench-tools", level=1),
    mcq("What is MLPerf Tiny?",
        ["An industry benchmark suite (MLCommons) for running ML on microcontroller-class devices, with fixed tasks, reference models and measured latency and energy",
         "A small version of a large language model",
         "A tiny GPU made by MLCommons",
         "A Python library for training small models"], 0,
        "MLPerf is the benchmark family; Tiny is the microcontroller track.",
        "MLPerf Tiny gives everyone the same tasks and rules (keyword spotting, visual wake words, image classification, anomaly detection) so results from different MCUs and accelerators are comparable. Energy is measured with EEMBC's EnergyRunner set-up.",
        topic="bench-tools", level=1),
    fill("Energy per inference = average power × ____. (one word)", "latency",
         "Watts times seconds gives joules.",
         "E = P × t. A board drawing 2 W for a 15 ms inference uses 30 mJ per inference. A low-power chip is not automatically low-energy: if it is much slower, the product can be larger.",
         topic="energy-kpis", level=1),
    tf("'Inferences per joule' is a higher-is-better energy-efficiency KPI.", True,
       "More work per unit of energy.",
       "Inferences per joule = 1 / (energy per inference in joules). 10 mJ per inference = 100 inferences per joule. For battery devices it maps directly to how much work one charge buys.",
       topic="energy-kpis", level=1),
    mcq("In the accuracy-latency comparison used in the end-sem papers, what does 'model A dominates model C' mean?",
        ["A is at least as good as C on both accuracy and latency, and strictly better on at least one",
         "A has higher accuracy than C, whatever the latency",
         "A is faster than C, whatever the accuracy",
         "A and C have the same file size"], 0,
        "Better or equal everywhere, strictly better somewhere.",
        "Dominance needs both conditions. In the paper, A (74%, 8 ms) dominates C (74%, 10 ms): same accuracy, faster. If A were more accurate but slower, neither would dominate: that is a trade-off, not dominance.",
        analogy="Like comparing two laptops: if one is both cheaper and faster, the other is simply out; if one is cheaper but slower, you have a real choice.",
        topic="pareto", level=1),
    fill("The set of models that no other model dominates is called the Pareto ____. (one word)", "frontier",
         "Also called the Pareto front.",
         "The Pareto frontier holds the best available trade-offs: moving along it you can only gain accuracy by giving up speed. Every model off the frontier is beaten by some model on it.",
         topic="pareto", level=1,
        diagram="""
accuracy
  ^          * D
  |     * A
  |  * B   o C (dominated by A)
  +-------------------> latency
frontier: B - A - D
"""),
    mcq("A deployment SLA says 'p95 latency strictly below 10 ms'. What is an SLA here?",
        ["A hard requirement the deployed model must meet; models that miss it are rejected",
         "A suggestion that can be ignored if the model is accurate",
         "The model's accuracy target",
         "The price of the edge device"], 0,
        "Service-level agreement.",
        "An SLA is a contract-like limit, often on tail latency. Model selection filters out every candidate that violates it first, then picks the best among the rest.",
        topic="sla-selection", level=1,
        analogy="Like an API's response-time SLO in a contract: a faster-but-buggy release and a correct-but-too-slow release both fail it."),
    tf("If the SLA requires latency strictly below 10 ms, a model measured at exactly 10 ms p95 meets the SLA.", False,
       "Read 'strictly' carefully.",
       "'Strictly below' means < 10, not ≤ 10. A 10 ms model fails. This is exactly the trap in the Sep 2026 paper, where model C (10 ms) sits on the boundary.",
       topic="sla-selection", level=1),
    mcq("What does TinyML mean in Session 16?",
        ["Running ML models on microcontrollers at milliwatt power levels or below, often always-on and battery-powered",
         "Training very small models in the cloud",
         "A version of Python for small screens",
         "Any model with fewer than 1,000 training examples"], 0,
        "Tiny device, tiny power.",
        "TinyML targets MCUs (e.g. ARM Cortex-M with ~256 KB SRAM and 1 MB Flash) for tasks like keyword spotting or vibration anomaly detection, running for months on a battery. TFLite Micro is the usual runtime.",
        topic="tinyml", level=1),
    mcq("What does 'Edge Generative AI' refer to?",
        ["Running compact language models and compressed image-generation (diffusion) models directly on phones, laptops or edge boards",
         "Generating new edge devices with AI",
         "Using the cloud to generate training data",
         "Building websites with generative design"], 0,
        "Generative models, but on the device.",
        "Small LLMs (about 1-4B parameters, quantized to 4-bit) and distilled diffusion models now run on phones and Jetsons. Benefits are the usual edge ones: privacy, offline use, no per-request cloud cost.",
        topic="edge-genai", level=1),
    mcq("A traffic system combines camera images, radar and microphone audio to decide whether an emergency vehicle is approaching. This is an example of:",
        ["Multimodal edge AI (sensor fusion)",
         "Split learning",
         "Federated analytics",
         "Model pruning"], 0,
        "Several kinds of input, one decision.",
        "Multimodal fusion combines different sensor types so each covers the others' blind spots: the siren is heard before the vehicle is visible, radar works in fog.",
        topic="collab-trends", level=1),
    mcq("What is swarm edge AI?",
        ["Many autonomous devices (drones, vehicles, robots) sharing information and making decisions together, without one central controller",
         "Training one model on many GPUs in a data centre",
         "A virus that spreads across IoT devices",
         "Buying a large number of the same device"], 0,
        "Think of a flock of birds.",
        "In a swarm each device senses and decides locally and coordinates with neighbours (e.g. drones splitting a search area for a missing person). No single point of failure, at the cost of communication and agreement overhead.",
        topic="collab-trends", level=1,
        analogy="Like a peer-to-peer network instead of a client-server one: no central server, nodes gossip state to their neighbours."),
    mcq("What is 'Green AI'?",
        ["Treating energy use and carbon emissions as first-class metrics, reported and optimized alongside accuracy",
         "AI used only for agriculture",
         "Models trained on images of plants",
         "Painting edge devices green to reduce heat"], 0,
        "Environmental cost of AI.",
        "Schwartz et al. (2020) contrasted 'Red AI' (accuracy at any compute cost) with 'Green AI' (efficiency reported and valued). For edge fleets it means measuring energy per inference and scheduling work to save energy.",
        topic="green-ai", level=1),
    tf("Reading a benchmark report, a model with lower average latency but a much higher p99 can be the worse choice for a real-time control loop.", True,
       "Control loops break on the slow cases.",
       "A robot arm or braking system must meet its deadline every cycle. Occasional long stalls (high p99) cause missed deadlines even when the mean looks good. Reports should show percentiles, not just averages.",
       topic="reports", level=1),
    # ------------------------------------------------------------------ L2
    mcq("benchmark_model prints: 'Init: 412000, First inference: 96000, Warmup (avg): 31000, Inference (avg): 24500' (microseconds). Which number is the steady-state latency to compare models with?",
        ["Inference (avg): 24.5 ms",
         "First inference: 96 ms",
         "Init: 412 ms",
         "The sum of all four: 563.5 ms"], 0,
        "Which line excludes one-off start-up costs?",
        "Init is loading the model and building the interpreter/delegate; first inference includes allocation and cold caches; warm-up runs are still settling. The 'Inference (avg)' line averages the timed runs after warm-up. Init and first inference matter for cold-start budgets and are reported separately.",
        topic="bench-metrics", level=2),
    out("latency_ms = 25                     # one inference, batch 1\n"
        "streams = 4                         # 4 cameras, one core each\n"
        "print(1000 / latency_ms, streams * 1000 / latency_ms)",
        ["40.0 160.0", "40 160", "0.04 0.16", "40.0 40.0"], 0,
        "Throughput = runs per second per stream × streams.",
        "One stream: 1000 / 25 = 40 inferences/s. Four independent streams on four cores: 160/s, while each inference still takes 25 ms. Parallelism raises throughput without lowering latency. (Python's / always returns a float: 40.0, not 40.)",
        question="Throughput of a gate-camera model on a quad-core board. What does this print?",
        topic="bench-metrics", level=2),
    tf("The peak memory a benchmark reports for a model includes more than the model file: the runtime, the activation (tensor) buffers and any delegate allocations.", True,
       "What else is in RAM while the model runs?",
       "A 3 MB model can need 10+ MB at run time: activations, the interpreter and delegate workspaces. benchmark_model reports a memory footprint for this reason. On an MCU the equivalent is the tensor arena size plus code.",
       topic="bench-metrics", level=2),
    out("import numpy as np\n"
        "rng = np.random.default_rng(1)\n"
        "lat = np.round(rng.normal(18, 1.0, 200), 1)   # 200 timed runs (ms)\n"
        "lat[::40] += 25                               # 5 runs hit a GC/IO stall\n"
        "print(round(float(lat.mean()), 1), float(np.percentile(lat, 50)),\n"
        "      round(float(np.percentile(lat, 99)), 1))",
        ["18.6 18.0 43.8", "18.0 18.6 43.8", "18.6 18.0 18.6", "43.8 18.0 18.6"], 0,
        "Five slow runs out of 200 is 2.5% of runs.",
        "The 5 stalls nudge the mean to 18.6 ms and leave the median at 18.0, but 2.5% of runs are slow, so p99 lands inside the stall group at ~43.8 ms. An SLA on p99 fails even though the mean looks fine.",
        question="Mean, p50 and p99 of a dairy-line inspection model. What does this print?",
        topic="latency-stats", level=2),
    mcq("A vendor reports only average latency (15 ms) for a crash-detection model. Your SLA is p99 < 20 ms. What should you ask for?",
        ["The per-run timings or a percentile summary (p50, p95, p99) from the same runs",
         "Nothing: if the average is 15 ms, p99 must be below 20 ms",
         "The model's training accuracy",
         "The price of the board"], 0,
        "Can an average tell you about the slowest 1%?",
        "The average says nothing about the tail: 95 runs at 12 ms plus 5 at 70 ms average 14.9 ms, but p99 is 70 ms. To check a tail SLA you need the distribution.",
        topic="latency-stats", level=2),
    fill("A safety system must meet its deadline in all but 1 run in 100. The latency statistic to check is p____ (a number).", "99",
         "1 in 100 slower.",
         "p99: 99% of runs at or below it. For harder real-time guarantees teams also look at p99.9 and the worst case seen, measured over many thousands of runs.",
         topic="latency-stats", level=2),
    out("runs = [210.0, 24.1, 23.8, 24.3, 23.9, 24.0, 24.2, 23.7, 24.0, 24.0]\n"
        "print(round(sum(runs) / len(runs), 1), round(sum(runs[1:]) / len(runs[1:]), 1))",
        ["42.6 24.0", "24.0 42.6", "42.6 42.6", "21.0 24.0"], 0,
        "The first run is the cold one.",
        "Including the 210 ms cold first run pulls the average of 10 runs to 42.6 ms, almost double the true steady state of 24.0 ms. This is the most common benchmarking mistake: discard warm-up runs and report start-up time separately.",
        question="Ten timings from a Raspberry Pi, the first one cold. What does this print?",
        analogy="Like timing a web page using the first request, which compiles templates and fills caches: true once, misleading as 'typical'.",
        diagram="""
run:  1     2     3     4    ...  10
ms:   210   24.1  23.8  24.3      24.0
      ^ cold start: discard (report separately)
""",
        topic="methodology", level=2),
    mcq("Two teams benchmark the same model on the same Jetson and get 9 ms and 21 ms. Which difference is most likely to explain it?",
        ["Different power modes / clock settings or thread counts (e.g. MAXN vs a 10 W mode), which must be fixed and reported",
         "One team used a newer laptop to type the command",
         "The model file was copied twice",
         "Latency is random and cannot be reproduced"], 0,
        "What settings change the hardware's speed?",
        "Jetson power modes (nvpmodel), DVFS governors, thread counts, delegates and batch size all change latency by 2x or more. A benchmark report must state them, or the numbers are not comparable.",
        topic="methodology", level=2),
    tf("For a product, end-to-end latency (capture + preprocessing + inference + postprocessing) can be much larger than the model-only latency that benchmark_model reports.", True,
       "What happens before and after the interpreter's invoke()?",
       "Resizing a 1080p frame, colour conversion, NMS on detections and drawing results can cost as much as the model. benchmark_model times only invoke(). Report both, and optimize the biggest stage.",
       topic="methodology", level=2,
       diagram="""
camera -> resize/normalise -> [ model ] -> NMS -> action
  8 ms         11 ms           14 ms      6 ms
model-only: 14 ms     end-to-end: 39 ms
"""),
    mcq("Which benchmark_model flags would you set to time a model fairly on 4 CPU threads with XNNPACK, 10 warm-up runs and 200 timed runs?",
        ["--graph=model.tflite --num_threads=4 --use_xnnpack=true --warmup_runs=10 --num_runs=200",
         "--model=model.tflite --cores=4 --repeat=200",
         "--graph=model.tflite --num_runs=1",
         "--train --epochs=200"], 0,
        "The tool names the model file 'graph'.",
        "--graph points at the .tflite file; --num_threads, --use_xnnpack (or --use_gpu, --use_nnapi) choose the execution set-up; --warmup_runs and --num_runs control the statistics. Add --enable_op_profiling=true for a per-operator breakdown.",
        topic="bench-tools", level=2),
    mcq("Which list gives the four MLPerf Tiny benchmark tasks?",
        ["Keyword spotting, visual wake words (person / no person), image classification (CIFAR-10), anomaly detection (machine sounds)",
         "Machine translation, summarisation, question answering, chat",
         "Object detection, segmentation, pose estimation, depth estimation at 4K",
         "Training ResNet-50, BERT, GPT-3 and a recommender"], 0,
        "Tasks small enough for a microcontroller.",
        "MLPerf Tiny v0.5 (2021): KWS on Speech Commands with a DS-CNN, VWW with a MobileNetV1 0.25x, CIFAR-10 with ResNet-8, and anomaly detection on ToyADMOS audio with a fully-connected autoencoder. Each has a quality target, so speed is not bought with accuracy.",
        topic="bench-tools", level=2),
    fill("To get a per-operator time breakdown from benchmark_model, add --____=true. (the flag name, no dashes)", "enable_op_profiling",
         "It profiles each op.",
         "--enable_op_profiling=true prints a table of operators (CONV_2D, DEPTHWISE_CONV_2D, RESIZE_BILINEAR...) with their time and % of the total, so you can see which op to optimise or which ones fell back from the delegate to the CPU.",
         topic="bench-tools", level=2),
    out("p_mw, t_ms = 12, 3.5          # MCU active power, keyword-spotting latency\n"
        "e_uj = p_mw * t_ms             # mW x ms = microjoules\n"
        "print(e_uj, round(1e6 / e_uj))   # uJ per inference, inferences per joule",
        ["42.0 23810", "42.0 238", "3.43 291545", "42 23810"], 0,
        "mW × ms = µJ; 1 J = 1,000,000 µJ.",
        "12 mW × 3.5 ms = 42 µJ per inference, so one joule buys 1e6 / 42 ≈ 23,810 inferences. MLPerf Tiny reports energy in µJ per inference for exactly this kind of always-on task. 42.0, not 42: 12 × 3.5 is a float.",
        question="Energy KPIs for an MLPerf-Tiny-style keyword spotter. What does this print?",
        topic="energy-kpis", level=2),
    mcq("A chip datasheet says '4 TOPS/W'. Why is that not the same as the energy efficiency of your model on it?",
        ["TOPS/W is a peak figure for ideal operations; your model's real efficiency depends on utilisation, memory traffic and which ops the accelerator supports, so you must measure inferences per joule",
         "TOPS/W measures storage, not compute",
         "It is the same: divide 4 TOPS/W by the model's operations to get exact energy",
         "TOPS/W only applies to training"], 0,
        "Peak vs achieved.",
        "Peak TOPS assume every MAC unit is busy every cycle on INT8 data already on-chip. Real models stall on memory, run unsupported ops on the CPU and leave units idle. Measured energy per inference (power meter × latency) is the honest KPI.",
        topic="energy-kpis", level=2,
        analogy="Like a car's top speed vs your commute time: the spec sheet number is real, but traffic decides when you arrive."),
    mcq("A latency histogram from 1,000 runs shows two separate humps, one at ~12 ms and one at ~45 ms. What does that usually indicate?",
        ["Two different execution behaviours, e.g. some runs fall back to the CPU, hit a cache miss path, or get preempted by another task",
         "The model is accurate",
         "The benchmark is perfectly stable",
         "The device has two batteries"], 0,
        "One hump = one behaviour.",
        "A bimodal histogram means the runs are not one distribution: find what differs between the fast and slow group (delegate fallback, thermal state, background service, garbage collection). The mean (somewhere between the humps) describes neither.",
        analogy="Like an API latency graph with two humps, cache hits and cache misses: the average is a latency no user ever sees.",
        topic="reports", level=2,
        diagram="""
count
 ##
 ##                       #
 ###                     ###
 ####                   ####
-----------------------------> ms
 12                      45
"""),
    out("ops = {\"CONV_2D\": 14.2, \"DEPTHWISE_CONV_2D\": 6.1, \"ADD\": 0.9,\n"
        "       \"RESIZE_BILINEAR\": 7.8, \"SOFTMAX\": 0.2}      # ms per op type\n"
        "total = sum(ops.values())\n"
        "print(round(total, 1), {k: round(100 * v / total) for k, v in ops.items()})",
        ["29.2 {'CONV_2D': 49, 'DEPTHWISE_CONV_2D': 21, 'ADD': 3, 'RESIZE_BILINEAR': 27, 'SOFTMAX': 1}",
         "29.2 {'CONV_2D': 14, 'DEPTHWISE_CONV_2D': 6, 'ADD': 1, 'RESIZE_BILINEAR': 8, 'SOFTMAX': 0}",
         "29.2 {'CONV_2D': 49, 'DEPTHWISE_CONV_2D': 21, 'ADD': 3, 'RESIZE_BILINEAR': 0, 'SOFTMAX': 1}",
         "14.2 {'CONV_2D': 100}"], 0,
        "Share of total = op time / total time.",
        "RESIZE_BILINEAR takes 27% of the time though it is not a learned layer: a classic sign that a preprocessing op ran on the CPU instead of the accelerator. Op-profile tables tell you where to optimise; total FLOPs would never show it.",
        question="Reading a per-op profile from benchmark_model. What does this print?",
        topic="reports", level=2),
    out("models = {\"P\": (81, 22), \"Q\": (84, 30), \"R\": (84, 35),   # (accuracy %, p95 ms)\n"
        "          \"S\": (79, 25), \"T\": (87, 41)}\n"
        "def dominates(a, b):\n"
        "    return a[0] >= b[0] and a[1] <= b[1] and a != b\n"
        "front = [m for m in models\n"
        "         if not any(dominates(models[o], models[m]) for o in models if o != m)]\n"
        "print(front)",
        ["['P', 'Q', 'T']", "['P', 'Q', 'R', 'T']", "['T']", "['P', 'S', 'T']"], 0,
        "Check each model: is there another at least as accurate AND at least as fast?",
        "R (84%, 35 ms) is dominated by Q (84%, 30 ms): same accuracy, faster. S (79%, 25 ms) is dominated by P (81%, 22 ms): better on both. P, Q and T survive. T alone would be 'highest accuracy', which is not the frontier.",
        question="Pareto frontier for five toll-plaza ANPR models. What does this print?",
        topic="pareto", level=2),
    mcq("Model X: 86% accuracy, 14 ms p95. Model Y: 83% accuracy, 11 ms p95. Which statement is right?",
        ["Neither dominates the other: X is more accurate, Y is faster, so both can be on the frontier",
         "X dominates Y because accuracy matters more",
         "Y dominates X because it is faster",
         "Both are dominated"], 0,
        "Dominance needs 'at least as good on both'.",
        "X wins on accuracy, Y on latency: a trade-off. Neither dominates. Which one to deploy depends on the SLA and how much accuracy you need, not on dominance. Calling the more accurate model 'dominant' is the common exam slip.",
        diagram="""
acc %
 86 |             X (14 ms)
 83 |      Y (11 ms)
    +----------------------> p95 ms
X wins on accuracy, Y on latency: no dominance
""",
        topic="pareto", level=2),
    out("def dominates(a, b):              # a, b = (accuracy %, p95 ms)\n"
        "    return a[0] >= b[0] and a[1] <= b[1] and a != b\n"
        "print(dominates((80, 10), (80, 10)),\n"
        "      dominates((80, 10), (80, 12)),\n"
        "      dominates((82, 12), (80, 10)))",
        ["False True False", "True True False", "False True True", "True True True"], 0,
        "Identical models: is either strictly better on anything?",
        "Equal on both metrics: no strict improvement, so no dominance (that is what a != b enforces). Same accuracy, 2 ms faster: dominates. More accurate but slower: a trade-off, no dominance. This mirrors the paper's A (74%, 8 ms) vs C (74%, 10 ms).",
        question="Three dominance checks. What does this print?",
        topic="pareto", level=2),
    out("models = {\"P\": (81, 22), \"Q\": (84, 30), \"T\": (87, 41)}   # the frontier\n"
        "ok = [m for m in models if models[m][1] < 30]   # SLA: p95 strictly below 30 ms\n"
        "print(ok, max(ok, key=lambda m: models[m][0]))",
        ["['P'] P", "['P', 'Q'] Q", "['P', 'Q', 'T'] T", "[] None"], 0,
        "Q sits exactly at 30 ms.",
        "Strictly below 30 ms means Q (30 ms) fails along with T (41 ms), so only P remains and is selected. Using <= would pick Q, the most common wrong answer. If the business needs Q's accuracy, the fix is to optimize Q, not to bend the SLA.",
        question="Selecting from the frontier under a strict SLA. What does this print?",
        topic="sla-selection", level=2),
    mcq("What is the right order of steps to select a model from a candidate table under a latency SLA?",
        ["Remove dominated models (find the frontier), remove models that violate the SLA, then pick the most accurate remaining model and check other constraints (size, power)",
         "Pick the most accurate model, then ask for the SLA to be relaxed",
         "Pick the fastest model, whatever its accuracy",
         "Average the accuracy and latency of each model and pick the highest average"], 0,
        "Frontier, filter, pick.",
        "The frontier step removes models that are never worth choosing; the SLA filter removes the infeasible ones (the two steps commute); among what remains you maximise accuracy. Mixing units into one 'average score' has no meaning.",
        diagram="""
candidates -> drop dominated   -> frontier
frontier   -> drop SLA misses  -> feasible
feasible   -> max accuracy     -> check size/power
""",
        topic="sla-selection", level=2),
    mcq("A TinyML benchmark report for a keyword spotter on a Cortex-M4 lists memory. Which two numbers should it give?",
        ["Flash used (model weights + code, read-only) and SRAM used (tensor arena + stack + buffers, read-write)",
         "Only the .tflite file size",
         "GPU memory and disk space",
         "The size of the training dataset and the number of epochs"], 0,
        "One memory holds what never changes, the other what changes every inference.",
        "On an MCU the weights live in Flash (often 1-2 MB) and run in place, while activations need SRAM (often 128-512 KB), which is usually the tighter limit. A report with only the model size cannot tell you whether the model will run.",
        topic="tinyml", level=2,
        diagram="""
Flash (1 MB):  [ firmware code ][ model weights 180 KB ]
SRAM (256 KB): [ stack ][ audio buffer ][ tensor arena ]
"""),
    tf("A common TinyML pattern is a cascade: a tiny always-on model (e.g. wake-word or motion detection) on the MCU wakes a larger model or a more powerful processor only when needed.", True,
       "Think of 'Hey Google' or 'Alexa'.",
       "The tiny first stage runs at ~mW all the time; the expensive stage runs rarely. Average power stays close to the tiny model's, while accuracy comes from the big one.",
       topic="tinyml", level=2,
       diagram="""
mic --> [KWS on MCU, ~1 mW, always on]
             | wake word detected (rare)
             v
        [big ASR on app CPU / cloud, ~1 W, seconds]
"""),
    out("params = 3e9                       # a 3B small language model\n"
        "for name, b in [(\"FP16\", 2), (\"INT8\", 1), (\"INT4\", 0.5)]:\n"
        "    gb = params * b / 1e9\n"
        "    print(name, gb, gb <= 4 * 0.5)  # phone with 4 GB, ~half free for one app",
        ["FP16 6.0 False\nINT8 3.0 False\nINT4 1.5 True", "FP16 6.0 False\nINT8 3.0 True\nINT4 1.5 True",
         "FP16 3.0 True\nINT8 1.5 True\nINT4 0.75 True", "FP16 6.0 False\nINT8 3.0 False\nINT4 1.5 False"], 0,
        "Weights only, before the KV cache and the app itself.",
        "3B × 2 B = 6 GB, × 1 B = 3 GB, × 0.5 B = 1.5 GB. Only 4-bit fits the ~2 GB an Android app can realistically use on a 4 GB phone, and the KV cache still needs room. That is why edge LLMs ship 4-bit.",
        question="Can a 3B edge LLM fit on a 4 GB phone? What does this print?",
        topic="edge-genai", level=2),
    mcq("Why does cutting the number of denoising steps (e.g. from 50 to 4 by step distillation) matter so much for running a diffusion image generator on a phone?",
        ["Each step is a full pass of the large denoising network, so generation time and energy scale almost linearly with the number of steps",
         "Fewer steps make the model file smaller",
         "Phones can only run 4 steps because of their screen",
         "Steps only affect training, not inference"], 0,
        "A diffusion image is generated by repeating one network many times.",
        "50 UNet passes at 0.4 s each is 20 s; 4 passes is 1.6 s. Step distillation (and smaller, quantized UNets) is how compressed diffusion models reach on-device speed. The file size depends on the network, not on the step count.",
        topic="edge-genai", level=2),
    mcq("An ATM-security system fuses a camera and a vibration sensor. What is the difference between early and late fusion?",
        ["Early fusion combines raw data or features into one model input; late fusion runs a model per sensor and combines their decisions",
         "Early fusion runs in the morning; late fusion at night",
         "Early fusion uses one sensor; late fusion uses two",
         "Late fusion trains the models later"], 0,
        "When are the streams merged: before or after the models?",
        "Early fusion can learn cross-sensor patterns but needs synchronised, always-present inputs. Late fusion is simpler and degrades gracefully if one sensor fails, but misses fine interactions. Intermediate fusion merges learned features in between.",
        topic="collab-trends", level=2,
        diagram="""
early: cam + vib --> [one model] --> decision
late:  cam --> [model A] --\\
                            +--> combine --> decision
       vib --> [model B] --/
"""),
    mcq("How does federated analytics differ from federated learning?",
        ["Federated analytics computes aggregate statistics (counts, histograms, averages) across devices without collecting raw data; federated learning trains a model",
         "They are the same thing",
         "Federated analytics sends all raw data to the cloud",
         "Federated learning never leaves the device; federated analytics trains in the cloud"], 0,
        "Statistics vs model weights.",
        "Example: a city learns how many e-scooter rides cross each zone per hour by having each scooter report only local counts to an aggregator (often with differential privacy). No model is trained. FL instead sends model updates.",
        diagram="""
FA: local counts   -> aggregator -> city-wide statistics
FL: local training -> updates    -> global model
raw data stays on the devices in both
""",
        topic="collab-trends", level=2),
    out("devices, watts, hours = 2000, 15, 24        # Jetson fleet, average draw\n"
        "kwh = devices * watts * hours / 1000\n"
        "print(kwh, round(kwh * 0.7))                 # kg CO2 at 0.7 kg/kWh (India grid)",
        ["720.0 504", "720 504", "720000.0 504000", "720.0 1029"], 0,
        "W × h / 1000 = kWh; then × grid intensity.",
        "2,000 × 15 W × 24 h = 720 kWh per day; × 0.7 kg CO2/kWh ≈ 504 kg CO2 per day. Dividing by 0.7 (1029) is the slip. Carbon follows energy, so every mJ per inference saved scales across the fleet.",
        question="Daily energy and carbon of a city-wide edge fleet. What does this print?",
        topic="green-ai", level=2),
    mcq("What is 'race-to-idle' in energy-aware scheduling?",
        ["Finish the work as fast as possible at high clock speed, then drop to a deep sleep state, because idle/sleep power is very low and static power is paid for every second awake",
         "Let devices race each other to finish first",
         "Always run at the lowest clock speed",
         "Keep the processor busy all the time to avoid sleeping"], 0,
        "Static power is paid for every second the chip is awake.",
        "Energy = power × time. Running slowly at low clock lowers dynamic power but stretches the awake time, during which static/leakage and board power keep draining. Often finishing fast and sleeping uses less energy; measure both on your device, because the best point varies.",
        analogy="Like batching background jobs so a server can sleep longer, instead of trickling them all day and never idling.",
        topic="green-ai", level=2),
    # ------------------------------------------------------------------ L3
    mcq("Delhi Metro evaluates four fare-gate face-mask models: A (91%, 16 ms p95, 7 MB), B (88%, 11 ms, 4 MB), C (88%, 13 ms, 5 MB), D (93%, 21 ms, 9 MB). The SLA requires p95 strictly below 16 ms. Which model is selected?",
        ["B: C is dominated by B, the frontier is B, A, D, and A (exactly 16 ms) and D (21 ms) both fail the strict SLA",
         "A: it is the most accurate model that meets 16 ms",
         "D: it is the most accurate model overall",
         "C: it meets the SLA and is more accurate than the slowest model"], 0,
        "Check the boundary case before picking the most accurate one.",
        "Dominance: B beats C (same 88%, faster). A, B, D are a trade-off chain: the frontier. SLA filter: A at 16 ms is not strictly below 16, D is far over, so B (88%, 11 ms) is the pick. 'A' is the boundary trap; C is never chosen because B is at least as good on everything.",
        topic="sla-selection", level=3,
        diagram="""
acc %
 93 |                      D (21)
 91 |               A (16)
 88 |      B (11)  C (13)
    +------|-------|----|----|----> p95 ms
          11      13   16   21
               SLA: < 16 ms
"""),
    out("models = {\"A\": (91, 16), \"B\": (88, 11), \"C\": (88, 13), \"D\": (93, 21)}\n"
        "def dominates(a, b):\n"
        "    return a[0] >= b[0] and a[1] <= b[1] and a != b\n"
        "front = [m for m in models\n"
        "         if not any(dominates(models[o], models[m]) for o in models if o != m)]\n"
        "ok = [m for m in front if models[m][1] < 16]\n"
        "print(front, ok, max(ok, key=lambda m: models[m][0]))",
        ["['A', 'B', 'D'] ['B'] B", "['A', 'B', 'D'] ['A', 'B'] A", "['A', 'B', 'C', 'D'] ['B', 'C'] C", "['D'] [] D"], 0,
        "Frontier first, then the strict filter, then the most accurate survivor.",
        "C is dominated by B. Of the frontier A, B, D only B is strictly below 16 ms. Changing < to <= would wrongly admit A: one character decides the exam answer.",
        question="The same metro selection, as code. What does this print?",
        topic="pareto", level=3),
    mcq("End-sem style, 1 mark: why should a Pareto-dominated model never be selected, even if it satisfies every deployment constraint?",
        ["Some frontier model is at least as good on every metric and strictly better on one, and it also satisfies the constraints, so choosing the dominated one gives up something for nothing",
         "Dominated models are always inaccurate",
         "Dominated models cannot be deployed technically",
         "Because the frontier always contains exactly one model"], 0,
        "If C meets the SLA, what about the model that dominates it?",
        "If B dominates C and C meets a latency SLA, B is at least as fast, so B meets it too, with equal or better accuracy. There is no situation (on these metrics) where C is the better choice. If another metric (size, power) matters, add it to the dominance check instead.",
        topic="pareto", level=3),
    mcq("A Surat diamond-sorting line has a frontier of three models: X (95%, 8 ms, 12 MB), Y (93%, 6 ms, 3 MB), Z (97%, 14 ms, 20 MB). SLA: p95 strictly below 10 ms; the controller has 8 MB free for the model. Which is selected?",
        ["Y: Z fails latency, X fails the 8 MB memory limit, Y passes both",
         "X: highest accuracy under 10 ms",
         "Z: highest accuracy",
         "None: no model is on the frontier"], 0,
        "Apply every constraint, not just latency.",
        "Latency removes Z (14 ms). Memory removes X (12 MB > 8 MB). Y remains. Picking X is the slip of checking only the latency SLA; the papers' size column is there for this check.",
        topic="sla-selection", level=3),
    mcq("A team measures their candidate at 9.2 ms p95 on a development laptop, against an SLA of p95 < 10 ms on a Raspberry Pi 4 in a hot enclosure. What is the sound conclusion?",
        ["Nothing yet: the SLA must be measured on the target device, in its real thermal and power conditions, ideally with some headroom",
         "It passes: 9.2 is below 10",
         "It fails, because laptops are always slower",
         "Add 0.8 ms to account for the Pi and it passes"], 0,
        "Where does the SLA apply?",
        "A laptop CPU can be 3-10x faster than a Cortex-A72, and a hot enclosure throttles clocks. The SLA is a property of the model on the deployed device. Teams also leave headroom (e.g. target 8 ms) for OS jitter and future features.",
        topic="sla-selection", level=3),
    out("import numpy as np\n"
        "a = np.array([12, 12, 13, 12, 13, 12, 12, 13, 12, 40])   # model A, ms\n"
        "b = np.array([15, 15, 15, 16, 15, 15, 16, 15, 15, 16])   # model B, ms\n"
        "for x in (a, b):\n"
        "    print(float(np.percentile(x, 50)), round(float(np.percentile(x, 99)), 2),\n"
        "          round(float(x.mean()), 1))",
        ["12.0 37.57 15.1\n15.0 16.0 15.3", "12.0 40.0 15.1\n15.0 16.0 15.3",
         "12.5 37.57 15.1\n15.0 16.0 15.3", "15.1 37.57 12.0\n15.3 16.0 15.0"], 0,
        "NumPy interpolates: position 0.99 × 9 = 8.91 in the sorted array.",
        "A is faster typically (p50 12 ms) but its one 40 ms stall puts p99 at 37.57 ms (13 + 0.91 × 27). B is slower on average yet tight (p99 16 ms, jitter ~1 ms). For a 20 ms motor-control deadline B is the safer model, though A has the better median.",
        question="Median, p99 and mean of two robot-arm models (10 runs each, NumPy's linear percentile). What does this print?",
        topic="latency-stats", level=3),
    out("import numpy as np\n"
        "lat = np.array([8.2, 9.1, 9.9, 10.0, 8.7, 9.5, 10.4, 9.0, 8.8, 9.7])\n"
        "print(int((lat < 10).sum()), round(float(np.percentile(lat, 95)), 2))",
        ["8 10.22", "9 10.22", "8 10.4", "10 9.9"], 0,
        "Strictly below 10: is 10.0 counted?",
        "Eight runs are strictly below 10 ms (10.0 and 10.4 are not). p95 interpolates between 10.0 and 10.4: 10.22 ms, which fails a 'p95 < 10 ms' SLA. Counting 10.0 as passing gives 9, the boundary slip again.",
        question="Checking ten runs of a weighbridge model against 'strictly below 10 ms'. What does this print?",
        topic="latency-stats", level=3),
    out("t = [20] * 30 + [32] * 90      # latency (ms) once per second for 2 minutes\n"
        "print(round(sum(t[:10]) / 10, 1), round(sum(t) / len(t), 1),\n"
        "      round(sum(t[-30:]) / 30, 1))",
        ["20.0 29.0 32.0", "20.0 26.0 32.0", "32.0 29.0 20.0", "20.0 29.0 29.0"], 0,
        "The board throttles after 30 s.",
        "A 10-second benchmark sees 20 ms. After 30 s the SoC heats up and drops its clocks: 32 ms. The 2-minute average (29 ms) mixes both. A product running all day sees the sustained 32 ms, so benchmark until temperature and latency stabilise, or add cooling.",
        question="Latency of a fanless Jetson in a toll booth over two minutes. What does this print?",
        topic="methodology", level=3,
        diagram="""
ms
32 |              ________________________
   |             |
20 |_____________|
   +-------------|------------------------> s
   0            30 (throttling starts)  120
"""),
    mcq("A report compares Board A (FP32 model, 640×640 input) at 48 ms with Board B (INT8 model, 320×320 input) at 9 ms and concludes 'B is 5x faster hardware'. What is wrong?",
        ["The model, precision and input size all differ, so the result mixes hardware with model changes; a fair hardware comparison runs the same model, precision and input on both",
         "Nothing; latency is latency",
         "INT8 models are always slower, so B must be faster still",
         "The comparison should use training time instead"], 0,
        "Change one variable at a time.",
        "320×320 is 4x fewer pixels and INT8 is often 2-3x faster than FP32 on the same chip, so most of the gap may be the model, not the board. MLPerf's closed division exists precisely to fix the model for hardware comparisons.",
        topic="methodology", level=3,
        analogy="Like comparing two databases by running different queries on each: the result says more about the queries than the engines."),
    mcq("In MLPerf Tiny, what is the difference between the closed and open divisions?",
        ["Closed: everyone runs the same reference model (to the quality target), so results compare hardware and software stacks. Open: submitters may change the model, to show what co-design achieves",
         "Closed results are secret; open results are public",
         "Closed division is for training, open for inference",
         "Closed uses batch 1, open uses batch 32"], 0,
        "What is held fixed?",
        "Fixing the model isolates the platform: if Board X beats Board Y in the closed division, it is the hardware/runtime, not a smaller network. The open division rewards model innovation but its numbers cannot be read as pure hardware comparisons.",
        diagram="""
task               data          reference model
keyword spotting   Speech Cmds   DS-CNN
visual wake words  COCO person   MobileNetV1 0.25x
image classif.     CIFAR-10      ResNet-8
anomaly detection  ToyADMOS      FC autoencoder
""",
        topic="bench-tools", level=3),
    mcq("benchmark_model with --use_gpu=true is barely faster than CPU. The op profile shows most CONV_2D ops on the GPU delegate but several RESIZE and custom ops on the CPU, with many 'delegate' partitions. What is the likely problem?",
        ["Unsupported ops split the graph into several GPU partitions with CPU ops between them, so data is copied back and forth and the gains are eaten up",
         "The GPU is broken",
         "Op profiling slows everything down, so the numbers are meaningless",
         "The model is too accurate for the GPU"], 0,
        "Each hop between delegate and CPU copies tensors.",
        "A delegate only runs the ops it supports. Each unsupported op forces a CPU island, and each transition costs a memory copy and synchronisation. Fixes: replace unsupported ops, move resize into preprocessing, or keep the whole model on one backend.",
        topic="bench-tools", level=3,
        diagram="""
[GPU: conv x12] -> CPU: RESIZE -> [GPU: conv x8]
     -> CPU: CUSTOM_OP -> [GPU: conv x4] -> out
each arrow = copy + sync
"""),
    tf("MLPerf Tiny attaches a quality target (e.g. a minimum accuracy) to each task, so a submission cannot report a faster time with a model that has lost too much accuracy.", True,
       "Speed without accuracy is not a result.",
       "Each benchmark has a target (e.g. ~90% top-1 for keyword spotting, ~85% for CIFAR-10, ~80% for visual wake words, AUC ~0.85 for anomaly detection). The rule mirrors product reality: latency only counts at acceptable accuracy.",
       topic="bench-tools", level=3),
    out("p_active_mw, p_sleep_mw = 30.0, 0.05\n"
        "t_active_ms, period_ms = 50, 1000          # one inference per second\n"
        "d = t_active_ms / period_ms\n"
        "avg_mw = p_active_mw * d + p_sleep_mw * (1 - d)\n"
        "battery_j = 2.5 * 3 * 3600                  # 2500 mAh at 3 V\n"
        "print(round(avg_mw, 4), round(battery_j / (avg_mw / 1000) / 86400, 1))",
        ["1.5475 201.9", "30.05 10.4", "1.5 208.3", "1.5475 8.4"], 0,
        "Average power = active × duty + sleep × (1 − duty).",
        "Duty cycle 5%: 30 × 0.05 + 0.05 × 0.95 = 1.5475 mW. A 7.5 Wh (27,000 J) pack lasts 27,000 / 0.0015475 s ≈ 202 days. Using active power alone (30 mW) predicts ~10 days. Ignoring sleep power (1.5 mW) gives 208 days: small here, but sleep dominates at lower duty cycles.",
        question="Battery life of a duty-cycled cold-chain sensor in a Kochi fish market. What does this print?",
        diagram="""
power
30 mW   |##                    ##
        |##                    ##
0.05 mW |##____________________##____
        0  50 ms            1000  1050 ms
""",
        topic="energy-kpis", level=3),
    out("chips = {\"A\": (4, 8), \"B\": (2, 5)}   # (datasheet TOPS/W, measured mJ/inference)\n"
        "for name, (tops_w, mj) in chips.items():\n"
        "    print(name, tops_w, round(1000 / mj))   # inferences per joule",
        ["A 4 125\nB 2 200", "A 4 200\nB 2 125", "A 4 8\nB 2 5", "A 4 0.125\nB 2 0.2"], 0,
        "1 J = 1000 mJ.",
        "Chip A has twice the datasheet TOPS/W but needs 8 mJ per inference on this model (125 inferences/J); chip B manages 200/J. Low utilisation, memory traffic or ops falling back to the CPU make peak efficiency irrelevant. Choose by the measured KPI on your model.",
        question="Datasheet vs measured efficiency for a dairy-cattle ID model. What does this print?",
        topic="energy-kpis", level=3),
    mcq("Which energy KPI best fits an always-on vibration sensor that runs one 2 ms inference every 10 seconds on a coin cell?",
        ["Average power over the duty cycle (dominated by sleep current), and the battery life it implies",
         "Peak TOPS of the MCU",
         "Inferences per second at full load",
         "Energy per inference only"], 0,
        "What is the chip doing 99.98% of the time?",
        "Active for 2 ms in 10 s is a 0.02% duty cycle, so sleep power and wake-up overhead dominate the battery budget. Energy per inference matters for burst workloads; for rare inferences, average power and battery life are the honest KPIs.",
        topic="energy-kpis", level=3),
    mcq("A box plot of latency for three runtimes shows: R1 median 20 ms, short box, few outliers; R2 median 15 ms, tall box, whiskers to 60 ms; R3 median 25 ms, very short box. For a p95 < 30 ms SLA, what can you read off?",
        ["R1 and R3 are likely to meet it (tight spread under 30); R2 has the best median but its wide spread and long whisker put its p95 at risk; check the actual p95 values",
         "R2 is best because its median is lowest",
         "R3 is worst because its median is highest",
         "Box plots cannot show latency"], 0,
        "The box spans the middle 50%; whiskers and dots show the tail.",
        "Box plots show median, interquartile range and outliers: exactly the distribution information an average hides. A low median with a long upper whisker is the classic 'fast usually, slow sometimes' profile that fails tail SLAs.",
        topic="reports", level=3),
    mcq("A latency-vs-batch-size chart for a Jetson shows throughput rising from 60 to 400 images/s as batch goes 1 -> 16, then flattening, while per-batch latency grows from 17 ms to 40 ms and then keeps growing. How should a CCTV-analytics team read it?",
        ["Batch ~16 is where the GPU saturates: larger batches only add latency. Choose the largest batch whose latency still meets the per-frame SLA",
         "Always use batch 1, because it has the lowest latency",
         "Always use the largest batch, because throughput never stops rising",
         "Latency and throughput are unrelated, so the chart is useless"], 0,
        "Find the knee of the throughput curve.",
        "Before the knee, batching fills idle GPU units, so throughput rises much faster than latency. After it, the GPU is saturated: more batching just makes each frame wait. The operating point sits at or below the knee, inside the SLA.",
        topic="reports", level=3,
        diagram="""
throughput                 latency
400 |      ________         |            /
    |     /                 |         /
 60 |____/                  |______/
    +---|-----> batch       +---|-----> batch
        16                      16
"""),
    out("sram_kb, reserved_kb = 256, 64     # Cortex-M4: app, stack, buffers\n"
        "arena_kb = 210                      # TFLite Micro arena reported for the model\n"
        "print(arena_kb <= sram_kb - reserved_kb, sram_kb - reserved_kb - arena_kb)",
        ["False -18", "True 46", "True -18", "False 46"], 0,
        "Only what is left after the application is available to the arena.",
        "256 − 64 = 192 KB free, the arena needs 210 KB: it does not fit by 18 KB. Comparing the arena with the full 256 KB says 'fits' and fails at start-up. Fixes: smaller input, fewer channels in early layers, INT8 activations, or a board with more SRAM.",
        question="Does a TinyML gesture model fit the MCU's SRAM? What does this print?",
        topic="tinyml", level=3),
    mcq("Which workload is a poor fit for TinyML on a Cortex-M class MCU?",
        ["Real-time multi-object detection on 1080p video at 30 FPS",
         "Keyword spotting on a 1-second audio window",
         "Vibration anomaly detection on a pump",
         "Person / no-person detection on a 96×96 grayscale image"], 0,
        "Compare the data rate and compute with ~100 KB of RAM and ~100 MHz.",
        "KWS, vibration and visual wake words use tiny inputs and models of tens to hundreds of KB: the MLPerf Tiny tasks. 1080p detection needs MBs of activations and billions of MACs per frame: a Jetson/NPU job. Knowing the boundary is part of designing the system.",
        topic="tinyml", level=3),
    out("bw_gb_s = 51.2                       # phone LPDDR5 memory bandwidth\n"
        "for model_gb in (1.5, 4.0):          # 3B and 8B models at 4-bit\n"
        "    print(round(bw_gb_s / model_gb, 1))   # tokens/s upper bound",
        ["34.1\n12.8", "12.8\n34.1", "76.8\n204.8", "34\n13"], 0,
        "Each generated token reads every weight once.",
        "Decoding one token streams the whole weight file from memory, so tokens/s ≤ bandwidth ÷ model bytes: ~34 tokens/s for a 1.5 GB model, ~13 for 4 GB, before any compute limits. That is why edge LLM benchmarks report tokens/s and why 4-bit and smaller models matter more than NPU TOPS.",
        question="Upper bound on decode speed for two on-device LLMs. What does this print?",
        diagram="""
every token: read ALL weights from DRAM
DRAM ==51.2 GB/s==> SoC
1.5 GB / 51.2 GB/s = 29 ms/token -> ~34 tok/s
""",
        topic="edge-genai", level=3),
    mcq("A benchmark of an on-device 3B LLM reports 'time to first token 2.8 s, decode 14 tokens/s'. A user complains that summarising a long WhatsApp chat takes ages before anything appears. Which number explains it, and what drives it?",
        ["Time to first token: the prompt (prefill) is processed before output starts, and it grows with prompt length",
         "Decode speed: 14 tokens/s is too slow to start",
         "Neither; the phone's screen is slow",
         "Model loading only happens once, so it cannot matter"], 0,
        "Which phase runs before the first word appears?",
        "Prefill processes all input tokens (compute-heavy, grows with prompt length) before the first output token; decode then produces tokens one by one (bandwidth-bound). Long prompts on phones hurt TTFT, so edge GenAI benchmarks report both, at stated prompt lengths.",
        topic="edge-genai", level=3),
    out("h, w, c = 28, 28, 32                 # cut-layer activation per image\n"
        "act_bytes = h * w * c * 4             # float32\n"
        "print(act_bytes, round(act_bytes * 32 / 1e6, 2))   # per image, per batch of 32 (MB)",
        ["100352 3.21", "25088 0.8", "100352 0.1", "401408 12.85"], 0,
        "Smashed data = the cut layer's activations, sent every step.",
        "28 × 28 × 32 × 4 B = 100,352 B per image, ~3.2 MB per batch of 32, uploaded every training step, with gradients of the same size coming back. Split learning saves device compute and memory but needs a steady link; compare with FL, which sends one model update per round.",
        question="Upload per training step in split learning for a smartphone-camera model. What does this print?",
        topic="collab-trends", level=3,
        diagram="""
device: input -> layers 1..k -> smashed acts --+
                                               | up
server: layers k+1..n -> loss <----------------+
device: <------ gradients at the cut (down)
"""),
    mcq("Why is split learning attractive for very small devices compared with federated learning?",
        ["The device runs only the first few layers, so it needs far less compute and memory than training the whole model locally as FL requires",
         "Split learning sends no data at all",
         "Split learning works offline for weeks",
         "Split learning makes the model more accurate than centralised training"], 0,
        "Who trains which layers?",
        "In FL every client trains the full model. In split learning the client only holds layers up to the cut, so a microcontroller-class device can take part. The price: a round-trip to the server every step, and activations that can leak information about the inputs.",
        analogy="Like a thin client that does the first bit of work locally and lets the server do the heavy part, at the cost of a network round-trip per interaction.",
        topic="collab-trends", level=3),
    mcq("Eight drones search a flooded area in Assam. Option 1: each streams video to a ground server that assigns zones. Option 2: drones share compact detections with neighbours and re-divide zones among themselves (swarm). When is option 2 the better design?",
        ["When the link to the ground is weak or may drop, because the swarm keeps working without a central point of failure and sends far less data",
         "When the ground link has unlimited bandwidth and never fails",
         "Always, because central control is never useful",
         "Only when all drones run identical models"], 0,
        "What happens to option 1 if the ground link fails?",
        "Central control is simpler and globally optimal when communication is reliable. Swarms trade that for robustness and bandwidth: local decisions, only small messages exchanged, graceful degradation if a drone or link is lost. The cost is coordination (agreement) overhead and harder testing.",
        topic="collab-trends", level=3),
    out("saved_j = (0.108 - 0.0468) * 10 * 86400 * 500   # J saved per inference x rate x s/day x devices\n"
        "print(round(saved_j / 3.6e6, 2))                  # kWh per day",
        ["7.34", "26438400.0", "0.73", "73.44"], 0,
        "1 kWh = 3.6 million joules.",
        "Saving 61.2 mJ per inference at 10 inferences/s on 500 devices saves 26.4 MJ, i.e. 7.34 kWh per day (~5 kg CO2 at 0.7 kg/kWh). Small per inference, large across a fleet and a year: the Green AI case for optimizing deployed models.",
        question="Fleet energy saved by an INT8 model (108 -> 46.8 mJ per inference). What does this print?",
        topic="green-ai", level=3),
    mcq("A cold-start budget says the app must show a result within 1.5 s of launch. benchmark_model reports Init 900 ms, First inference 650 ms, Inference (avg) 40 ms. Does it meet the budget?",
        ["No: launch needs init + first inference ≈ 1.55 s, so the steady-state 40 ms is irrelevant for this budget",
         "Yes: inference takes only 40 ms",
         "Yes: init does not count",
         "No: 40 ms is too slow"], 0,
        "Which numbers does a user pay at launch?",
        "Cold start = model load and interpreter/delegate set-up + the slow first inference: 900 + 650 = 1,550 ms > 1,500 ms. Fixes: cache the compiled delegate (e.g. GPU serialization), load in the background, or warm the model before showing the screen.",
        diagram="""
launch |--- init 900 ---|-- first 650 --|> 1550 ms
budget |------------ 1500 ms ----------|
""",
        topic="bench-metrics", level=3),
    # ------------------------------------------------------------------ L4
    out("m = {\"A\": (90, 12, 6.0), \"B\": (88, 9, 3.0),     # (acc %, p95 ms, MB)\n"
        "     \"C\": (88, 10, 2.5), \"D\": (86, 10, 4.0)}\n"
        "def dom(a, b):     # acc up, latency down, size down\n"
        "    return a[0] >= b[0] and a[1] <= b[1] and a[2] <= b[2] and a != b\n"
        "print([k for k in m if not any(dom(m[o], m[k]) for o in m if o != k)])",
        ["['A', 'B', 'C']", "['A', 'B']", "['A', 'B', 'C', 'D']", "['B', 'C']"], 0,
        "On accuracy and latency alone, B dominates C. Does it still with size added?",
        "With two objectives C (88%, 10 ms) is dominated by B (88%, 9 ms). With size as a third objective C is the smallest (2.5 MB), so nothing beats it on all three: it rejoins the frontier. D is dominated by C (better accuracy, same latency, smaller). Which objectives you include changes the frontier, so state them.",
        question="A three-objective Pareto frontier for a smart-meter model. What does this print?",
        topic="pareto", level=4),
    mcq("The paper's Pareto question uses accuracy and p95 latency only, and the table also lists model size. When should size be added as a third objective rather than checked afterwards as a constraint?",
        ["When smaller is genuinely better across the range (e.g. OTA bandwidth costs or many models sharing Flash), not just 'must be under X MB'; a hard limit is handled as a constraint filter",
         "Never: Pareto analysis only works with two metrics",
         "Always: every column in a table must be an objective",
         "Only when all models have the same size"], 0,
        "Objective = 'more is better'; constraint = 'must pass'.",
        "A hard limit (≤ 8 MB) is a filter: any model under it is equally fine. If every MB costs money (cellular OTA to 10,000 meters), size is a real objective and belongs in the dominance check. Adding objectives makes the frontier larger, so fewer models can be discarded.",
        topic="pareto", level=4),
    out("import numpy as np\n"
        "rng = np.random.default_rng(3)\n"
        "lat = rng.lognormal(mean=3.0, sigma=0.3, size=20000)   # 'true' distribution, ms\n"
        "print(round(float(lat[:20].max()), 1), round(float(np.percentile(lat, 99)), 1))",
        ["54.4 40.3", "40.3 54.4", "54.4 54.4", "20.1 40.3"], 0,
        "With 20 runs, how many land in the slowest 1%?",
        "The max of the first 20 runs (54.4 ms) is not the p99 (40.3 ms over 20,000 runs): with 20 samples the 'tail' is one or two lucky or unlucky values, so it can over- or under-state p99 badly. Estimating p99 needs hundreds to thousands of runs; p99.9 needs more.",
        question="Is the slowest of 20 runs a good p99 estimate? What does this print?",
        topic="latency-stats", level=4),
    out("import math\n"
        "import numpy as np\n"
        "x = np.array([10, 11, 11, 12, 12, 12, 13, 14, 15, 30])   # ms, 10 runs\n"
        "interp = round(float(np.percentile(x, 95)), 2)\n"
        "nearest = int(np.sort(x)[math.ceil(0.95 * len(x)) - 1])\n"
        "print(interp, nearest)",
        ["23.25 30", "30 30", "15 30", "23.25 15"], 0,
        "Nearest-rank takes an actual sample; NumPy interpolates.",
        "Linear interpolation: position 0.95 × 9 = 8.55, so 15 + 0.55 × 15 = 23.25 ms. Nearest-rank: the ceil(9.5) = 10th value, 30 ms. Same data, two 'p95s'. With few runs the convention matters, so state it in the answer (the bank uses NumPy's default) and prefer more runs.",
        question="Two percentile conventions on the same 10 runs. What does this print?",
        topic="latency-stats", level=4),
    out("idle_w, busy_w, t_ms = 3.1, 4.3, 20      # USB power meter on a Pi\n"
        "print(round(busy_w * t_ms, 1), round((busy_w - idle_w) * t_ms, 1))   # mJ",
        ["86.0 24.0", "24.0 86.0", "86.0 62.0", "4.3 1.2"], 0,
        "Total energy vs energy above the idle baseline.",
        "Total: 4.3 W × 20 ms = 86 mJ per inference. Marginal (above idle): 1.2 W × 20 ms = 24 mJ. For a dedicated device that is on anyway, the total over time matters; for comparing models on the same board, the marginal energy isolates the model. Reports must say which they used.",
        question="Two ways to report energy per inference from a wall-plug meter. What does this print?",
        topic="energy-kpis", level=4),
    mcq("A Pi benchmarked under the default 'ondemand' CPU governor shows the first ~50 timed runs much slower and very spiky, then stable. What is the best practice for a reproducible benchmark?",
        ["Fix the governor and clocks (e.g. 'performance') or warm up long enough for clocks to settle, and report the setting; also check for thermal throttling during long runs",
         "Average all runs anyway; spikes cancel out",
         "Use only the fastest run",
         "Benchmark only on the cloud"], 0,
        "Who is changing the clock speed?",
        "Dynamic governors raise clocks only after load is detected, so early runs run slow. Fixing the governor removes one source of variance; reporting it lets others reproduce the number. Product teams may also benchmark with the default governor, because that is what users get: say which.",
        topic="methodology", level=4),
    mcq("In MLPerf Inference's edge category, what metric does the single-stream scenario report, and what does offline report?",
        ["Single-stream: 90th-percentile latency of one-at-a-time queries. Offline: throughput (samples per second) with all data available at once",
         "Single-stream: average latency. Offline: average latency at batch 1",
         "Single-stream: energy only. Offline: accuracy only",
         "Both report the maximum latency"], 0,
        "One models a phone camera, the other a batch job.",
        "Single-stream mimics an app sending one query after another (a tail-latency metric, the 90th percentile). Offline mimics batch processing (photo library indexing), where only throughput matters. Multi-stream models several cameras. Picking the scenario that matches your product is the point.",
        topic="bench-tools", level=4),
    tf("In MLPerf Tiny energy runs, EEMBC's EnergyRunner set-up powers the device under test from a separate energy monitor and talks to it through an isolated IO manager, so the host's USB connection does not distort the energy measurement.", True,
       "What else would a USB cable supply?",
       "If the host's USB powered the board, its current would mix into the reading. The EnergyRunner rig isolates the device's supply, measures only its energy, and times inferences via a separate interface. Home-made energy numbers that skip this often include large board and USB overheads.",
       topic="bench-tools", level=4),
    mcq("After an update, the report says 'average latency improved 20% (25 -> 20 ms)', but p99 went from 40 to 85 ms. The model drives a conveyor reject gate with a 50 ms deadline. Ship?",
        ["No: the deadline is a tail requirement and the new p99 (85 ms) misses it; investigate what causes the new slow runs before release",
         "Yes: the average improved by 20%",
         "Yes: p99 is only 1% of runs, which never matters",
         "No: averages above 15 ms are never acceptable"], 0,
        "1% of a conveyor's items is a lot of items.",
        "At 20 items per second, 1% slow means a missed reject every 5 seconds. Reports that headline averages can hide tail regressions (new CPU fallback, garbage collection, a larger buffer). Release gates on edge should check p95/p99 against the deadline.",
        analogy="Like a deploy that improves average API latency but doubles p99: the dashboard looks green while the slowest users time out.",
        topic="reports", level=4),
    mcq("A candidate's p95 over 100 runs is 9.6 ms; the SLA is p95 < 10 ms. A bootstrap of the runs gives a 95% interval of [9.3, 10.4] ms for p95. What is the sound engineering call?",
        ["Not yet proven: the interval crosses 10 ms; collect more runs (and under field conditions) or optimise for headroom before declaring the SLA met",
         "Pass: the point estimate 9.6 is below 10",
         "Fail: any interval above 10 means it always fails",
         "Bootstraps cannot be used for latency"], 0,
        "How sure are you that the true p95 is below 10?",
        "A p95 from 100 runs is set by the 5-6 slowest values, so it is noisy. When the uncertainty band straddles the limit, gather thousands of runs and test in the real thermal/power state, or make the model faster so the margin is comfortable.",
        topic="sla-selection", level=4),
    out("p_kws_mw, p_big_mw, t_big_s = 1.0, 900.0, 2   # stage 1 always on; stage 2 per wake\n"
        "for wakes_per_hour in (30, 300):              # true wakes + false wakes\n"
        "    avg = p_kws_mw + p_big_mw * t_big_s * wakes_per_hour / 3600\n"
        "    print(wakes_per_hour, round(avg, 1))",
        ["30 16.0\n300 151.0", "30 901.0\n300 901.0", "30 1.0\n300 1.0", "30 16.0\n300 16.0"], 0,
        "Average power = always-on stage + big stage × its share of time.",
        "At 30 wakes/hour the cascade averages 16 mW instead of 900 mW for an always-on big model (~56x less). If the wake-word model's false-accept rate pushes wakes to 300/hour, average power jumps to 151 mW. In a cascade, the first stage's false-positive rate is an energy metric, not just an accuracy one.",
        question="Average power of a TinyML wake-word cascade in a smart speaker. What does this print?",
        analogy="Like a cheap health-check endpoint that runs every second and only triggers the expensive full diagnostic when something looks wrong.",
        topic="tinyml", level=4),
    mcq("A Jetson's NPU/GPU has 4x the TOPS of the CPU. Moving an 8B 4-bit LLM to it speeds up prompt processing a lot but token generation only a little. Why?",
        ["Prefill processes many tokens per weight read (compute-bound), so more TOPS help; decode reads all weights for every single token (bandwidth-bound), and the memory bandwidth is shared and unchanged",
         "The NPU cannot run 4-bit models at all",
         "Decode runs on the CPU no matter what",
         "Token generation is limited by the screen refresh rate"], 0,
        "Arithmetic per byte: many tokens vs one token.",
        "Benchmarks of edge LLMs must report prefill (tokens/s or TTFT) and decode separately. On unified-memory SoCs CPU, GPU and NPU share one memory bus, so decode speed tracks bandwidth ÷ model bytes whichever unit runs it.",
        analogy="Like upgrading a server's CPU when the query is waiting on disk: the faster CPU just waits faster.",
        topic="edge-genai", level=4),
    mcq("For an offline Hindi voice assistant with a fixed 2 GB memory budget, the team compares a 3B model at 4-bit (~1.5 GB) with a 1.5B model at 8-bit (~1.5 GB). How should they decide?",
        ["Benchmark task quality (e.g. intent accuracy, answer quality on Hindi prompts), TTFT and tokens/s for both on the target phone: more parameters at lower precision often wins, but it must be measured",
         "Always the 8-bit model, because higher precision is always better",
         "Always the 3B model, because bigger is always better",
         "Pick the one with the smaller file, they are identical otherwise"], 0,
        "Same memory, different trade-off.",
        "At equal bytes, a larger 4-bit model usually beats a smaller 8-bit one on quality, but low-resource languages and aggressive quantization can break that rule. The two have similar decode speed (same bytes), so quality on the real task decides.",
        topic="edge-genai", level=4),
    tf("Split learning keeps raw data on the device, but the activations sent from the cut layer can still leak information about the inputs, so defences such as moving the cut deeper, adding noise or combining with differential privacy may be needed.", True,
       "The first layers of a CNN look a lot like the image.",
       "Activations from early layers can be inverted to reconstruct inputs (model-inversion attacks). More device-side layers, noise/DP on the smashed data, or decorrelation losses reduce leakage, each costing device compute or accuracy. 'No raw data leaves the device' is not the same as 'private'.",
       topic="collab-trends", level=4),
    mcq("An early-fusion model combines a 30 FPS camera with a 100 Hz IMU on a delivery robot. In the field, accuracy drops sharply whenever the camera stutters. What design change addresses this?",
        ["Timestamp-align the streams and train with modality dropout, or move to intermediate/late fusion so the model can still decide when one modality is late or missing",
         "Increase the IMU rate to 1 kHz",
         "Remove the IMU so only one sensor is used",
         "Lower the camera to 1 FPS so it never stutters"], 0,
        "Early fusion assumes both inputs are always there and in sync.",
        "Early fusion learns joint patterns but breaks when one stream is missing or misaligned. Explicit synchronisation, modality dropout during training and later fusion make the system degrade gracefully. Benchmarks of multimodal edge systems should include missing-modality cases.",
        topic="collab-trends", level=4),
    mcq("A solar-powered crop-monitoring station runs real-time pest detection plus a nightly 3 kWh model-refresh and analytics job. What is the most effective energy-aware scheduling change?",
        ["Move the deferrable 3 kWh job into the midday solar window (or when the battery is full) and keep real-time detection as is; only deferrable work should be shifted",
         "Shift real-time pest detection to midday only",
         "Run everything at night when the grid is less busy",
         "Run the 3 kWh job twice to finish faster"], 0,
        "Which workloads can wait?",
        "Energy-aware scheduling moves flexible work to when energy is cheap or clean and leaves latency-critical inference alone. Here the 3 kWh job at night would come from the battery or grid (~2.1 kg CO2 at 0.7 kg/kWh); at midday it can come from surplus solar.",
        topic="green-ai", level=4),
    mcq("Green AI advocates reporting efficiency (energy, FLOPs, carbon) alongside accuracy. For an edge fleet, which reporting practice best follows that idea?",
        ["Report energy per inference and per-day fleet energy (with the grid intensity used) next to accuracy for every model version, so efficiency regressions are as visible as accuracy gains",
         "Report only accuracy, because energy is the hardware team's problem",
         "Report only the training energy, because inference is free",
         "Report the chip's TOPS/W instead of measuring"], 0,
        "Make the cost visible per version.",
        "Schwartz et al. (2020) argue efficiency should be a first-class evaluation criterion. At fleet scale, inference energy usually exceeds one-time training energy, so a version that adds 1% accuracy for 2x the energy should be a visible trade-off, not a silent one.",
        topic="green-ai", level=4),
    mcq("Which pairing of product and primary benchmark metric is right?",
        ["Emergency-braking camera: p99 latency on the device; photo-library tagging at night: throughput and total energy; coin-cell leak sensor: average power / battery life",
         "Emergency-braking camera: throughput; photo tagging: p99 latency; leak sensor: TOPS",
         "All three: average latency",
         "All three: model file size"], 0,
        "Ask what failure looks like for each product.",
        "A braking system fails on one late frame (tail latency). An overnight batch job fails if it does not finish or drains the battery (throughput, energy). A coin-cell sensor fails when the battery dies (average power). Benchmarks should measure the metric that maps to the product's failure.",
        topic="bench-metrics", level=4),
    # ------------------------------------------------------------------ extra fills
    fill("The usual runtime for TinyML on microcontrollers is TensorFlow Lite for ____. (one word)", "Microcontrollers",
         "Often shortened to TFLite Micro or TFLM.",
         "TFLite for Microcontrollers is a small C++ interpreter with no dynamic allocation and no OS dependency. It runs the same .tflite flatbuffer, compiled into the firmware as a C array, inside a fixed tensor arena.",
         topic="tinyml", level=2),
    fill("MLPerf Tiny measures energy per inference with EEMBC's ____ framework. (one word)", "EnergyRunner",
         "EEMBC's tool that runs the energy measurements.",
         "EnergyRunner drives the device under test, an energy monitor and an IO manager, so energy can be measured without the host's USB supply polluting the reading. Latency-only runs use a simpler set-up.",
         topic="bench-tools", level=2),
    fill("A board draws 2.5 W during a 12 ms inference. Its energy per inference is ____ mJ (a number).", "30",
         "W × ms = mJ.",
         "2.5 W × 12 ms = 30 mJ, i.e. ~33 inferences per joule. The common slips are mixing units (0.03 is in joules) or using idle power instead of the power drawn during the inference.",
         topic="energy-kpis", level=3),
    fill("In split learning, the cut-layer activations a device sends to the server are often called ____ data. (one word)", "smashed",
         "The input after it has been 'smashed' through the first layers.",
         "Smashed data is what crosses the network in split learning, every step, together with the gradients coming back. It is not raw data, but it is not automatically private either.",
         topic="collab-trends", level=3),
    fill("Carbon emitted (kg CO2) = energy used (kWh) × the grid's carbon ____. (one word)", "intensity",
         "kg CO2 per kWh.",
         "Grid carbon intensity varies by country and hour (India ~0.7 kg CO2/kWh, the convention used here; much lower when solar or hydro dominate). The same kWh can therefore cost very different carbon, which is why carbon-aware schedulers move flexible work in time.",
         topic="green-ai", level=2),
    fill("Models E (85%, 9 ms) and F (85%, 9 ms) are identical on accuracy and latency. How many of these two models are Pareto-dominated? ____ (a number)", "0",
         "Dominance needs a strict improvement somewhere.",
         "Neither is strictly better on any metric, so neither dominates the other: both stay on the frontier (as ties). Answering 1 assumes 'at least as good' is enough; the strict part of the definition matters in exam answers.",
         topic="pareto", level=3),
    fill("A chart that draws the middle 50% of runs as a box, the median as a line and outliers as dots is a ____ plot. (one word)", "box",
         "Also called a box-and-whisker plot.",
         "Box plots compare latency distributions across devices or runtimes in one picture: the median, the interquartile range (the box), whiskers and outliers show both the typical case and the tail.",
         topic="reports", level=2),
    # ---- top-up 19-Nov-2026: Webinar Experiment 1 (edge vs cloud)
    mcq("The webinar times each inference with time.perf_counter() rather than time.time(). Why?",
        ["perf_counter is a high-resolution clock that only moves forward, made for measuring short intervals; time.time is wall-clock time that can be coarse and can jump when the system clock is adjusted",
         "time.time() returns minutes, not seconds",
         "perf_counter runs the model faster",
         "time.time() includes the warm-up run automatically"], 0,
        "The edge runs take about 0.03 ms.",
        "At tens of microseconds, the clock's resolution and stability matter. perf_counter is monotonic with the best available resolution; time.time follows the wall clock, which NTP can step. Both return seconds, so the notebook multiplies by 1000 to get ms.",
        topic="methodology", level=1),
    tf("In the webinar, the cloud round-trip time (RTT) measured by the client includes the model's own inference time on the server.", True,
       "Where are the start and end timestamps taken?",
       "The client starts the clock before requests.post and stops it after the response arrives, so RTT = encode + HTTP + server parsing + model (~0.13 ms) + response + decode. That is why the server also reports its own model time: subtracting it shows what the trip costs.",
       diagram="""
client t0 |--JSON+HTTP-->|[parse][model 0.13][json]|<--HTTP--| t1
          RTT = t1 - t0 = 5.30 ms (mean)
""",
       topic="bench-metrics", level=1),
    fill("The webinar's cloud path had a mean RTT of 5.30 ms. Run one request at a time, that is about 1000 / 5.30 ≈ ____ inferences per second (whole number).", "189",
         "Requests per second = 1000 / ms per request.",
         "1000 / 5.30 = 188.7, which the notebook prints as 188.72. It holds only for sequential requests: each must finish before the next starts. The edge path's 0.079 ms mean gives ~12,585 per second the same way.",
         topic="bench-metrics", level=1),
    mcq("The webinar reports an edge median latency of 0.028 ms over 100 timed runs. What does that number tell you?",
        ["Half of the 100 runs took 0.028 ms or less, and half took longer",
         "The average of the 100 runs was 0.028 ms",
         "95% of the runs took 0.028 ms or less",
         "The fastest run took 0.028 ms"], 0,
        "Median = the middle value.",
        "Sort the 100 timings; the median sits between the 50th and 51st. It ignores how extreme the slowest runs are, which is why it (0.028 ms) is far below the mean (0.079 ms) here: a few very slow runs pulled the mean up but not the median.",
        topic="latency-stats", level=1),
    out("edge_mean, cloud_mean = 0.07946, 5.29875     # ms, from the webinar\nprint(round(cloud_mean / edge_mean, 1), round(1000 / edge_mean), round(1000 / cloud_mean))",
        ["66.7 12585 189", "0.0 12585 189", "66.7 79 5299", "67.0 12585 189"], 0,
        "Speed-up = slow / fast; per second = 1000 / ms.",
        "5.299 / 0.0795 = 66.7x (the notebook prints 66.69 from unrounded values), and the two throughputs are 12,585 and 189 inferences per second. Speed-up on the means is sensitive to outliers: on the medians (5.161 / 0.028) it would be ~184x, so always say which statistic a ratio uses.",
        question="Edge vs cloud from the webinar's means. What does this print?",
        topic="bench-metrics", level=1),
    out("import numpy as np\nlat = [0.025] * 50 + [0.03] * 45 + [0.06, 0.07] + [1.5, 1.8, 2.1]   # 100 runs, ms\na = np.array(lat)\nprint(round(float(np.median(a)), 4), round(float(np.percentile(a, 95)), 4), round(float(a.mean()), 4))",
        ["0.0275 0.0315 0.0813", "0.0275 1.5 0.0813", "0.03 0.0315 0.0275", "0.0275 0.0315 0.0275"], 0,
        "Three huge runs out of 100 sit above the 95th percentile.",
        "Like the webinar (median 0.028, P95 0.067, mean 0.079), the mean lands ABOVE the P95. Only the top 3 values are huge, and they are beyond the 95th percentile, so P95 barely moves, but they add 5.4 ms to a total of only 8.13 ms, pulling the mean up. A mean above the P95 is the signature of a few extreme outliers.",
        question="A latency list shaped like the webinar's edge runs. What does this print?",
        topic="latency-stats", level=2),
    mcq("The webinar's edge runs give median 0.028 ms, mean 0.079 ms and P95 0.067 ms. Which number should go into a latency SLA, and why?",
        ["A percentile (P95 or P99), with the median as the typical case: the mean is pulled up by a handful of outliers and describes no real request",
         "The mean, because it uses all 100 runs",
         "The fastest run, because it shows what the hardware can do",
         "The median alone, because outliers are measurement errors"], 0,
        "An SLA promises something about most requests.",
        "Percentiles say 'x% of requests finish within T', which is what users and control loops feel. Here the mean (0.079) is higher than 95% of the runs, so it overstates the typical case and still hides the worst case. Outliers are real (scheduling, garbage collection): count them in a P99, do not delete them.",
        analogy="Like web API SLOs: teams promise 'p95 < 200 ms', not 'average < 200 ms', because a few slow database calls can wreck the average while most users are fine.",
        topic="latency-stats", level=2),
    tf("The webinar reused one test image for all 100 timed runs. For a fixed-shape CNN that is acceptable for measuring latency, but a report should say so, and it says nothing about accuracy.", True,
       "Does a CNN's arithmetic depend on the pixel values?",
       "A dense CNN does the same operations for any 28x28 input, so latency barely changes between images. Caching can still make a repeated input look slightly faster, and models with data-dependent work (early exit, NMS on detections) do vary. State the input set in the method section either way.",
       topic="methodology", level=2),
    out("rtt_ms, server_ms = 5.2987, 0.1297       # webinar means\noverhead = rtt_ms - server_ms\nprint(round(overhead, 2), round(100 * overhead / rtt_ms, 1))",
        ["5.17 97.6", "5.17 2.4", "5.43 102.4", "5.17 3986.0"], 0,
        "Overhead share = overhead / total.",
        "5.17 ms of the 5.30 ms round trip is HTTP, JSON and the Python stack around the model: 97.6% (the guide rounds it down to '97%'). The model is 2.4% of the cloud path. Dividing by the server time instead of the total gives the absurd 3986% option.",
        question="How much of the cloud round trip is not the model? What does this print?",
        topic="reports", level=2),
    fill("The webinar's 'cloud' server listens on 127.0.0.1, the loopback address, also known by the host name ____.", "localhost",
         "The name you type for 'this machine'.",
         "Loopback traffic never touches a network card: no Wi-Fi, no internet, no TLS. That makes the 5.30 ms a best case for a cloud call, which is the main reason the 67x is a lower bound for the edge's latency advantage.",
         topic="methodology", level=2),
    mcq("Which statement about the webinar's 'edge is ~67x faster than cloud' result is right?",
        ["The cloud side is a best case (loopback on the same machine: no Wi-Fi/4G, no internet, no TLS), so a real cloud widens the gap; but the edge side ran on a Colab CPU, not the target device, so the real ratio must be measured on that device",
         "67x is an upper bound: a real deployment can only be closer than that",
         "67x holds for any edge device, because the model file is the same",
         "The ratio is meaningless because the predictions matched"], 0,
        "Two simplifications push in opposite directions.",
        "Real networks add tens to hundreds of ms to the 5.3 ms, so for the transport cost 67x is a lower bound. A Raspberry Pi or MCU will run the model slower than a Colab server CPU, which pushes the other way. A defensible report states both and re-measures on the target with a real network path.",
        diagram="""
webinar : [Colab CPU] --loopback--> [server, same box]
reality : [Pi / MCU ] --Wi-Fi/4G--TLS--internet--> [cloud]
           edge slower              cloud far slower
""",
        topic="methodology", level=3),
    out("edge_colab, edge_pi = 0.079, 2.5       # ms; Pi figure is an assumption\ncloud_local, wan_extra = 5.3, 60.0       # 4G + TLS adds ~60 ms\nreal_cloud = cloud_local + wan_extra\nprint(round(real_cloud / edge_colab), round(real_cloud / edge_pi, 1))",
        ["827 26.1", "67 2.1", "759 24.0", "827 2.1"], 0,
        "Add the network to the cloud side first, then divide.",
        "With a 60 ms 4G + TLS trip, the cloud call is 65.3 ms. Against the Colab edge figure the gap grows to ~827x; against a Pi that needs 2.5 ms per inference it is ~26x. Both are far from 67x, which is why the webinar's number is a demo, not a design input. Dropping the 5.3 ms local overhead gives the 759 / 24.0 option.",
        question="Re-estimating the edge advantage for a 4G-connected kiosk in Pune. What does this print?",
        topic="bench-metrics", level=3),
    tf("In the webinar, the edge mean (0.079 ms) is higher than the edge P95 (0.067 ms). This implies that the slowest few runs, no more than 5 of the 100, account for a large share of the total time.", True,
       "95 runs are at or below 0.067 ms. What must the rest add up to?",
       "If 95 runs are at most 0.067 ms, they sum to at most 6.38 ms, but the total is 100 x 0.079 = 7.95 ms. The 5 or fewer runs above P95 must carry the remaining 1.57 ms or more: at least 20% of all the time in at most 5% of the runs. That is what 'a few huge outliers' means in numbers.",
       topic="latency-stats", level=3),
    mcq("The webinar's comparison table lists 'Data per request: Edge 0 bytes, Cloud 5,687 B'. Which caveat belongs in the report?",
        ["5,687 B is only the JSON request body: HTTP headers, the JSON response and TCP/IP framing come on top, and the edge's '0 bytes' excludes the one-time model download and any OTA updates",
         "The 5,687 B is wrong; the real figure is 3,136 B",
         "The edge also sends 5,687 B, to a log server",
         "Bytes per request do not matter for benchmarking"], 0,
        "What else crosses the wire besides the body?",
        "Bandwidth per request = request (headers + body) + response, plus connection set-up when it is not reused. On the edge, the cost moves to model delivery: 54.65 KB once per version. For a metered 4G fleet the right comparison is bytes per day for each design.",
        topic="reports", level=3),
    fill("The webinar's JSON payload is 5,687 B, while the raw float32 image is 784 x 4 = 3,136 B. The JSON is about ____% larger (whole number).", "81",
         "(5687 / 3136 − 1) x 100.",
         "5687 / 3136 = 1.813, so JSON adds ~81% (the guide says '~80%'). Each zero pixel costs 5 characters ('0.0, ') and each non-zero one about 20 ('0.7843137383460999, '), against a fixed 4 bytes in binary. Text encodings of numbers are a hidden bandwidth and parsing cost in any REST inference API.",
         topic="bench-metrics", level=3),
    out("n, mean, p95 = 100, 0.07946, 0.06719     # webinar edge runs, ms\ntop_min = n * mean - 95 * p95              # 95 runs are at most p95\nprint(round(top_min, 3), round(top_min / 5, 3), round(100 * top_min / (n * mean)))",
        ["1.563 0.313 20", "1.227 0.245 15", "0.012 0.002 0", "7.946 1.589 100"], 0,
        "Total time minus the most the 95 fast runs can contribute.",
        "The 5 runs above P95 must add up to at least 1.563 ms, so they average at least 0.313 ms each, about 4.7x the P95 and 11x the median, and they hold at least 20% of all the measured time. (Strictly, with NumPy's linear percentile at most 5 runs lie above P95.) In practice these are OS scheduling or garbage-collection pauses, which a P99 would expose.",
        question="Lower bound on the outliers hiding in the webinar's edge timings. What does this print?",
        topic="latency-stats", level=4),
    mcq("The webinar computes throughput as 1000 / mean latency (189 inferences/s for the cloud path). If 8 clients send requests concurrently to a server that can work on several at once, what happens to that formula?",
        ["It no longer holds: with requests overlapping, throughput ≈ concurrency / latency (Little's law), so it can rise well above 189/s until a resource (CPU cores, the GIL, a lock on the interpreter) saturates, after which latency grows instead",
         "Throughput stays exactly 189/s, since it is a property of the model",
         "Throughput becomes 189 / 8",
         "Throughput becomes 1000 / P95"], 0,
        "1000 / latency assumes one request in flight.",
        "Sequential throughput is the inverse of latency only when nothing overlaps. With 8 in flight and RTT staying near 5.3 ms, throughput could approach 8 / 5.3 ms ≈ 1,500/s; in practice Python's GIL and a single shared interpreter cap it, and queues raise the P95. Load tests sweep concurrency and plot throughput and P95 together.",
        analogy="Like a web server: one user clicking repeatedly gives requests/s = 1 / response time, but a load test with 100 users measures how many the server handles in parallel before response times climb.",
        diagram="""
1 client : |req|req|req|           thru = 1 / RTT
8 clients: |req|req|req|
           |req|req|req|  ...x8    thru ~ 8 / RTT
                                   (until CPU saturates)
""",
        topic="bench-metrics", level=4),
    out("import base64, json\nimport numpy as np\nx = np.zeros(784, dtype=np.float32)\nx[:150] = np.float32(200 / 255)              # 150 ink pixels\nj = len(json.dumps({'data': x.tolist()}))\nb = len(base64.b64encode(x.tobytes()))\nu = len(base64.b64encode((x * 255).round().astype(np.uint8).tobytes()))\nprint(j, x.nbytes, b, u)",
        ["6180 3136 4184 1048", "6180 3136 3136 784", "6180 784 4184 1048", "3920 3136 4184 1048"], 0,
        "base64 turns every 3 bytes into 4 characters.",
        "The JSON list costs 6,180 B here (the webinar's real digit gave 5,687 B). base64 of the raw float32 bytes is 4 x ceil(3136 / 3) = 4,184 B, a third more than binary but a third less than JSON, and it decodes without parsing 784 numbers. Sending the original uint8 pixels gives 1,048 B, ~6x smaller than the JSON. The cheapest fix is often sending less precision, not a cleverer encoding.",
        question="Four ways to send one MNIST image. What does this print?",
        topic="bench-metrics", level=4),
    mcq("You must turn the webinar into a benchmark that a review board will accept for a Raspberry Pi 4 kiosk versus a cloud API in Mumbai. Which method is best?",
        ["Run the edge path on the Pi itself, the cloud path over the kiosk's real 4G/Wi-Fi link with TLS to the actual region, use many different test images, warm up, record each run, and report median/P95/P99, bytes per request and the quantized model's accuracy",
         "Re-run the notebook on Colab with 10,000 runs instead of 100",
         "Measure only the mean, but on the Pi",
         "Measure the server's model time only, because that is what differs between edge and cloud"], 0,
        "Target hardware, real network, real data, full distribution.",
        "Each part fixes a gap in the webinar: target device (not Colab), real network path (not loopback), varied inputs (not one image), the tail (P95/P99, not the mean) and the accuracy of the artefact being timed. More runs on the wrong machine only make a wrong number more precise.",
        topic="methodology", level=4),
    tf("In the webinar, the server's mean model time (0.13 ms) is higher than the edge mean (0.079 ms), which shows the server's CPU is slower than the edge CPU.", False,
       "Where did the server run?",
       "Both paths ran on the same Colab machine. The server's interpreter runs inside a uvicorn worker thread that competes with the client for the CPU and Python's GIL, its timer starts at set_tensor like the edge loop, and both figures are means over only 100 noisy runs. A 0.05 ms difference at this scale is noise and context, not hardware.",
       topic="reports", level=4),
    # ---- top-up Dec-2026: Lab Experiment 1 (EC-1) edge vs cloud measurements
    mcq("Lab 1's report headlines 'edge 52.8x faster than the cloud round trip'. Which calculation produces that figure?",
        ["Cloud RTT mean divided by edge mean latency (1.089 ms / ~0.021 ms, from the unrounded values); the throughputs give the same ratio, 48,489 / 919",
         "Edge mean divided by cloud mean",
         "Cloud p95 minus edge p95",
         "Edge throughput minus cloud throughput"], 0,
        "A speed-up is slow time over fast time.",
        "Speed-up = slower time / faster time, and for one-at-a-time requests the throughput ratio is the same number, since throughput = 1000 / mean. Say which statistic you divided: on p95 values (1.419 / 0.023) the ratio is about 62x, so a ratio without its statistic is half a fact.",
        topic="bench-metrics", level=1),
    fill("Lab 1's JSON request body is 5,687 B. At 30 frames per second the client must upload 5,687 x 30 / 1024 ≈ ____ KB/s (whole number).", "167",
         "Bytes per frame x frames per second, then divide by 1024.",
         "5,687 x 30 = 170,610 B/s ≈ 167 KB/s for one tiny 28x28 grey-scale stream, before HTTP headers and responses. The edge path uploads 0 B per frame. Multiply by cameras and by real image sizes and you get R3's gigabit numbers.",
         topic="bench-metrics", level=1),
    fill("Lab 1's factory story: the line makes 600 parts per minute, so each verdict must arrive within ____ ms.", "100",
         "60,000 ms in a minute.",
         "60,000 ms / 600 parts = 100 ms per part. That is the latency budget R1 asks you to test both designs against: the story's cloud took 350 ms and missed it; the camera's on-board model took 8 ms.",
         topic="sla-selection", level=1),
    tf("Lab 1's cloud path averaged 1.09 ms, far inside the factory's 100 ms budget, so the lab shows that a real cloud deployment would also keep up with the line.", False,
       "Where did Lab 1's 'cloud' server run?",
       "The lab's server ran on the same laptop (localhost): no Wi-Fi, no internet, no TLS, no queueing behind other customers. The model itself took ~0.03 ms, so almost all of a real cloud call is the trip, and the story's real cloud took 350 ms. A localhost number is a lower bound, not evidence that the cloud is fast enough.",
       topic="sla-selection", level=1),
    mcq("Lab 1's Extension B reports both 'per-request latency' and 'throughput' for 4 cameras. What is the difference?",
        ["Per-request latency is how long each camera waits for its own answer; throughput is how many answers the server completes per second in total, across all cameras",
         "They are the same number written in different units",
         "Throughput is the latency of the fastest request",
         "Latency counts failed requests; throughput does not"], 0,
        "One is per customer, one is for the whole shop.",
        "Adding cameras can raise throughput while every camera waits longer: in Lab 1, 4 cameras pushed latency from 2.36 to 7.81 ms while throughput rose only from 424 to 487 requests/s. A real-time camera cares about its own latency; the server owner cares about throughput. Report both.",
        analogy="Like a single checkout counter: a longer queue does not make the cashier serve more customers per hour, it only makes each customer wait longer.",
        topic="bench-metrics", level=1),
    tf("In Lab 1 the cloud server ran on localhost, so the 1.068 ms 'Edge advantage (RTT − local)' that the brief labels 'network overhead quantified' is time spent on the network.", False,
       "What 'network' is there between two processes on one laptop?",
       "On loopback, no packet leaves the machine. The 1.068 ms is JSON encoding and decoding, HTTP parsing, the kernel's TCP loopback path, FastAPI and pydantic validation and the thread-pool hop. A better label is 'serving and transport overhead'. On a real network, transmission and propagation come on top of all of it.",
       diagram="""
RTT 1.089 ms = model ~0.03 ms
             + JSON encode/decode, HTTP parse
             + kernel TCP loopback (no wire)
             + FastAPI/pydantic, thread-pool hop
""",
       topic="methodology", level=2),
    mcq("Lab 1's Extension E changed the cloud path in steps C0 -> C5, adding one change at a time and re-measuring after each. Why that method rather than applying all five tweaks and measuring once?",
        ["Only one-at-a-time measurement shows how much each change contributes (keep-alive saved the most, the byte formats almost nothing on localhost), and it catches a change that makes things worse or breaks the answer (each step re-checked the prediction)",
         "Because applying all changes at once is not possible in Python",
         "Because the server can only be restarted five times",
         "It gives a lower final latency than applying everything at once"], 0,
        "With one combined run, which tweak got the credit?",
        "An ablation turns 'it is 2.2x faster' into 'this change bought this much'. That tells you which tweak is worth carrying into production, and stops you from keeping a complex change that did nothing. The order of a cumulative ablation still matters, which is a separate caveat.",
        analogy="Like git bisect or a one-variable A/B test: change one thing, measure, and you know what moved the number.",
        topic="methodology", level=2),
    mcq("Lab 1's Extension E table lists the edge E0 row as mean 0.0224 ms and p95 0.0210 ms. A reviewer marks it as a typo, because 'the mean cannot be above the p95'. What is the right reply?",
        ["It is not necessarily a typo: if a handful of runs (at most 5% of the 2,000) are much slower, they can pull the mean above the p95; look at the max, the p99 or a histogram, and quote the median and p95 rather than the mean",
         "It is a typo: the mean is always between the median and the p95",
         "It is a typo: the p95 is always the largest statistic",
         "It means the timer was broken, so the run must be discarded"], 0,
        "The mean feels every slow run in full; the p95 ignores how slow the top 5% are.",
        "The p95 only says where the 95th-percentile run sits; how far above it the slowest runs go does not move it. The mean adds every run's full time. A few scheduling or page-fault spikes can therefore push the mean past the p95. Such runs are real, not errors; they belong in a p99 or a max.",
        topic="latency-stats", level=2),
    tf("The warm-up call in Lab 1's local_inference.py is needed because the TFLite interpreter JIT-compiles the model on its first invoke(), as the brief's code comment says.", False,
       "Does the TFLite interpreter compile anything at run time?",
       "The TFLite interpreter runs precompiled kernels from the FlatBuffer; it does not JIT. The first call is slower for other reasons: lazy kernel preparation and scratch buffers, cold CPU caches, page faults as the memory-mapped weights are first touched, and CPU clocks ramping up. Calling it 'JIT' is a slip, but discarding the warm-up is still right.",
       topic="methodology", level=2),
    out("base_rps, conc_rps = 424, 487       # requests/s: 1 camera vs 4 cameras (lock)\nbase_ms, conc_ms = 2.36, 7.81       # mean per-request latency\nprint(round(conc_rps / base_rps, 2), round(conc_ms / base_ms, 2), 4 * base_rps)",
        ["1.15 3.31 1696", "4.0 1.0 1696", "1.15 0.3 1696", "0.87 3.31 424"], 0,
        "Ratios: new over old.",
        "Four cameras gave 1.15x the throughput, not the 1,696 requests/s that 4 independent servers would give, and each camera waited 3.31x longer. With one locked interpreter the requests mostly queue. Edge AI's scaling argument in one line: every camera with its own model brings its own compute.",
        question="Lab 1 Extension B, fixed server. What does this print?",
        topic="bench-metrics", level=2),
    out("steps = [('C0', 1.221), ('C1 keep-alive', 0.954), ('C2 uvloop', 0.794),\n         ('C3 async+orjson', 0.624), ('C4 float32 body', 0.621), ('C5 uint8 body', 0.559)]\ngains = [(b[0], round(a[1] - b[1], 3)) for a, b in zip(steps, steps[1:])]\nprint(max(gains, key=lambda g: g[1]), round(steps[0][1] / steps[-1][1], 1))",
        ["('C1 keep-alive', 0.267) 2.2", "('C3 async+orjson', 0.17) 2.2", "('C5 uint8 body', 0.062) 2.2", "('C1 keep-alive', 0.267) 0.5"], 0,
        "Each gain is the previous step's mean minus this step's.",
        "Reusing the connection saved the most (0.267 ms), the async endpoint + orjson and the faster HTTP stack about 0.16-0.17 ms each, and the binary bodies almost nothing on localhost. Overall 1.221 -> 0.559 ms is 2.2x. Note these are gains given the earlier steps, because the ablation is cumulative.",
        question="Lab 1 Extension E: the largest single step. What does this print?",
        topic="methodology", level=2),
    mcq("In Lab 1's Extension E, more TFLite interpreter threads made the tiny MNIST model slower: 1 thread 0.0205 ms, 2 threads 0.0351 ms, 4 threads 0.1461 ms. Why?",
        ["Each op's work is only microseconds, so waking, coordinating and synchronising worker threads costs more than the work they share; for tiny models one thread is fastest",
         "The model is int8, and int8 cannot use more than one thread",
         "The laptop had only one core",
         "More threads make the interpreter load the model again on each call"], 0,
        "Compare the size of the work with the cost of splitting it.",
        "Multi-threading pays only when an op has enough work to split. A 50k-parameter CNN finishes an op before the extra threads are even busy, so 4 threads were ~7x slower. Treat num_threads as a parameter to benchmark per model and device, not a 'more is better' switch.",
        diagram="""
1 thread : [work ~20 us]
4 threads: [wake][split][w|w|w|w][sync]  ~146 us
""",
        topic="bench-metrics", level=2),
    fill("Lab 1's Extension E cut the request body from 5,687 B (JSON list of floats) to 784 B (raw uint8 pixels). That is about ____x fewer bytes (one decimal).", "7.3",
         "Old size / new size.",
         "5,687 / 784 = 7.25, about 7.3x. On localhost it saved only ~0.06 ms, because loopback moves bytes almost for free; on a metered or slow uplink, bytes are time and money, which is why the byte cuts still matter.",
         topic="bench-metrics", level=2),
    mcq("While doing Extension E, the learner first timed get_tensor() + argmax inside the edge loop and used a very short warm-up. Full INT8 then looked SLOWER than the dynamic-range model. Why did that set-up mislead?",
        ["At ~0.012 ms per inference, a few microseconds of result reading and argmax, plus first-call costs left in the timed runs, are a large share of the total; the two models were no longer being timed on the same work as Task 1",
         "argmax runs slower on int8 outputs than on float outputs by design",
         "perf_counter cannot measure intervals below 1 ms",
         "Full INT8 is always slower than dynamic range on laptops"], 0,
        "When the thing you time is tiny, everything else in the loop is big.",
        "At microsecond scale, the timed region must contain exactly what you mean to compare (here set_tensor + invoke, as in Task 1), with enough warm-up runs to clear first-call costs. Fixing both showed full INT8 at 0.0118 ms, about 1.9x faster. Catching a result that contradicts expectations, and checking the method before believing it, is the skill.",
        topic="methodology", level=3),
    out("import numpy as np\ndef timed_mean(model_ms, warmup, n=2000, extra_ms=0.0):\n    t = np.full(warmup + n, model_ms + extra_ms)\n    t[:20] += 0.5                      # the first 20 calls pay cold-start costs\n    return t[warmup:].mean()           # only the timed runs\ndyn = timed_mean(0.0208, warmup=200)\nint8_bad = timed_mean(0.0118, warmup=1, extra_ms=0.006)   # read + argmax timed too\nint8_ok = timed_mean(0.0118, warmup=200)\nprint(round(dyn, 4), round(int8_bad, 4), round(int8_ok, 4))",
        ["0.0208 0.0226 0.0118", "0.0208 0.0178 0.0118", "0.0208 0.0118 0.0118", "0.0258 0.0226 0.0168"], 0,
        "With warm-up 1, 19 of the 20 slow calls stay in the timed window.",
        "The flawed loop adds 0.006 ms of extra work and 19 x 0.5 ms of cold-start time spread over 2,000 runs (+0.00475 ms), so INT8 reads 0.0226 ms and 'loses' to 0.0208. Timing the same work with a proper warm-up gives 0.0118 ms. A simulation like this is a quick way to check whether a method error can explain a surprising result.",
        question="A simulation of the Extension E measurement mistake. What does this print?",
        topic="methodology", level=3),
    mcq("Why did 4 cameras give only 1.15x the throughput of 1 camera on Lab 1's fixed (locked) server, rather than something close to 4x?",
        ["The lock lets only one request use the interpreter at a time, and the rest of each request (JSON parsing, validation, HTTP) runs in Python threads that share one GIL; little of the work can overlap, so requests mostly queue",
         "httpx can only send one request at a time",
         "The laptop's network card limits localhost traffic to 1.15x",
         "The test image was too small to keep 4 threads busy"], 0,
        "What can actually run at the same time inside one Python server process?",
        "Throughput scales only with the parts that can run in parallel. Here the interpreter is serialised by the lock and most of the Python work by the GIL, so extra cameras mostly add queueing. More workers (processes, replicas) or more edge devices are what add capacity.",
        diagram="""
cam1: [parse][LOCK infer][reply]
cam2:   [parse] wait.....[LOCK infer][reply]
cam3:     [parse] wait..........[LOCK infer]
GIL : one thread runs Python bytecode at a time
""",
        topic="bench-metrics", level=3),
    fill("In Extension B, 4 cameras each keep one request in flight and the mean latency is 7.81 ms. Little's law (throughput = requests in flight / latency) predicts about ____ requests per second (whole number).", "512",
         "4 / 0.00781 s.",
         "4 / 0.00781 ≈ 512 requests/s, close to the measured 487 (the gap is time each camera spends between requests, outside the server). Checking measured throughput against in-flight / latency is a quick sanity test of a load-test result.",
         topic="bench-metrics", level=3),
    out("for name, b in [('JSON', 5687), ('float32', 3136), ('uint8', 784)]:\n    print(name, round(b * 8 / 2e6 * 1000, 1))   # ms to upload at 2 Mbit/s",
        ["JSON 22.7\nfloat32 12.5\nuint8 3.1", "JSON 2.8\nfloat32 1.6\nuint8 0.4", "JSON 22745.0\nfloat32 12544.0\nuint8 3136.0", "JSON 0.0\nfloat32 0.0\nuint8 0.0"], 0,
        "Bytes x 8 = bits; bits / bits-per-second = seconds.",
        "On localhost the byte cuts in Extension E saved ~0.06 ms, but on a 2 Mbit/s uplink the JSON body alone takes 22.7 ms to send against 3.1 ms for uint8, more than the whole tuned localhost round trip. Forgetting x 8 gives the 2.8 ms row. Byte savings that look like noise on loopback become the main cost on a real link.",
        question="Upload time of one request body over a 2 Mbit/s cellular uplink. What does this print?",
        topic="bench-metrics", level=3),
    out("cams, fps, kb = 500, 25, 50              # R3: 1080p cameras, 50 KB per frame\ncloud = cams * fps * kb * 1000          # bytes per second, send every frame\nedge = cams * fps * 1                   # 1-byte label per frame\nprint(cloud * 8 / 1e9, edge * 8 / 1e3, cloud // edge, round(cloud * 86400 / 1e12))",
        ["5.0 100.0 50000 54", "0.625 12.5 50000 54", "5.0 100.0 50 54", "5.0 0.1 50000 0"], 0,
        "Gbit/s for the cloud, kbit/s for the edge, then the ratio and TB per day.",
        "500 x 25 x 50 KB = 625 MB/s = 5 Gbit/s of uplink (~54 TB per day); 1-byte labels need 12.5 KB/s = 100 kbit/s, 50,000x less. Forgetting x 8 gives the 0.625 option. The report's caveat holds: real H.264 sends small inter-frames, so the cloud figure is pessimistic, but still Gbit/s.",
        question="Lab 1 R3: smart-city uplink, cloud vs edge. What does this print?",
        topic="bench-metrics", level=3),
    mcq("Lab 1 has three timers: the edge loop times set_tensor + invoke; the server's server_latency_ms times set_tensor + invoke inside /infer; the client's RTT wraps requests.post(). Which work is inside the RTT but in NEITHER of the other two timers?",
        ["Encoding the 784 floats as JSON, HTTP and TCP on both sides, pydantic validation, rebuilding the NumPy array, reading the output and argmax on the server, encoding the reply and decoding it on the client",
         "Only the invoke() call",
         "Nothing: all three timers measure the same work",
         "Only the warm-up request"], 0,
        "Draw where each pair of perf_counter calls sits.",
        "server_latency_ms starts after np.array(req.data) and stops before get_tensor/argmax, so even server-side preprocessing and post-processing fall outside it. RTT - server time is therefore everything around the model, not 'network'. Write down what each timer includes before comparing or subtracting them.",
        diagram="""
client: t0 [json][HTTP][parse][np.array]
server:        [set+invoke] <- server_ms
               [get+argmax][json][HTTP][decode] t1
edge  : [set+invoke] <- edge timer
""",
        topic="methodology", level=3),
    tf("Lab 1's Extension E shows that with enough tuning, a cloud call on localhost gets close to edge latency.", False,
       "Compare the best cloud step with the best edge step.",
       "After keep-alive, uvloop/httptools, an async endpoint, orjson and uint8 bodies, the cloud path was 0.559 ms; full-INT8 edge was 0.0118 ms, still 47x faster. The ~0.5 ms left is the fixed cost of any HTTP request (system calls, parsing, Python request handling) with zero distance. Tuning narrows the gap; only removing the trip closes it.",
       topic="reports", level=3),
    mcq("In Extension B, the lock-free server showed 519 successful requests/s with 4 cameras, against 487/s for the locked server. A teammate proposes keeping the lock-free version 'because it is faster'. What is wrong with that reading?",
        ["Throughput only counts if the answers are right: the lock-free server failed 14.5% of requests and its 'successes' cannot be shown correct, so its 519/s is not comparable; compare designs only among correct ones, then on latency and throughput",
         "Nothing: 519 is greater than 487",
         "The difference is within noise, so either is fine",
         "Locked servers are always faster, so the measurement must be wrong"], 0,
        "What does a fast wrong answer cost a defect-detection line?",
        "A benchmark compares designs that meet the correctness bar; speed of a broken design is not a result. The lock-free server is faster partly because it skips the waiting that makes it correct. Report error rate next to throughput, and treat any error rate above zero for a race condition as a fail.",
        analogy="Like a database benchmark that wins by turning off transactions: impressive numbers, corrupted data.",
        topic="reports", level=4),
    mcq("Extension E's ablation is cumulative (C1 adds keep-alive, C2 adds uvloop on top of C1, and so on), and C4 vs C5 swapped order between runs. A reviewer asks whether keep-alive is really the biggest win or only came first. What is the sound answer?",
        ["A cumulative ablation credits each change given the earlier ones, so order can shift the credit; to rank the changes, also measure each one alone against C0 (or remove each one from the full set), repeat runs, and treat differences smaller than the run-to-run spread (like C4 vs C5) as noise",
         "The order never matters, so the cumulative table is the final ranking",
         "Keep-alive came first, so by definition it is the largest",
         "Run the whole ablation once more and keep the faster table"], 0,
        "Do changes always add up independently?",
        "Changes interact: a faster HTTP parser saves less once connections are reused, for instance. Single-change and leave-one-out runs separate main effects from interactions, and repeated runs give the noise band. Here keep-alive is very likely the top win, because connection set-up is a large fixed cost, but the table alone does not prove it.",
        diagram="""
cumulative : C0 -> +A -> +A+B -> +A+B+C   (credit given order)
alone      : C0+A | C0+B | C0+C          (main effects)
leave-one  : all-A | all-B | all-C       (interactions)
""",
        topic="methodology", level=4),
    tf("Because loopback has no real network, opening a new TCP connection on localhost costs almost nothing, so Extension E's keep-alive step should not have helped much there.", False,
       "C0 -> C1 on localhost: 1.221 -> 0.954 ms.",
       "Even on loopback a new connection means socket creation, a kernel handshake, accept() and the client library's connection set-up on every call: 0.267 ms here, the biggest single saving. On a real network a new connection also costs one round trip for TCP and one or two more for TLS, each tens of ms, so keep-alive matters even more in production.",
       analogy="Like dialling a new phone call for every sentence instead of staying on the line: even a local call spends time ringing and saying hello.",
       topic="methodology", level=4),
    mcq("Extension E found 1 interpreter thread fastest for the tiny MNIST model. A team generalises this to 'always use num_threads=1' for a 30 ms MobileNet on a 4-core Raspberry Pi serving one camera. What is the better rule?",
        ["Benchmark num_threads per model and device: a larger model has enough work per op for 2-4 threads to cut latency, while a server with several concurrent requests may do better with 1 thread per request so requests use the cores in parallel",
         "Always use 1 thread, because Extension E proved it",
         "Always use as many threads as cores",
         "Thread count never matters on ARM"], 0,
        "Work per op, and how many requests compete for the cores.",
        "The thread setting trades per-request latency against throughput and depends on op size. Lab 1's model is so small that thread overhead dominates; a MobileNet's convolutions are big enough to split. Under concurrent load, intra-op threads compete with other requests for the same cores. Measure the configuration you will deploy.",
        topic="bench-metrics", level=4),
    # ---- top-up Dec-2026: M6 evaluation-metrics slides (deck pages 487-496) and the
    # "Benchmarking and Future Directions I and II" notes (notes pages 302-379)
    mcq("The Benchmarking I deck separates benchmark, profile, test and monitor. Which activity answers 'where does time, memory or energy go inside one run?'",
        ["Profiling", "Benchmarking", "Testing / validation", "Monitoring"], 0,
        "Per-operator times, flame graphs, traces.",
        "A benchmark compares systems on a fixed workload under stated rules (latency percentiles, inferences/s, J per inference); a test answers pass/fail against a requirement; monitoring watches the field. A profiler shows where the time goes, but it perturbs the run, so you profile to find and benchmark to confirm.",
        analogy="Like load-testing an API (benchmark) versus attaching a flame graph to find the slow function (profile).",
        topic="bench-tools", level=1),
    mcq("Timing MobileNetV2 inference alone, at batch 1 with a 224x224 input, is which level of benchmark in the deck?",
        ["Macro", "Micro", "End-to-end", "Field monitoring"], 0,
        "One whole model on one runtime, nothing around it.",
        "Micro times one kernel (a 3x3 conv, an INT8 matmul) to find hardware ceilings; macro times a whole model on a runtime to compare models; end-to-end times camera -> resize -> NPU -> NMS -> MQTT publish, which is what the user feels. The deck: micro to pick hardware, macro to pick the model, end-to-end to sign off the product.",
        diagram="""
micro : [3x3 conv]
macro : [MobileNetV2 inference]
e2e   : camera -> resize -> [model] -> NMS -> MQTT
        diagnostic power <-----> realism
""",
        topic="methodology", level=1),
    tf("A latency number without its 'spec card' (hardware and power mode, thermal state, runtime and version, threads, model and precision, input and batch, what was timed and which statistic) cannot be reproduced, so the deck treats it as marketing.", True,
       "Could another engineer rebuild the run?",
       "Each field moved a measured number by 25% or more in the deck's own runs: power mode changes clocks, a hot start throttles, 1 vs 2 threads gave 1.3-1.5x, static INT8 ran slower than FP32, and the first call took 2x the median. If a reader cannot rebuild the run from the card, the number is not evidence.",
       analogy="Like a bug report with no version, OS or steps to reproduce: nobody can act on it.",
       topic="reports", level=1),
    fill("Besides keyword spotting, visual wake words, image classification and anomaly detection, current MLPerf Tiny rounds add a fifth task: streaming ____ word detection. (one word)", "wake",
         "'Hey ...' on a continuous audio stream.",
         "Streaming wake word is scored on false positives and false negatives over continuous audio rather than one clip at a time. The MLPerf Tiny page mixes version labels (title v1.1, benchmarks v1.3, results v1.4), so cite the round you read.",
         topic="bench-tools", level=1),
    mcq("For an on-device LLM the deck says to report TTFT and TPOT separately. What are they?",
        ["Time to first token (set by processing the prompt, prefill) and time per output token (set by decode)",
         "Total tokens and tokens per terabyte",
         "Training time and test time",
         "Time to fetch the model and time to parse the prompt"], 0,
        "One is paid once per prompt, the other once per generated token.",
        "TTFT grows with prompt length because prefill processes every prompt token (compute-bound). TPOT is the gap between generated tokens (bandwidth-bound: every weight is read for each token). One 'tokens per second' figure hides which phase is slow; report both, with the prompt and context lengths.",
        topic="edge-genai", level=1),
    tf("Federated analytics has run in production: Google reports using it, with differential privacy, to discover new words typed on Gboard without collecting what users type.", True,
       "A statistic, not a model.",
       "Each phone sends a small noised report (a few bits to a few KB) instead of raw text or a megabyte model update, usually while idle and charging. The deck quotes ε = 0.315 for that deployment. The price: the same noise hides rare words, so heavy hitters only appear with many clients.",
       topic="collab-trends", level=1),
    fill("Patterson et al.'s '4Ms' for cutting the carbon of ML are Model, Machine, Mechanization and ____. (one word)", "Map",
         "Where on the grid the work runs.",
         "Map = the carbon intensity of where the work runs. For the edge the deck reads them as: Model = quantise, prune, distil; Machine = NPU or MCU class; Mechanization matters little on-device; Map = where the device charges and where the cloud step runs. The paper's large multipliers are estimates for data-centre training and multiply only if independent.",
         topic="green-ai", level=1),
    out("cap, i_act, i_sleep, period = 220, 5.0, 0.005, 200   # mAh, mA, mA, ms\n"
        "for active in (60, 35):        # 50 or 25 ms inference + 10 ms pre/post\n"
        "    d = active / period\n"
        "    i_avg = d * i_act + (1 - d) * i_sleep\n"
        "    print(active, round(i_avg, 2), round(cap / i_avg))",
        ["60 1.5 146\n35 0.88 250", "60 1.5 146\n35 0.75 293", "60 5.0 44\n35 5.0 44", "60 1.5 146\n35 0.88 292"], 0,
        "I_avg = duty × I_active + (1 − duty) × I_sleep.",
        "A 30% duty cycle gives 1.50 mA and 146 h; cutting inference to 25 ms gives 17.5%, 0.88 mA and 250 h: 1.71x the life, not 2x, because pre/post-processing and sleep current stay. The deck also checks a textbook example: 60 ms every 200 ms is 30% and 300 ms per second, not the 35% / 350 ms printed in its source.",
        question="The deck's duty-cycle example: 220 mAh cell, 5 mA active, 5 µA sleep, one wake every 200 ms. Average current (mA) and life (hours) before and after halving a 50 ms inference. What does this print?",
        diagram="""
mA
5 |####                ####
  |####                ####
0 |####________________####____
  0   60              200  260 ms
""",
        topic="energy-kpis", level=2),
    tf("With 100 test images and accuracy near 90%, the 95% confidence interval is about ±5.9 points, so 'INT8 keeps 89% vs FP32 90%' on that set cannot show a real difference.", True,
       "SE = sqrt(p(1 − p) / n).",
       "SE = sqrt(0.9 × 0.1 / 100) = 0.03, and 1.96 × 0.03 = 5.9 points. About 1,000 images give ±1.9 and 10,000 give ±0.6. The deck admits its own Part I runs used 540 samples (±2.5), so 0.3-point differences there were noise. Compare two models on the same samples with a paired test such as McNemar's.",
       topic="reports", level=2),
    mcq("On the deck's CPU, MobileNetV3-Small does 106 images/s at batch 1 (p50 9.4 ms) and 460 images/s at batch 16. A single camera sends one frame at a time. What does batch 16 do to that camera's latency?",
        ["Each frame now waits for its whole batch: 16 / 460 s ≈ 35 ms per batch, against 9.4 ms at batch 1",
         "It falls to 1 / 460 s ≈ 2.2 ms per frame",
         "It stays at 9.4 ms; batching only adds throughput",
         "It falls to 9.4 / 16 ms"], 0,
        "Little's law: items in flight = throughput × latency.",
        "16 = 460/s × 35 ms. Batching is a trade, not a free win: it helps a gateway serving many sensors, not one camera stream. Small models gained most from batching (4.3x here) because per-call overhead dominates; ResNet-50 gained nothing (19 -> 17 images/s).",
        analogy="Like a shuttle that waits to fill 16 seats: more passengers per hour, but the first one waits for the bus to fill.",
        topic="bench-metrics", level=2),
    tf("A closed-loop load test, which sends request k+1 only after request k finishes, under-represents stalls: during a 200 ms stall it simply issues fewer requests, so few samples record the wait.", True,
       "How many requests does a closed loop send while the system is stuck?",
       "This is coordinated omission. An open-loop test schedules arrivals independently and measures completion minus scheduled arrival, so queueing time is counted. A camera sampling every 33 ms regardless of the model is open loop; a user who taps and waits is closed loop. The arrival process belongs on the spec card.",
       analogy="Like a load tester that politely waits for each response before sending the next: it never sees the queue real users build up.",
       topic="methodology", level=2),
    fill("The deck's tail rule asks for at least 10 samples beyond a percentile: N ≥ 10 / (1 − q). For p99 that is about ____ timed calls.", "1000",
         "10 / 0.01.",
         "p99 needs ~1,000 calls, p99.9 ~10,000 and p99.99 ~100,000. With 100 calls the 95% rank interval for p99 reaches rank 100, so a 'p99' from 100 calls is the maximum in disguise. The interval also assumes independent calls; correlated calls need more.",
         topic="latency-stats", level=2),
    mcq("The deck's dominance table uses latency and file size only: MobileNetV2 FP32 9.7 ms, 13.3 MB; MobileNetV2 INT8 18.5 ms, 3.6 MB; EfficientNet-B0 FP32 17.1 ms, 20.1 MB; ResNet-50 FP32 64.0 ms, 97.3 MB. EfficientNet-B0 and ResNet-50 are dominated by MobileNetV2 FP32, yet the deck says ResNet-50 'may still be right'. Why?",
        ["Accuracy is not on the axes; dominance only holds over every metric that matters, so add accuracy (and RAM, energy) before rejecting a model",
         "ResNet-50 is larger, so it is always more accurate",
         "Dominated models should be kept as backups",
         "The INT8 model dominates every other model because it is the smallest"], 0,
        "What is missing from the table?",
        "MobileNetV2 FP32 beats B0 and ResNet-50 on latency and size, but if only ResNet-50 meets the accuracy floor, a two-axis frontier is irrelevant. The INT8 MobileNetV2 is not dominated either (smaller but slower). The deck's rule: never one number, and never a frontier that leaves out an axis you care about.",
        topic="pareto", level=2),
    mcq("Which set of question-and-plot pairings matches the deck's advice?",
        ["Latency spread -> histogram with log counts or an ECDF; is the hardware the limit? -> roofline; where does energy go? -> stacked bar by phase",
         "Latency spread -> bar of the mean; is A faster than B? -> two bars; energy -> one total in joules",
         "Latency spread -> box plot only; hardware limit -> vendor peak TOPS; time per op -> pie chart of FLOPs",
         "Every question -> one table of means"], 0,
        "Choose the plot from the question.",
        "Each wrong pairing is one of the deck's 'common mistakes': a mean bar hides spread, two bars without intervals hide noise, vendor peak plotted as achieved hides utilisation, one energy total hides the sleep floor. A box plot can also hide a long tail that a log-count histogram or ECDF shows. For 'is A faster than B?' the deck wants a dot plot of the ratio with its interval.",
        topic="reports", level=2),
    fill("A 224 x 224 x 3 INT8 camera frame takes ____ bytes, already 57% of a 256 KB MCU's SRAM before any layer runs.", "150528",
         "224 × 224 × 3.",
         "150,528 B = 147 KB. That is why TinyML vision starts at 96 × 96 or smaller (MLPerf Tiny's visual wake words uses 96 × 96): a 96 × 96 greyscale frame is 9 KB. The input buffer, the tensor arena, the stack and the application all share the same SRAM.",
         topic="tinyml", level=2),
    tf("In the deck's test, a busy process on the SAME core as the model roughly doubled median latency (10.1 -> 21.9 ms), while the same process on another core raised the tail by only about 11%.", True,
       "Who shares the core's time slices?",
       "The scheduler time-slices the shared core. On an edge box a logger, MQTT client or video encoder on the inference core behaves like this burner. Controls: pin and isolate cores (cpuset, isolcpus), set priorities, and record the load average and top processes next to every result.",
       analogy="Like a noisy-neighbour VM on a shared cloud host: your code did not change, your latency did.",
       topic="methodology", level=2),
    mcq("You compare models A and B on a Raspberry Pi with 200 timed runs each. Which ordering does the deck recommend?",
        ["Interleave them (A, B, A, B ...) with the order randomised inside each pair, so drift and heating affect both equally; then repeat whole launches",
         "All 200 A runs, then all 200 B runs, so each model's caches stay warm",
         "Run A today and B tomorrow at the same time of day",
         "Run the faster model 200 times and the other once"], 0,
        "What else changes while 200 runs of A are going on?",
        "The deck's 12 consecutive 500-run blocks in one process had medians from 9.7 to 11.5 ms (18% spread): time of run alone moves the number. Running A then B confounds the model with drift and thermal state. Pairing on the same minute, device and inputs removes that bias.",
        analogy="Like an A/B test that randomises users to variants, instead of showing variant A on Monday and B on Tuesday.",
        topic="methodology", level=2),
    fill("A typical 20 ppm crystal drifts 20 × 10⁻⁶ × 3600 s ≈ ____ ms per hour (a number), more than two frames of a 30 fps camera.", "72",
         "ppm × seconds.",
         "0.000020 × 3,600 s = 0.072 s. Multimodal fusion must align streams by timestamps taken at the sensor or driver, not by arrival order, and re-sync clocks periodically. Test it by shifting one stream by Δ ms and plotting accuracy against Δ.",
         topic="collab-trends", level=2),
    out("pi, beta = 124.0, 22.4                  # GFLOP/s, GB/s (measured on the VM)\n"
        "for name, I, got in [('conv3x3', 84, 69), ('depthwise', 2.2, 2.6), ('fc', 0.5, 4.5)]:\n"
        "    roof = min(pi, beta * I)            # attainable GFLOP/s at intensity I\n"
        "    print(name, round(roof, 1), round(100 * got / roof))\n"
        "print(round(pi / beta, 1))              # ridge point, FLOP/B",
        ["conv3x3 124.0 56\ndepthwise 49.3 5\nfc 11.2 40\n5.5",
         "conv3x3 1881.6 4\ndepthwise 49.3 5\nfc 11.2 40\n5.5",
         "conv3x3 124.0 56\ndepthwise 124.0 2\nfc 124.0 4\n5.5",
         "conv3x3 124.0 56\ndepthwise 49.3 5\nfc 11.2 40\n0.2"], 0,
        "Attainable = min(compute roof, bandwidth × intensity).",
        "Dense 3x3 convs (I ≈ 84 FLOP/B) sit right of the ridge (5.5 FLOP/B) and reach 56% of the compute roof. Depthwise convs (I ≈ 2.2) are memory-bound with a 49 GFLOP/s roof, yet reach only 5% of it: far below both roofs means overhead or poor layout, not a hardware limit, so a faster chip would not help. The FC layer reaches 40% of its bandwidth roof.",
        question="The deck's measured roofline (π = 124 GFLOP/s, β = 22.4 GB/s): roof and % reached for three operator types, then the ridge point. What does this print?",
        diagram="""
GFLOP/s      ridge 5.5 FLOP/B
124 |          _______________ compute roof
    |        /       conv3x3: 69
 49 |      /  <- roof at I = 2.2
    |    /
    |  /   depthwise 2.6, fc 4.5
    +-------------------------> FLOP/byte
""",
        topic="bench-metrics", level=3),
    out("e_inf = 0.018 * 3.3 * 0.025             # J: 18 mA at 3.3 V for 25 ms\n"
        "dv2 = 3.3 ** 2 - 1.8 ** 2               # V_max^2 - V_min^2\n"
        "c_min = 2 * e_inf / dv2                 # farads\n"
        "print(round(e_inf * 1e6), round(dv2, 2), round(c_min * 1e6),\n"
        "      round(100 * 0.5 * 100e-6 * dv2 / e_inf))",
        ["1485 7.65 388 26", "1485 2.25 1320 8", "1485 7.65 194 52", "1485 7.65 388 100"], 0,
        "E_cap = ½ C (V_max² − V_min²).",
        "E = 0.018 × 3.3 × 0.025 = 1,485 µJ; C ≥ 2E / (V_max² − V_min²) = 388 µF, so the deck picks 470 µF for margin. A 100 µF part holds only 383 µJ, 26% of one inference: without checkpoints the MCU browns out mid-network every time. Using (V_max − V_min)² instead of the difference of squares gives the 1,320 µF slip; dropping the 2 gives 194.",
        question="Battery-free TinyML: size the capacitor so one inference finishes between 3.3 V and 1.8 V without a checkpoint. Energy (µJ), V² difference, minimum C (µF) and the % of an inference a 100 µF part can power. What does this print?",
        topic="tinyml", level=3),
    out("p_c, t_loc = 2.0, 0.200          # W, s -> 0.40 J to decide locally\n"
        "p_tx, s_mbit = 1.2, 0.8          # radio W, Mbit per frame\n"
        "rtt, t_srv = 0.020, 0.010        # s\n"
        "b_energy = p_tx * s_mbit / (p_c * t_loc)      # Mbit/s\n"
        "b_time = s_mbit / (t_loc - rtt - t_srv)        # Mbit/s\n"
        "print(round(b_energy, 2), round(b_time, 2))",
        ["2.4 4.71", "4.71 2.4", "2.4 4.0", "0.42 0.21"], 0,
        "Offload saves energy when P_tx·S/B < P_c·t_loc, and time when S/B + RTT + t_srv < t_loc.",
        "Above 2.4 Mbit/s offloading costs less radio energy than the 0.40 J of local compute; only above 4.7 Mbit/s does it also finish sooner. In between it saves battery but adds latency. In a swarm B is not constant (distance, neighbours sharing the channel), so decide per call with a safe local fallback, and keep anything inside a control loop local. 4.0 ignores the RTT and server time.",
        question="A drone decides whether to offload a frame. Break-even uplink bandwidth for energy and for latency. What does this print?",
        diagram="""
Mbit/s  0 ...... 2.4 ........ 4.7 .........>
        local    | offload saves energy
        wins     |            | ... and time
""",
        topic="collab-trends", level=3),
    out("phases = {'sensor': (10, 3), 'infer': (25, 18), 'radio': (3, 45), 'sleep': (162, 0.005)}\n"
        "q = {k: t * i for k, (t, i) in phases.items()}     # mA x ms per 200 ms cycle\n"
        "tot = sum(q.values())\n"
        "print(round(tot / 200, 2), round(tot * 3.3))        # mean mA, uJ per cycle at 3.3 V\n"
        "print({k: round(100 * v / tot, 2) for k, v in q.items()})",
        ["3.08 2032\n{'sensor': 4.87, 'infer': 73.07, 'radio': 21.92, 'sleep': 0.13}",
         "3.08 2032\n{'sensor': 4.87, 'infer': 73.07, 'radio': 21.92, 'sleep': 0.04}",
         "615.81 2032\n{'sensor': 4.87, 'infer': 73.07, 'radio': 21.92, 'sleep': 0.13}",
         "3.08 2032\n{'sensor': 5.0, 'infer': 12.5, 'radio': 1.5, 'sleep': 81.0}"], 0,
        "Charge per phase = time × current; a share divides by the total charge, not the total time.",
        "615.8 mA·ms per 200 ms is 3.08 mA and 2,032 µJ per cycle, as on the slide. Inference is 73% of the charge and the 3 ms radio burst 22%, while sleep is 81% of the TIME but 0.13% of the charge (0.81 of 615.8 mA·ms). The slide prints 0.04% for sleep, which does not follow from its own numbers; either way, at this wake rate halving inference is the lever (1.58x life), not the sleep current.",
        question="The deck's simulated duty-cycled node: mean current (mA), energy per cycle (µJ) and each phase's share of the charge (%). What does this print?",
        diagram="""
mA
45 |                   #   radio 3 ms
18 |       #########       inference 25 ms
 3 | ####                  sensor 10 ms
 0 |                    ___________ sleep 162 ms
   +--------------------------------> 200 ms
""",
        topic="energy-kpis", level=3),
    tf("In a two-stage cascade with energy E = E_s + p·E_l, escalating more than p* = 1 − E_s/E_l of the inputs costs more energy than always running the large model; with E_l = 8·E_s that break-even is 87.5%.", True,
       "Every input pays E_s; the escalated fraction also pays E_l.",
       "With 2% real events and a 5% false-alarm rate, p = 0.02 × 0.95 + 0.98 × 0.05 = 0.068 and the cascade costs 1.54·E_s instead of 8·E_s (5.2x less). Using latency as the energy proxy, ResNet-18 vs MobileNetV2 (30.2 vs 9.8 ms) gives p* = 0.68. Report the first stage's recall too: a cascade can also save energy by missing events.",
       analogy="Like a cache in front of a database: worth it only while the hit rate pays for the extra lookup.",
       topic="tinyml", level=3),
    mcq("The deck's liveness analysis gives INT8 peak activations of ResNet-8 48 KB, MobileNetV2 (224 px) 2,364 KB, ResNet-50 2,374 KB and EfficientNet-B0 3,553 KB, and says 'all are 4 to 14x over a 520 KB part'. What is right?",
        ["Against 520 KB the three large models are about 4.5-6.8x over; 14x is EfficientNet-B0 against a 256 KB part. Either way none fits, and MobileNetV2 with 3.5 M parameters needs about as much SRAM as the 25.6 M-parameter ResNet-50",
         "ResNet-8 fails too, since 48 KB is 4x over 520 KB",
         "MobileNetV2 fits after INT8 because it has only 3.5 M parameters",
         "The ratios are right: 3,553 / 520 = 14"], 0,
        "Divide 3,553 by 520, then by 256.",
        "3,553 / 520 = 6.8 and 3,553 / 256 = 13.9: two SRAM sizes were mixed. The lesson the slide draws is right: parameter count and file size say nothing about peak activation memory, which depends on resolution and layer widths. Patch-based inference (MCUNetV2) attacks that peak; and a liveness analysis is only a lower bound (no scratch buffers or fragmentation).",
        diagram="""
peak act. (KB)       vs 520 KB   vs 256 KB
ResNet-8        48   fits        fits
MobileNetV2   2364   4.5x        9.2x
ResNet-50     2374   4.6x        9.3x
EffNet-B0     3553   6.8x       13.9x
""",
        topic="tinyml", level=3),
    mcq("The deck's tail table (p50 / p95, ms): ShuffleNetV2 1.0 11.1 / 17.6; MobileNetV3-Large 11.9 / 18.8; MobileNetV2 13.3 / 18.4. The slide illustrates 'a model with a better median can have a worse tail' with ShuffleNetV2 1.0 vs MobileNetV2. Which pair actually shows it?",
        ["MobileNetV3-Large vs MobileNetV2: better median (11.9 vs 13.3 ms) but worse p95 (18.8 vs 18.4 ms); ShuffleNetV2 1.0 beats MobileNetV2 on both",
         "ShuffleNetV2 1.0 vs MobileNetV2, as the slide says",
         "ShuffleNetV2 1.0 vs MobileNetV3-Large",
         "None: a better median always means a better tail"], 0,
        "Compare both columns for each pair.",
        "ShuffleNetV2 1.0 has the lower median AND the lower p95, so it simply dominates MobileNetV2 on latency. MobileNetV3-Large's p95/p50 is 1.58 against 1.38, which flips the order in the tail. The principle stands (the ratio ranged 1.11-1.59 across 12 models on the shared VM), but with 40 runs per model and ~15% noise, a 0.4 ms p95 gap is itself inside the noise.",
        topic="latency-stats", level=3),
    mcq("Requirement: p50 ≤ 15 ms at batch 1, INT8 flash ≤ 6 MB, maximise ImageNet top-1. Candidates (p50 ms, INT8 MB, top-1 %): ShuffleNetV2 0.5 (6.8, 1.4, 60.6), MobileNetV3-Small (9.4, 2.5, 67.7), ShuffleNetV2 1.0 (11.1, 2.3, 69.4), MobileNetV3-Large (11.9, 5.5, 74.0), EfficientNet-B0 (16.8, 5.3, 77.7), all measured on a shared CPU with ~15% run-to-run noise. What is the defensible decision?",
        ["Select MobileNetV3-Large for now, but re-measure EfficientNet-B0 on the target: it misses by 1.8 ms (12%), inside the noise, and is 3.7 points more accurate",
         "EfficientNet-B0, because it has the highest accuracy",
         "ShuffleNetV2 0.5, because it has the most headroom",
         "Reject EfficientNet-B0 for good: 16.8 > 15 is final"], 0,
        "Is a miss smaller than the noise floor a measured failure?",
        "Constraint first: filter by the hard limits, then maximise accuracy, which gives MobileNetV3-Large. But these are FP32 eager numbers on a shared VM, not the device, and B0's miss is within the noise. The deck: B0 'misses by 1.8 ms -- inside our 15% noise, so re-measure on target before rejecting it'; for a real decision add p95, RAM and energy columns.",
        topic="sla-selection", level=3),
    mcq("trtexec on a Jetson reports an enqueue time larger than the GPU compute time, and a throughput well below 1 / GPU compute time. What does that indicate?",
        ["The host is the bottleneck: the CPU cannot launch work fast enough, so the GPU idles between inferences (try CUDA graphs, fewer small kernels or larger batches)",
         "The GPU is saturated and needs a faster GPU",
         "Host-device copies are free, so the numbers are invalid",
         "The model is memory-bound on the GPU"], 0,
        "If launching takes longer than computing, what waits for what?",
        "trtexec splits host latency into H2D copy, GPU compute and D2H copy, and reports enqueue time separately. When enqueue exceeds compute, a faster GPU will not help. --useCudaGraph captures the launches once, --noDataTransfers isolates compute and --dumpProfile gives per-layer times. trtexec does not print percentiles, so compute them from repeated runs.",
        topic="bench-tools", level=3),
    fill("Systems A and B run three workloads: A = 10, 20, 100 ms; B = 20, 10, 60 ms. The geometric mean of the B/A ratios (2, 0.5, 0.6) is ____ (two decimals).", "0.84",
         "(2 × 0.5 × 0.6)^(1/3).",
         "0.6^(1/3) = 0.84, so B is about 16% faster overall, and the A/B mean is 1.19 = 1 / 0.84. Arithmetic means of the ratios give 1.03 (B/A) and 1.39 (A/B): each system looks slower than the other depending on the reference. Suites that publish one composite use the geometric mean; MLPerf publishes per-benchmark results instead. Always show the per-workload table.",
         topic="reports", level=3),
    out("def speedup(a, g, c):           # acceptance rate, draft length, draft/target cost\n"
        "    tokens = (1 - a ** (g + 1)) / (1 - a)      # expected tokens per target pass\n"
        "    return round(tokens / (g * c + 1), 2)\n"
        "print(speedup(0.8, 6, 0.1), speedup(0.8, 12, 0.1),\n"
        "      max(speedup(0.5, g, 0.1) for g in range(1, 11)))",
        ["2.47 2.15 1.46", "3.95 4.73 2.0", "2.47 2.47 1.46", "2.47 2.15 2.0"], 0,
        "More draft tokens raise the expected accepted tokens, but each one costs c.",
        "At α = 0.8 a 6-token draft yields 3.95 tokens per target pass and a 2.47x speed-up, but a 12-token draft drops to 2.15x: the extra drafts are rarely accepted and still cost 0.1 each. At α = 0.5 no draft length beats 1.46x. The output distribution is unchanged, so the gain is pure speed, and it depends on how well the draft matches the target on your prompts: measure α.",
        question="Speculative decoding: speed-up = expected tokens per target pass / (γ·c + 1), with draft/target cost c = 0.1. What does this print?",
        topic="edge-genai", level=4),
    out("ps, k, W = 0.8, 1.0, 1.0            # static W, W per GHz^3, Gcycles of work\n"
        "E = lambda f: (ps + k * f ** 3) * W / f     # joules at clock f (GHz)\n"
        "f_star = (ps / (2 * k)) ** (1 / 3)\n"
        "print(round(f_star, 2), round(E(f_star), 2), round(E(0.3), 2), round(E(2.0), 2))",
        ["0.74 1.63 2.76 4.4", "0.3 2.76 2.76 4.4", "0.74 1.2 0.83 8.8", "2.0 4.4 2.76 4.4"], 0,
        "E(f) = P_s·W/f + k·f²·W: static energy grows as you slow down, dynamic energy as you speed up.",
        "Slowing to 0.3 GHz cuts dynamic power but stretches the job to 3.3 s, and leakage over that time costs 2.76 J, more than at f* (1.63 J); racing at 2 GHz costs 4.4 J. The '1.2 / 0.83 / 8.8' option prints power (W), not energy. With high static power f* rises (1.0 GHz at P_s = 2 W), favouring race-to-idle. Real parts have discrete steps, voltage floors and deadlines: measure the curve.",
        question="The deck's DVFS model, P(f) = P_s + k·f³, for a 1 Gcycle job: optimal clock and energy at f*, 0.3 GHz and 2.0 GHz. What does this print?",
        diagram="""
J
4.4 |                          * 2.0 GHz
2.8 |  * 0.3 GHz
1.6 |          * f* = 0.74 GHz
    +-----------------------------> clock
""",
        topic="green-ai", level=4),
    mcq("The deck counts bytes for a 1.9 K-parameter CNN on 1,400 digit images, cut after the first pool (128 values per sample): over 30 rounds FedAvg moves 0.91 MB with 2 clients and 22.8 MB with 50, while split learning moves ~43 MB at any client count. When does split learning send fewer bytes than federated learning?",
        ["When p·q < N·|W| (samples × cut values < clients × model size): big models, many clients, little data per client; here that needs about 95 clients, because the model is tiny and the data volume is fixed",
         "Always, because split learning never sends model weights",
         "Never, because activations are always bigger than weights",
         "When each client holds more data"], 0,
        "One protocol's traffic scales with the data, the other's with the clients.",
        "Split learning sends 2·p·q values per epoch (activations up, gradients down) plus the small client half; FedAvg sends 2·N·|W| per round. 1,400 × 128 / 1,898 ≈ 94.4, so N ≥ 95 here (the slide rounds to '≈ 94'). For CNNs an early cut can even be larger than the input (ResNet-8 sends 16,384 values per 3,072-value image), so compression at the cut is usually needed.",
        topic="collab-trends", level=4),
    mcq("The deck's hypothetical edge device (5 W active, 60 kg CO2e embodied, fixed life) has embodied carbon at 44% of its per-inference footprint on a 429 g/kWh grid and 94% on a 20 g/kWh hydro grid. On the hydro grid, which lever cuts carbon per inference the most?",
        ["Keep each device in service longer and raise its utilisation (more inferences over its life), since embodied carbon is spread over the work done",
         "Switch to a lower-power chip",
         "Shift inference to midday solar hours",
         "Report operational carbon only, since embodied carbon is fixed"], 0,
        "SCI = ((E × I) + M) / R. Which term is large on a clean grid?",
        "On a clean grid E × I is tiny, so the embodied share M dominates, and only spreading it over more work R (higher utilisation, longer life) or a lower-M device moves it; in the deck's model, 30 vs 1 inference/s cut SCI 30x on both grids. Time shifting helps only where grid intensity varies, and leaving M out is the 'boundary game' the deck warns about.",
        topic="green-ai", level=4),
    mcq("6,000 consecutive latency samples have lag-1 autocorrelation 0.63 (0.24 at lag 10, about 0 at lag 50). A teammate computes a 95% CI for p95 with an ordinary i.i.d. bootstrap. What is wrong, and what is the fix?",
        ["Slow calls come in bursts, so samples are not independent: n_eff ≈ n(1 − r)/(1 + r) ≈ 0.23n ≈ 1,400, and the i.i.d. interval is too narrow; use a block bootstrap with blocks longer than the correlation length (~10-20 calls) or replicate whole launches",
         "Nothing: 6,000 samples is plenty for any statistic",
         "Keep every other sample to remove the correlation",
         "Report the mean instead, since correlation does not affect it"], 0,
        "Is a burst of ten slow calls ten pieces of evidence, or one?",
        "DVFS, the scheduler, cache state or a competing process make a slow call likely to be followed by another, so a burst is one event. The deck measured i.i.d. statistics understating uncertainty 2-5x, and six fresh launches still differed by 6.9% (p50), 10.7% (p95) and 12% (p99): that spread is the noise floor a CI gate should use. Lag 2 is still 0.52, so thinning by two does not help.",
        analogy="Like counting the error log lines of one outage as hundreds of independent incidents.",
        topic="latency-stats", level=4),
    mcq("The deck's open-loop test of one model (closed-loop p99 15-17 ms): with Poisson arrivals, p99 was 41 ms at utilisation ρ = 0.35, 94 ms at 0.62, 147 ms at 0.87 and 288 ms at 0.95; with fixed-interval arrivals at ρ = 0.59 the p99 stayed at 16.1 ms. What should the capacity plan for an edge gateway say?",
        ["Run below about ρ = 0.6 to keep p99 within ~6x the service time, state the arrival process (Poisson or periodic) on the spec card, and predict the knee with M/G/1 before the load test",
         "Run up to ρ = 0.95, because the hardware is not saturated yet",
         "The arrival pattern does not matter, only utilisation",
         "Use the closed-loop p99 of 16 ms as the SLA figure at any load"], 0,
        "Same model, same utilisation band, very different tails. What changed?",
        "Queueing multiplies the tail long before the device is 'full': p99 rose 2.5x at 35% load and 5.8x at 62%. The M/G/1 (Pollaczek-Khinchine) formula predicted the measured mean within ~12% (20.1 vs 22.2 ms at 0.62) but says nothing directly about p99, which was 3-6x the mean. Periodic sensors queue far less than random client traffic, so the arrival process is part of the benchmark.",
        diagram="""
p99 ms
288 |                          *
147 |                   *
 94 |           *
 41 |    *
 16 |_______________________ closed loop / periodic
    +-0.35---0.62----0.87--0.95--> utilisation
""",
        topic="latency-stats", level=4),
    mcq("A node wakes once every 10 minutes for a 50 ms inference at 18 mA and sleeps at 5 µA in between. You log it with a meter on a 50 mA full-scale range at 12-bit resolution. Why is the battery-life estimate badly wrong?",
        ["The LSB is 50 mA / 4096 ≈ 12.2 µA, so the 5 µA sleep current reads as 0; sleep is about 77% of this node's charge, so energy is underestimated by ~77% (use a dual-range or auto-ranging meter)",
         "12 bits clip the 18 mA inference peak",
         "The inference is too short for any meter, so the error is in the inference energy",
         "Nothing: sleep current is negligible for every duty-cycled node"], 0,
        "Compute the meter's smallest step, then the sleep charge over 10 minutes.",
        "Per 10 minutes: active 18 mA × 0.05 s = 0.9 mA·s; sleep 5 µA × 600 s = 3.0 mA·s, 77% of the total. Too small a range clips peaks (a 5 mA range cut the 18 and 45 mA phases: −72%); too large a range quantises the sleep floor away. Which term dominates depends on the duty cycle: at one wake every 200 ms sleep was negligible. Also sample at least 10x faster than the shortest event (≥ 3 kHz for a 3 ms radio burst).",
        topic="energy-kpis", level=4),
]
