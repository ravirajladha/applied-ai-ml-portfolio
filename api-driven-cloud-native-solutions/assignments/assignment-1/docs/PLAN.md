# ChurnOps Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A telecom-churn data pipeline (clean, explore, train a model) that runs every 2 minutes on Prefect Cloud, our own FastAPI service for predictions and pipeline status, and a REST client that reads the pipeline's own details back from Prefect Cloud, with the report and video that Assignment I asks for.

**Class guidance (session 5, 28-Nov-2026):** the professor expects ingest, pre-process (duplicates, missing, outliers, scaling, encoding, with before/after row counts), EDA, **a trained model**, artifacts + logs, **an own REST API layer (GET/POST, Swagger/Postman)**, Prefect dashboard screenshots, code on **GitHub**. The plan below was updated for this on 2026-11-30.

**Architecture:** Pure pandas functions (ingest, quality, preprocess, EDA, charts) driven by one YAML config, wrapped by a thin Prefect flow that is served from our machine and scheduled by Prefect Cloud. A separate `httpx` client reads flows, deployments, runs, logs and artifacts from the Prefect Cloud REST API and renders them.

**Tech Stack:** Python 3.12, pandas 3, scikit-learn, scipy, matplotlib, seaborn, Prefect 3.9, httpx, FastAPI + uvicorn (Phase 4), pydantic 2, pydantic-settings, PyYAML, Typer, pytest, GitHub Actions.

**Spec:** `docs/SPEC.md` (same folder). Module contracts in SPEC §4 are binding: names and signatures there are what the tasks below implement.

## How to resume (read this first in a new session)

1. Project root is `C:\dev\ai-ml\api-driven-cloud-native-solutions\assignments\assignment-1`. All paths below are relative to it. Git branch: `api-driven/assignment-1` (branched from `llm/assignment-1a`, **not** from `master`, which is stale).
2. Read `docs/SPEC.md`, then the **Status** table below. Start at the first unchecked task of the first unfinished phase.
3. Python is `.venv\Scripts\python.exe`. If `.venv` is missing: `python -m venv .venv`, then `.venv\Scripts\python.exe -m pip install --only-binary=:all: -e ".[dev]"`.
4. Run the tests before changing anything: `.venv\Scripts\python.exe -m pytest -q`. They must be green.
5. One phase per session. At the end: tick the boxes, update **Status**, add a line to **Log**, commit.

## Status

| Phase | State | Notes |
| --- | --- | --- |
| 0 Foundation | done | 2026-11-26 |
| 1 Data in | done | 2026-11-30 |
| 2 Insight + model | done | 2026-11-30 |
| 3 DataOps | done | 2026-11-30; dashboard screenshots by the author |
| 4 API access | done | 2026-11-30; Postman screenshots by the author |
| 5 Submission | in progress (group work left) | Group 80: Ravi Raj Ladha, A Yamuna Shivani, Aditya Anand, Ankita Priya. Due 2026-12-08. Still needed: BITS IDs, group GitHub repo |
| 6 Beyond | optional | |

## Log

