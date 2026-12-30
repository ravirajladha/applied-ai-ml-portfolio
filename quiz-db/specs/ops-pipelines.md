# ML Pipelines & Feature Stores: coverage spec

**Ladder:** L5 · Shipping It › Production ML   ·   **Prerequisites:** ml-basics (train/test split, cross-validation), pandas basics (merge, groupby), Python functions and dicts
**Why it matters for AI/ML:** A model is the last step of a chain: load, clean, build features, train, evaluate. When that chain lives in a notebook run by hand, it cannot be repeated, retried or trusted. A pipeline makes every step explicit, ordered and re-runnable, and a feature store makes sure the features a model trains on are the ones it will see when it serves, as they were known at that time.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `why-pipelines` | Why pipelines beat notebooks run by hand | what a pipeline is; hidden notebook state; a cell run twice | explicit inputs and outputs; what automation buys (repeatable, reviewable, schedulable) | choosing step boundaries (one giant step vs too many tiny ones) | what wrapping a notebook in one scheduled task does and does not give you |
| 2 | `dags` | DAGs and dependencies | directed, acyclic; upstream and downstream; a valid run order | what can run in parallel; more than one valid order | cycles are rejected; which steps to rerun after a change; wall-clock time with parallel branches (critical path) | undeclared dependencies that only fail when tasks run in parallel |
| 3 | `idempotency` | Idempotent steps and retries | idempotent = safe to run again; append vs upsert; what a retry can and cannot fix | overwrite a partition vs append; delete-then-write; picking the idempotent step | dedupe by event ID; atomic writes after a partial failure | external side effects and idempotency keys; at-least-once delivery plus idempotent steps |
| 4 | `caching` | Caching and incremental runs | reuse a saved output; process only new partitions | cache key = hash of inputs and parameters; the word "incremental" | a key that misses the code version gives stale results; a change upstream invalidates everything downstream; caching a step that reads the clock | incremental tables after a logic change (mixed old and new logic) and when to recompute in full |
| 5 | `scheduling` | Scheduling, backfills and late-arriving data | what a schedule is; what a backfill is; event time vs processing time | reading a cron line; the list of days in a backfill; a run covers the interval that just ended; late rows change yesterday's count | using "today" inside a task breaks backfills; a high-watermark filter skips late rows; wait for the data, not for the clock | freshness vs completeness when choosing how to handle late data; running a large backfill safely |
| 6 | `validation` | Data validation gates between steps | what a gate is; a clean exit does not prove good data; simple checks | a failed gate stops downstream steps; where to put gates; schema as a contract | volume checks against history; a type change upstream; block vs warn | quarantine vs fail the batch; silent row dropping biases the data |
| 7 | `sklearn-pipeline` | scikit-learn `Pipeline` and `ColumnTransformer` against leakage | what a Pipeline is; what leakage is; fit on train, predict on test | the scaler keeps the training mean; `predict` only transforms; `ColumnTransformer` drops unlisted columns | preprocessing is refitted inside every CV fold; feature selection outside CV inflates scores; `step__param` names; `get_dummies` vs a fitted encoder | the leakage a Pipeline cannot prevent; stateless vs learned transforms |
| 8 | `feature-stores` | Feature stores: offline and online | what a feature store is; offline vs online store; the online store keeps the latest value | which store for which job; two implementations of one feature disagree; no history online | freshness of batch-loaded features; one definition for training and serving | when a feature store is not worth it; debugging an online value that differs from the offline one |
| 9 | `point-in-time` | Point-in-time correctness | use only what was known at prediction time; a later value is leakage | an as-of join picks the latest earlier row; reading a timeline; the "at or before" rule | a latest-value join leaks; no earlier row gives a missing value; a maximum age (TTL) for features | event time vs the time a feature became available; exact-timestamp matches; great offline and poor online scores |
| 10 | `orchestrators` | Orchestration tools at a glance | what an orchestrator does; what Airflow, Prefect and Kubeflow Pipelines have in common; reading a dependency line | orchestrator vs plain cron; a failed task skips its downstream tasks; retries | one container per step: gains and costs; pass paths, not big data, between tasks | picking a tool for a small team; code that runs at definition time vs at run time |

