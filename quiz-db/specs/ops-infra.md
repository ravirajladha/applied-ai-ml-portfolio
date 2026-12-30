# Infrastructure for ML: coverage spec

**Ladder:** L5 · Shipping It › Production ML   ·   **Prerequisites:** ml-basics (train / predict), basic Python and arithmetic, a first idea of what a server and a container are (ops-serving helps but is not required)
**Why it matters for AI/ML:** Every model runs on some machine that someone pays for. Knowing what CPUs, GPUs, memory, storage, containers, Kubernetes and cloud platforms actually do lets you pick the right machine, explain why a job crashed or sat waiting, estimate the bill before it arrives, and keep data and keys safe. This subject is about the machines and platforms underneath training and serving; the serving API itself is in ops-serving.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `compute` | CPU, GPU and memory for training and inference | why GPUs help (many simple cores); VRAM; weights = params x bytes; training needs more memory than inference | dtype sizes (`.nbytes`); out-of-memory -> lower the batch size; why training keeps activations | largest batch that fits (fixed + per-sample memory); data-loading bottleneck (busy CPU, idle GPU); gradient accumulation; optimiser state memory (Adam) | reserved vs allocated GPU memory when a framework caches freed blocks |
| 2 | `storage` | Storage: object, block, file, warehouse and lake | what object storage and block storage are; where a big dataset lives; dataset size arithmetic | warehouse vs lake; schema-on-read; file storage for many machines | many small objects -> shards; read throughput vs GPU demand; objects cannot be edited in place | cross-region reads: latency and transfer charges |
| 3 | `vm-container-serverless` | VMs, containers and serverless | VM vs container (own kernel vs shared kernel); serverless is pay per call | picking serverless for bursty small work; why long GPU training does not fit; image is tied to OS kernel and CPU architecture | packing density (VM overhead vs container); isolation for untrusted code; break-even of always-on VM vs pay per call | per-instance state in serverless (model in a global, in-memory counters) |
| 4 | `kubernetes` | Kubernetes essentials | pod, Deployment (self-healing), Service (stable name) | requests vs limits; memory over limit -> OOMKilled; CPU over limit -> throttled; pods per node from requests | Pending with "Insufficient memory" at low real usage; GPUs are requested as whole units | exit code 137 and CrashLoopBackOff; killed below the limit when request < limit and the node runs short |
| 5 | `autoscaling` | Autoscaling, batch queues and spot machines | horizontal vs vertical; what a spot machine is; checkpoint; what a job queue does | resume point arithmetic; what a checkpoint must contain; checkpoints must go to durable storage | spot vs on-demand cost with rework; scaling a GPU node group to zero for batch work | choosing a checkpoint interval (saving time vs lost work); starvation of large jobs and all-or-nothing (gang) scheduling |
| 6 | `platforms` | Managed ML platforms vs building your own | ML as a service; use an existing API for a common task; what stays your responsibility | the trade-off (unit price and control vs team time); break-even volume; reducing lock-in | total cost including people; when self-hosting wins; data-location rules decide before price | a hosted model can change under you |
| 7 | `edge` | Edge, mobile and browser deployment | why on-device (latency, offline, privacy) | model size vs download budget; in-browser inference; distillation; end-to-end latency with the network trip | energy per inference and battery; slow, fragmented updates | different results across device hardware; per-device testing and fallback |
| 8 | `cost` | Cost and capacity planning | GPU-hours; GPUs x hours x price; utilisation | rupees per 1,000 predictions; machines needed = ceil(load / capacity); utilisation multiplies cost; price x time, not price per hour | imperfect multi-GPU speed-up; estimating a run from samples per second; early stopping in a sweep; on-demand vs committed vs spot | break-even utilisation for reserved capacity; finding idle GPUs behind a bill |
| 9 | `security` | Platform security basics | least privilege; a committed key stays in Git history | narrow permissions for a job; roles with short-lived credentials vs long-lived keys; network boundary | open notebook server = remote code execution; blast radius of a shared all-powerful role | malicious dependency + broad role (narrow role, restrict egress); namespaces are not a network boundary |

