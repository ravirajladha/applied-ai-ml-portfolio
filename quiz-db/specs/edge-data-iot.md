# Edge Data & IoT Integration (M3, S5-S6): coverage spec

**Ladder:** Machine Learning on the Edge (AIMLCZG535) › Module 3 Edge Data & IoT Integration   ·   **Prerequisites:** edge-foundations (pipeline stages, decision framework), edge-hardware (device tiers), basic Python/NumPy
**Why it matters for AI/ML:** An edge model is only as good as the data path that feeds it. Module 3 covers how sensor data is ingested, windowed, turned into features on the device, fused, stored and shipped (MQTT, Kafka, REST, gRPC), and why sending features instead of raw samples is the core economic argument for edge AI. The mid-sem papers test it with by-hand bandwidth and cost calculations, MQTT QoS handshakes and streaming-window arithmetic.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `ingestion` | Edge data ingestion, preprocessing and storage | sampling rate, sample size in bytes, timestamps | Nyquist and aliasing, ring buffers, consistent normalisation | store-and-forward under patchy links, flash wear and retention | clock skew, event time vs arrival time, edge storage budgets |
| 2 | `bandwidth` | Raw vs feature bandwidth and cost | bytes = rate x 4 B x 86,400 | raw daily MB and cost; feature daily MB | reduction ratio = window / bins; MB vs MiB convention | the cost argument vs the latency/privacy argument; "compute where the data is" |
| 3 | `feature-extraction` | On-device feature extraction and transformation | what a feature vector is; RMS, FFT | FFT bins and resolution fs / N; band energies | feature pipeline must match training exactly; window length vs resolution | choosing features for a slow-wear signal; DSP cost on an MCU |
| 4 | `windows` | Streaming windows (tumbling, sliding/hopping, session) | the three window names | inferences per minute = 60 / step; overlap | which window for gradual wear vs bursts vs sessions | Azure hopping vs sliding naming; detection delay; compute cost of overlap |
| 5 | `event-driven` | Event-driven pipelines and streaming analytics | event vs polling | threshold triggers, cascades, wake-on-event | back-pressure, late and out-of-order events | watermarks, exactly-once effects, designing an event pipeline |
| 6 | `fusion` | Data fusion techniques | combining sensors | early vs feature-level vs late fusion | time alignment and resampling; inverse-variance weighting | Kalman/complementary filter intuition; failure of one modality |
| 7 | `storage-queues` | Lightweight databases and message queues | SQLite, time-series DB | local queue / buffer for offline periods | choosing SQLite vs TSDB vs ring buffer; queue sizing | durability vs flash wear; brokerless (ZeroMQ) vs broker |
| 8 | `mqtt` | MQTT protocol and QoS | publish/subscribe, broker, topic | QoS 0/1/2 guarantees and handshakes (PUBACK; PUBREC/PUBREL/PUBCOMP) | wildcards, retained messages, LWT, keep-alive, effective QoS = min | message counts per QoS, duplicates under QoS 1, persistent sessions |
| 9 | `protocols` | MQTT vs Kafka vs REST vs gRPC | what each is for | pub/sub vs request/response; footprint | Kafka log and replay vs MQTT broker; gRPC streaming | choosing a protocol per tier of an edge-to-cloud path |
| 10 | `edge-analytics` | Edge analytics frameworks (EdgeX, Azure Stream Analytics) | what an edge analytics service does | EdgeX device/core/app services; ASA on IoT Edge | SQL-like window queries, rules engine (eKuiper) | where analytics runs vs where the model runs |
| 11 | `use-cases` | Use cases and fleet data volumes | predictive maintenance, robotics, IIoT | fleet daily volume per vehicle and total | cheap transmission is not the same as viable | vendor proposals that fail on latency, connectivity or confidentiality |
| 12 | `pipelines` | Data pipelines, storage architectures and dataset management | batch vs stream; ETL letters; records, features, labels, metadata | ETL vs ELT; database vs warehouse vs lake; feature store offline vs online; data versioning | training-serving skew; drift and continuous collection | hybrid ETL-at-edge / ELT-in-lake under storage limits |