## Must-know facts
- A pipeline is a set of steps with declared inputs and outputs that a machine can run from start to finish with no manual action.
- A notebook keeps variables in memory between cells, so the result depends on which cells were run and in what order. A fresh top-to-bottom run is the only fair test.
- A DAG (directed acyclic graph) has one-way arrows and no loops. A valid run order (topological order) puts every step after all the steps it depends on.
- Steps that do not depend on each other, directly or through other steps, can run in parallel. With parallel branches, the wall-clock time is the longest path, not the sum.
- A cycle has no valid run order, so tools refuse it.
- Idempotent means running a step twice leaves the same result as running it once. Append is not idempotent; upsert by key and overwrite-the-partition are.
- Retries only help with transient failures (a timeout, a busy database). A bug fails the same way every time.
- Retries are only safe when the step is idempotent. At-least-once execution plus idempotent steps gives the effect of exactly once.
- Write to a temporary location and publish in one atomic move, so a crash never leaves half an output that looks complete.
- A cache key must cover everything that changes the output: input data, parameters and the step's code version. A change upstream changes every key downstream.
- Never cache (or cache with care) a step whose output depends on something outside its key: the clock, a random seed that is not fixed, a "latest" table.
- An incremental run processes only new or changed data. After a logic change the old partitions still hold the old logic until they are recomputed.
- A scheduled run should be parameterised by the period it covers (its logical date), never by the wall clock, so that a backfill of an old day reads that old day.
- Event time is when something happened; processing time is when the pipeline received it. Late data is data whose event time is in a period already processed.
- Late data is handled by waiting longer before running, by re-processing a lookback window, or both. It is a trade of freshness against completeness.
- A validation gate checks data between steps and stops the run when a check fails. A step that exits cleanly has only proved that the code ran.
- Typical gate checks: schema (columns and types), nulls, ranges, uniqueness of keys, and row counts compared with recent history.
- Dropping bad rows silently is not neutral: the rows that fail are rarely a random sample.
- Anything learned from data (a mean, a vocabulary, selected features) must be fitted on the training rows only. A scikit-learn `Pipeline` does this automatically, also inside each cross-validation fold.
- `pipe.fit` calls `fit_transform` on every transformer and `fit` on the model; `pipe.predict` calls only `transform` and then `predict`.
- `ColumnTransformer` applies different transformers to different columns and, by default, drops the columns you did not list (`remainder="drop"`).
- A Pipeline does not stop every leak: a feature that encodes the answer, duplicate rows across the split and a random split of time-ordered data all leak with a perfect Pipeline.
- A feature store keeps feature definitions in one place and serves them two ways: an offline store with full history for training, and an online store with the latest value per key for low-latency lookups.
- Training-serving skew appears when the training code and the serving code compute "the same" feature in two different ways. One shared definition removes that cause.
- Point-in-time correctness: each training row gets the feature values that were available at that row's timestamp, never later ones. In pandas this is `merge_asof`, which needs both tables sorted by time.
- The timestamp that matters is when a feature value became available, not only the time of the event it describes.
- Airflow, Prefect and Kubeflow Pipelines share the same core: tasks, dependencies between them, a schedule or trigger, retries, and a record of every run with its logs. They differ in how you write the workflow and where each task runs.