| Date | What happened |
| --- | --- |
| 2026-11-30 | Phase 5 (agent part) done: `.github/workflows/ci.yaml`, README (Group 80), `docs/report/REPORT.md` (15 sections, professor's layout, verified numbers), `CONTRIBUTIONS.md`, `SCREENSHOTS.md` (how to capture each of the 25), `VIDEO_SCRIPT.md` (10 min, split by workstream), `export_docx.py` -> `Group80.docx` (4 of 25 screenshots embedded, red placeholders for the rest). Left for the group: screenshots, BITS IDs and workstreams, group GitHub repo + green Actions run, export, video, every member uploads by 2026-12-08. |
| 2026-11-30 | Phase 4 built: `api/client.py` (every path checked live first, `docs/API.md`), `api/report.py` (6 details, console + HTML, call evidence table), `service.py` FastAPI (`/health`, `/runs`, `/runs/latest`, `/runs/{id}`, `/pipeline/status`, `POST /predict`; 404/409/422/502/503 paths), `api-report`, `api-serve`, Postman collection of 20 requests. 130 tests green. Live: api-report shows 7 runs, 100% success, mean 7.0 s, tags incl. group-80; the whole Postman collection replayed against Prefect Cloud and the service: 20/20 expected statuses (13 Prefect incl. 401/404/422, 7 service incl. 404/422). /predict: new month-to-month fibre customer 0.88, loyal two-year 0.04. |
| 2026-11-30 | Phase 3 built: `pipeline.py` (shared summary lines, `run_local`), `flow.py` (7 tasks, ingest retried 2x, NO_CACHE, 4 artifacts per run), `run-once` runs the flow (`--local` skips Prefect), `serve`, `docs/RUNBOOK.md`. 90 tests. Served on Prefect Cloud: 5+ scheduled runs every 120 s, all Completed, ~7 s each. Deployment tagged group-80. Due date set: 2026-12-08. |
| 2026-11-30 | Phase 2 built: `eda.py`, `charts.py` (11 PNGs per run), `train.py`, `model:` config, `RunContext.save_joblib`; `run-once` now writes eda.json, charts, model.json, model.joblib (87 tests green, a run takes about 5 s). Full data (7,043 rows, churn 26.5%): Cramer's V Contract 0.410 (highest), OnlineSecurity 0.347, TechSupport 0.343; point-biserial tenure -0.352, MonthlyCharges 0.193, TotalCharges -0.199. Churn by contract: month-to-month 42.7%, one year 11.3%, two year 2.8%; by tenure band: 0-1 yr 47.4%, 1-2 yr 28.7%, 2-4 yr 20.4%, 4-6 yr 9.5%. Random-forest importance top 5: TotalCharges 0.173, MonthlyCharges 0.150, tenure 0.145, Contract_Month-to-month 0.061, TechSupport_No 0.030 (impurity importance favours continuous columns; Cramer's V and the LR weights are the better story for the report). Logistic regression on full data (5,634 train / 1,409 test): accuracy 0.738, precision 0.504, recall 0.783, F1 0.614, ROC-AUC 0.841; random forest: accuracy 0.762, recall 0.738, ROC-AUC 0.836. Growing run 2 (1,500 rows): accuracy 0.757, recall 0.747, ROC-AUC 0.842. Deviations: categorical count plots and churn-rate bars are one grid figure each instead of one file per column; numeric charts are one file per column (histogram + box). |
| 2026-11-30 | Phase 1 built: `docs/BUSINESS.md`, `ingest.py`, `quality.py`, `preprocess.py`, `fetch-data` and `run-once` (63 tests green). Real data: sha256 matches; full mode 7,043 -> 7,043 rows (0 duplicates, 0 repeated ids, 0 IQR outliers), 11 `TotalCharges` imputed with median 1,397.475; first growing run 1,000 rows, quality passed, 3 imputed. The report should say plainly that this dataset needed little cleaning; the checks are what make it safe when the data changes. Quality limits (50 % missing, 5 % minority class) are module constants in `quality.py`. |
| 2026-11-30 | Plan updated from the session 5 class guidance: duplicates + outlier capping in pre-processing, churn model (Task 2.3), own FastAPI service (Task 4.3), GitHub repo + Actions CI (Task 5.1), report in the professor's layout. Old Phase 6.2 and 6.4 moved into scope. |
| 2026-11-26 | Spec and plan written. Environment verified: Prefect 3.9.5 runs on this Windows-ARM laptop when installed with `--only-binary=:all:`. Dataset verified: 7,043 rows × 21 columns, 11 blank `TotalCharges`, churn 1,869 yes / 5,174 no. Phase 0 built. |

## Global Constraints

- Python 3.12; install only with `pip install --only-binary=:all: -e ".[dev]"`.
- pandas 3: text columns are dtype `str`. Never test `dtype == object`.
- Layer 2 modules (`ingest`, `quality`, `preprocess`, `eda`, `charts`) never import `prefect`. `churnops/api/` never imports `prefect`.
- Core functions never mutate their input DataFrame.
- Result objects are frozen dataclasses with `to_dict()` returning JSON-safe values (`None` instead of NaN, plain `int`/`float`).
- No secret in git, logs, test output, screenshots or video.
- Tests never use the network or Prefect Cloud.
- Schedule interval is exactly 120 seconds (assignment 1.5).
- At least four application details displayed (assignment 3.2); we show six.
- `service.py` never imports `prefect`; it reads run folders and uses `api/client.py` for Prefect data.
- No mention of any AI assistant in files or commit messages; no co-author trailers.
- Commit after each task on `api-driven/assignment-1`. Do not push until the author says so.

