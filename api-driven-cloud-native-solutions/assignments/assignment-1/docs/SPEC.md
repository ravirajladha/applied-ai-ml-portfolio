# ChurnOps: architecture spec

Assignment I, AIMLCZG549 API-driven Cloud Native Solutions. Group assignment, 15 marks, 3 weeks.
The assignment text is in `../Assignment 1.pdf` (one folder up, git-ignored). This file is the design.
`PLAN.md` next to it is the task list. Read both before touching code.

## 1. What we are building

A cloud-orchestrated data pipeline for **telecom customer churn**, plus an API layer that reads the
pipeline's own operational details back out of the cloud platform.

| Assignment step | Requirement | Where it lives |
| --- | --- | --- |
| 1.1 Business understanding | A data science business problem | `docs/BUSINESS.md` |
| 1.2 Data ingestion | Public dataset with enough records | `churnops/ingest.py`, `configs/pipeline.yaml` |
| 1.3 Pre-processing | Summary stats, dtypes, missing check, numeric imputation, normalisation | `churnops/preprocess.py` |
| 1.4 EDA | Correlations, numeric/categorical association, binning, encoding, feature importance, univariate + bivariate charts | `churnops/eda.py`, `churnops/charts.py` |
| 1.5 DataOps | Automate 1.3 + 1.4, run every 2 minutes, log everything, show on a cloud dashboard | `churnops/flow.py` on Prefect Cloud |
| 3.1 Retrieve details | Built-in APIs for flow, deployment, etc. | `churnops/api/client.py` |
| 3.2 Display details | At least four application details | `churnops/api/report.py` |
| 3.3 Test + document | API client, status codes, screenshots | `postman/`, `docs/report/` |
| Submission a | Report with screenshots and per-member contribution | `docs/report/` |
| Submission b | Demo video | `docs/report/VIDEO_SCRIPT.md` |

## 2. Decisions (and what would change them)

| # | Decision | Why | Revisit if |
| --- | --- | --- | --- |
| D1 | Orchestrator = **Prefect 3 + Prefect Cloud** (free Hobby tier) | The assignment's words "flow", "deployment", "built-in APIs", "cloud dashboard" are Prefect's own terms. Verified: `prefect==3.9.5` installs and runs on this machine. | The professor names a different tool. Only `flow.py` and `api/` change; the core modules do not import Prefect. |
| D2 | Dataset = **Telco Customer Churn** (7,043 rows, 21 columns, 11 blank `TotalCharges`) | Numeric + categorical columns, real missing values to impute, a clear target for feature importance. Downloadable without an account. | The group picks another dataset. Then only `configs/pipeline.yaml` and `docs/BUSINESS.md` change (see D4). |
| D3 | The flow runs with `flow.serve()` on our own machine; Prefect Cloud does scheduling, logs and the dashboard | No Docker, no cloud VM, no work pool to pay for. One command starts it. | We want it running unattended: move the same command to a small VM or a Prefect managed work pool (Phase 6). |
| D4 | **Config-driven, dataset-agnostic core.** Column roles (id, target, numeric, categorical), bins and thresholds are in `configs/pipeline.yaml`, never hard-coded | Swapping the dataset is a config edit. Tests can use a tiny synthetic frame. | Never. |
| D5 | **Pure core, thin orchestration.** `ingest`, `quality`, `preprocess`, `eda`, `charts` are plain functions: DataFrame in, result object out, no Prefect import, no global state | Unit-testable in milliseconds; portable to Airflow or a notebook; the orchestration layer stays about 100 lines. | Never. |
| D6 | **Every run is a folder**: `artifacts/runs/<run_id>/` with `metrics.json`, `preprocess.json`, `eda.json`, charts as PNG, and `manifest.json` listing them | Reproducible evidence for the report; later runs can be compared for drift. | Never. |
| D7 | **Growing-batch simulation.** Run *n* ingests the first `min(rows, base + n * step)` rows, so a pipeline that fires every 2 minutes shows data arriving and metrics moving | Running the same static file 100 times gives a dull dashboard and nothing to monitor. `batch.mode: full` turns it off. | The grader wants the full dataset every run: set `batch.mode: full`. |
| D8 | Results are published to the dashboard as **Prefect artifacts** (markdown summary, tables, chart images) as well as log lines | "Display on a cloud dashboard" is then more than a wall of text. | Artifact API changes; logging alone still satisfies 1.5. |
| D9 | API layer = our own small **typed client over the Prefect Cloud REST API** with `httpx`, not the Prefect Python SDK | The marks are for using the REST APIs and showing HTTP status codes; the same calls go straight into Postman. | Never. |
| D10 | Secrets only in `.env` (git-ignored), read by `pydantic-settings`. `.env.example` lists the names | API keys must never reach git, the report or the video. | Never. |

## 3. Architecture

