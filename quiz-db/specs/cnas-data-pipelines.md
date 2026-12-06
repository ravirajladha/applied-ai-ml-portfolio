# Data Science & DataOps Pipelines (S4-S5): coverage spec

**Ladder:** API-driven Cloud Native Solutions (AIMLCZG549) › Data Science & DataOps Pipelines (S4-S5)   ·   **Prerequisites:** cnas-apis (REST, JSON), cnas-cloudnative (DevOps, CI/CD); ml-data for general data preparation
**Why it matters for AI/ML:** Every model sits on a data pipeline. Sessions 4-5 build an API-driven, cloud-native data pipeline: the big data Vs that make it hard, the data science process that structures the work (Big Data Analytics Life Cycle, SEMMA, CRISP-DM), DataOps as DevOps applied to data, Prefect as the orchestrator (flows, tasks, retries, caching, deployments, Prefect Cloud REST API) and GitHub Actions as the CI that triggers it. Lab: an API-based data pipeline with DataOps.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `big-data-vs` | Characteristics of big data (the 5 Vs) | name the five Vs | match a scenario to the V; velocity drives volume | size a sensor stream by hand; veracity and provenance | value vs aggregation trade-off (raw vs aggregated IoT readings) |
| 2 | `ds-foundations` | Data science definitions, supporting technologies, hierarchy of needs | data science as the study of data, storytelling | the four supporting technologies; DS/AI/ML convergence | hierarchy of needs: why AI sits on top of collect/store/clean | hidden technical debt: ML code is a small box |
| 3 | `ds-process` | Data science methodologies (CRISP-DM, DASC-PM, BDA life cycle, SEMMA) | the four methodologies the slides list | CRISP-DM's six phases | SEMMA vs CRISP-DM: what SEMMA leaves out | picking a methodology for a project |
| 4 | `bda-lifecycle` | Big Data Analytics Life Cycle and the cardiac-surgery case study | the nine stages in order | what each stage does in the case study | which role owns a stage; acquisition vs extraction vs cleansing | spotting a stage done in the wrong order (leakage, utilisation before validation) |
| 5 | `semma` | SEMMA as a data-science process and the Covid discharge case | expand the acronym | what happens in each step | classify activities (PCA, partitioning, correlation) into steps | the slide's Covid mapping vs the standard SEMMA mapping |
| 6 | `dataops` | DataOps: need, challenges, definition, architecture, automation, tools | DataOps in one line | DataKitchen's formula; DevOps concepts reused | why data is harder than code; canonical and functional architecture; automated data tests | designing DataOps checks for a pipeline; tool choice |
| 7 | `pipeline-stages` | Pipeline stages: ingestion, (pre)processing, storage, integration, monitoring and alerting, scalability and reliability | name the stages | batch vs streaming ingestion; storage choices | idempotent ingestion, freshness alerts, chunking | reliability design: retries plus idempotency, backfills |
| 8 | `prefect-core` | Prefect: flows, tasks, architecture, folder structure | @flow and @task | flow vs task vs run; local server vs Prefect Cloud | the architecture (account, workspace, API key, deployment, schedule, runs); hybrid model | one deployment and one main flow for the DS project |
| 9 | `prefect-ops` | Prefect retries, caching, deployments, REST API | what a retry is | retries and retry_delay_seconds; caching by inputs | retry timing and cache expiry by hand; deployment run naming | retry vs non-idempotent side effects; reading run states from the REST API |
| 10 | `github-actions` | CI with GitHub Actions | what GitHub Actions is | workflow, event, job, runner, step, action | the main.yaml triggers, secrets, job ordering with needs | flaws in a workflow (secrets in plain text, wrong trigger, jobs not sharing files) |
| 11 | `reliable-pipelines` | Reliable pipelines in production: contracts, incremental runs, idempotency, release | data contract; raw/validated/curated zones; feature flags | safe vs breaking schema changes; parameters vs config vs secrets | watermark/checkpoint order; partition backfills; retry classes | shadow vs canary; promote one artifact; concurrency limits for backfills |
| 12 | `pipeline-observability` | Quality gates, observability, SLOs, lineage and incident response | the five quality gates; quarantine | the five observability dimensions | error budget by hand; RPO vs RTO | fatal vs warning gates; 'proven' in the readiness review |