## Review Focus

1. **Blank strings in a numeric column** (`TotalCharges` has 11 `" "` values): must become NaN at load, be counted as missing, then imputed. Pinned in Task 1.2 and 1.4.
2. **A tiny early batch in growing mode** (for example 200 rows where one category or the positive class is absent): quality records a warning, EDA still returns a result, the run completes. Pinned in Task 1.3 and 2.2.
3. **A constant numeric column** (zero variance): normalisation returns 0.0, correlation returns `None`, nothing divides by zero. Pinned in Task 1.4 and 2.1.
4. **A configured column missing from the file**: `DataContractError` naming the column, not a pandas `KeyError` deep in EDA. Pinned in Task 1.3.
5. **Bad or missing API key**: `api-report` prints a one-line reason and exits non-zero on 401/403; it never prints the key or a traceback. Pinned in Task 4.1 and 4.3.

---

## Phase 0: Foundation (done)

### Task 0.1: Project skeleton and config

**Files:** `pyproject.toml`, `.gitignore`, `.env.example`, `README.md`, `configs/pipeline.yaml`, `src/churnops/__init__.py`, `src/churnops/config.py`, `tests/conftest.py`, `tests/test_config.py`

**Interfaces — Produces:** `load_config(path=None) -> PipelineConfig`, `ConfigError`, `PROJECT_ROOT`; fixtures `cfg` (a `PipelineConfig` over a tiny synthetic dataset) and `tiny_df` in `tests/conftest.py`.

- [x] Tests: default config loads with `schedule.interval_seconds == 120`, `dataset.target == "Churn"`; unknown `batch.mode` raises `ConfigError`; a numeric column also listed as categorical raises `ConfigError`.
- [x] Implement, install editable, tests green, commit.

### Task 0.2: Settings and run folders

**Files:** `src/churnops/settings.py`, `src/churnops/runs.py`, `tests/test_settings.py`, `tests/test_runs.py`

**Interfaces — Produces:** `Settings`, `SettingsError`, `Settings.api_base_url`; `new_run_id`, `RunContext`, `count_runs` (SPEC §4).

- [x] Tests: `api_base_url` builds the documented URL; missing account id raises `SettingsError` naming `PREFECT_ACCOUNT_ID`; `repr(settings)` does not contain the key; `save_json` converts NaN to `None` and numpy scalars to plain numbers; `write_manifest` lists every saved file; `count_runs` counts only folders that have a `manifest.json`.
- [x] Implement, tests green, commit.

### Task 0.3: CLI shell

**Files:** `src/churnops/cli.py`, `tests/test_cli.py`

**Interfaces — Produces:** Typer app `churnops` with `doctor` working and `fetch-data`, `run-once`, `serve`, `api-report` registered as stubs that exit 2 with "not built yet (Phase N)".

- [x] Tests: `doctor` exits 0 and prints `PREFECT_API_KEY: missing` or `set`, never the value.
- [x] Implement, tests green, commit.

---

## Phase 1: Data in (assignment 1.1, 1.2, 1.3) (done)

### Task 1.1: Business understanding

**Files:** Create `docs/BUSINESS.md`

- [x] Write one page: the business problem (which customers are likely to leave, and what drives it), who uses the answer (retention team), the decision it supports, the dataset (source, rows, columns, target, class balance from the Log), why 7,043 rows are enough, and three questions the EDA must answer. No code.
- [x] Commit.

### Task 1.2: Ingestion

**Files:** Create `src/churnops/ingest.py`, `tests/test_ingest.py`. Modify `src/churnops/cli.py` (`fetch-data`).

**Interfaces — Consumes:** `PipelineConfig`, `PROJECT_ROOT`. **Produces:** `ensure_dataset`, `load_raw`, `select_batch`, `IngestResult`, `DatasetError` (SPEC §4).

