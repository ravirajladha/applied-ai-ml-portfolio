# Screenshot checklist (25 files in `docs/report/screenshots/`)

Before every capture: close or hide `.env`, never show the API key (Postman environment values, terminal history, Prefect profile page). Use the exact file names below; the report already points at them. PNG, a readable window size (about 1400 px wide).

Start what you need first (in `assignments/assignment-1`):

```
.venv\Scripts\churnops.exe serve          # keep running: the dashboard fills every 2 minutes
.venv\Scripts\churnops.exe api-serve      # second terminal: our API at http://127.0.0.1:8000
```

Prefect Cloud workspace: https://app.prefect.cloud/account/cdff902a-d2cd-4e55-a8fb-b64ef21dafb5/workspace/2d1a442b-2f1b-4959-8185-486950d73df6
Deployment page: https://app.prefect.cloud/account/cdff902a-d2cd-4e55-a8fb-b64ef21dafb5/workspace/2d1a442b-2f1b-4959-8185-486950d73df6/deployments/deployment/07e8a394-0ddf-4c46-af8f-e4674d14d660

| # | File | Status | How to capture |
| --- | --- | --- | --- |
| 01 | `01-dataset.png` | missing | Terminal: `churnops fetch-data` (shows 7043 rows, 21 columns, sha256). Optionally open `data/raw/telco_churn.csv` in VS Code beside it. |
| 02 | `02-summary-stats.png` | missing | Terminal: `churnops run-once --local`, then open the newest `artifacts/runs/<id>/preprocess.json` in VS Code at `summary_before` → `numeric`. |
| 03 | `03-missing-imputation.png` | missing | Same `preprocess.json`: `missing_before.TotalCharges` (11), `fill_values` (1397.475), `missing_after.TotalCharges` (0). Use a full-data run (set `batch.mode: full` in `configs/pipeline.yaml` for this one run, then set it back to `growing`). |
| 04 | `04-cleaning-numbers.png` | missing | Terminal output line `preprocess: 7043 -> 7043 rows (0 duplicate rows, 0 repeated ids removed); imputed {'TotalCharges': 11}; 0 outliers capped` from the full-data `run-once --local`. |
| 05 | `05-normalisation.png` | missing | Same `preprocess.json` at `scale_params` (min-max: center and scale per column). |
| 06 | `06-correlation-heatmap.png` | done | Copied from a full-data run. |
| 07 | `07-univariate.png` | done | Copied from a full-data run (categorical counts grid). Optional extra: `uni_numeric_tenure.png` from any run folder. |
| 08 | `08-bivariate.png` | done | Copied from a full-data run (churn rate per category). |
| 09 | `09-feature-importance.png` | done | Copied from a full-data run. |
| 10 | `10-model-metrics.png` | missing | Terminal `model:` line from the full-data `run-once --local`, or `model.json` open in VS Code (metrics + confusion matrix). |
| 11 | `11-code-vscode.png` | missing | VS Code with `src/churnops/flow.py` open at the `@flow` function `churn_pipeline`. |
| 12 | `12-project-structure.png` | missing | VS Code Explorer with `src/churnops`, `tests`, `configs`, `docs`, `postman` expanded. |
| 13 | `13-deployment-schedule.png` | missing | Prefect Cloud → Deployments → `churn-pipeline-every-2-min` (shows "Every 2 minutes", status Ready, tags incl. group-80). |
| 14 | `14-flow-runs.png` | missing | Prefect Cloud → Runs (or the deployment's Runs tab) after 10+ minutes of `serve`: a row of green Completed runs 2 minutes apart. |
| 15 | `15-task-states.png` | missing | Open one completed flow run → its task graph/list with the 7 tasks Completed. |
| 16 | `16-task-logs.png` | missing | Same flow run → Logs tab (ingest rows, quality checks, model line visible). |
| 17 | `17-artifacts.png` | missing | Same flow run → Artifacts tab, or the workspace Artifacts page; open `churn-run-summary`. |
| 18 | `18-api-report-html.png` | missing | Terminal: `churnops api-report --html artifacts/api-details.html`, open the HTML in the browser; capture the six detail cards and the API-calls table. |
| 19 | `19-swagger.png` | missing | Browser: http://127.0.0.1:8000/docs (all endpoints listed). |
| 20 | `20-predict-post.png` | missing | Swagger → `POST /predict` → Try it out → Execute with the example body; capture request and 200 response with probabilities. |
| 21 | `21-runs-get.png` | missing | Browser: http://127.0.0.1:8000/runs?limit=5 (JSON), or Swagger `GET /runs` → Execute. |
| 22 | `22-postman-200.png` | missing | Postman: Import `postman/churnops.postman_collection.json` and the environment example; set `base_url` and `api_key` (secret type, hidden). Run "Recent flow runs": capture status 200 and the Test Results tab (all passed). Better: Collection → Run → capture the runner summary (20 requests, all tests passed). Hide the environment values. |
| 23 | `23-postman-401.png` | missing | Postman: "NEGATIVE: wrong API key -> 401": status 401 and `Invalid authentication credentials`. |
| 24 | `24-postman-404.png` | missing | Postman: "NEGATIVE: unknown flow id -> 404": status 404 and `Flow not found`. |
| 25 | `25-github-actions.png` | missing | GitHub → the group repo → Actions → the green test workflow run. |

After capturing, rebuild the Word file: `.venv\Scripts\python.exe docs\report\export_docx.py` (it embeds every screenshot that exists).