## Common traps (each one must have at least one question)
- "It ran fine in my notebook" -> the notebook's memory held state from cells run earlier or twice; a fresh run gives something else.
- Wrapping the whole notebook in one scheduled task -> it runs on time, but a failure at minute 50 restarts from zero and nothing can be cached, retried or parallelised by step.
- Thinking a DAG has exactly one run order -> independent steps can go in either order or at the same time.
- A step that reads a file another step writes, with no declared dependency -> works when tasks happen to run in sequence, fails at random in parallel.
- Retrying a step that appends -> duplicate rows and doubled totals.
- "Retries make the pipeline reliable" -> retries do not fix bugs, and they multiply side effects (emails, payments) unless the step is idempotent.
- A crash halfway through writing -> a partial output that the next step happily reads; write to a temporary place and publish atomically.
- A cache key built from the inputs only -> changing the step's code still returns the old result.
- Caching a step that reads the clock or a "latest" table -> a cache hit returns yesterday's answer.
- Changing feature logic in an incremental job -> old partitions keep the old logic; the table is silently mixed.
- Using `today()` inside a task -> every day of a backfill processes today.
- Filtering "newer than the last timestamp I saw" -> rows that arrive late with an older event time are never loaded.
- Starting a job at a fixed clock time and hoping the upstream data is there -> it sometimes is not; depend on the data.
- "The step finished without an error, so the data is fine" -> an empty or half-loaded file also finishes without an error.
- Dropping invalid rows quietly so the run stays green -> the survivors are a biased sample and nobody knows.
- Fitting a scaler, an imputer or a feature selector on all the data before the split -> the test rows shaped the preprocessing; scores are too good.
- Calling `fit_transform` on the test set -> the test set is scaled by its own statistics, not the training ones.
- Expecting `ColumnTransformer` to pass unlisted columns through -> they are dropped unless `remainder="passthrough"`.
- `pd.get_dummies` on training and serving data separately -> the columns differ whenever the categories present differ.
- "I used a Pipeline, so there is no leakage" -> target leakage, duplicates and time-order leaks pass straight through.
- Joining the latest feature value onto historical labels -> the model trains on the future.
- Joining on the event's time when the value only arrived later -> training sees a value that serving would not have had yet.
- Re-implementing a feature in the serving code -> two definitions drift apart (training-serving skew).
- Expecting the online store to answer historical questions -> it holds only the latest value per key.
- Adopting a feature store or a heavy orchestrator for one batch model -> more moving parts than the problem needs.

## Interview angle
- **"Why turn a notebook into a pipeline?"** A notebook's result depends on hidden state and on a person. A pipeline declares steps, inputs and outputs, so it can be re-run from scratch, scheduled, retried step by step, cached and reviewed. SDE analogy: it is the difference between commands typed into a production shell and a build script in version control.
- **"What makes a pipeline step safe to retry?"** Idempotency. The step is parameterised by the period it covers, and it writes by overwriting that period's partition or by upserting on a key, through a temporary location and an atomic publish. Then a retry, a rerun and a backfill all leave the same result.
- **"How do you avoid data leakage in preprocessing?"** Fit everything that learns from data on the training rows only. Put scaling, imputing, encoding and feature selection in a `Pipeline` so that cross-validation refits them per fold. Then check the leaks a Pipeline cannot see: target leakage, duplicates across the split and time order.
- **"What is a feature store and when do you need one?"** One place for feature definitions, with an offline store (history, for building training sets with point-in-time joins) and an online store (latest value per key, for low-latency serving). It pays off when several models share features or when online serving needs the same features as training; a single batch model rarely needs it.
- **"Offline AUC is 0.95, online it is 0.70. Where do you look?"** First at time: were training features joined as of the prediction time, using the time each value became available? Then at skew: is the serving feature computed by the same code, and how stale is the online value? Compare logged serving features with the training features for the same entities.
- **"Airflow, Prefect or Kubeflow Pipelines?"** They share the core (tasks, dependencies, schedules, retries, run history). Choose by where the team already runs things and what the steps need: a Python-first scheduler for data jobs, container-per-step on Kubernetes when steps need isolated environments or GPUs. For three nightly scripts, cron plus good logging can be enough.

## Source material
To be added.
