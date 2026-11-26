# ChurnOps Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A telecom-churn data pipeline that runs every 2 minutes on Prefect Cloud, plus a REST client that reads the pipeline's own details back, with the report and video that Assignment I asks for.

**Architecture:** Pure pandas functions (ingest, quality, preprocess, EDA, charts) driven by one YAML config, wrapped by a thin Prefect flow that is served from our machine and scheduled by Prefect Cloud. A separate `httpx` client reads flows, deployments, runs, logs and artifacts from the Prefect Cloud REST API and renders them.

**Tech Stack:** Python 3.12, pandas 3, scikit-learn, scipy, matplotlib, seaborn, Prefect 3.9, httpx, pydantic 2, pydantic-settings, PyYAML, Typer, pytest.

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
| 1 Data in | next | |
| 2 Insight | pending | |
| 3 DataOps | pending | needs a Prefect Cloud account + API key from the author |
| 4 API access | pending | needs Phase 3 running |
| 5 Submission | pending | needs group id, member names, due date |
| 6 Beyond | optional | |

## Log

| Date | What happened |
| --- | --- |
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

## Phase 1: Data in (assignment 1.1, 1.2, 1.3)

### Task 1.1: Business understanding

**Files:** Create `docs/BUSINESS.md`

- [ ] Write one page: the business problem (which customers are likely to leave, and what drives it), who uses the answer (retention team), the decision it supports, the dataset (source, rows, columns, target, class balance from the Log), why 7,043 rows are enough, and three questions the EDA must answer. No code.
- [ ] Commit.

### Task 1.2: Ingestion

**Files:** Create `src/churnops/ingest.py`, `tests/test_ingest.py`. Modify `src/churnops/cli.py` (`fetch-data`).

**Interfaces — Consumes:** `PipelineConfig`, `PROJECT_ROOT`. **Produces:** `ensure_dataset`, `load_raw`, `select_batch`, `IngestResult`, `DatasetError` (SPEC §4).

- [ ] Tests (network-free; `ensure_dataset` takes an injectable `fetch: Callable[[str], bytes]`):
  - `load_raw` on a CSV where a numeric column holds `" "` returns NaN there and a float dtype.
  - `ensure_dataset` does not call `fetch` when the file exists and the hash matches.
  - a hash mismatch raises `DatasetError` and leaves no partial file.
  - `select_batch` in `growing` mode with `base_rows=100, step_rows=50`: run 0 → 100 rows, run 2 → 200, run 10_000 → all rows; `full` mode → all rows regardless of run index.
- [ ] Implement. `fetch-data` downloads and prints rows, columns, sha256.
- [ ] Run `churnops fetch-data` for real once; confirm 7043 rows and the sha256 in `configs/pipeline.yaml`.
- [ ] Commit.

### Task 1.3: Quality checks (monitoring)

**Files:** Create `src/churnops/quality.py`, `tests/test_quality.py`

**Interfaces — Produces:** `check_quality(df, cfg) -> QualityReport`, `Check`, `DataContractError`.

- [ ] Tests: clean frame → `passed is True`; dropping a configured column → `DataContractError` whose message contains the column name; duplicate ids → a failed `duplicate_ids` check but no exception; a frame with only the negative class → a failed `target_balance` check but no exception; `min_rows` is not enforced when `batch.mode == "growing"`.
- [ ] Implement, tests green, commit.

### Task 1.4: Pre-processing

**Files:** Create `src/churnops/preprocess.py`, `tests/test_preprocess.py`

**Interfaces — Produces:** `summary_statistics`, `data_types`, `missing_values`, `impute_numeric`, `normalise`, `run_preprocess`, `PreprocessResult`, `MissingInfo`, `ScaleParams` (SPEC §4).

- [ ] Tests:
  - `missing_values` reports count and percent per column, and the 2 NaN planted in `tiny_df`.
  - `impute_numeric` with `median` fills with the median of the non-missing values, returns `{column: fill_value}`, leaves no NaN in numeric columns, and the input frame still has its NaN.
  - `normalise` `minmax` → every numeric column has min 0.0 and max 1.0; `zscore` → mean ≈ 0, std ≈ 1.
  - a constant column normalises to all 0.0 with no warning raised.
  - `run_preprocess(...)[1].to_dict()` passes `json.dumps(..., allow_nan=False)`.
- [ ] Implement, tests green.
- [ ] Wire `run-once` in `cli.py` to: ingest → quality → preprocess → write the run folder. Run it; open `artifacts/runs/<id>/preprocess.json` and check the 11 imputed `TotalCharges`.
- [ ] Commit. Update Status and Log.