```
            configs/pipeline.yaml
                    |
                    v
 data/raw/*.csv -> ingest -> quality -> preprocess -> eda -> charts
 (public CSV)        |          |           |          |        |
                     +----------+-----------+----------+--------+
                                    |
                 artifacts/runs/<run_id>/  (json + png + manifest)
                                    |
     churnops/flow.py  (Prefect tasks wrap the functions above)
                                    |  flow.serve(interval=120)
                                    v
            Prefect Cloud: schedule, flow runs, logs, artifacts
                                    |
                     Prefect Cloud REST API (Bearer key)
                                    |
        churnops/api/client.py -> report.py -> console table + HTML page
                                    |
                               Postman collection
```

Layers, from inside out. A layer may import only from layers above it in this list:

1. `config.py`, `settings.py`, `runs.py`: configuration, secrets, run folder.
2. `ingest.py`, `quality.py`, `preprocess.py`, `eda.py`, `charts.py`: pure data functions.
3. `flow.py`: Prefect tasks and the flow. The only pipeline file that imports `prefect`.
4. `api/client.py`, `api/report.py`: REST client and display. Imports `httpx`, never `prefect`.
5. `cli.py`: the single entry point for humans.

## 4. Module contracts

Types are in `churnops/config.py` and `churnops/runs.py` unless noted. All result objects are
frozen dataclasses with a `to_dict()` that returns JSON-safe values (no numpy types, no NaN: use `None`).

### `config.py`
- `load_config(path: Path | None = None) -> PipelineConfig`. Default path is `configs/pipeline.yaml`
  at the project root. Raises `ConfigError` with the offending key on a bad file.
- `PipelineConfig` (pydantic): `dataset: DatasetConfig`, `batch: BatchConfig`,
  `preprocess: PreprocessConfig`, `eda: EdaConfig`, `schedule: ScheduleConfig`, `paths: PathsConfig`.
- `DatasetConfig`: `name`, `url`, `filename`, `sha256 | None`, `id_column | None`, `target`,
  `positive_label`, `numeric: list[str]`, `categorical: list[str]`, `min_rows: int`.
- `BatchConfig`: `mode: Literal["full", "growing"]`, `base_rows`, `step_rows`.
- `PreprocessConfig`: `impute: Literal["median", "mean"]`, `normalise: Literal["minmax", "zscore"]`.
- `EdaConfig`: `bins: dict[str, BinSpec]` (`edges`, `labels`), `top_k_features: int`,
  `importance: Literal["random_forest", "mutual_info"]`, `random_state: int`.
- `ScheduleConfig`: `interval_seconds: int = 120`, `deployment_name`, `flow_name`, `tags`.
- `PathsConfig`: `raw_dir`, `artifacts_dir` (relative to project root).

### `settings.py`
- `Settings` (pydantic-settings, reads `.env`): `prefect_api_key: SecretStr | None`,
  `prefect_account_id: str | None`, `prefect_workspace_id: str | None`.
- `Settings.api_base_url -> str`:
  `https://api.prefect.cloud/api/accounts/{account_id}/workspaces/{workspace_id}`.
  Raises `SettingsError` naming the missing variable.

### `runs.py`
- `new_run_id(now: datetime | None = None) -> str`: UTC, `YYYYMMDDTHHMMSSZ-<4 hex>`.
- `RunContext(run_id, root: Path)`: `dir`, `save_json(name, obj) -> Path`,
  `save_figure(name, fig) -> Path` (closes the figure), `write_manifest() -> Path`.
- `count_runs(artifacts_dir) -> int`: number of finished runs, used by the growing batch.

### `ingest.py`
- `ensure_dataset(cfg) -> Path`: download once to `raw_dir`, verify `sha256` when set.
- `load_raw(path, cfg) -> pd.DataFrame`: reads as-is; blank strings in numeric columns become NaN.
- `select_batch(df, cfg, run_index: int) -> pd.DataFrame`.
- `IngestResult`: `rows`, `columns`, `source`, `sha256`, `batch_mode`, `run_index`.

### `quality.py` (monitoring)
- `check_quality(df, cfg) -> QualityReport`: schema (all configured columns present), row count
  against `min_rows` (skipped in growing mode until reached), duplicate ids, missing % per column,
  target class balance. `QualityReport.passed: bool`, `checks: list[Check]` (`name`, `passed`, `detail`).
- A missing configured column is a hard failure (`DataContractError`); everything else is a
  recorded warning so the run still completes and shows on the dashboard.

### `preprocess.py` (1.3)
- `summary_statistics(df, cfg) -> dict`, `data_types(df) -> dict[str, str]`,
  `missing_values(df) -> dict[str, MissingInfo]`,
  `impute_numeric(df, cfg) -> tuple[pd.DataFrame, dict[str, float]]` (returns fill values used),
  `normalise(df, cfg) -> tuple[pd.DataFrame, dict[str, ScaleParams]]`.