- [x] Tests (network-free; `ensure_dataset` takes an injectable `fetch: Callable[[str], bytes]`):
  - `load_raw` on a CSV where a numeric column holds `" "` returns NaN there and a float dtype.
  - `ensure_dataset` does not call `fetch` when the file exists and the hash matches.
  - a hash mismatch raises `DatasetError` and leaves no partial file.
  - `select_batch` in `growing` mode with `base_rows=100, step_rows=50`: run 0 → 100 rows, run 2 → 200, run 10_000 → all rows; `full` mode → all rows regardless of run index.
- [x] Implement. `fetch-data` downloads and prints rows, columns, sha256.
- [x] Run `churnops fetch-data` for real once; confirm 7043 rows and the sha256 in `configs/pipeline.yaml`.
- [x] Commit.

### Task 1.3: Quality checks (monitoring)

**Files:** Create `src/churnops/quality.py`, `tests/test_quality.py`

**Interfaces — Produces:** `check_quality(df, cfg) -> QualityReport`, `Check`, `DataContractError`.

- [x] Tests: clean frame → `passed is True`; dropping a configured column → `DataContractError` whose message contains the column name; duplicate ids → a failed `duplicate_ids` check but no exception; a frame with only the negative class → a failed `target_balance` check but no exception; `min_rows` is not enforced when `batch.mode == "growing"`.
- [x] Implement, tests green, commit.

### Task 1.4: Pre-processing

**Files:** Create `src/churnops/preprocess.py`, `tests/test_preprocess.py`

**Interfaces — Produces:** `summary_statistics`, `data_types`, `missing_values`, `drop_duplicates`, `impute_numeric`, `cap_outliers`, `normalise`, `run_preprocess`, `PreprocessResult`, `MissingInfo`, `DuplicateInfo`, `OutlierInfo`, `ScaleParams` (SPEC §4). Config gains `preprocess.outliers` and `preprocess.iqr_factor`.

- [x] Tests:
  - `missing_values` reports count and percent per column, and the 2 NaN planted in `tiny_df`.
  - `impute_numeric` with `median` fills with the median of the non-missing values, returns `{column: fill_value}`, leaves no NaN in numeric columns, and the input frame still has its NaN.
  - `normalise` `minmax` → every numeric column has min 0.0 and max 1.0; `zscore` → mean ≈ 0, std ≈ 1.
  - a constant column normalises to all 0.0 with no warning raised.
  - `drop_duplicates` removes an exact duplicate row and a repeated id (keeps the first), and reports both counts.
  - `cap_outliers` with `iqr_clip` clips a planted extreme value to `Q3 + 1.5 * IQR` and reports `capped == 1`; `none` changes nothing; a constant column is left alone.
  - `run_preprocess` returns `(clean, scaled, result)`: `clean` has no NaN in numeric columns and is in original units; `scaled` is normalised; `result.rows_in`/`rows_out` match the duplicates removed.
  - `run_preprocess(...)[2].to_dict()` passes `json.dumps(..., allow_nan=False)`.
- [x] Implement, tests green.
- [x] Wire `run-once` in `cli.py` to: ingest → quality → preprocess → write the run folder (`ingest.json`, `quality.json`, `preprocess.json`, manifest). Run it; open `artifacts/runs/<id>/preprocess.json` and check the 11 imputed `TotalCharges` and the rows in → rows out numbers.
- [x] Commit. Update Status and Log.

---

## Phase 2: Insight + model (assignment 1.4, class guidance) (done)

### Task 2.1: EDA numbers

**Files:** Create `src/churnops/eda.py`, `tests/test_eda.py`

**Interfaces — Consumes:** the `clean` frame (imputed, capped, not normalised) from `run_preprocess`. **Produces:** every function in SPEC §4 `eda.py`, `EdaResult`, `FeatureScore(name, score)`.

- [x] Tests:
  - `numeric_correlations` is symmetric, diagonal 1.0; a constant column gives `None` in `to_dict()`, not NaN.
  - `categorical_associations` returns Cramér's V in [0, 1]; a column identical to the target scores above 0.99; an independent one scores below 0.2 (seeded data).
  - `bin_features` adds `<col>_bin` with the configured labels; a value outside the edges falls in the last/first bin rather than NaN.
  - `encode_features` output is fully numeric, has no id column, target is 0/1 with `positive_label` → 1.
  - `feature_importance` returns `top_k_features` scores sorted descending, and on seeded data where one feature determines the target, that feature ranks first.