---

## Phase 2: Insight (assignment 1.4)

### Task 2.1: EDA numbers

**Files:** Create `src/churnops/eda.py`, `tests/test_eda.py`

**Interfaces — Consumes:** the imputed (not normalised) frame from `run_preprocess`. **Produces:** every function in SPEC §4 `eda.py`, `EdaResult`, `FeatureScore(name, score)`.

- [ ] Tests:
  - `numeric_correlations` is symmetric, diagonal 1.0; a constant column gives `None` in `to_dict()`, not NaN.
  - `categorical_associations` returns Cramér's V in [0, 1]; a column identical to the target scores above 0.99; an independent one scores below 0.2 (seeded data).
  - `bin_features` adds `<col>_bin` with the configured labels; a value outside the edges falls in the last/first bin rather than NaN.
  - `encode_features` output is fully numeric, has no id column, target is 0/1 with `positive_label` → 1.
  - `feature_importance` returns `top_k_features` scores sorted descending, and on seeded data where one feature determines the target, that feature ranks first.
- [ ] Implement. Cramér's V via `scipy.stats.chi2_contingency`; importance via `RandomForestClassifier(n_estimators=200, random_state=cfg.eda.random_state)` or `mutual_info_classif` per config.
- [ ] Commit.

### Task 2.2: Charts and small-batch safety

**Files:** Create `src/churnops/charts.py`, `tests/test_charts.py`. Modify `src/churnops/cli.py` (`run-once` adds EDA + charts).

**Interfaces — Produces:** `univariate_charts`, `bivariate_charts`, `correlation_heatmap`, `importance_chart`.

- [ ] Tests: each function returns non-empty `dict[str, Figure]` / `Figure`; keys are filesystem-safe; `run_eda` and all chart functions succeed on a 30-row frame where one category value is absent and on a frame with a single target class (importance returns an empty list, charts still render).
- [ ] Implement: histogram + box per numeric, count plot per categorical (univariate); numeric vs target box plots, churn rate per category bars, binned-feature churn rate (bivariate).
- [ ] Run `churnops run-once`; look at every PNG in the run folder; fix anything unreadable.
- [ ] Commit. Update Status and Log.

---

## Phase 3: DataOps (assignment 1.5)

**Author action first:** create a free Prefect Cloud account and workspace, create an API key, and put `PREFECT_API_KEY`, `PREFECT_ACCOUNT_ID`, `PREFECT_WORKSPACE_ID` in `.env`. Then `prefect cloud login -k <key>` in the venv. The agent never types the key.

### Task 3.1: The flow

**Files:** Create `src/churnops/flow.py`, `tests/test_flow.py`

**Interfaces — Produces:** `churn_pipeline(config_path: str | None = None) -> dict` (returns the manifest dict), the six tasks, `serve_pipeline(cfg)`.

- [ ] Tests (inside `prefect_test_harness`, dataset fetch monkeypatched to the synthetic CSV): the flow returns a manifest listing `preprocess.json`, `eda.json` and at least one PNG; a second call in `growing` mode ingests more rows than the first; a `DataContractError` makes the flow run fail (state `Failed`), not pass silently.
- [ ] Implement. Each task logs: rows in, rows out, missing counts, fill values, top 5 features, files written. Task retries: `ingest_task` 2 retries, 5 s delay; others none.
- [ ] `publish_task`: one markdown artifact (run summary), one table artifact (top features), one table artifact (quality checks), and image/link artifacts for charts if the installed Prefect supports them; otherwise log the file paths. Check the installed API with `python -c "import prefect.artifacts as a; print(dir(a))"` before writing.
- [ ] Commit.

### Task 3.2: Schedule and cloud dashboard

**Files:** Modify `src/churnops/cli.py` (`serve`, `run-once` now calls the flow). Create `docs/RUNBOOK.md`.

- [ ] `churnops serve` calls `serve_pipeline`; interval comes from config (120).
- [ ] Run it against Prefect Cloud for at least 10 minutes. Confirm on the dashboard: the deployment with a 2-minute interval schedule, five or more completed runs, task-level logs, artifacts.
- [ ] `docs/RUNBOOK.md`: start, stop, what a healthy dashboard looks like, how to read a failed run, how to pause the schedule.
- [ ] Capture screenshots into `docs/report/screenshots/` using the names listed in Task 5.1.
- [ ] Commit. Update Status and Log.

---

## Phase 4: API access (assignment 3.1, 3.2, 3.3)