## Must-know facts
- Raw daily bytes = sampling rate (Hz) x bytes per sample x 86,400 s. A 32-bit float is 4 bytes. The course uses 1 MB = 10^6 bytes.
- Features per day = (rate x 86,400 / window samples) windows x bins x 4 B. Reduction ratio = window samples / bins per window (1,024 / 32 = 32x).
- "Compute where the data is" (data gravity): move the computation to the sensor and ship the small result, not the big raw stream.
- Nyquist: sample at more than twice the highest frequency you need, or high frequencies alias into low ones.
- An N-point FFT at sampling rate fs has frequency resolution fs / N and N/2 useful bins; band energies compress those bins further.
- Preprocessing and feature extraction on the device must be the same code and constants as in training.
- Tumbling windows: fixed size, no overlap (step = size). Sliding/hopping windows: fixed size, step < size, overlap. Session windows: close after an inactivity gap, variable length.
- Results per minute = 60 / step in seconds (30 s window, 5 s step -> 12 per minute).
- MQTT QoS 0 = at most once (PUBLISH only); QoS 1 = at least once (PUBLISH -> PUBACK, duplicates possible); QoS 2 = exactly once (PUBLISH -> PUBREC -> PUBREL -> PUBCOMP).
- MQTT effective delivery QoS = min(publisher QoS, subscription QoS). `+` matches one topic level, `#` matches all remaining levels and must be last.
- Retained message: the broker stores the last one per topic and gives it to new subscribers. Last Will and Testament: the broker publishes it when a client drops without a clean DISCONNECT.
- Kafka is a partitioned, replicated, replayable log for edge servers and cloud; MQTT is a lightweight broker protocol for constrained devices; REST is request/response over HTTP; gRPC is HTTP/2 + protobuf with streaming.
- Fusion levels: early (raw data), feature-level (intermediate), decision-level (late). Sensors must be time-aligned before early fusion.
- Inverse-variance weighting gives the minimum-variance combination of two independent noisy readings.
- EdgeX Foundry: device services -> core services (core data, metadata, command) -> application services, with eKuiper as the rules/analytics engine. Azure Stream Analytics runs SQL-like window queries in the cloud or as an IoT Edge module.
- Store-and-forward: buffer locally while offline, forward when the link returns; size the buffer from data rate x longest outage.
- Low transmission cost does not make a cloud-only design viable: latency deadlines, connectivity and confidentiality can still force edge inference.