- [x] Implement. Cramér's V via `scipy.stats.chi2_contingency`; importance via `RandomForestClassifier(n_estimators=200, random_state=cfg.eda.random_state)` or `mutual_info_classif` per config.
- [x] Commit.

### Task 2.2: Charts and small-batch safety

**Files:** Create `src/churnops/charts.py`, `tests/test_charts.py`. Modify `src/churnops/cli.py` (`run-once` adds EDA + charts).

**Interfaces — Produces:** `univariate_charts`, `bivariate_charts`, `correlation_heatmap`, `importance_chart`.

- [x] Tests: each function returns non-empty `dict[str, Figure]` / `Figure`; keys are filesystem-safe; `run_eda` and all chart functions succeed on a 30-row frame where one category value is absent and on a frame with a single target class (importance returns an empty list, charts still render).
- [x] Implement: histogram + box per numeric, count plot per categorical (univariate); numeric vs target box plots, churn rate per category bars, binned-feature churn rate (bivariate).
- [x] Run `churnops run-once`; look at every PNG in the run folder; fix anything unreadable.
- [x] Commit.

### Task 2.3: Churn model

**Files:** Create `src/churnops/train.py`, `tests/test_train.py`. Modify `configs/pipeline.yaml`, `src/churnops/config.py` (`model:` section), `src/churnops/cli.py` (`run-once` trains).

**Interfaces — Consumes:** `clean` frame + `PreprocessResult`, `encode_features`. **Produces:** `train_model`, `ModelBundle`, `TrainResult`, `predict`, `Prediction(churn_probability, churn: bool)` (SPEC §4).

- [x] Tests:
  - on seeded `tiny_df` (plan drives the target) recall on the positive class is above 0.6 and ROC-AUC above 0.7.
  - metrics are plain floats in [0, 1]; the confusion matrix sums to the test-set size.
  - one target class → `skipped=True` with a reason, no exception.
  - `predict` on raw records (with a missing `total`, an unseen category value) returns one probability per record without raising; the bundle survives a `joblib` round trip.
- [x] Implement: `LogisticRegression(class_weight="balanced", max_iter=1000)`, stratified `train_test_split(test_size=cfg.model.test_size, random_state=...)`. Save `model.joblib` and `model.json` (metrics) in the run folder.
- [x] Run `churnops run-once`; note accuracy, recall and ROC-AUC on the full data in the Log.
- [x] Commit. Update Status and Log.

---

## Phase 3: DataOps (assignment 1.5) (done except screenshots)

**Author action first:** create a free Prefect Cloud account and workspace, create an API key, and put `PREFECT_API_KEY`, `PREFECT_ACCOUNT_ID`, `PREFECT_WORKSPACE_ID` in `.env`. Then `prefect cloud login -k <key>` in the venv. The agent never types the key.

### Task 3.1: The flow

**Files:** Create `src/churnops/flow.py`, `tests/test_flow.py`

**Interfaces — Produces:** `churn_pipeline(config_path: str | None = None) -> dict` (returns the manifest dict), the seven tasks (`train_task` included), `serve_pipeline(cfg)`.

- [x] Tests (inside `prefect_test_harness`, dataset fetch monkeypatched to the synthetic CSV): the flow returns a manifest listing `preprocess.json`, `eda.json` and at least one PNG; a second call in `growing` mode ingests more rows than the first; a `DataContractError` makes the flow run fail (state `Failed`), not pass silently.
- [x] Implement. Each task logs: rows in, rows out, duplicates removed, missing counts, fill values, outliers capped, top 5 features, model metrics, files written. Task retries: `ingest_task` 2 retries, 5 s delay; others none.
- [x] `publish_task`: one markdown artifact (run summary incl. cleaning numbers and model metrics), one table artifact (top features), one table artifact (quality checks), and image/link artifacts for charts if the installed Prefect supports them; otherwise log the file paths. Check the installed API with `python -c "import prefect.artifacts as a; print(dir(a))"` before writing.
- [x] Commit.