### Task 4.1: REST client

**Files:** Create `src/churnops/api/__init__.py`, `src/churnops/api/client.py`, `tests/test_api_client.py`

**Interfaces — Produces:** `PrefectCloudClient`, `ApiResponse`, `ApiError` (SPEC §4).

- [ ] First: open `https://app.prefect.cloud/api/docs` and write the exact method + path + body for each of the nine client methods into a table in `docs/API.md`. Do not code from memory.
- [ ] Tests with `httpx.MockTransport`: each method sends the documented method and path and `Authorization: Bearer <key>`; a 200 gives `ApiResponse.status_code == 200` and parsed `data`; 401, 404 and 429 raise `ApiError` with the right `status_code`; `repr(client)` and `str(ApiError)` never contain the key.
- [ ] Implement, tests green, commit.

### Task 4.2: Details report

**Files:** Create `src/churnops/api/report.py`, `tests/test_api_report.py`

**Interfaces — Produces:** `collect_details(client) -> AppDetails`, `render_console`, `render_html`.

- [ ] Tests (fake client returning canned payloads): `AppDetails` carries flow name, deployment name and schedule interval, at least 5 runs with state and duration, a success rate, log lines and artifact keys of the latest run; `render_html` writes a self-contained file (no external URLs) containing each of those; with zero runs it renders "no runs yet" instead of failing.
- [ ] Implement. The HTML shows, for every call made, the method, path, status code and elapsed ms: that is the evidence for 3.3.
- [ ] Commit.

### Task 4.3: CLI and Postman

**Files:** Modify `src/churnops/cli.py` (`api-report`). Create `postman/churnops.postman_collection.json`, `postman/churnops.postman_environment.example.json`.

- [ ] `churnops api-report [--html PATH]`. On `ApiError` 401/403: print `Prefect Cloud rejected the API key (401)`, exit 1, no traceback. Test it with a fake client.
- [ ] Postman collection: one request per client method using `{{base_url}}` and `{{api_key}}` variables, plus two negative requests (bad key → 401, unknown flow id → 404), each with a status-code test script. The environment example has placeholders only.
- [ ] Author runs the collection in Postman and saves screenshots (names in Task 5.1).
- [ ] Commit. Update Status and Log.

---

## Phase 5: Submission (a, b)

### Task 5.1: Report

**Files:** Create `docs/report/REPORT.md`, `docs/report/CONTRIBUTIONS.md`, `docs/report/screenshots/`

- [ ] Screenshot list (exact filenames): `01-dataset.png`, `02-summary-stats.png`, `03-missing-imputation.png`, `04-normalisation.png`, `05-correlation-heatmap.png`, `06-univariate.png`, `07-bivariate.png`, `08-feature-importance.png`, `09-deployment-schedule.png`, `10-flow-runs.png`, `11-task-logs.png`, `12-artifacts.png`, `13-api-report-html.png`, `14-postman-200.png`, `15-postman-401.png`, `16-postman-404.png`.
- [ ] `REPORT.md`: one section per assignment step in order (1.1 … 1.5, 3.1 … 3.3), each with what was done, the screenshot, and two or three sentences of explanation in the group's own words.
- [ ] `CONTRIBUTIONS.md`: a table of member → workstream → concrete pieces. Names and group id come from the author.
- [ ] Export to `<groupid>.docx` or `<groupid>.pdf`. The author uploads; the agent does not.

### Task 5.2: Video

**Files:** Create `docs/report/VIDEO_SCRIPT.md`

- [ ] A timed shot list: problem (30 s), dataset and config, `run-once` and the run folder, `serve` and the dashboard filling up, logs and artifacts, `api-report`, Postman positive and negative calls, wrap-up. Hide `.env` and the API key in every shot.
- [ ] Update Status and Log.

---

## Phase 6: Beyond (optional; start only when 1 to 5 are safe)

Each is independent; write a short plan for the chosen one before starting.

- **6.1 Drift monitoring:** compare this run's `eda.json` with the previous run's; publish a "what changed" artifact; fail-soft warning when churn rate moves more than a configured threshold.
- **6.2 Model + service:** a training task (logistic regression baseline), model saved per run, and a FastAPI service with `/health`, `/runs/latest`, `/predict`. This is the likely shape of Assignment II.
- **6.3 Container:** Dockerfile for the served flow and for the API service; needs Docker installed.
- **6.4 CI:** GitHub Actions running `pytest` on push.
- **6.5 Unattended runs:** move `serve` to a small VM or a Prefect managed work pool.
