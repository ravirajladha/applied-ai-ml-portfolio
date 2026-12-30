# CI/CD & Testing for ML: coverage spec

**Ladder:** L5 · Shipping It › Production ML   ·   **Prerequisites:** ml-basics (train/test split, accuracy), Python functions, pandas basics, Git basics (commit, branch, pull request)
**Why it matters for AI/ML:** An ML system changes in three ways: the code changes, the data changes and the trained model changes. Ordinary CI/CD only guards the first. Testing data and models, gating promotion between environments and automating retraining as a pipeline is what lets a team ship models often without shipping broken ones.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `ci-cd-basics` | What CI and CD mean | CI = merge often + automatic build and test; a pipeline; "works on my machine" | continuous delivery vs continuous deployment; continuous deployment still has checks; why small frequent merges | green code tests do not cover data or model | choosing delivery vs deployment from cost of error and how fast checks can verify |
| 2 | `test-pyramid` | The ML test pyramid | many fast unit tests, few slow end-to-end; ML adds data and model tests | time cost per layer; a unit test passes while the data is wrong; integration tests | why model tests use thresholds, not exact outputs; flaky model tests | the single slow end-to-end test (inverted pyramid); a fixed seed hides variance |
| 3 | `unit-tests` | Unit tests for feature and preprocessing code | what a unit test is; `assert`; a failing assert | float tolerance; edge cases (constant column); no production database in a unit test | NaN equality; fit preprocessing on train only; small hand-made fixtures | parity test between two implementations of one feature |
| 4 | `data-tests` | Data tests as pipeline gates | schema, nulls; why check data before training | uniqueness and range checks; wrong dtype; duplicate rows | a gate that stops training; tolerances vs zero-tolerance; form is not truth | tests copied from a profile of today's data |
| 5 | `model-tests` | Model tests | minimum-metric threshold; baseline | per-slice metrics; majority-class baseline; invariance and directional tests | a failing invariance test; non-regression per slice; float comparison at the threshold | gain vs seed-to-seed noise; over-using one test set as a gate |
| 6 | `ci-for-ml` | CI for ML: pull request vs nightly | pull request checks; linting; no full training per PR | time budget; smoke training run; reading a CI workflow | overfit-a-tiny-batch check; nightly failures need bisecting | cutting a slow CI without losing protection |
| 7 | `promotion` | Continuous delivery and promotion gates | dev, staging, production; a promotion gate | a failed gate blocks; build once and promote the same artifact; config differs per environment | what only staging can find; a manual approval is not automatically safer | staging never equals production |
| 8 | `continuous-training` | Continuous training | what CT is; behaviour changes without a code change | the pipeline is the product; a row-count gate before training | which trigger runs which checks; gates when no human is watching | evaluation data that overlaps the retraining data |
| 9 | `iac` | Infrastructure and configuration as code | what IaC is and why; config in versioned files | per-environment overrides; source of truth; configuration drift | declarative vs imperative (idempotent apply); plan before apply | the hand-patched "snowflake" server |
| 10 | `review` | Reviewing ML changes | what a reviewer needs beyond the code diff; a one-line diff can change everything | metric diff table; "on which data?"; reproducible | data diff between snapshots; what an ML pull request must contain | standard error of a small test set; metrics produced by CI, not typed by hand |

## Must-know facts
- Continuous integration: merge small changes often; every change is built and tested automatically on a clean machine.
- Continuous delivery: every change that passes the pipeline is ready to release, and a person decides when. Continuous deployment: it is released automatically.
- Continuous deployment removes the manual approval, not the checks.
- ML behaviour = code + data + trained model. Code tests alone cannot show that a model is good.
- The pyramid: many fast unit tests, fewer integration tests, few slow end-to-end tests. ML adds data tests and model tests.
- A unit test uses a small hand-made input with a known answer and touches no network or database.
- Compare floats with a tolerance (`math.isclose`, `np.allclose`); `NaN == NaN` is False.
- Preprocessing statistics (mean, min, max, vocabulary) are fitted on the training split only.
- Data tests: schema, nulls, ranges, uniqueness. They run as a gate before training and they check form, not truth.
- Set data-test limits from how the data really behaves; zero-tolerance rules that fail daily get switched off.
- Model tests: a minimum threshold against a baseline, per-slice checks, behavioural tests (invariance, directional expectation) and non-regression against the current model.
- A majority-class baseline on 95/5 data already scores 95% accuracy.
- A good average can hide a failing slice.
- A gain smaller than the seed-to-seed or sampling noise is not evidence of a better model.
- On a pull request: lint, unit tests, data tests on a sample, a tiny smoke training run. Nightly: full training and full evaluation.
- A smoke run proves the pipeline runs end to end; it says nothing about quality.
- Build once, promote the same artifact through dev, staging and production; only configuration differs.
- Continuous training: a deployed pipeline retrains, validates and ships models; its gates replace the human who is no longer watching.
- Infrastructure and configuration live in versioned files; the files are the source of truth and manual edits are drift.
- Declarative definitions are idempotent: applying them twice changes nothing the second time.
- An ML pull request shows the data change, the metric change (overall and per slice, same test data) and how to reproduce it.