## Must-know facts
- The five Vs: Volume (too big for one machine), Velocity (how fast it is generated), Variety (structured, semi-structured, unstructured), Veracity (accuracy, provenance, noise), Value (usefulness, tied to veracity and sometimes to speed of processing).
- High velocity makes volume pile up in a short time.
- Supporting technologies for data science: powerful algorithms (transformers), open-source tools (Python), cloud computing (speed, accuracy, cost) and cheap storage.
- The data science hierarchy of needs: collect -> move/store -> explore/transform -> aggregate/label -> learn/optimize. AI is the top of a pyramid that needs reliable data plumbing first.
- The slides list four methodologies: CRISP-DM, DASC-PM, the Big Data Analytics Life Cycle and SEMMA (for ML projects).
- Big Data Analytics Life Cycle: business case evaluation -> data identification -> data acquisition and filtering -> data extraction -> data validation and cleansing -> data aggregation and representation -> data analysis -> data visualization -> utilization of analysis results.
- SEMMA (SAS): Sample, Explore, Modify, Model, Assess. It covers model development only; it has no business-understanding or deployment phase (CRISP-DM has both).
- DataOps = Agile practices + Lean thinking + Data analytics + DevOps (DataKitchen). It reuses Git, CI, CD, monitoring/logging and a culture of collaboration.
- DataOps automation orchestrates, tests and monitors the pipeline: check data for anomalies, notify on test failures, show metrics on a dashboard.
- Tools: Apache Airflow, Prefect (+ Prefect Cloud), Dagster (open source); DataKitchen, Unravel (commercial).
- Prefect turns Python functions into a flow (@flow) made of tasks (@task). Each execution is a flow run / task run. A deployment adds a schedule or trigger to a flow and is run as 'flow-name/deployment-name'.
- Prefect Cloud keeps the metadata (runs, states, logs, schedules) in an account and workspace reached with an API key; your code and data run on your own infrastructure. `prefect server start` runs the same API locally.
- Retries: `@task(retries=3, retry_delay_seconds=10)` re-runs a failed task; a list of delays gives a custom backoff. Retrying is only safe if the task is idempotent.
- Caching: a cache key (for example from the task inputs) lets a later call reuse the stored result instead of running again, until the cache expires.
- GitHub Actions: a workflow (.github/workflows/*.yml) is triggered by events (push, pull_request, schedule, webhook); it has jobs; each job runs on a runner (a fresh GitHub-hosted VM) and has steps; a step is a shell command (run) or an action (uses).
- Jobs run in parallel by default and do not share a file system; `needs:` orders them. Secrets go in `${{ secrets.NAME }}`, never in the YAML.
- DataOps (new deck): five operating principles (collaboration, automation, quality built in, fast feedback, continuous improvement); a six-stage lifecycle loop (Plan, Develop, Integrate, Release, Operate, Improve); Gartner: a collaborative data-management practice improving communication, integration and automation of data flows.
- Quality gates: schema, completeness, validity, uniqueness, reconciliation; release rule = fail fast, quarantine, notify the owner. Observability: freshness, volume, distribution, lineage, reliability.
- Reproducible runs version five things: code, data, environment, parameters, metadata.
- Prefect core concepts: flow, task, deployment, work pool (orchestration-to-infrastructure bridge), worker (polls the pool, starts runs), state. With `.serve()` the serving process executes the runs; Prefect Cloud only schedules and records.
- Retry transient failures (network, 429/503, timeouts) with backoff and a cap; escalate data-quality, code, capacity and dependency failures. Cache keys = code + parameters + input versions.
- Incremental runs: checkpoint (watermark) only after successful publication. Partition by time/business key so a backfill rebuilds only the affected range; limit concurrency to protect databases.
- Release: build one artifact, promote it (never rebuild); rolling, blue-green, canary, shadow (outputs unused), feature flags (deploy vs activate). SLO error budget = runs x (1 - SLO). RPO = data you can lose, RTO = time you can be down.

## Common traps (each one must have at least one question)
- Veracity confused with variety -> veracity is accuracy and trust, variety is the forms of data.
- Treating volume and velocity as unrelated -> high velocity is what makes volume explode.
- Thinking SEMMA covers the whole project -> it has no business understanding and no deployment phase.
- Doing feature selection or scaling on the whole dataset before Sample's train/test partition -> leakage.
- Data acquisition vs extraction mixed up -> acquisition gathers and filters records, extraction pulls the needed fields.
- Assuming data can be CI/CD'd exactly like code -> data changes without a commit, environments are hard to reproduce, exploration is iterative.
- Believing a retry is always safe -> a non-idempotent task (send SMS, insert row) repeats its side effect.
- Expecting a cached task to see new source data -> the cache key ignores what it does not hash.
- Thinking Prefect Cloud runs your code -> it orchestrates and stores metadata; your worker or process runs the code.
- Assuming two jobs in a workflow share files -> each job gets a fresh runner; use artifacts or put steps in one job.
- Hard-coding the Prefect API key in main.yaml -> use repository secrets.
- Believing `on: push` with `branches: [main]` runs for a push to a feature branch -> it does not.
- Retrying a data-quality failure (missing column) -> it fails identically; fail fast and escalate.
- Saving the watermark before publishing -> a crash silently loses the batch.
- Counting a Late (still Scheduled) run as a failed run in a reliability report -> it is an executor/queue problem, not a run failure.
- Expecting `.serve()` runs to continue when the laptop sleeps -> runs go Late; use a work pool and an always-on worker.
- Rebuilding the artifact for production -> what ships is not what was tested.
- Using canary when no customer may be affected -> only shadow has zero consumer impact.

## Interview angle
1. **"What is DataOps and how is it different from DevOps?"** DevOps applied to data pipelines, plus Agile, Lean and analytics. The extra difficulty is that data changes on its own: you test the data at every stage, not only the code.
2. **"Why use an orchestrator like Prefect instead of cron + scripts?"** Retries, caching, logging, state tracking, schedules, a UI and an API for runs; a failing step is visible and re-runnable instead of a silent cron failure.
3. **"How do you make a pipeline reliable?"** Idempotent tasks (upserts, dedupe keys), retries with backoff, data tests between stages, freshness and volume alerts, and the ability to backfill.
4. **"SEMMA vs CRISP-DM?"** SEMMA is the model-building core (sample, explore, modify, model, assess); CRISP-DM wraps it with business understanding and deployment.
5. **"How would CI trigger a data pipeline?"** A GitHub Actions workflow on push to main installs dependencies, logs in to Prefect Cloud with a secret API key and runs the deployment.

## Source material
- Slides (old batch, p98-146): the five Vs with the IoT air-pollution aggregation example; data science definitions (study of data, storytelling, all aspects from collection to insight); supporting technologies; the DS/AI/ML convergence and key-takeaway slides including "Hidden Technical Debt in ML Systems"; the data science hierarchy of needs (image only).
- Slides: the four methodologies (CRISP-DM, DASC-PM, Big Data Analytics Life Cycle, SEMMA); the nine-stage Big Data Analytics Life Cycle and the case study "Predicting Patient Survival After Cardiac Surgery" with each stage's objective, activities and role.
- Slides: SEMMA steps and the Covid patient discharge case (1,233 patients, 2nd wave Apr-Jun 2021; univariate/bivariate exploration with Pearson and chi-square; PCA; seven X variables; seven classifiers; Random Forest best at 92%).
- Slides: need for DataOps, data teams' challenges and bottlenecks, the DataKitchen definition, the DevOps concepts reused, the canonical and functional architectures (images), automation, tools.
- Slides: Prefect (Python-only orchestration, local server vs Prefect Cloud, architecture: account ID, workspace ID, API key, deployment, schedule/trigger, flow, tasks, runs), the DS project as one deployment with one main flow and tasks (ingestion, pre-processing, EDA, analysis, visualization), the folder structure, the Prefect Cloud REST API (deployment and flow details); GitHub Actions concepts and the course's main.yaml.
- Handout (S4-S5): API-driven cloud-native data pipeline with ingestion, (pre)processing, storage, integration, monitoring and alerting, scalability and reliability; lab: API-based data pipeline with DataOps.
- No past papers; scenario style modelled on BITS WILP papers (Bengaluru food delivery, Pune smart-city, agritech cooperative, ₹ costs, by-hand computations).
- **Standard practice (slides thin or image-only):** the hierarchy of needs levels (Rogati), CRISP-DM phases, the canonical/functional DataOps architecture (DataKitchen: production and development pipelines, automated tests at each stage), the pipeline-stage questions (batch vs streaming, idempotent ingestion, freshness alerts, backfills), Prefect retries/caching/deployments/states/hybrid model and GitHub Actions job isolation, `needs`, secrets and triggers (Prefect and GitHub documentation). Snippets simulate Prefect behaviour in plain Python; nothing imports prefect.
- **Course-material notes:** the Covid SEMMA slide puts "Feature Engineering, Subset selection" under Model; in standard SEMMA, creating and selecting variables is Modify (the slide's own Modify definition says so). The GitHub Actions slide says "each job runs inside a container"; on GitHub-hosted runners a job runs directly on a fresh VM unless the job sets `container:`. The main.yaml's `prefect deployment run ... --workspace-key` flag is not a documented Prefect CLI option; the workspace is selected at `prefect cloud login`. The YAML also uses old action versions (checkout@v2, setup-python@v2).

### Current-batch top-up (Dec-2026)
46 questions added (100 -> 146) and two topics (`reliable-pipelines`, `pipeline-observability`). They test only what is new in this semester's material:
- Lecture 4 (`lec4.txt`, transcript S4, CS04 notes): the big data workflow (collection, storage, processing, analysis, analytics; 'storing data creates no value'), data science vs AI/ML/DL (a DS project can have no ML), the hidden-technical-debt categories (data dependencies scenario). The rest of the deck repeats the old one and was not re-asked.
- Lectures 5-6, slides 1-21 (transcript S5, CS05 notes): the five DataOps operating principles, the six-stage DataOps lifecycle, 'DataOps is a team sport' roles, the Gartner definition next to DataKitchen's, quality gates and the release rule (fail fast, quarantine, notify), the five observability dimensions, the five things to version for reproducible runs, governance.
- Slides 22-41: Prefect core concepts (work pool, worker, state), build-a-flow and deploy-a-scheduled-flow steps (worker needs code, data and secrets), Prefect API automation (reliability report from run states), the CI/CD stages for a data pipeline (lint/unit/schema/scan on PR, one artifact on merge, integration tests, smoke run), secure automation (least-privilege permissions, pinned actions).
- Slides 42-89 (CS06 notes): layered platform (raw/validated/curated), data contracts and schema evolution, incremental processing with checkpoints after publication, partitioned backfills, idempotent tasks, the five failure classes and which to retry, cache keys from code + parameters + input versions, SLOs and error budgets, RPO/RTO, promote one tested artifact, release strategies (shadow vs canary), worker concurrency, parameters vs config vs secrets, the production-readiness review.
- Professor's Assignment 1 guidance (S5 Q&A): pre-processing is plain Python; APIs come at the end (prediction serving, pipeline status, Prefect REST API).
- Assignment 1 (worked implementation; scenarios and numbers only): the 7-task flow served every 120 s (30 flow runs / 210 task runs an hour), ingest `retries=2, retry_delay_seconds=5` vs an unretried quality task, the growing batch 1,000 + 250n (run index 25 is the first to see all 7,043 rows, about 50 minutes in), schema gate fatal (DataContractError) while other gates warn, blank TotalCharges as ' ' coerced to NaN, median 1,397.475 vs mean 2,283.30 (and the tenure-0 domain fill), IQR fences, `get_run_logger`, markdown/table artifacts, serve vs work pool (Late runs when the laptop sleeps), NO_CACHE for DataFrame-passing scheduled tasks, CI with read-only permissions and no secrets.
- Snippets simulate everything in plain Python/pandas; nothing imports prefect.
- **Errors and contradictions found in the new material:**
  - Slide 41 still says each GitHub Actions job 'runs inside a container' (default is a fresh VM; see above).
  - Slide 36 main.yaml: besides `--workspace-key` (not a Prefect CLI option) and old `@v2` actions, `steps:` is indented at the job-id level and the 'Install dependencies' item is mis-indented, so the YAML as printed (in the extracted slide text) would not define the job's steps; the `WORKSPACE_KEY` secret is read but never needed. The assignment's own CI (read-only permissions, no secrets, current action versions) is the reference used in questions.
  - The deck repeats slides 42-61 as 62-89 with small wording drifts (slide 42's contract list omits 'freshness', slide 63 adds it; slide 46 lists failure classes, slide 69 gives the retry rules). Questions follow the fuller version.
  - Slide 15 names a vendor model as the transformer example and misspells 'Google'; questions say 'transformer models' only.
  - The CS04 notes give Stage 1 the role 'Business'; slide 28 names no role for Stage 1.
  - Assignment 1 report: the argument that the mean 'would make a brand-new customer look like they had already paid over 2,000' applies to the median too (1,397); all 11 blanks have tenure 0, so 0 is the domain-faithful fill. Tested as an L4 review question, impact noted as tiny (0.16% of rows).
  - Transcripts are auto-transcribed: 'prefix' = Prefect, 'MLM Ops' = MLOps; nothing was taken from a garbled term.
