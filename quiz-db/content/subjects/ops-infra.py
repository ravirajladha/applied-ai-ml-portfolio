from helpers import mcq, tf, out, fill, lesson

SUBJECT = "ops-infra"

TOPICS = [
    ("compute", "CPU, GPU and memory for training and inference"),
    ("storage", "Storage: object, block, file, warehouse and lake"),
    ("vm-container-serverless", "VMs, containers and serverless"),
    ("kubernetes", "Kubernetes essentials"),
    ("autoscaling", "Autoscaling, batch queues and spot machines"),
    ("platforms", "Managed ML platforms vs building your own"),
    ("edge", "Edge, mobile and browser deployment"),
    ("cost", "Cost and capacity planning"),
    ("security", "Platform security basics"),
]

LESSONS = {
    "compute": lesson(
        "Training and running a model both come down to three resources: CPU, GPU and memory. "
        "Knowing what each one does tells you which machine to ask for and why a job crashes.",
        ["A CPU has a few powerful cores and is good at varied, step-by-step work. A GPU has thousands of simple cores and is good at doing the same maths on many numbers at once.",
         "Neural networks are mostly matrix multiplications, which split into many identical small sums, so a GPU runs them far faster than a CPU.",
         "VRAM is the GPU's own memory. The weights and the data being processed must fit in it, so VRAM, not speed, usually decides what you can run.",
         "Memory for the weights = parameters x bytes per weight. A float32 number takes 4 bytes and a float16 number takes 2.",
         "Training needs much more memory than inference: backpropagation needs each layer's results again on the way back, and every weight also gets a gradient. That extra grows with batch size."],
        example="""
import numpy as np
params = 25_000_000
print(params * 4 / 1e6)         # 100.0 MB as float32
print(params * 2 / 1e6)         # 50.0 MB as float16
x = np.zeros((32, 3, 224, 224), dtype=np.float32)
print(round(x.nbytes / 1e6, 1)) # 19.3 MB for one batch
""",
        trap="Treating \"out of memory\" as a speed problem. A faster GPU with the same VRAM fails the same way. "
             "Lower the batch size, use fewer bytes per number, or get a GPU with more VRAM."),
    "storage": lesson(
        "Datasets, checkpoints and model files all have to live somewhere. The common kinds of storage "
        "behave very differently, and the wrong choice makes training slow or costly.",
        ["Object storage keeps whole files (objects) under a key in a bucket, reached over HTTP. It is cheap, grows without planning, and is the usual home for datasets and model files.",
         "Block storage is a virtual disk attached to a machine. It is fast for small random reads and writes, so it suits databases and a machine's own working disk.",
         "File storage is a shared folder on the network that many machines can mount at once, with ordinary paths and directories.",
         "A data warehouse holds cleaned tables for SQL analysis. A data lake keeps raw files of any kind on object storage and applies structure only when they are read.",
         "An object cannot be edited in place: changing one byte means uploading the whole object again. So save each checkpoint as a new object."],
        example="""
kind       looks like             good for
object     bucket + key (HTTP)    datasets, models, backups
block      a disk on one machine  databases, scratch space
file       shared mounted folder  many machines, one tree
warehouse  SQL tables             reports, clean features
lake       raw files in buckets   keep all, shape it later
""",
        lang="text",
        trap="Training straight from millions of tiny objects. Every read is a separate network request, so the GPU "
             "sits waiting for data. Pack samples into larger shard files, or copy them to a local disk first."),
    "vm-container-serverless": lesson(
        "There are three common ways to rent compute: a whole virtual machine, a container, or a function "
        "that runs only when called. They differ in isolation, start-up time and how much you manage.",
        ["A virtual machine (VM) is a full computer simulated in software, with its own operating system kernel. It isolates strongly and takes from tens of seconds to minutes to boot.",
         "A container is an isolated process that shares the host's kernel and brings only its own files and libraries, built for one processor type. It usually starts in a second or two, far faster than a VM.",
         "Serverless, or functions as a service (FaaS), runs your function on demand. The provider manages servers and scaling, and you pay per call, with no charge while idle.",
         "The more the provider manages, the less you control: serverless platforms usually cap run time, memory and package size, and often offer no GPU.",
         "Serverless suits small, stateless work that arrives in bursts. Long training jobs and large GPU models suit VMs or containers on machines you choose."],
        example="""
              VM         container     serverless
you manage    OS + app   image + app   one function
own kernel    yes        no (shared)   hidden from you
start-up      ~1 minute  ~1 second     ms, or a cold start
idle cost     full       full          zero
run-time cap  none       none          minutes
""",
        lang="text",
        trap="\"A container is a small VM.\" It has no kernel of its own: it is a process on the host's kernel. "
             "That is why it starts fast, and also why its isolation is weaker than a VM's."),
    "kubernetes": lesson(
        "Kubernetes runs containers across a group of machines and keeps them running. "
        "A handful of its objects cover most of what an ML engineer touches.",
        ["A pod is the smallest unit Kubernetes runs: one or more containers that share a network address and are placed together on one machine, called a node.",
         "A Deployment states how many copies (replicas) of a pod should exist. Kubernetes replaces pods that die, so you declare the wanted state instead of starting pods by hand.",
         "A Service gives a set of pods one stable name and address and spreads traffic across them, because single pods come and go with new addresses.",
         "A resource request is what the scheduler reserves for a container when it picks a node. A limit is the most the container may use.",
         "Over its memory limit a container is killed (OOMKilled) and restarted. Over its CPU limit it is only slowed down (throttled)."],
        example="""
resources:
  requests:
    cpu: "500m"      # half a core, used for scheduling
    memory: "2Gi"
  limits:
    cpu: "1"         # above this: throttled
    memory: "4Gi"    # above this: OOMKilled
""",
        lang="text",
        trap="Expecting a slow service when memory runs out. Memory cannot be throttled, so the container is killed "
             "and restarted, often in a loop. Look at the pod's last state for the reason OOMKilled."),
    "autoscaling": lesson(
        "Load changes through the day and GPU machines are expensive. Autoscaling, job queues and cheap "
        "interruptible machines let you pay for what you use, if the work can survive being stopped.",
        ["Horizontal scaling adds more copies of a machine or pod. Vertical scaling makes one machine bigger. Horizontal has no hard ceiling but needs work that can be split.",
         "Training and batch jobs go into a queue: a job waits until a GPU is free instead of failing, and a scheduler decides which job runs next.",
         "A spot (or preemptible) machine is spare capacity sold at a large discount. The provider can take it back at short notice.",
         "A checkpoint is a saved copy of the training state: weights, optimiser state and step number. After an interruption the job resumes from the last checkpoint.",
         "Checkpoints must go to storage that outlives the machine, such as object storage. The local disk of a reclaimed machine is gone."],
        example="""
total_steps, ckpt_every = 10_000, 500
killed_at = 7_340               # spot machine taken away
resume = killed_at // ckpt_every * ckpt_every
print(resume)                   # 7000
print(killed_at - resume)       # 340 steps lost
print(total_steps - resume)     # 3000 steps still to run
""",
        trap="Running a 20-hour job on a spot machine with no checkpoints. One interruption at hour 19 throws away "
             "19 hours. With a checkpoint every 30 minutes, the most you can lose is 30 minutes."),
    "platforms": lesson(
        "You can call a ready-made ML service, use a managed platform, or build on raw machines. "
        "The choice trades money and control against the engineering time you have.",
        ["ML as a service means calling someone else's trained model through an API, such as speech to text or an LLM. There is nothing to train or host, and you pay per call.",
         "A managed ML platform runs your own training and serving code on machines the provider operates: you bring the model, it handles servers, scaling and patching.",
         "Building your own on raw VMs or Kubernetes gives the most control and the lowest price per unit of compute, but your team now carries the operations work.",
         "Managed options cost more per unit and less in people. They tend to win for small teams and low or uncertain volume; self-hosting tends to win at steady high volume.",
         "Lock-in is the cost of leaving a provider. Keep it low with portable pieces: containers, open model formats and data kept in storage you control."],
        example="""
api_per_1k = 40             # Rs per 1,000 predictions
gpu_month = 60_000          # Rs, own GPU server
people_month = 40_000       # Rs, share of an engineer
fixed = gpu_month + people_month
print(fixed // api_per_1k * 1000)   # 2500000 a month
# Below 2.5 million predictions a month, the API is
# cheaper; above it, the own server starts to win.
""",
        trap="Comparing only the hardware price. A self-hosted GPU looks cheaper per hour, but someone must patch it, "
             "watch it and be on call for it. Count people's time and idle hours before deciding."),
    "edge": lesson(
        "A model does not have to run in a data centre. It can run on a phone, in a browser or on a small "
        "device next to the user, and that changes what the model is allowed to be.",
        ["Edge deployment means running the model on or near the user's device instead of on a cloud server.",
         "The reasons are: no network round trip (low latency), it works offline, the data can stay on the device (privacy), and there is no server bill per prediction.",
         "The limits are small memory, slow chips, battery and download size. So models are shrunk: quantisation stores fewer bits per weight, pruning removes weights, distillation trains a small model to copy a big one.",
         "In a browser the model file is downloaded and runs inside the page, using WebAssembly or WebGPU, so the user's own hardware does the work.",
         "Updates are harder: each device keeps the version it downloaded, so several versions are in use at once, and anyone holding the device can copy the weights."],
        example="""
params = 5_000_000
print(params * 4 / 1e6)     # 20.0 MB as float32
print(params * 1 / 1e6)     # 5.0 MB as int8
budget_mb = 10              # what the app may download
print(params * 1 / 1e6 <= budget_mb)    # True
""",
        trap="Assuming an on-device model is as easy to fix as a server one. A server is redeployed in minutes; "
             "phones update when their owners choose, so a bad model can stay in use for months."),
    "cost": lesson(
        "Most infrastructure decisions end in one question: what will it cost? A few lines of arithmetic "
        "answer it well enough to compare options before any money is spent.",
        ["A GPU-hour is one GPU used for one hour. Training cost = number of GPUs x hours x price per GPU-hour.",
         "Cost per prediction = machine cost per hour / predictions served per hour. It is usually quoted per 1,000 predictions.",
         "Utilisation is the share of paid time spent on useful work. An idle machine is still billed, so real cost per prediction = cost at full load / utilisation.",
         "Machines needed = load / capacity of one machine, rounded up, with some spare for peaks and failures.",
         "Twice the GPUs rarely means half the time, so measure the speed-up before paying for more."],
        example="""
import math
gpu_hour = 90                # Rs per GPU-hour
print(4 * 12 * gpu_hour)     # 4320 Rs: 4 GPUs for 12 h
full = 36_000                # predictions/hour, full load
print(gpu_hour * 1000 / full)          # 2.5 Rs per 1,000
print(gpu_hour * 1000 / (full * 0.4))  # 6.25 at 40% use
print(math.ceil(100_000 / full))       # 3 machines
""",
        trap="Costing a service as if it were always at full load. A GPU that is busy 30% of the time makes each "
             "prediction cost more than three times the full-load figure. Divide by utilisation."),
    "security": lesson(
        "ML systems hold valuable things: data, model weights and cloud keys that can spend money. "
        "A few habits at the platform level stop most leaks.",
        ["A secret is any value that grants access: an API key, a database password, a token. Keep secrets out of code, notebooks and container images, and supply them when the job runs.",
         "Least privilege means each person or job gets only the permissions it needs. A training job that reads one bucket should not be able to delete it or read the others.",
         "Give a workload a role, an identity that hands out short-lived credentials, instead of a long-lived key copied onto the machine.",
         "A network boundary limits who can reach a machine: training nodes and databases sit in a private network, and only the public API faces the internet.",
         "A leaked key must be revoked and replaced (rotated). Deleting it from the newest commit is not enough, because the history and every copy still hold it."],
        example="""
internet
   |
[ load balancer ]        public: HTTPS only
   |
[ model API ]            private network
   |          \\
[ database ]  [ bucket ]   reachable only from inside
""",
        lang="text",
        trap="Pasting a cloud key into a notebook \"just for now\". Notebooks get shared, committed and exported with "
             "their outputs, and automated scanners search public repositories for keys."),
}