### Task 3.2: Schedule and cloud dashboard

**Files:** Modify `src/churnops/cli.py` (`serve`, `run-once` now calls the flow). Create `docs/RUNBOOK.md`.

- [x] `churnops serve` calls `serve_pipeline`; interval comes from config (120).
- [x] Run it against Prefect Cloud for at least 10 minutes. Confirm on the dashboard: the deployment with a 2-minute interval schedule, five or more completed runs, task-level logs, artifacts.
- [x] `docs/RUNBOOK.md`: start, stop, what a healthy dashboard looks like, how to read a failed run, how to pause the schedule.
- [ ] **Author:** Capture screenshots into `docs/report/screenshots/` using the names listed in Task 5.1.
- [x] Commit. Update Status and Log.

---

## Phase 4: API access (assignment 3.1, 3.2, 3.3, class guidance) (done except screenshots)

### Task 4.1: REST client

**Files:** Create `src/churnops/api/__init__.py`, `src/churnops/api/client.py`, `tests/test_api_client.py`

**Interfaces — Produces:** `PrefectCloudClient`, `ApiResponse`, `ApiError` (SPEC §4).

- [x] First: open `https://app.prefect.cloud/api/docs` and write the exact method + path + body for each of the nine client methods into a table in `docs/API.md`. Do not code from memory.
- [x] Tests with `httpx.MockTransport`: each method sends the documented method and path and `Authorization: Bearer <key>`; a 200 gives `ApiResponse.status_code == 200` and parsed `data`; 401, 404 and 429 raise `ApiError` with the right `status_code`; `repr(client)` and `str(ApiError)` never contain the key.
- [x] Implement, tests green, commit.

### Task 4.2: Details report

**Files:** Create `src/churnops/api/report.py`, `tests/test_api_report.py`

**Interfaces — Produces:** `collect_details(client) -> AppDetails`, `render_console`, `render_html`.

- [x] Tests (fake client returning canned payloads): `AppDetails` carries flow name, deployment name and schedule interval, at least 5 runs with state and duration, a success rate, log lines and artifact keys of the latest run; `render_html` writes a self-contained file (no external URLs) containing each of those; with zero runs it renders "no runs yet" instead of failing.
- [x] Implement. The HTML shows, for every call made, the method, path, status code and elapsed ms: that is the evidence for 3.3.
- [x] Commit.

### Task 4.3: Own REST service (FastAPI)

**Files:** Create `src/churnops/service.py`, `tests/test_service.py`. Modify `pyproject.toml` (add `fastapi`, `uvicorn`), `src/churnops/cli.py` (`api-serve`).

**Interfaces — Consumes:** run folders, `predict`, `PrefectCloudClient`. **Produces:** `create_app(cfg, client_factory=None)` (SPEC §4).

- [x] Install with `--only-binary=:all:`; confirm `fastapi` and `uvicorn` import on this Windows-ARM laptop.
- [x] Tests with `fastapi.testclient.TestClient` over a temp artifacts folder: `/health` 200; `/runs` lists finished runs newest first; `/runs/latest` 404 with no runs, 200 after one; `/runs/{bad}` 404; `/pipeline/status` 503 without an API key and 200 with a fake client; `POST /predict` 409 before any model, 200 with probabilities after, 422 on a record with a wrong type.
- [x] Implement. Pydantic request/response models so Swagger at `/docs` shows real schemas and an example customer.
- [x] `churnops api-serve` runs uvicorn on `127.0.0.1:8000`. Open `/docs`, try GET and POST once.
- [x] Commit.

### Task 4.4: CLI and Postman

**Files:** Modify `src/churnops/cli.py` (`api-report`). Create `postman/churnops.postman_collection.json`, `postman/churnops.postman_environment.example.json`.

- [x] `churnops api-report [--html PATH]`. On `ApiError` 401/403: print `Prefect Cloud rejected the API key (401)`, exit 1, no traceback. Test it with a fake client.
- [x] Postman collection, two folders: **Prefect Cloud** (one request per client method using `{{base_url}}` and `{{api_key}}`, plus bad key → 401, unknown flow id → 404) and **ChurnOps service** (`{{service_url}}`: health, runs, latest run, predict 200, predict 422). Each request has a status-code test script. The environment example has placeholders only.
- [ ] **Author:** Author runs the collection in Postman and saves screenshots (names in Task 5.1).
- [x] Commit. Update Status and Log.