- `run_preprocess(df, cfg) -> tuple[pd.DataFrame, PreprocessResult]`: never mutates its input.

### `eda.py` (1.4)
- `numeric_correlations(df, cfg) -> pd.DataFrame` (Pearson),
  `categorical_associations(df, cfg) -> dict[str, float]` (Cramér's V against the target),
  `numeric_target_association(df, cfg) -> dict[str, float]` (point-biserial),
  `bin_features(df, cfg) -> pd.DataFrame`, `encode_features(df, cfg) -> pd.DataFrame`
  (one-hot for multi-class, 0/1 for binary, target mapped with `positive_label`),
  `feature_importance(encoded, cfg) -> list[FeatureScore]`.
- `run_eda(df, cfg) -> EdaResult`.

### `charts.py` (1.4)
- `univariate_charts(df, cfg) -> dict[str, Figure]`, `bivariate_charts(df, cfg) -> dict[str, Figure]`,
  `correlation_heatmap(corr) -> Figure`, `importance_chart(scores) -> Figure`.
- Uses the `Agg` backend; never calls `plt.show()`.

### `flow.py` (1.5)
- Tasks `ingest_task`, `quality_task`, `preprocess_task`, `eda_task`, `charts_task`, `publish_task`.
- `@flow(name=cfg.schedule.flow_name) churn_pipeline(config_path: str | None = None) -> dict`.
- Every task logs its headline numbers with `get_run_logger()`. `publish_task` creates the artifacts.
- `serve_pipeline(cfg)`: `churn_pipeline.serve(name=..., interval=cfg.schedule.interval_seconds, tags=...)`.

### `api/client.py` (3.1)
- `PrefectCloudClient(base_url, api_key, timeout=30)`: `list_flows()`, `get_flow(id)`,
  `list_deployments()`, `get_deployment(id)`, `list_flow_runs(limit, deployment_id=None)`,
  `get_flow_run(id)`, `list_logs(flow_run_id, limit)`, `list_artifacts(flow_run_id)`,
  `workspace_health()`.
- Every method returns `ApiResponse(status_code, elapsed_ms, method, url, data)`; a non-2xx raises
  `ApiError` carrying the same fields. Exact paths are confirmed against
  `https://app.prefect.cloud/api/docs` in Phase 4 before they are written into code.

### `api/report.py` (3.2)
- `collect_details(client) -> AppDetails`: flow, deployment + schedule, last N runs with state and
  duration, success rate, latest run's logs, latest run's artifacts. More than the required four.
- `render_console(details) -> str`, `render_html(details, out: Path) -> Path`.

### `cli.py`
`churnops fetch-data | run-once | serve | api-report [--html PATH] | doctor`

## 5. Non-negotiables

- Python 3.12. Install with `pip install --only-binary=:all: -e ".[dev]"`. This laptop is Windows on
  ARM: without `--only-binary` pip tries to compile `cryptography` and fails.
- pandas 3: text columns have dtype `str`, not `object`. Select them with
  `df.select_dtypes(include="str")` or by the configured column lists, never `== object`.
- No secret in git, logs, screenshots or the video. `doctor` prints key *presence*, never the key.
- Core modules (layer 2) never import `prefect`. `api/` never imports `prefect`.
- Core functions never mutate the DataFrame they are given.
- `data/` and `artifacts/` are git-ignored. Evidence chosen for the report is copied into `docs/report/`.
- Tests never touch the network or Prefect Cloud. Flow tests use `prefect_test_harness`; API tests use
  `httpx.MockTransport`.

## 6. Roadmap

| Phase | Outcome | Assignment steps |
| --- | --- | --- |
| 0 Foundation | Project skeleton, config, settings, run folders, CLI shell, tests green | none (enabler) |
| 1 Data in | Dataset download, batch selection, quality checks, pre-processing | 1.1, 1.2, 1.3 |
| 2 Insight | EDA numbers and charts | 1.4 |
| 3 DataOps | Prefect flow, 2-minute schedule, logs and artifacts on Prefect Cloud | 1.5 |
| 4 API access | REST client, details report, Postman collection | 3.1, 3.2, 3.3 |
| 5 Submission | Report, screenshots, contributions, video script | a, b |
| 6 Beyond (optional) | Drift between runs, churn model + `/predict` service, container, CI | none; groundwork for Assignment II |

Phases 1 to 5 are the graded scope. Phase 6 is only started when 1 to 5 are submitted or clearly safe.

## 7. What is deliberately not here yet

- No database: run folders and Prefect Cloud are the stores.
- No model training before Phase 6: the assignment asks for a pipeline and feature importance, not a model.
- No Docker before Phase 6: Docker is not installed on this machine and `serve()` does not need it.
- No web framework for the details page: a static HTML file is enough for "display".