## Common traps (each one must have at least one question)
- Forgetting the 86,400 seconds per day, or using 3,600 -> answer off by 24x.
- Using bits instead of bytes, or 1 byte per float -> off by 4x or 8x.
- Mixing MiB (2^20) with the course's MB (10^6) -> 1,648 vs 1,728 MB.
- Reduction ratio computed as bins / window or from total bytes with the wrong window count.
- Inferences per minute computed as 60 / window size instead of 60 / step.
- Thinking a tumbling window catches slow trends as well as a sliding one -> it reports less often and splits events at boundaries.
- QoS 1 assumed to be exactly once -> duplicates when PUBACK is lost; consumers must be idempotent.
- QoS 2 assumed to be free -> four packets and broker state per message.
- Publishing at QoS 2 but subscribing at QoS 0 -> delivered at QoS 0.
- `#` placed in the middle of a filter -> invalid.
- Retained message confused with a queued message -> only the last one per topic is kept.
- Kafka put on a microcontroller -> too heavy; MQTT (or MQTT-SN) at the device, Kafka at the edge server/cloud.
- "Transmission is cheap, so the cloud proposal is viable" -> the papers' fleet numbers are tiny; the proposal fails on deadline and confidentiality.
- Training features computed with one FFT size and deployment with another -> silent accuracy loss.
- Early fusion of unsynchronised streams -> misaligned samples.
- Counting Edge Impulse windows as sample / window (tumbling) -> a 10 s sample with a 2000 ms window and 80 ms increase gives 101 windows; a 2 s sample gives 1.
- "Send features, not raw" applied to heavily overlapping windows -> 39 float features every 80 ms (1,950 B/s) cost more than the raw 62.5 Hz x 3-axis stream (750 B/s); send labels/events instead.
- Feeding raw accelerometer samples to the Edge Impulse .tflite -> its input is the DSP block's feature vector; the DSP runs outside the model.
- Zero-padding treated as neutral -> an accelerometer at rest reads ~9.8 m/s² on the gravity axis, so padded zeros add a step artefact.
- Random train/test split of overlapping windows -> near-duplicate windows leak into the test set; split by recording.
- "JSON is a fixed ~1.8x of binary" -> JSON size depends on the values (MNIST's zeros give 5,687 B, a random image ~15.7 KB); uint8 bytes are exact only for integer-valued data.

- Retrying a malformed message like a timeout -> it fails every time; transient errors get backoff retries, poison messages go to a dead-letter queue.
- Feature store stores swapped -> offline store = bulk history for training; online store = low-latency freshest values for inference.
- "Last 60 messages" used on device for a feature trained as "last 60 seconds" -> training-serving skew.
- Per-window min-max scaling on the device -> erases amplitude (e.g. a 3x wear signal); reuse the training scaler's constants.
- Queue drain time computed as backlog / consumer rate -> new data keeps arriving, so divide by (capacity - normal inflow).
- "MQTT = Message Queuing ..., so the broker keeps a queue" -> MQTT is not an acronym in the standard; the broker keeps only retained and persistent-session messages.

## Interview angle
1. **"Why not stream raw vibration data to the cloud?"** 5 kHz x 4 B x 86,400 = 1.73 GB/day per sensor; 32 FFT bins per 1,024 samples cuts it 32x. Compute where the data is, send features or alerts.
2. **"Explain MQTT QoS levels."** 0 fire-and-forget; 1 PUBLISH/PUBACK, at least once, duplicates possible; 2 four-way PUBREC/PUBREL/PUBCOMP, exactly once, costliest. Pick 1 with idempotent consumers for most telemetry.
3. **"Tumbling or sliding window for bearing wear?"** Sliding: 30 s window, 5 s step gives 12 overlapping results per minute, a smooth RMS trend and no boundary splits.
4. **"MQTT or Kafka?"** MQTT from devices to the gateway (small footprint, QoS, LWT); Kafka from the gateway/edge server to the cloud when you need durable replayable streams and many consumers.
5. **"How do you fuse a camera and a radar?"** Time-align, then choose early, feature-level or late fusion by bandwidth, synchronisation and robustness to one sensor failing.

## Source material
- Handout (`edge-src/handout.txt`), session 5 (Edge Data & IoT Integration I): edge data ingestion, preprocessing and storage; event-driven pipelines and streaming analytics; data fusion techniques; on-device feature extraction and transformation (T1 Ch 5, 7; R1 Ch 6).
- Handout, session 6 (Edge Data & IoT Integration II): lightweight databases and message queues; communication protocols MQTT, Kafka, REST APIs, gRPC; edge analytics frameworks EdgeX Analytics Services and Azure Stream Analytics; use cases predictive maintenance, robotics, industrial IoT (T1 Ch 5, 7; R1 Ch 4).
- Lab experiment 3 (M3): simulate real-time IoT data ingestion via MQTT and perform on-device inference for anomaly detection.
- Mid-sem Jun 2026 Set 1 Q2: 5,000 Hz, 32-bit floats, $0.15/MB -> 1,728 MB and $259.20/day raw; 32 FFT bins per 1,024-sample window -> 54 MB and $8.10/day; 32x reduction; the architectural principle.
- Mid-sem Jun 2026 Set 2 Q2: 8,000 Hz, $0.12/MB -> 2,764.8 MB and $331.78 raw; 64 bins per 2,048 samples -> 86.4 MB and $10.37; 32x.
- Mid-sem Set 1 Q1(e): the three MQTT QoS levels with their guarantees and message exchanges.
- Mid-sem Set 2 Q1(e): the three streaming window types; 2,000 Hz bearing vibration, 30 s window and 5 s step -> 12 inferences per minute, sliding window, why better than tumbling for gradual wear.
- Mid-sem Q3 (both sets): fleet volumes. Trawlers: (1 + 0.25) Hz x 4 B x 86,400 = 0.432 MB/vessel/day, 77.76 MB for 180 vessels, ~₹7/day. Tankers: (2 + 1) Hz -> 1.0368 MB/truck, 155.52 MB for 150 trucks, ~₹10.89/day. Both are cheap; the vendor proposals fail on deadline, connectivity and confidentiality, not cost.
- **Exam patterns:** the bank mirrors these with new scenarios and numbers: raw vs feature MB and cost per day, the reduction ratio, results per minute = 60 / step, QoS handshake packet counts, and fleet volume totals with a "cheap but not viable" twist. MB = 10^6 bytes throughout, as the papers' numbers imply.
- **Standard practice (no slides exist):** Nyquist and aliasing, ring buffers, store-and-forward, FFT resolution, fusion levels and inverse-variance weighting, Kalman/complementary filters, event time and watermarks, MQTT details beyond QoS (wildcards, retained messages, LWT, keep-alive, effective QoS, MQTT 5 shared subscriptions), Kafka/REST/gRPC trade-offs, EdgeX Foundry service layers and eKuiper, Azure Stream Analytics window functions (where Azure's "hopping" is the course's "sliding" and Azure's own "sliding" window is event-triggered), SQLite and time-series databases are written from T1 Ch 5/7, protocol specifications and vendor documentation.
- **Gap flagged:** the handout names "EdgeX Analytics Services" but gives no detail; questions use the EdgeX Foundry architecture (device, core, application services, eKuiper rules engine) as documented by LF Edge.

## Lab 1 top-up (Dec-2026)
- **Source:** Lab Experiment 1 (EC-1) Task 2, the Edge Impulse magic wand (`quizdb-tools/edge-src/lab1/brief.txt`; the learner's `task2-edge-impulse/GUIDE.md` and report §7): phone accelerometer at 62.5 Hz, 2 s samples, 20 per class (idle, up-down, left-right, circle), 80/20 split, 2000 ms window with 80 ms increase and zero-pad, Spectral Analysis (low-pass filter, FFT length 16), feature explorer, Dense classifier, int8 .tflite in Netron (input = spectral features, not raw), cloud Live classification vs on-phone WebAssembly (airplane mode). Task 2's measured numbers are not filled in yet, so the questions test concepts only. Also Task 1's payload formats (JSON 5,687 B vs float32 3,136 B vs uint8 784 B, Extension E step C5).
- **Added 20 questions** (L1 6, L2 7, L3 4, L4 3; 9 mcq, 5 out, 3 tf, 3 fill), tagged `ingestion`, `windows`, `feature-extraction`, `bandwidth`, `use-cases` (no new topic): samples per axis, windows per sample and overlap, zero-padding's gravity artefact, why spectral features suit repetitive gestures, FFT-16 bin spacing at 62.5 Hz, the low-pass filter, what circle vs up-down looks like (two axes 90° apart), a simulated up-down spectrum, the feature explorer, the DSP outside the .tflite, the 80/20 split and window leakage, cloud live classification vs WebAssembly, airplane mode, raw vs features vs labels bandwidth with overlapping windows, JSON vs binary payload size, and why uint8 pixels are lossless.
- **Material slips:** none in Task 2 itself; the one Task 1 point used here is that JSON payload size is content-dependent, so the brief's "≈ 6 KB of JSON per request" holds for a mostly-zero MNIST digit, not for images in general.

## Slides top-up (Dec-2026)
- **Decks used** (`quizdb-tools/edge-src/combined/edge-data-iot.txt`): "Edge Data & IoT Integration I" (pages 247-273, AI at the Edge Ch 4 and 7) and "Edge Data & IoT Integration II" (274-296, Edge AI: Convergence of Edge Computing and AI, Applied Edge AI, EdgeX and Microsoft docs).
- **Added 35 questions** (L1 7, L2 10, L3 11, L4 7; 16 mcq, 7 out, 7 tf, 5 fill; 6 diagrams, 5 analogies): dataset anatomy (records, features, labels, metadata), batch vs stream, ETL vs ELT, database vs warehouse vs lake, feature store offline/online and training-serving skew, data versioning, drift and continuous collection, overlapping windows and the probability that an event fits one window, retries with capped backoff vs dead-letter queues, downsampling with and without a moving-average low-pass, band-pass filtering, cooperative / complementary / competitive fusion, align-scale-combine with linear-interpolation upsampling, feature scaling (min-max, and per-window scaling erasing amplitude), lightweight DB rule of thumb, queue backlog and drain time, Kafka replay vs MQTT, Mosquitto port 1883, eKuiper in EdgeX's supporting services, the EdgeX vs ASA comparison, gRPC per-event calls from a stream processor, the four maintenance eras, the fused health metric, the IIoT three-layer architecture and hybrid ETL/ELT under edge storage limits.
- **New topic:** `pipelines` (data pipelines, storage architectures and dataset management) for the slides' ingestion-architecture material that did not fit `ingestion` or `storage-queues`.
- **The slides now confirm** the "Standard practice" items above on windows (including ASA's tumbling / hopping / sliding / session functions), MQTT QoS, Kafka as a replayable log bridged from MQTT, REST for the control plane, gRPC for model serving, EdgeX's service layers with eKuiper as the rules engine, and ASA on IoT Edge as a Docker module. They add error handling, feature stores, ETL/ELT, lakes, versioning and drift, which the bank had not covered. The slides do not cover watermarks, MQTT wildcards/LWT or inverse-variance weighting explicitly, so those stay standard practice.
- **Material slips:** (1) MQTT is expanded as "Message Queuing Telemetry Transport"; the name came from IBM MQ Series ("MQ Telemetry Transport") and the OASIS standard treats MQTT as a name, and the broker is not a message queue; (2) "Redis (embedded mode)" in the lightweight-DB table: Redis runs as a separate server process, not in-process like SQLite or RocksDB; (3) the "EdgeX vs Azure Stream Analytics" table's row labels are shifted by one row ("Vendor lock-in: Rules engine", "Best fit: None"); (4) the fusion slide says alignment is "typically by upsampling the lower-frequency signal" while the resampling slide says "downsampling the faster one is often computationally cheaper": both are valid, the deck does not reconcile them; (5) the predictive-maintenance framework fuses sensors "via weighted variance", most likely meaning inverse-variance weighting; (6) Kafka is contrasted with "MQTT's fire-and-forget model", which ignores MQTT QoS 1/2 (the real difference is replayable retention); (7) SQLite is said to run "on microcontrollers with enough flash"; in practice it needs a filesystem/VFS layer and is uncommon below Linux-class devices.