QUESTIONS = [
    # ---------------- compute ----------------
    mcq("Training a neural network is mostly the same simple maths repeated on millions of numbers. Why does a GPU (graphics processing unit) do this faster than a CPU?",
        ["A GPU has thousands of simple cores that do the same operation on many numbers at once",
         "A GPU has a much higher clock speed, so each single operation finishes sooner than on a CPU core",
         "A GPU stores the dataset permanently, so nothing has to be read from disk",
         "A GPU runs Python code directly without an interpreter"], 0,
        "Think many workers doing one easy task, not one very fast worker.",
        "A CPU has a few strong cores for varied work. A GPU has thousands of simple ones, which suits matrix maths where the same sum is done on many numbers in parallel.",
        analogy="A CPU is a few expert chefs who can cook anything. A GPU is a thousand helpers who can each only chop onions, which is perfect when the order is one tonne of chopped onions.",
        topic="compute", level=1),
    fill("Fill in the blank (4 letters): the memory built into a GPU, which must hold the model's weights and the batch being processed, is called ____.",
         "VRAM",
         "It is the GPU's counterpart of the computer's RAM, with one letter in front.",
         "VRAM is the GPU's own memory, separate from the computer's main RAM. If the weights plus the working data do not fit in it, the job fails with an out-of-memory error.",
         analogy="VRAM is the size of the workbench; the GPU's speed is how fast the worker's hands move. A job that does not fit on the bench cannot start, however fast the hands.",
         topic="compute", level=1),
    out("params = 10_000_000        # weights in the model\nbytes_each = 4             # one float32 number\nprint(params * bytes_each // 1_000_000, \"MB\")",
        ["40 MB", "10 MB", "80 MB", "4 MB"], 0,
        "Memory for the weights = number of weights x bytes per weight.",
        "10 million weights x 4 bytes = 40 million bytes = 40 MB. This one multiplication is the first check of whether a model fits on a machine.",
        topic="compute", level=1),
    tf("If a model fits in GPU memory for inference (making predictions), it will also fit for training at the same batch size.", False,
       "What does training have to remember that inference can throw away?",
       "Training keeps each layer's outputs for backpropagation, plus a gradient for every weight and the optimiser's state. It can need several times the memory of inference.",
       topic="compute", level=1),
    out("import numpy as np\na = np.zeros((1000, 1000), dtype=np.float32)\nb = np.zeros((1000, 1000), dtype=np.float64)\nprint(a.nbytes // 10**6, b.nbytes // 10**6)",
        ["4 8", "1 1", "32 64", "8 16"], 0,
        "The number after 'float' is bits. Eight bits make a byte.",
        "One million numbers at 4 bytes each (float32) is 4 MB; at 8 bytes each (float64) it is 8 MB. Choosing float32 over float64 halves the memory of every array.",
        topic="compute", level=2),
    mcq("A training script stops with 'CUDA out of memory' at batch size 64. The model and the code are otherwise correct. What is the usual first thing to try?",
        ["Lower the batch size, for example to 32",
         "Lower the learning rate, for example by half",
         "Add more CPU cores to the machine",
         "Train for fewer epochs"], 0,
        "Which setting decides how many samples are held in GPU memory at one time?",
        "Activation memory grows with the number of samples processed together, so a smaller batch needs less VRAM. Learning rate, epochs and CPU cores do not change how much the GPU must hold at once.",
        topic="compute", level=2),
    mcq("Why does training a network need much more GPU memory than running the same network for predictions?",
        ["Training keeps every layer's outputs for the backward pass, plus gradients and optimiser state",
         "Training loads the whole dataset into GPU memory before the first step, and inference loads none of it",
         "Training uses larger weights than inference does",
         "Inference compresses the weights automatically while it runs, and training is not allowed to"], 0,
        "Backpropagation walks back through the layers. What must still be there when it does?",
        "The backward pass needs the outputs (activations) of each layer, so they are kept until then. Add one gradient per weight and the optimiser's own numbers. Inference can drop each layer's output as soon as the next layer has used it.",
        diagram="""
inference:  x -> [L1] -> [L2] -> [L3] -> y
            (each output is dropped once used)

training:   x -> [L1] -> [L2] -> [L3] -> loss
                  a1      a2      a3   <- all kept
            grads <------ backward pass -----
""",
        topic="compute", level=2),
    out("vram_gb, fixed_gb = 16, 3      # fixed: weights, optimiser\nper_sample_gb = 0.25           # activations for one sample\nroom = vram_gb - fixed_gb\nprint(int(room / per_sample_gb))",
        ["52", "64", "13", "48"], 0,
        "Take off the part that does not depend on batch size first.",
        "16 - 3 = 13 GB is left for activations, and 13 / 0.25 = 52 samples. Dividing all 16 GB by 0.25 (64) forgets that the weights and optimiser state take their share whatever the batch size.",
        question="A rough plan for the largest batch size that fits on a 16 GB GPU. What does this print?",
        diagram="""
|<------------------ 16 GB of VRAM ------------------>|
[ fixed: 3 GB |   room for activations (per sample)   ]
""",
        topic="compute", level=3),
    mcq("During training, the GPU shows about 30% utilisation while every CPU core is at 100%. What is the most likely cause, and the fix?",
        ["The CPU cannot load and prepare batches fast enough, so the GPU waits: speed up the input pipeline",
         "The GPU is too slow for this model, so the CPU cores have to take over part of its work: rent a faster GPU",
         "The batch size is too large for the GPU, so it keeps pausing: halve it",
         "The learning rate is too low, so each step does little work: raise it"], 0,
        "Which side is busy and which side is waiting?",
        "A busy CPU and an idle GPU mean the GPU is starved of data. Use more data-loader workers, do heavy preprocessing ahead of time, or store data in a faster format. A faster GPU would only wait more.",
        diagram="""
disk -> [ CPU: decode, augment ] -> [ GPU: train step ]
              100% busy                 30% busy
                  ^                        ^
              bottleneck             waits for batches
""",
        topic="compute", level=3),
    mcq("A model trains well with batch size 32, but only 8 samples fit in VRAM. Which change gives updates based on 32 samples while keeping peak memory at the 8-sample level?",
        ["Add up the gradients of 4 batches of 8, then take one optimiser step",
         "Run 4 optimiser steps on each batch of 8, so every batch counts four times",
         "Multiply the learning rate by 4 and keep stepping on batches of 8",
         "Put all 32 samples on the GPU, but stored as float64 so they pack tighter"], 0,
        "Memory depends on how many samples are on the GPU together, not on how many feed one update.",
        "This is gradient accumulation. Only 8 samples are on the GPU at any moment, and their gradients are summed over 4 batches before the weights change. It costs time, not memory. A higher learning rate does not make a noisy 8-sample gradient equal to a 32-sample one.",
        topic="compute", level=3),
    out("params = 1_000_000_000\ngb = params * 4 / 1e9      # float32 weights\n# weights + gradients + Adam's two running averages\ncopies = 1 + 1 + 2\nprint(gb, gb * copies)",
        ["4.0 16.0", "4.0 8.0", "1.0 4.0", "4.0 12.0"], 0,
        "The Adam optimiser stores two extra numbers for every weight.",
        "The weights alone are 4 GB. Full fine-tuning with Adam also holds a gradient and two running averages per weight: about 4 x 4 = 16 GB before a single activation is stored. That is why a model that runs on a 12 GB GPU may not be trainable on it.",
        question="A 1-billion-parameter model is fine-tuned in float32 with the Adam optimiser. What does this estimate print (GB for weights, then GB before any activations)?",
        topic="compute", level=3),
    mcq("A PyTorch training job shows 15 GB used in `nvidia-smi`, but `torch.cuda.memory_allocated()` reports 9 GB. No error has occurred. What is the most likely explanation?",
        ["PyTorch keeps freed GPU blocks in its own cache for reuse, so the driver counts them as used",
         "6 GB has leaked from tensors that were never freed, and the job will certainly crash soon",
         "`nvidia-smi` adds the computer's main RAM to the GPU figure, so its number is always higher",
         "The model has silently been converted to float64 on the GPU, which `memory_allocated()` cannot see"], 0,
        "There is a difference between memory a framework has reserved and memory its tensors occupy right now.",
        "PyTorch's allocator holds on to memory it has freed so the next allocation is fast. `nvidia-smi` sees everything the process holds (the cache plus some fixed overhead of the GPU runtime); `memory_allocated()` counts live tensors only. Compare with `torch.cuda.memory_reserved()` before suspecting a leak.",
        topic="compute", level=4),
    # ---------------- storage ----------------
    mcq("What is object storage?",
        ["A service that keeps whole files (objects) under a name (key) inside a bucket, reached over the network",
         "A virtual hard disk that is attached to one machine and formatted like a normal drive",
         "A database that keeps data as rows and columns in tables and is queried with SQL over the network",
         "The memory inside a GPU that holds the model while it runs"], 0,
        "Think of a giant locker room: you hand over a whole item and get it back by its tag.",
        "Object storage stores each file as one object, found by its key in a bucket and fetched over HTTP. It is cheap and grows without planning, which is why datasets, checkpoints and model files usually live there.",
        analogy="A cloakroom: you hand over a whole bag, get a token, and later swap the token for the whole bag. You cannot open the bag while it is behind the counter.",
        topic="storage", level=1),
    mcq("A team has 200 GB of training images that several training machines must read. Where does this data most sensibly live?",
        ["In object storage, read by each machine when it trains",
         "Inside the Git repository next to the code",
         "Copied into the container image of the training job",
         "In the rows of a relational database, one image per cell"], 0,
        "Which option is built for large files and many readers?",
        "Object storage is made for large files, is cheap per GB and can be read by any number of machines. Git and container images become huge and slow with data in them, and a relational database is built for small structured rows.",
        topic="storage", level=1),
    tf("Block storage behaves like a hard disk attached to a machine: the machine formats it and reads and writes small pieces anywhere on it.", True,
       "A 'block' is a small fixed-size piece of a disk.",
       "Block storage is a virtual disk. The operating system puts a file system on it and can change any small part quickly, which is what databases and a machine's working disk need.",
       analogy="A pen drive that is plugged into one computer: that computer formats it and can change any file on it.",
       topic="storage", level=1),
    out("images = 1_000_000\nkb_each = 150                 # average size of one image\ntotal_kb = images * kb_each\nprint(total_kb // 1_000_000, \"GB\")",
        ["150 GB", "15 GB", "1500 GB", "150 MB"], 0,
        "1 GB is a million KB here.",
        "1,000,000 images x 150 KB = 150,000,000 KB = 150 GB. Estimating dataset size like this tells you which disk to ask for before the download fills it.",
        topic="storage", level=1),
    mcq("What is the main difference between a data warehouse and a data lake?",
        ["A warehouse holds cleaned, structured tables for SQL; a lake holds raw files and adds structure when they are read",
         "A warehouse is for images and audio files; a lake is only for numbers that fit in tables",
         "A warehouse always runs on your own servers; a lake always runs in the cloud, on a provider's object storage",
         "A warehouse keeps data for a short time and then deletes it; a lake never deletes anything but cannot be queried at all"], 0,
        "One is tidy shelves, the other is everything poured in as it arrived.",
        "A warehouse makes data fit a schema before it is stored, which makes reports fast and reliable. A lake stores files as they are (logs, images, Parquet) and leaves the shaping to whoever reads them, which suits ML's raw data.",
        diagram="""
warehouse:  source -> clean + shape -> [ tables ] -> SQL

lake:       source -> [ raw files ] -> shape when read
                       images, logs,
                       CSV, Parquet
""",
        analogy="A warehouse is a supermarket: everything cleaned, labelled and on its shelf. A lake is the godown behind it, where goods are unloaded as they arrived.",
        topic="storage", level=2),
    fill("Fill in the blank (one word): a data lake stores raw files and applies a structure only when the data is used. This approach is called schema-on-____.",
         "read",
         "The opposite approach fixes the structure at the moment the data is stored.",
         "Schema-on-read means the files are stored as they arrive and a schema is applied by the query or job that reads them. A warehouse uses schema-on-write: data must fit the tables before it gets in.",
         topic="storage", level=2),
    mcq("Eight training machines must all see the same folder of files at once, using ordinary paths such as `/data/train/img_001.jpg`. Which kind of storage is designed for this?",
        ["File storage: a shared network file system that many machines mount",
         "Block storage: one ordinary virtual disk attached to all eight machines",
         "A data warehouse with one table per folder",
         "The local disk of the first machine"], 0,
        "An ordinary disk expects exactly one machine to be in charge of it.",
        "A network file system is built to be mounted by many machines, with normal directories and paths. An ordinary block volume is attached to one machine at a time (its file system is not built for several writers), and a local disk is visible only to its own machine.",
        topic="storage", level=2),
    mcq("A dataset of 5 million small images is stored as 5 million separate objects. Training reads them one by one and the GPU is mostly idle. What is the standard fix?",
        ["Pack the samples into a few thousand larger shard files that are read in sequence",
         "Split the images into even smaller objects so each request is quicker",
         "Store the bucket in a different file format without changing the objects",
         "Raise the batch size so fewer objects are needed per epoch"], 0,
        "Each object read is a separate network request with a fixed delay.",
        "With tiny objects, the per-request overhead dominates and the data loader cannot keep up. Large shards (tar files, record files, Parquet) turn millions of requests into long sequential reads. An epoch needs every image whatever the batch size.",
        diagram="""
5,000,000 objects:  GET GET GET GET GET ...  (one each)
                    every request pays a fixed delay

5,000 shards:       GET ==========> 1,000 images in a row
""",
        topic="storage", level=3),
    out("readers, ms_per_get = 16, 20    # parallel readers; time per object\nloaded = readers * 1000 // ms_per_get   # images per second\ngpu_needs = 2000                        # images per second\nprint(loaded, loaded * 100 // gpu_needs)",
        ["800 40", "320 16", "800 100", "2000 100"], 0,
        "One reader fetches 1000 / 20 objects each second.",
        "Each reader manages 50 objects a second, so 16 readers deliver 800 images per second. The GPU could use 2,000, so it works at most 40% of the time. Storage read speed, not the GPU, sets the training speed here.",
        question="Images are read one object at a time from object storage. What does this print (images loaded per second, then the highest GPU utilisation in percent)?",
        topic="storage", level=3),
    mcq("A training job in one cloud region reads a 2 TB dataset every epoch from a bucket in another region. Training is slow and the bill has a large unexpected line. What is the most likely explanation, and the fix?",
        ["Data crossing regions is slower and is usually charged per GB: keep the data and the compute in one region",
         "Buckets charge more for files that are read often: split the dataset across more buckets so each file is read less",
         "A GPU is billed at a higher rate while its data is in another region: switch to a CPU machine",
         "Object storage re-encrypts the whole dataset on every epoch, which is billed: turn off encryption"], 0,
        "What is paid for when bytes travel a long way, again and again?",
        "Cross-region reads add network delay to every request, and providers usually bill data that leaves a region by the GB. Fifty epochs of 2 TB is 100 TB of transfer. Put compute next to the data, or copy the data once to storage beside the GPUs.",
        topic="storage", level=4),
    tf("To add one line to the end of a 5 GB log kept as a single ordinary object in object storage, only that one line has to be uploaded.", False,
       "The basic operations on an object are 'put the whole object' and 'get the object'.",
       "An ordinary object cannot be changed in place, so adding a line means writing the whole 5 GB again (a few services offer special append-only object types). Write logs to a local disk and upload them now and then, or write many small new objects.",
       topic="storage", level=3),
    # ---------------- vm-container-serverless ----------------
    mcq("What is the key technical difference between a virtual machine (VM) and a container?",
        ["A VM runs its own operating system; a container is a process that shares the host's kernel",
         "A VM can run only one program at a time; a container can run many programs side by side at once",
         "A VM exists only in the cloud; a container exists only on a developer's laptop",
         "A VM shares the host's kernel; a container brings its own kernel and operating system"], 0,
        "The kernel is the core of the operating system. Which of the two carries its own?",
        "A VM is a whole simulated computer with its own kernel, so it is heavy but strongly isolated. A container packs only the app and its libraries and uses the host's kernel, so it is small and starts quickly.",
        analogy="A VM is a separate house with its own foundation and plumbing. A container is a flat in a shared building: its own rooms and locks, but one foundation for everyone.",
        diagram="""
   VM                         container
[ app + libs ]            [ app + libs ] [ app + libs ]
[ guest OS + kernel ]     ---------------------------
[ hypervisor ]            [ host OS kernel (shared)  ]
[ hardware ]              [ hardware                 ]
""",
        topic="vm-container-serverless", level=1),
    fill("Fill in the blank (one word): a container starts quickly because it does not boot an operating system of its own. It shares the host machine's operating system ____.",
         "kernel",
         "It is the core part of an operating system, the part that talks to the hardware.",
         "Containers on one host all use that host's kernel. This makes them light and quick to start, and it is also why a Linux container needs a Linux kernel underneath.",
         topic="vm-container-serverless", level=1),
    tf("With serverless functions under the usual pay-per-call pricing, you are not charged for compute during hours when no request arrives.", True,
       "Serverless is billed by use, not by machines kept switched on.",
       "A serverless platform runs your function only when it is called and bills for those runs. A VM or an always-on container is billed for every hour it exists, busy or not.",
       analogy="An auto-rickshaw is paid per trip. A car you own costs its EMI every month, even while it is parked.",
       topic="vm-container-serverless", level=1),
    mcq("A small model resizes and tags a photo in about one second. Requests arrive in short bursts a few times an hour, and nothing happens in between. Which compute choice fits best?",
        ["A serverless function, which runs per request and costs nothing while idle",
         "A large GPU virtual machine kept running all day and night, ready for the next burst",
         "A cluster of twenty always-on containers",
         "A training job queue on spot machines"], 0,
        "Match the bill to the shape of the traffic.",
        "The work is short, small, stateless and rare, which is the pattern serverless is built for. An always-on machine would be idle, and billed, for almost every hour.",
        topic="vm-container-serverless", level=2),
    tf("A container image built for Linux on an x86 processor will run unchanged on any machine, including one with an ARM processor, because the image contains everything the program needs.", False,
       "What does a container NOT bring with it?",
       "An image carries the program and its libraries, compiled for one processor type, and relies on the host's kernel. On a different processor architecture it needs a separate build of the image (or slow emulation).",
       topic="vm-container-serverless", level=2),
    out("host_gb = 64\napp_gb = 6          # memory one copy of the model server needs\nguest_os_gb = 2     # extra memory for each VM's own OS\nprint(host_gb // (app_gb + guest_os_gb), host_gb // app_gb)",
        ["8 10", "10 8", "8 8", "10 10"], 0,
        "A VM pays for its own operating system every time. A container does not.",
        "Each VM needs 6 + 2 = 8 GB, so 8 fit. Each container needs about 6 GB, so 10 fit. Sharing one kernel is why containers pack more copies onto the same hardware.",
        question="How many copies of a model server fit on a 64 GB host as VMs, and as containers? What does this print?",
        topic="vm-container-serverless", level=3),
    mcq("A platform must run code uploaded by unknown outside users, each in its own sandbox. Why are plain containers on one shared host usually considered too weak for this, compared with virtual machines?",
        ["All containers share the host's kernel, so one kernel bug can let code escape into the host and the other tenants",
         "Containers cannot limit how much memory or CPU a tenant uses, so one tenant can starve the rest",
         "Containers cannot have separate file systems for separate tenants, so every tenant sees the others' files",
         "Virtual machines encrypt all code automatically and containers are not allowed to"], 0,
        "What single piece of software do all the tenants' containers depend on?",
        "Containers separate processes with features of one shared kernel. A flaw in that kernel breaks every wall at once. A VM boundary puts a hypervisor and a separate kernel between tenants, which is why untrusted code is usually run in VMs or VM-backed sandboxes.",
        topic="vm-container-serverless", level=3),
    out("vm_rs = 20 * 24 * 30          # always-on VM: Rs 20 an hour, 30 days\nfn_paise = 5                  # serverless: 5 paise per request\nbreak_even = vm_rs * 100 // fn_paise\nprint(vm_rs, break_even)",
        ["14400 288000", "14400 2880", "480 9600", "14400 72000"], 0,
        "Rs 1 is 100 paise. Find the number of requests at which the two monthly bills are equal.",
        "The VM costs 20 x 24 x 30 = Rs 14,400 a month whatever happens. At 5 paise a request, serverless reaches that only at 288,000 requests a month. Below that, pay-per-call is cheaper; far above it, the always-on machine wins.",
        question="An always-on VM is compared with a serverless function for the same small model. What does this print (VM rupees per month, then break-even requests per month)?",
        topic="vm-container-serverless", level=3),
    mcq("A serverless function loads a model into a global variable and also counts requests in a global counter. In production, some requests take 50 ms and others 6 seconds, and the counter's total is far below the real number of requests. What explains both?",
        ["The platform creates and destroys many separate instances: each new one loads the model again and has its own counter",
         "Global variables are forbidden in serverless functions, so the model and the counter are both reset on every single request",
         "The model is being retrained inside the slow requests, and retraining resets the counter",
         "The slow requests time out and are retried, and a retried request is never counted"], 0,
        "How many copies of your function exist at a given moment, and for how long does each live?",
        "Memory belongs to one instance. A warm instance reuses its loaded model (50 ms); a fresh one must load it first (6 s). Each instance counts only its own requests, and the count dies with it. Keep shared state in an external store, and treat memory only as a cache.",
        diagram="""
requests -> [ instance A ] model loaded, count = 41
         -> [ instance B ] model loaded, count = 17
         -> [ instance C ] NEW: loads the model first (slow)
            (instances appear and vanish with the load)
""",
        topic="vm-container-serverless", level=4),
    tf("A 30-hour GPU training run is a natural fit for a typical serverless function platform, because serverless scales automatically.", False,
       "Think of the limits a provider must set to run millions of short functions cheaply.",
       "Function platforms are built for short, small tasks: they stop a function after a set time (often minutes), restrict its memory and often offer no GPU. Long GPU jobs belong on a VM or in a container job on a machine you choose.",
       topic="vm-container-serverless", level=2),
    # ---------------- kubernetes ----------------
    mcq("Kubernetes is a system that runs containers across a group of machines. What is a pod?",
        ["The smallest unit Kubernetes runs: one or more containers placed together on one machine",
         "A physical server in the cluster, on which Kubernetes places the containers",
         "A file that lists the Python packages a container needs before it can start",
         "A dashboard that shows the cluster's CPU and memory use for each machine"], 0,
        "It is a thin wrapper around your container.",
        "Kubernetes does not schedule bare containers. It schedules pods, and a pod usually holds one main container. Containers in one pod share a network address. The machines that pods run on are called nodes.",
        topic="kubernetes", level=1),
    mcq("What does a Kubernetes Deployment do for a model server?",
        ["It keeps the stated number of identical pods running and replaces any that fail",
         "It trains the model again every night and swaps in the new weights",
         "It stores the model's weights and keeps the history of their versions",
         "It gives the pods a public web address that users on the internet can call"], 0,
        "You state how many copies you want. Something has to keep that true.",
        "A Deployment holds the wanted state, for example '3 replicas of this image'. If a pod crashes or its node dies, Kubernetes starts another to get back to 3.",
        analogy="A thermostat: you set 22 degrees once, and it keeps switching the heater on and off to hold that. A Deployment holds '3 copies' the same way.",
        topic="kubernetes", level=1),
    fill("Fill in the blank (one word): pods are replaced often and each new pod gets a new address. The Kubernetes object that gives a set of pods one stable name and spreads traffic across them is a ____.",
         "Service",
         "Callers need something that stays put while the pods behind it change.",
         "A Service is a fixed name and address in front of a changing group of pods. Other programs call the Service, and it passes each request to one of the healthy pods.",
         diagram="""
caller -> [ Service: model-api ]  (stable name)
               /      |      \\
           [pod]    [pod]    [pod]   (come and go)
""",
         topic="kubernetes", level=1),
    tf("If a pod that belongs to a Deployment crashes at 3 a.m., it stays down until an engineer starts it again by hand.", False,
       "A Deployment describes a wanted state, and Kubernetes keeps working towards it.",
       "Kubernetes notices that fewer pods are running than the Deployment asks for and starts a replacement on its own. This self-healing is a main reason teams use it.",
       topic="kubernetes", level=1),
    mcq("In this container spec, which value does the Kubernetes scheduler use when deciding whether a node has room for the pod?",
        ["The requests: 2Gi of memory and half a CPU core",
         "The limits: 4Gi of memory and one CPU core",
         "The average of the requests and the limits",
         "Neither: it measures what the container really uses after it starts"], 0,
        "One of the two is a reservation, the other is a ceiling.",
        "The scheduler adds up requests. A node is a fit if its unreserved capacity covers the pod's requests. Limits are enforced later, while the container runs.",
        code="""
resources:
  requests:
    cpu: "500m"
    memory: "2Gi"
  limits:
    cpu: "1"
    memory: "4Gi"
""",
        lang="text",
        analogy="The request is the seat you booked on the train; the limit is how far you may spread out if the next seats happen to be empty.",
        topic="kubernetes", level=2),
    mcq("A model server's container has a memory limit of 4Gi. A large request makes it try to use 5 GB. What does Kubernetes do?",
        ["The container is killed (reason: OOMKilled) and then restarted",
         "The container is slowed down (throttled) until its memory use drops below the limit",
         "The limit is raised automatically to 5Gi",
         "The extra 1 GB is quietly moved to another node"], 0,
        "Memory cannot be handed out more slowly the way CPU time can.",
        "A process that goes over its memory limit is killed by the kernel's out-of-memory killer, and the pod shows OOMKilled before it restarts. Requests in flight are lost.",
        diagram="""
memory
 5 GB |            x  <- over the limit: killed
 4 GB |- - - - - -/- - - - - - limit
 2 GB |      ___/
      |_____/                 _____  (restarted)
      +---------------------------------> time
""",
        topic="kubernetes", level=2),
    tf("A container that tries to use more CPU than its CPU limit is killed by Kubernetes.", False,
       "CPU is time, and time can be rationed.",
       "Going over a CPU limit only gets the container throttled: it is given less CPU time and runs slower. Being killed is what happens with memory.",
       topic="kubernetes", level=2),
    out("node_gb = 16\nsystem_gb = 1                # kept back for the node itself\npod_request_gb = 4           # memory request of one pod\nper_node = (node_gb - system_gb) // pod_request_gb\nprint(per_node, 10 // per_node + (10 % per_node > 0))",
        ["3 4", "4 3", "3 3", "4 4"], 0,
        "First find how many pods fit on one node, then how many nodes hold 10 pods.",
        "15 GB is free for pods and each reserves 4 GB, so 3 pods fit per node (the last 3 GB is wasted). Ten pods then need 4 nodes. Scheduling works on requests, so the leftover matters.",
        question="Ten pods each request 4 GB of memory, on nodes with 16 GB. What does this print (pods per node, then nodes needed)?",
        topic="kubernetes", level=2),
    mcq("A new training pod stays in the Pending state and its events show the message below. The nodes' dashboards show memory use of only 40%. What is the cause?",
        ["The pod's memory request is larger than the unreserved memory on any node",
         "The container image is too large to download onto nodes that are 40% full",
         "The pod was OOMKilled before it could start, and the event text reports that",
         "The Service in front of the pod has no address yet, so no node will accept it"], 0,
        "'Insufficient memory' here is about reservations.",
        "Each running pod has reserved its request, used or not. A node at 40% real use can be 95% reserved. Lower over-generous requests, add a bigger node, or free reservations.",
        code="""
0/3 nodes are available: 3 Insufficient memory.
""",
        lang="text",
        diagram="""
one node, 16 GB
reserved by requests: [##############..]  15 GB
really in use:        [######..........]   6 GB
new pod requests 4 GB -> only 1 GB unreserved -> Pending
""",
        topic="kubernetes", level=3),
    mcq("A model-server pod is in CrashLoopBackOff. Its last state shows exit code 137, and the restarts happen only when a client sends very large batches. What should you conclude and do?",
        ["It was most likely killed for exceeding its memory limit: cap the batch size or raise the limit",
         "Exit code 137 means the image is missing from the registry: build the image and push it once more",
         "The CPU limit was exceeded and the container was shut down: raise the CPU limit",
         "The Service is sending traffic before the pod is ready: delete and recreate the Service"], 0,
        "An exit code above 128 means the process was ended by a signal. Subtract 128.",
        "An exit code above 128 means 'killed by signal (code - 128)', and 137 - 128 = 9, which is SIGKILL. A forced kill arriving with memory-heavy requests points to the out-of-memory killer; the pod's last state usually gives the reason OOMKilled. Bound the memory a request can need, then size the limit for it.",
        code="""
State:       Waiting  (CrashLoopBackOff)
Last State:  Terminated
  Exit Code: 137
Restart Count: 14
""",
        lang="text",
        topic="kubernetes", level=4),
    mcq("A model server has a memory request of 4Gi and a limit of 12Gi. It is killed while using 7 GB, well under its limit. How is that possible?",
        ["Only the 4Gi request is reserved: when the node runs short of memory, a pod using more than it requested can be killed",
         "Limits are counted in total across all pods of a Deployment, and the other replicas had used up the 12Gi",
         "A memory limit applies only during the first minute after start-up; after that the request is the ceiling",
         "The pod exceeded its CPU limit, which Kubernetes reports as a memory kill when the node is busy"], 0,
        "A limit is permission to use more if it is free. It is not a promise.",
        "The space between request and limit is shared with every other pod on the node. If they all grow, the node runs out and pods above their requests are the ones at risk of being killed or evicted (moved off the node). For a server that must not die, set the request equal to the real need.",
        topic="kubernetes", level=4),
    tf("A container can ask Kubernetes for half a GPU by writing the request shown, in the same way that it can ask for half a CPU core.", False,
       "CPU time can be sliced finely by the kernel. Is a GPU handed out the same way?",
       "GPUs are requested as whole numbers, and a GPU given to one container is not shared with others unless the cluster has been specially set up for sharing. A pod that needs 'a bit of GPU' still occupies a whole one, which matters for cost.",
       code="""
resources:
  limits:
    nvidia.com/gpu: 0.5
""",
       lang="text",
       topic="kubernetes", level=3),
    # ---------------- autoscaling ----------------
    mcq("A service is running out of capacity. What is the difference between scaling it horizontally and scaling it vertically?",
        ["Horizontal adds more machines or copies; vertical makes one machine bigger",
         "Horizontal makes one machine bigger; vertical adds more machines or copies of it",
         "Horizontal adds more disk; vertical adds more network speed",
         "Horizontal is for training and vertical is for inference"], 0,
        "Picture the machines side by side, or one machine growing taller.",
        "Horizontal scaling (scaling out) adds copies and shares the work between them. Vertical scaling (scaling up) gives one machine more CPU, memory or a larger GPU. Vertical is simple but stops at the biggest machine you can rent.",
        diagram="""
horizontal (out):   [box]  ->  [box] [box] [box]

vertical (up):      [box]  ->  [   B I G   ]
                               [   B O X   ]
""",
        topic="autoscaling", level=1),
    mcq("A cloud provider sells 'spot' (also called preemptible) machines at a large discount. What is the catch?",
        ["The provider can take the machine back at short notice",
         "The machine has no network connection",
         "The machine can be used for only one hour in a day",
         "Results computed on the machine belong to the provider"], 0,
        "It is spare capacity. What happens when a full-price customer needs it?",
        "Spot machines are unsold capacity, so they are cheap, but they can be reclaimed with only a brief warning. Work that runs on them must be able to stop and carry on later.",
        analogy="A standby flight ticket: far cheaper, but you can be moved off the plane when a full-fare passenger turns up.",
        topic="autoscaling", level=1),
    fill("Fill in the blank (one word): a saved copy of the weights, the optimiser state and the step number, written during training so that the job can resume later, is called a ____.",
         "checkpoint",
         "Video games use the same word for the place you restart from.",
         "A checkpoint lets training continue from where it was saved instead of from step 0. It is what makes long jobs safe on machines that can crash or be taken away.",
         topic="autoscaling", level=1),
    tf("When training jobs are submitted through a job queue and every GPU is busy, a new job fails straight away.", False,
       "What is a queue for?",
       "A queue holds the job until a GPU is free, then a scheduler starts it. People can submit work at any time and expensive GPUs stay busy instead of sitting idle between manual runs.",
       analogy="The token system at a bank: when every counter is busy you take a token and wait your turn; you are not sent home.",
       topic="autoscaling", level=1),
    out("ckpt_every = 1000             # save a checkpoint every 1000 steps\nkilled_at = 12_870            # the spot machine is reclaimed here\nresume = killed_at // ckpt_every * ckpt_every\nprint(resume, killed_at - resume)",
        ["12000 870", "12870 0", "13000 130", "12000 1000"], 0,
        "The job restarts from the last checkpoint that was fully written.",
        "The last checkpoint before step 12,870 is at step 12,000, so training resumes there and 870 steps of work are repeated. The gap between checkpoints is the most you can lose.",
        diagram="""
step: 0 ... 11000 ... 12000 ....... 12870
                |        |             X  machine reclaimed
              ckpt     ckpt
                         ^ resume here
""",
        topic="autoscaling", level=2),
    mcq("A training job must resume after an interruption as if nothing had happened. Besides the model's weights, what must the checkpoint hold?",
        ["The optimiser's state and the current step (with the learning-rate schedule position)",
         "Only the weights: everything else is rebuilt identically from them",
         "A copy of the whole training dataset",
         "The gradients of the last batch, because they cannot be computed again"], 0,
        "Optimisers such as Adam remember things between steps.",
        "Weights alone restart the optimiser from zero and the learning-rate schedule from its beginning, so training jumps or wobbles after the resume. Save the optimiser state and the step count with the weights.",
        topic="autoscaling", level=2),
    mcq("A job on a spot machine writes its checkpoints to that machine's local disk. The machine is reclaimed. What happens?",
        ["The checkpoints are lost with the machine, so the job restarts from step 0",
         "The checkpoints are moved to the replacement machine automatically",
         "Nothing is lost, because a local disk outlives its machine",
         "The job continues in memory on another machine without needing a checkpoint"], 0,
        "Where does the local disk go when the machine goes?",
        "A reclaimed machine takes its local disk with it, so the job starts again from step 0. A checkpoint only protects you if it is stored somewhere that survives the machine, such as object storage or a network volume.",
        diagram="""
[ spot machine ] --checkpoint--> [ object storage ]
      X  reclaimed                      |
[ new machine  ] <-----resume-----------+
""",
        topic="autoscaling", level=2),
    out("hours = 20\non_demand, spot = 100, 35     # Rs per GPU-hour\nrework_pct = 15               # extra hours on spot, from interruptions\nspot_cost = spot * hours * (100 + rework_pct) // 100\nprint(on_demand * hours, spot_cost)",
        ["2000 805", "2000 700", "2000 2300", "805 2000"], 0,
        "Interruptions make the spot job run longer, so add the repeated work before comparing.",
        "On demand: 100 x 20 = Rs 2,000. On spot the job needs 15% more hours: 35 x 20 x 1.15 = Rs 805. Even after paying for repeated work, spot is far cheaper, provided the job can resume.",
        question="A 20-hour training job is costed on normal (on-demand) and on spot machines. What does this print?",
        topic="autoscaling", level=3),
    mcq("A team's GPU nodes are busy for a nightly 6-hour batch of training jobs and idle for the other 18 hours, yet they are billed all day. Which change fits this workload best?",
        ["Let the GPU node group shrink to zero when the job queue is empty and add nodes when jobs are waiting",
         "Replace the GPUs with larger ones so the nightly batch finishes sooner on machines that stay on all day",
         "Keep the nodes running all day and lower the pods' memory limits so each job is charged less",
         "Move the batch to the daytime, when cloud machines work faster, and leave the nodes on at night"], 0,
        "Batch jobs can wait a few minutes. Idle machines cannot stop costing money unless they are gone.",
        "Queued batch work tolerates the minutes a new node takes to start, so the nodes can exist only while there is work. Bigger machines that stay on are still idle most of the day.",
        topic="autoscaling", level=3),
    out("ckpt_min, gap_min = 2, 240    # one save takes 2 min; a kill every 240 min\nfor every in (10, 30, 60):\n    saving = gap_min / every * ckpt_min   # minutes spent saving\n    lost = every / 2                      # average work redone after a kill\n    print(every, saving + lost)",
        ["10 53.0\n30 31.0\n60 38.0", "10 48.0\n30 16.0\n60 8.0", "10 5.0\n30 15.0\n60 30.0", "10 53.0\n30 38.0\n60 31.0"], 0,
        "Two costs pull in opposite directions: time spent saving, and work lost since the last save.",
        "Every 10 minutes: 48 minutes of saving + 5 lost = 53. Every 30: 16 + 15 = 31. Every 60: 8 + 30 = 38. Checkpointing too often wastes time on saving and too rarely wastes it on redone work, so the best interval is in between.",
        question="A job on spot machines is interrupted about every 4 hours. For three checkpoint intervals, this prints the minutes wasted per interruption cycle. What does it print?",
        topic="autoscaling", level=4),
    mcq("On a shared 64-GPU cluster, a job that needs all 64 GPUs at once has waited for days, while small 1-GPU and 2-GPU jobs start within minutes. The cluster is always full. What is happening, and what fixes it?",
        ["Every freed GPU is taken at once by a small job, so 64 are never free together: the scheduler must hold GPUs back for the large job",
         "Large jobs are slower to start because their container image is larger: shrink the image so it is pulled sooner",
         "The large job asks for too little memory, so the scheduler ranks it last: raise its memory request",
         "A 64-GPU cluster is too small for a 64-GPU job, since some GPUs are always kept spare: such a job can never run"], 0,
        "The cluster is busy all the time. Is that the same as every job getting its turn?",
        "This is starvation. A first-fit scheduler keeps the cluster busy but never gathers 64 free GPUs. A reservation with all-or-nothing start (gang scheduling) fixes it, at the price of some GPUs idling while they are collected.",
        analogy="A restaurant that seats couples the instant two chairs free up will never have twelve empty chairs for the big booking, unless it starts holding chairs back.",
        topic="autoscaling", level=4),
    # ---------------- platforms ----------------
    fill("Fill in the blank (one word): calling a provider's ready-trained model through an API, with nothing to train or host yourself, is known as ML as a ____.",
         "service",
         "The same phrase pattern is used for software you rent instead of install.",
         "With ML as a service you send data to an API and get a prediction back. The provider owns the model and the machines, and you usually pay per call.",
         topic="platforms", level=1),
    mcq("Two developers need to read text from scanned bills in a prototype that is due next week. What is the sensible first choice?",
        ["Call an existing text-recognition API and pay per page",
         "Collect a million labelled bills and train their own model first",
         "Buy GPU servers and set up a Kubernetes cluster",
         "Wait until the team is large enough to build everything in-house"], 0,
        "What do they have least of: money per page, or time and people?",
        "For a common task, a small team and a short deadline, a ready-made service gives a working result in hours. Building your own only pays off later, if volume, cost or special needs justify it.",
        topic="platforms", level=1),
    tf("On a managed ML platform the provider operates the machines, but your team is still responsible for the quality of its data and for checking that the model's predictions are good.", True,
       "What can a provider not know about your problem?",
       "A managed platform takes over servers, scaling and patching. It cannot know whether your labels are right or your model is good enough for your users. That stays with you.",
       topic="platforms", level=1),
    mcq("What is the basic trade-off between a managed ML platform and building the same thing on raw machines?",
        ["Managed costs more per unit of compute and gives less control, but needs far less of your team's time to run",
         "Managed is always cheaper per unit of compute and always gives more control, so only habit favours self-built",
         "Self-built is always faster to set up, but machines you run yourself can never use GPUs",
         "There is no trade-off: the two differ only in the name on the invoice"], 0,
        "You pay either with money or with engineers' hours.",
        "A managed platform charges a premium to do the operations work for you. Raw machines are cheaper per hour and fully under your control, but your team must build, secure, upgrade and watch the system.",
        analogy="Renting a furnished flat against building a house: the flat costs more per month and you cannot move the walls, but you can live in it tomorrow and the landlord fixes the plumbing.",
        diagram="""
                 hosted API  managed platform  own machines
model            provider    you               you
servers, scaling provider    provider          you
control          low         medium            high
your team's time low         medium            high
""",
        topic="platforms", level=2),
    out("fixed = 150_000       # Rs per month: own GPU server + people's time\napi_per_1k = 30       # Rs per 1,000 predictions from a hosted API\nprint(fixed * 1000 // api_per_1k)",
        ["5000000", "5000", "4500000", "500000"], 0,
        "At the break-even volume, the API bill equals the fixed monthly cost.",
        "Rs 150,000 buys 150,000 / 30 = 5,000 lots of 1,000 predictions, which is 5 million. Below 5 million predictions a month the API costs less; above it, running your own starts to pay.",
        question="How many predictions per month make a hosted API cost the same as running your own server? What does this print?",
        topic="platforms", level=2),
    mcq("A team worries about 'vendor lock-in' on a cloud ML platform. Which habit reduces it most?",
        ["Package code in containers, keep models in open formats, and keep the data in storage the team controls",
         "Use as many of the provider's special features as possible, so the provider values the team more",
         "Sign a longer contract with the provider, which fixes the price for the years ahead",
         "Keep the only copy of the trained model inside the provider's service, where it is backed up"], 0,
        "Lock-in is the cost of leaving. What makes leaving cheap?",
        "Portable pieces can be moved: a container runs anywhere, an open model format loads in other tools, and data you hold can be read from elsewhere. Each proprietary feature you depend on is something to rebuild on the way out.",
        topic="platforms", level=2),
    out("requests = 2_000_000              # predictions per month\napi = requests // 1000 * 40       # hosted API: Rs 40 per 1,000\nown = 60_000 + 200_000 // 4       # GPU server + a quarter of an engineer\nprint(api, own, \"api\" if api < own else \"own\")",
        ["80000 110000 api", "80000 60000 own", "80000 260000 api", "8000 110000 api"], 0,
        "The engineer's time is part of the price of running your own.",
        "The API costs 2,000 x 40 = Rs 80,000. Self-hosting costs 60,000 for the server plus 50,000 of an engineer's time = Rs 110,000. Counting only the server (60,000) would have pointed to the wrong choice.",
        question="A monthly comparison of a hosted API with a self-hosted model. What does this print?",
        topic="platforms", level=3),
    mcq("In which situation does running your own model servers most clearly beat paying for a hosted API?",
        ["Steady, very high volume, and a team that already runs production systems",
         "A two-person team testing an idea with a few hundred requests a day",
         "Traffic that is close to zero most days with rare, unpredictable spikes",
         "A task where no one on the team has run a server before and the deadline is this week"], 0,
        "Fixed costs are worth paying only when they are spread over a lot of use.",
        "Self-hosting has large fixed costs (machines, people, on-call) and a low cost per extra request. High steady volume spreads those costs thin, and running the servers yourself also gives control over latency and over where the data goes. Low or spiky use leaves your machines idle while still being billed.",
        topic="platforms", level=3),
    mcq("A hospital wants to summarise patient records with a third-party LLM API. The API is cheaper and better than anything the hospital could host. Its rules say patient data may not leave systems the hospital controls. What decides the design?",
        ["The data rule decides first: the records cannot be sent out, so the model must run inside the hospital's own environment",
         "Price decides: the cheapest option is always the right engineering choice",
         "Quality decides: the rule can be ignored if the API's answers are better",
         "Encryption decides: over an encrypted connection the records never leave the hospital's control, so the API is allowed after all"], 0,
        "Some requirements are limits, not preferences.",
        "Calling an outside API sends the input to someone else's machines, which must decrypt it to use it, so encrypting the connection does not change where the data ends up. A constraint on where data may go removes options before cost and quality are compared. The choice is then between self-hosting and a managed service that runs inside the hospital's own controlled environment.",
        topic="platforms", level=3),
    mcq("A product depends on a hosted model API. One Monday the answers change format and a downstream parser breaks, although the team deployed nothing. What is the general lesson?",
        ["A hosted model can change under you: pin a model version where possible, and run your own fixed test set on a schedule",
         "Hosted APIs never change without a deploy on your side, so the cause must be hidden in the team's own code",
         "A hosted model is unreliable on its first try: send every request twice and keep the second answer",
         "Set the sampling temperature to 0: after that, a hosted model's output for a given input can never change"], 0,
        "Who decides when the model behind someone else's API is updated?",
        "With ML as a service, the provider controls the model's release schedule. Changes arrive without a deploy on your side. Version pinning, a regression test set of your own and a tolerant parser turn a surprise outage into a planned upgrade.",
        topic="platforms", level=4),
    # ---------------- edge ----------------
    mcq("Why would a team run a model on the user's phone instead of on a cloud server?",
        ["It can answer without a network round trip, work offline, and keep the user's data on the device",
         "Phones have more memory and faster processors than cloud servers, so the model runs better there",
         "Models on phones never need to be updated",
         "A model on a phone is always more accurate than the same model on a server, because it is closer to the user"], 0,
        "Think about what a network call costs: time, a connection, and sending the data away.",
        "On-device (edge) inference removes the trip to a server, so it is quick, works with no signal, and private data need not leave the phone. The price is the phone's limited memory, speed and battery.",
        analogy="A calculator in your pocket against phoning an accountant: the calculator is weaker, but it answers at once, needs no signal, and nobody else hears your numbers.",
        topic="edge", level=1),
    tf("If a photo-tagging model runs entirely on the phone, the photo does not have to be sent to a server to be tagged.", True,
       "Where is the computation happening?",
       "The model and the photo are both on the device, so nothing has to be uploaded. This privacy benefit is one of the main reasons for on-device ML.",
       topic="edge", level=1),
    out("params = 8_000_000\nbudget_mb = 25                 # most the app may download\nf32 = params * 4 // 10**6      # MB with 4-byte weights\ni8 = params * 1 // 10**6       # MB with 1-byte weights\nprint(f32, f32 <= budget_mb, i8, i8 <= budget_mb)",
        ["32 False 8 True", "32 True 8 True", "8 True 32 False", "32 False 16 True"], 0,
        "Size in MB = weights x bytes per weight / one million.",
        "At 4 bytes a weight the model is 32 MB and breaks the 25 MB budget. Stored as 1-byte integers it is 8 MB and fits. On devices, download size is often the first limit a model hits.",
        question="A phone app may download at most 25 MB of model. What does this print?",
        topic="edge", level=2),
    mcq("A web app runs a small model 'in the browser'. What does that mean?",
        ["The model file is downloaded to the user's machine and the page runs it there",
         "The browser sends each input to a server, which runs the model and returns the answer",
         "The model runs on the web server while the page is being built",
         "The model is stored in a cookie and run by the internet provider"], 0,
        "Whose processor does the work?",
        "In-browser inference uses the visitor's own hardware, through browser technologies such as WebAssembly or WebGPU. The site pays nothing per prediction and the input stays local, but the user must first download the model, and speed depends on their device.",
        diagram="""
server-side:  browser --input--> [ server: model ] -> answer

in-browser:   server --model file (once)--> browser
              browser: [ model ] runs locally, no upload
""",
        topic="edge", level=2),
    fill("Fill in the blank (one word): training a small 'student' model to copy the outputs of a large 'teacher' model, so that it can fit on a device, is called knowledge ____.",
         "distillation",
         "The same word describes concentrating a liquid down to its essence.",
         "Distillation moves much of a big model's behaviour into a much smaller one. With quantisation (fewer bits per weight) and pruning (removing weights), it is a main way to make models fit on devices.",
         topic="edge", level=2),
    out("joules_each, per_second = 0.5, 3\nused = joules_each * per_second * 3600    # one hour of use\nbattery = 15 * 3600                       # a 15 Wh battery, in joules\nprint(used, round(used / battery * 100))",
        ["5400.0 10", "5400.0 36", "1.5 10", "90.0 6"], 0,
        "One watt-hour is 3,600 joules.",
        "0.5 J x 3 per second x 3,600 s = 5,400 J in an hour. The battery holds 15 x 3,600 = 54,000 J, so the model alone uses 10% of it per hour. On a device, energy per prediction is a design limit like memory.",
        question="A camera app runs a model 3 times a second, at 0.5 joules per run. What does this print (joules used in an hour, then percent of the battery)?",
        topic="edge", level=3),
    mcq("A team ships a model inside a mobile app. A month later they find a serious flaw in the model. Why is this harder to fix than the same flaw in a server model?",
        ["Each phone keeps its version until it updates, so old and new models stay in use together",
         "Mobile models cannot be replaced once the app is published, so the flaw is permanent for every user",
         "The server model would need retraining, but the mobile one would not",
         "Phones delete the model after each prediction, so there is nothing to fix"], 0,
        "Who decides when a phone gets the new version?",
        "A server model is replaced in one deploy. On devices, users update when they choose, so several versions are live at once. Teams plan for it: models fetched separately from the app, version numbers reported back, and a server side that still accepts old versions.",
        diagram="""
server:   [ v1 ] --deploy--> [ v2 ]   everyone on v2 at once

phones:   week 0   v1 v1 v1 v1 v1
          week 4   v2 v1 v2 v1 v1     (users update slowly)
          week 12  v2 v2 v2 v1 v2
""",
        topic="edge", level=3),
    mcq("The same quantised model file gives slightly different outputs on two phone models, and on one of them accuracy on a test set drops by several points. Nothing differs in the app's code. What is the most reasonable explanation and response?",
        ["Each chip and accelerator runs the maths with its own implementation and rounding: test on each class of device and keep a CPU fallback",
         "One phone has a corrupted download: ask those users to reinstall, since devices always compute identically",
         "The model has retrained itself on one phone's data and drifted: disable on-device learning in the app",
         "The same file cannot give different accuracy on two devices, so the test set must be wrong: rebuild it and test again"], 0,
        "On a server you choose the hardware. On devices, the users do.",
        "Phones differ in processors, accelerators and the libraries that run each operation, and low-precision arithmetic can magnify small differences into wrong predictions. An edge release therefore needs testing across device classes and a slower reference path on the CPU to fall back to. On a server fleet you pick one kind of hardware and test once.",
        topic="edge", level=4),
    fill("Fill in the blank (a number): a cloud model computes its answer in 20 ms, and the phone's network round trip to reach it takes 150 ms. A smaller on-device model takes 60 ms. Through the cloud, the user waits ____ ms in total.",
         "170",
         "Latency is what the user waits for, end to end.",
         "150 ms of network + 20 ms of compute = 170 ms, against 60 ms on the device. A slower chip can still give the faster answer when it removes the network trip. The on-device model is smaller, so its accuracy must be checked too.",
         topic="edge", level=2),
    # ---------------- cost ----------------
    out("gpus, hours = 2, 10\nprice = 90                 # Rs per GPU-hour\ngpu_hours = gpus * hours\nprint(gpu_hours, gpu_hours * price)",
        ["20 1800", "12 1080", "20 900", "10 1800"], 0,
        "Multiply GPUs by hours first, then by the price.",
        "2 GPUs x 10 hours = 20 GPU-hours, and 20 x Rs 90 = Rs 1,800. This is the basic sum behind every training budget.",
        topic="cost", level=1),
    fill("Fill in the blank (a number): a GPU machine is paid for 24 hours a day but does useful work for only 6 of them. Its utilisation is ____ percent.",
         "25",
         "Utilisation = time doing useful work / time paid for.",
         "6 / 24 = 0.25, or 25%. The other 18 hours are billed all the same, which is why low utilisation makes everything the machine produces more expensive.",
         topic="cost", level=1),
    out("price = 72                     # Rs per hour for the machine\nper_hour = 20 * 3600           # it serves 20 predictions a second\nprint(per_hour, price * 1000 / per_hour)",
        ["72000 1.0", "72000 0.001", "1200 60.0", "72000 3.6"], 0,
        "Cost per 1,000 = hourly price x 1000 / predictions per hour.",
        "20 a second is 72,000 predictions an hour. Rs 72 spread over 72,000 predictions is Rs 0.001 each, or Rs 1 per 1,000. Quoting per 1,000 keeps the number readable.",
        question="A machine costs Rs 72 an hour and is fully busy. What does this print (predictions per hour, then rupees per 1,000 predictions)?",
        topic="cost", level=2),
    out("import math\nrows_m = 450              # million rows to score tonight\nper_machine_m = 120       # million rows one machine finishes in time\nprint(rows_m / per_machine_m, math.ceil(rows_m / per_machine_m))",
        ["3.75 4", "3.75 3", "3.75 5", "4.0 4"], 0,
        "You cannot rent three-quarters of a machine.",
        "450 / 120 = 3.75, and machines come whole, so round up to 4. Rounding down to 3 would leave 90 million rows unscored when the time runs out.",
        question="A nightly batch job must score 450 million rows before morning. What does this print?",
        topic="cost", level=2),
    tf("A GPU server that is busy 25% of the time has about four times the cost per prediction of the same server kept fully busy.", True,
       "The bill is the same in both cases. What changes is how many predictions share it.",
       "The hourly price does not depend on load. At 25% utilisation a quarter as many predictions share the same bill, so each one costs four times as much.",
       analogy="A taxi hired for the whole day costs the same whether it makes 4 trips or 16. With 4 trips, each trip carries four times as much of the day's hire.",
       topic="cost", level=2),
    out("one_gpu_h, four_gpu_h, price = 40, 12.5, 90\nspeedup = one_gpu_h / four_gpu_h\nextra = 4 * four_gpu_h * price - one_gpu_h * price\nprint(speedup, extra)",
        ["3.2 900.0", "4.0 0.0", "3.2 -900.0", "3.2 3600.0"], 0,
        "With perfect scaling, 4 GPUs would take 10 hours and cost the same as 1 GPU for 40.",
        "Four GPUs give a 3.2x speed-up, not 4x, so the run uses 4 x 12.5 = 50 GPU-hours where one GPU used 40. That is Rs 900 more for finishing 27.5 hours sooner: a trade to make on purpose, not by accident.",
        question="A run takes 40 hours on 1 GPU and 12.5 hours on 4 GPUs, at Rs 90 per GPU-hour. What does this print (speed-up, then extra rupees for using 4 GPUs)?",
        diagram="""
GPUs   hours   GPU-hours
 1     40.0      40
 4     12.5      50
 4     10.0      40    <- perfect scaling
""",
        topic="cost", level=3),
    out("samples, epochs = 1_200_000, 30\nper_sec = 400 * 4 * 90 // 100      # 4 GPUs at 90% scaling efficiency\nhours = samples * epochs / per_sec / 3600\nprint(round(hours, 1), round(hours * 4 * 90))",
        ["6.9 2500", "6.3 2250", "25.0 9000", "6.9 625"], 0,
        "Time = total samples to process / samples per second.",
        "The job must process 1.2 million x 30 = 36 million samples at 1,440 a second: 25,000 seconds, about 6.9 hours. Four GPUs for that time at Rs 90 per GPU-hour is Rs 2,500. A sum like this, done before launch, tells you whether the plan fits the budget.",
        question="One GPU processes 400 samples a second. Estimate a training run before starting it. What does this print (hours, then rupees at Rs 90 per GPU-hour)?",
        topic="cost", level=3),
    out("trials, hours, price = 60, 3, 90\nfull = trials * hours * price\n# stop the worse half of the trials after 1 hour\nearly = (30 * 3 + 30 * 1) * price\nprint(full, early, round(1 - early / full, 2))",
        ["16200 10800 0.33", "16200 8100 0.5", "16200 10800 0.67", "5400 2700 0.5"], 0,
        "Only the stopped half saves anything, and it still pays for its first hour.",
        "All 60 trials for 3 hours cost Rs 16,200. Stopping 30 of them after 1 hour gives 90 + 30 = 120 GPU-hours, Rs 10,800: a third saved. It is a third and not a half because stopped trials have already spent an hour.",
        question="A hyperparameter search runs 60 trials of 3 GPU-hours each. What does this print (full cost, cost with early stopping, share saved)?",
        topic="cost", level=3),
    mcq("A provider offers three ways to pay for the same GPU: on demand (full price, no promise), a one-year commitment (cheaper, billed whether used or not), and spot (cheapest, can be reclaimed). A team has a model API that needs 4 GPUs all day every day, plus training jobs at random times. What is a sensible split?",
        ["Commit to the 4 always-on GPUs, and run the training jobs on spot with checkpoints",
         "Run the always-on API on spot and commit a year of capacity for the occasional training jobs",
         "Use on demand for everything, because it is the only kind that can run GPUs",
         "Commit to the peak number of GPUs ever needed, so nothing is ever bought at full price"], 0,
        "Match each kind of pricing to the shape of the load.",
        "A commitment pays off only for capacity that is used nearly all the time: the steady API. Interruptible, restartable training suits spot. Committing to the peak means paying all year for machines that mostly sit idle.",
        topic="cost", level=3),
    out("reserved, on_demand = 50, 90      # Rs per hour\nmonth_h = 720\n# reserved is billed for all 720 hours; on demand only when used\nbreak_even_h = reserved * month_h // on_demand\nprint(break_even_h, round(break_even_h / month_h * 100, 1))",
        ["400 55.6", "400 44.4", "320 44.4", "1296 180.0"], 0,
        "Find the hours of use at which the on-demand bill equals the fixed reserved bill.",
        "Reserved costs 50 x 720 = Rs 36,000 a month, used or not. On demand reaches Rs 36,000 after 36,000 / 90 = 400 hours, which is 55.6% of the month. Used more than that, reserving wins; used less, the discount is a loss.",
        question="A reserved GPU is cheaper per hour but billed for the whole month. What does this print (break-even hours of use, then that as a percent of the month)?",
        topic="cost", level=4),
    mcq("A team's monthly GPU bill is Rs 4 lakh, but adding up the logged run time of every training job gives only Rs 1.5 lakh. Prices have not changed. Where should they look first?",
        ["Machines that are switched on with no job running, such as idle notebooks and forgotten test machines",
         "A billing error to dispute with the provider, since GPUs are only ever charged while a job is using them",
         "The training code, which must be running slower than its own logs say it does",
         "The learning rate, since a high learning rate uses more GPU-hours per step"], 0,
        "The bill counts hours a GPU was held. The logs count hours a job ran.",
        "GPUs are billed for being allocated, not for being used. The gap between the bill and logged work is idle time: notebooks left open with a GPU attached, forgotten test machines, nodes that never scaled down. Tag every machine with an owner, shut down idle notebooks automatically, and report utilisation with the bill.",
        topic="cost", level=4),
    fill("Fill in the blank (a number): 4 GPUs held for 30 hours appear on a cloud invoice as ____ GPU-hours.",
         "120",
         "It multiplies two things: how many, and for how long.",
         "GPU-hours = number of GPUs x hours they were held: 4 x 30 = 120. It counts time rented, not work done, so an idle GPU still adds GPU-hours to the bill.",
         topic="cost", level=1),
    fill("Fill in the blank (a number): GPU A costs Rs 60 an hour and finishes a training run in 10 hours, Rs 600 in all. GPU B costs Rs 150 an hour and finishes the same run in 3 hours. The run on GPU B costs Rs ____.",
         "450",
         "Compare the cost of the whole job, not the price of an hour.",
         "150 x 3 = Rs 450, less than GPU A's Rs 600. B's hour costs 2.5 times as much, but it needs 3.3 times fewer hours, so the run is cheaper and finishes sooner. The hourly price alone tells you little.",
         topic="cost", level=2),
    # ---------------- security ----------------
    fill("Fill in the blank (one word): giving each person or job only the permissions it needs, and no more, is called the principle of least ____.",
         "privilege",
         "A privilege is a permission to do something.",
         "Under least privilege, a job that only reads one dataset gets read access to that dataset and nothing else. If the job is buggy or taken over, the damage is limited to what it was allowed to do.",
         analogy="A hotel key card opens your room and the lift, not every room and the safe. Losing it is a small problem instead of a disaster.",
         topic="security", level=1),
    tf("If an API key was committed to a Git repository, deleting it from the file in a new commit removes it from the repository's history.", False,
       "Git keeps every earlier version of every file.",
       "The old commit still holds the key and anyone with a copy of the repository can read it. A key that was ever committed must be treated as leaked: revoke it and issue a new one.",
       topic="security", level=1),
    mcq("A training job only needs to read images from one bucket and write checkpoints to another. Which permission set follows least privilege?",
        ["Read on the images bucket and write on the checkpoints bucket, nothing else",
         "Administrator on the whole cloud account, to avoid permission errors",
         "Read, write and delete on every bucket in the project",
         "No permissions at all: the job should use a team member's personal login instead"], 0,
        "List exactly what the job does, then allow exactly that.",
        "Narrow permissions mean a bug or a stolen credential can touch only those two buckets, and cannot delete the dataset. Broad permissions are convenient until the day something goes wrong.",
        topic="security", level=2),
    mcq("A job running on a cloud machine needs to read a bucket. Why is attaching a role to the machine preferred over copying a long-lived access key onto it?",
        ["A role hands out short-lived credentials, so there is no permanent key to leak or forget to rotate",
         "A role makes the bucket public, so no credentials are needed at all on the machine",
         "A long-lived key stops working after one use, so the job would fail on its second read",
         "A role lets the job run faster because permission checks are skipped for machines that have a role attached"], 0,
        "What is the lifetime of each kind of credential if it is stolen?",
        "A role is an identity given to the workload itself. The platform issues it temporary credentials that expire in a short time, so a stolen one soon becomes useless and nothing has to be stored in files or images.",
        analogy="A visitor pass that expires tonight, against a master key that works for ever. Losing the pass is a small matter.",
        topic="security", level=2),
    mcq("Which layout of a model service follows the idea of a network boundary?",
        ["Only the load balancer is reachable from the internet; everything else sits in a private network",
         "Every machine has a public address so that engineers can reach it easily from home or the office",
         "The database is public but protected by a long password that is changed every month",
         "The training machines are public and the load balancer sits in a private network"], 0,
        "Expose the one door users need and nothing else.",
        "Each machine reachable from the internet is something an attacker can probe. Keeping all but the public entry point on a private network removes most of that exposure, whatever passwords are in use.",
        diagram="""
internet --> [ load balancer ]      <- only public door
                   |
        .--------- private network ---------.
        | [ model servers ]  [ database ]   |
        | [ training nodes ] [ buckets ]    |
        '-----------------------------------'
""",
        topic="security", level=2),
    mcq("A data scientist starts a notebook server on a GPU machine with a public address and no password 'just for the afternoon'. Why is this dangerous beyond someone seeing the notebooks?",
        ["A notebook runs any code typed into it, so a stranger gets a shell on the machine, with its cloud permissions and data",
         "Visitors can run cells, but notebook code is sandboxed away from the machine's files and credentials",
         "Search engines will list the notebook, and the extra visitors slow the kernel down for its owner",
         "Nothing more: without the owner's login a notebook can only display its saved results"], 0,
        "What is a notebook, to an attacker?",
        "An open notebook server is remote code execution by design. The visitor can read the data, run crypto-mining on the GPU, and use whatever role the machine has. Keep notebooks on a private network and reach them through an authenticated tunnel or proxy.",
        topic="security", level=3),
    mcq("For convenience, every training job in a company runs with one shared role that can read, write and delete every bucket. A new job has a bug in its clean-up code that deletes 'old files' from the wrong path. What does the role design change about this incident?",
        ["Its reach: the bug can delete any dataset in the company, not only the job's own buckets",
         "Nothing: a bug deletes the same files whatever permissions the job runs with",
         "Its speed: a shared role is checked more slowly, giving engineers time to stop the deletion",
         "Its outcome: the deletion is refused, because a role shared by many jobs is always read-only"], 0,
        "Permissions decide how far a mistake can travel.",
        "Least privilege matters for honest mistakes as much as for attackers. The set of things a credential can touch is its blast radius. With one all-powerful shared role, every bug has the whole company's data within reach; a role limited to the job's own buckets would have confined the damage to them.",
        topic="security", level=3),
    mcq("A training job installs unpinned packages from the public package index at start-up and runs with a role that can read every bucket. A malicious package version is published under a name the job installs. Which pair of controls limits the damage most?",
        ["A role limited to the job's own data, and blocking outbound network access except to approved destinations",
         "Encrypting every bucket at rest, and downloading the packages only over an HTTPS connection",
         "Running the job at night when fewer people are online, and deleting its logs afterwards",
         "A stronger password on the team's dashboard, and more replicas of the job in case one fails"], 0,
        "The malicious code runs as your job. What can your job read, and where can it send it?",
        "Code inside the job has the job's permissions. A narrow role limits what it can read; outbound traffic restricted to approved destinations limits where stolen data and credentials can go. Pinning and verifying dependencies lowers the chance of it happening at all. Encryption at rest does not help, because the job's own role is allowed to read the data.",
        diagram="""
[ training job + bad package ]
     |  reads with the job's role      -> narrow the role
     v
[ buckets ]
     |  sends data out to the internet -> restrict egress
     v
[ attacker's server ]
""",
        topic="security", level=4),
    mcq("Two teams share one Kubernetes cluster, each in its own namespace (a named group of resources). Team A assumes team B's pods cannot reach its internal model server. With no extra configuration, is that right?",
        ["No: by default pods can connect to pods in other namespaces; network policies must be added to block it",
         "Yes: a namespace is a firewall, so traffic between namespaces is always blocked unless a rule opens it up",
         "Yes: pods in different namespaces are always placed on different machines",
         "No, but only because both teams use the same container image"], 0,
        "A namespace separates names and permissions. Does it separate the network?",
        "Namespaces organise resources and scope access rules, but in a standard cluster the pod network is flat: any pod can reach any other. Isolation between teams needs explicit network policies, enforced by the cluster's network layer, and authentication on the service itself.",
        topic="security", level=4),
    # --END--
]