## Common traps (each one must have at least one question)
- "Tests pass on my laptop, so CI adds nothing" -> a clean machine finds the dependency or file that only your laptop has.
- "Continuous deployment means no checks" -> only the manual step goes; the automated gates must be stronger.
- "All unit tests pass, so the model is good" -> code can be right while the data or the model is wrong.
- One big end-to-end test that trains and checks accuracy -> slow, and a failure does not say what broke.
- Asserting an exact model output -> breaks on every retrain; use thresholds, tolerances and properties.
- Re-running a flaky model test until it passes -> hides real variance; control the randomness and set a margin.
- `0.1 + 0.2 == 0.3` in a test -> False; use a tolerance.
- Comparing expected and actual with `==` when both hold NaN -> False even when they match.
- Testing only the normal input -> the constant column divides by zero in production.
- Fitting a scaler on train and test together -> leakage; the test statistics leak into training.
- A number column stored as text -> `max` and sorting compare text ("75" > "250").
- Zero-tolerance data rules -> fail every day, get disabled.
- "The data tests pass, so the labels are right" -> tests check form, not truth.
- Writing data tests by copying today's profile -> they encode today's bugs and break on every legitimate change.
- "95% accuracy must be good" -> compare with the majority-class baseline.
- Gating on the overall metric only -> a slice can collapse while the average rises.
- `candidate >= baseline + 0.03` with floats -> 0.83 fails against 0.80 + 0.03.
- Treating a 0.4-point gain as real -> check it against seed and sampling noise (twice the spread is a rough rule, not a formal test).
- Gating hundreds of candidates on one test set -> the set is slowly overfitted.
- Full training on every pull request -> CI takes hours and people route around it.
- "The smoke run passed, so the model is fine" -> it only proves the code runs.
- Retraining again for production -> you ship a model that was never tested.
- "A manual approval makes it safe" -> an approver who is shown no evidence is a rubber stamp.
- "CT means retrain and deploy automatically, no gates" -> a half-loaded table ships a bad model.
- Evaluating the retrained model on days it was trained on -> it always wins.
- Fixing production by hand -> configuration drift; the next apply of the files can undo it.
- Imperative "add 2 servers" scripts run twice -> 5 servers, not 3.
- "The diff is one line, so the change is small" -> one line can change every prediction.
- Approving on a headline metric -> ask: which data, which slices, how much noise.

## Interview angle
- **"How is CI/CD for ML different from ordinary CI/CD?"** Three things change, not one: code, data and model. So besides unit tests you gate on data tests (schema, nulls, ranges, uniqueness) and model tests (threshold against a baseline, slices, behavioural checks, non-regression). And the thing you deploy is often a training pipeline, which then produces models on its own (continuous training). SDE analogy: you ship the factory as well as the product.
- **"What do you test in an ML project?"** Feature code with unit tests on small hand-made inputs and edge cases; the data with gates before training; the trained model with thresholds, slices and behavioural tests; the whole pipeline with a tiny smoke run on every pull request and a full run nightly.
- **"What runs on a pull request and what runs nightly?"** Anything that answers in minutes runs on the PR: lint, unit tests, data tests on a sample, a smoke training run. Full training, full evaluation and long integration tests run on a schedule, with the cost that a nightly failure has to be traced back to one of the day's merges.
- **"How does a model get to production?"** Build one artifact, promote that same artifact through dev, staging and production, with a gate before each step: tests, metric against the current model, latency budget in staging, then an approval or an automatic rule. Only configuration differs between environments.
- **"A PR says accuracy went from 91% to 93%. Do you approve?"** Not yet. Same test set as the old number? What happened per slice? How large is the noise (seeds, test-set size)? Which data version, and can CI reproduce the number from the committed code?

## Source material
To be added.