## Must-know facts
- A CPU has a few strong cores for varied work; a GPU has thousands of simple cores for the same operation on many numbers at once, which is what matrix maths needs.
- VRAM is the GPU's own memory. If weights plus working data do not fit, the job fails; a faster GPU with the same VRAM does not help.
- Weights memory = parameters x bytes per weight (float32 = 4 bytes, float16 = 2, int8 = 1).
- Training needs far more memory than inference: activations kept for the backward pass, one gradient per weight, and optimiser state (Adam keeps two extra numbers per weight). Activation memory grows with batch size.
- An idle GPU next to a busy CPU means the input pipeline is the bottleneck.
- Object storage: whole objects under keys in a bucket, cheap and elastic, not editable in place. Block storage: a disk normally attached to one machine at a time. File storage: a shared mounted folder.
- Warehouse = structured tables, schema-on-write. Lake = raw files, schema-on-read.
- Millions of tiny objects make training slow; pack samples into shards.
- A VM has its own kernel (strong isolation, slow start). A container shares the host kernel (light, fast start, weaker isolation, tied to the host's kernel type and CPU architecture).
- Serverless: provider runs and scales the function, pay per call, with limits on run time, memory and hardware; memory is per instance and not durable.
- Kubernetes: pod = smallest unit; Deployment keeps N replicas alive; Service = stable name in front of changing pods.
- The scheduler places pods by requests, not by live usage. Limits are enforced at run time.
- Over the memory limit a container is killed (OOMKilled, exit code 137). Over the CPU limit it is throttled.
- Horizontal scaling adds copies; vertical scaling makes one machine bigger.
- Spot / preemptible machines are cheap and can be reclaimed at short notice: use them only for work that checkpoints to durable storage.
- A checkpoint for exact resume holds weights, optimiser state and step (schedule position).
- Managed services cost more per unit and less in people; self-hosting has high fixed cost and wins at steady high volume. Count people's time and idle hours.
- Edge deployment buys latency, offline use and privacy, and pays in small memory, battery, download size and slow updates.
- Cost = GPUs x hours x price. Cost per prediction = hourly price / predictions per hour / utilisation. Machines needed = ceil(load / capacity).
- Secrets stay out of code, notebooks and images; a leaked key is revoked and replaced. Prefer roles with short-lived credentials, least privilege, and private networks with one public entry point.

## Common traps (each one must have at least one question)
- "Out of memory, so I need a faster GPU" -> memory and speed are separate; lower the batch size or get more VRAM.
- "It fits for inference, so it fits for training" -> training keeps activations, gradients and optimiser state.
- Dividing all of VRAM by per-sample memory -> forgets the fixed share for weights and optimiser.
- GPU at 30% and blaming the GPU -> the CPU input pipeline is starving it.
- `nvidia-smi` shows more than the framework says is allocated -> cached (reserved) memory, not necessarily a leak.
- Training from millions of small objects -> per-request overhead; use shards.
- Appending to a large object -> the whole object is rewritten.
- Reading a dataset across regions every epoch -> slow and billed per GB.
- "A container is a small VM" -> it shares the host kernel.
- "An image runs anywhere" -> it is built for one kernel type and CPU architecture.
- Long GPU training on serverless -> run-time, memory and hardware limits.
- Keeping state in a serverless function's memory -> each instance has its own, and it vanishes.
- "Over the CPU limit the container is killed" -> it is throttled; memory is what gets you killed.
- Pod Pending while the node looks half empty -> requests are reserved whether used or not.
- Request far below the limit -> the pod can be killed below its limit when the node runs short.
- Asking for half a GPU -> GPUs are whole units by default.
- Checkpoints on the spot machine's local disk -> lost with the machine.
- Checkpointing weights only -> optimiser and schedule restart.
- Checkpointing as often, or as rarely, as possible -> both waste time; the best interval is in between.
- A full cluster that never runs the large job -> starvation; needs reservation and all-or-nothing start.
- Comparing an API with self-hosting on hardware price alone -> people's time and idle hours are missing.
- Sending regulated data to an outside API because it is cheaper -> the data rule decides first.
- Assuming a hosted model never changes -> pin versions and keep a regression set.
- "The cloud model is faster because its compute time is lower" -> the network trip counts.
- Treating an on-device model like a server deploy -> versions linger for months.
- Choosing the GPU with the lowest hourly price -> job cost is price x time.
- Costing a service at full load -> divide by utilisation.
- "4 GPUs = a quarter of the time" -> speed-up is usually less, so GPU-hours rise.
- Rounding machines down -> work left undone; round up.
- Reserving capacity for the peak -> paying all year for idle machines.
- Deleting a committed key in a new commit -> still in history; rotate it.
- One shared all-powerful role -> every bug or leak reaches everything.
- An open notebook server -> remote code execution with the machine's permissions.
- "Namespaces isolate teams on the network" -> pods can reach each other by default.

## Interview angle
- **"Your training job dies with CUDA out of memory. What do you do?"** Separate fixed memory (weights, gradients, optimiser state) from per-sample memory (activations). Lower the batch size and use gradient accumulation to keep the effective batch, use fewer bytes per number (mixed precision), or move to a GPU with more VRAM. A faster GPU with the same memory changes nothing.
- **"VM, container or serverless for this workload?"** Ask how long it runs, how big it is, how bursty it is and how much isolation it needs. Short, small, stateless and bursty: serverless. Long-running services and training: containers on machines you pick. Untrusted code or hard tenant separation: VMs. Many systems use containers inside VMs.
- **"A pod keeps restarting. How do you debug it?"** Read the last state: OOMKilled / exit code 137 means it went over its memory limit (or the node ran out and it was above its request). Compare real peak memory with requests and limits, bound what one request can use, and set the request close to real need. CPU limits only slow a container down.
- **"How would you cut the training bill?"** Measure utilisation first: idle notebooks and nodes that never scale down are usually the biggest waste. Then run restartable jobs on spot with checkpoints to durable storage, scale GPU node groups to zero between batches, stop bad trials early, and commit only to capacity that is busy most of the month.
- **"Build or buy?"** Buy (API or managed platform) while volume is low or uncertain and the team is small. Build when volume is high and steady, the team can run production systems, or data-location rules or latency needs rule out a third party. Compare total cost, including people, and keep the pieces portable.
- **"How do you keep a training platform secure?"** No secrets in code, notebooks or images; workloads use roles with short-lived credentials scoped to their own data; machines sit in a private network with one public entry point; outbound traffic and dependencies are controlled; leaked keys are revoked, not just deleted.

## Source material
To be added.