---

## Phase 5: Submission (a, b)

Every group member uploads the **same** report **and** the video link individually (the PDF's "one per group" was a mistake, said in class). The video is a Google Drive link inside the report. Report cover and README carry the group id (Group 80) and every member's name and BITS ID; the Prefect deployment is tagged `group-80` so dashboard screenshots identify the group.

### Task 5.1: GitHub repo and CI

**Files:** Create `.github/workflows/ci.yaml`.

- [ ] **Author action:** create (or get access to) the group's GitHub repo. The agent does not create accounts or repos.
- [x] `ci.yaml`: on push and pull request; `ubuntu-latest`; `actions/checkout` and `actions/setup-python` pinned to a version; Python 3.12; `pip install -e ".[dev]"`; `pytest -q`. No secrets needed (tests are offline).
- [ ] Copy the project into the group repo (without `.env`, `data/`, `artifacts/`, `.venv`), push, confirm the Actions run is green, screenshot it.
- [ ] Commit.

### Task 5.2: Report

**Files:** Create `docs/report/REPORT.md`, `docs/report/CONTRIBUTIONS.md`, `docs/report/screenshots/`

- [x] Screenshot list (exact filenames): `01-dataset.png`, `02-summary-stats.png`, `03-missing-imputation.png`, `04-cleaning-numbers.png`, `05-normalisation.png`, `06-correlation-heatmap.png`, `07-univariate.png`, `08-bivariate.png`, `09-feature-importance.png`, `10-model-metrics.png`, `11-code-vscode.png`, `12-project-structure.png`, `13-deployment-schedule.png`, `14-flow-runs.png`, `15-task-states.png`, `16-task-logs.png`, `17-artifacts.png`, `18-api-report-html.png`, `19-swagger.png`, `20-predict-post.png`, `21-runs-get.png`, `22-postman-200.png`, `23-postman-401.png`, `24-postman-404.png`, `25-github-actions.png`.
- [x] `REPORT.md` in the layout the professor showed from last batch's best report: problem statement → objectives → architecture by layer (presentation, API, orchestration, artifacts, observability) → end-to-end flow diagram → code and project structure → Prefect screenshots (per-task state, scheduled run history) → cleaning numbers (rows in → rows out) → EDA → model → API evidence (JSON in browser, GET + POST, Postman). Then a mapping table back to assignment steps 1.1 … 1.5, 3.1 … 3.3 so the grader finds each one. Explanations in the group's own words.
- [x] `CONTRIBUTIONS.md`: a table of member → workstream → concrete pieces. Names and group id come from the author.
- [ ] Export to `<groupid>.docx` or `<groupid>.pdf`. Each member uploads it; the agent does not.

### Task 5.3: Video

**Files:** Create `docs/report/VIDEO_SCRIPT.md`

- [x] A timed shot list: problem (30 s), dataset and config, `run-once` and the run folder, `serve` and the dashboard filling up, logs and artifacts, `api-report`, Swagger GET + POST, Postman positive and negative calls, GitHub Actions run, wrap-up. Hide `.env` and the API key in every shot. Upload to Google Drive, put the link in the report.
- [ ] Update Status and Log.

---

## Phase 6: Beyond (optional; start only when 1 to 5 are safe)

Each is independent; write a short plan for the chosen one before starting.

- **6.1 Drift monitoring:** compare this run's `eda.json` with the previous run's; publish a "what changed" artifact; fail-soft warning when churn rate moves more than a configured threshold.
- **6.2 Container:** Dockerfile for the served flow and for the API service; needs Docker installed.
- **6.3 Unattended runs:** move `serve` to a small VM or a Prefect managed work pool.
- **6.4 CD:** a GitHub Actions step that logs in to Prefect Cloud with `secrets.PREFECT_API_KEY` and triggers the deployment (the course's `main.yaml` pattern).

(The model, the FastAPI service and CI were here before 2026-11-30; they are now Tasks 2.3, 4.3 and 5.1.)
