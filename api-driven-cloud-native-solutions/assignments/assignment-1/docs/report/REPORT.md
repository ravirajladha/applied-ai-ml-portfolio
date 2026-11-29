# ChurnOps: a cloud-orchestrated churn data pipeline with API access

**AIMLCZG549 API-driven Cloud Native Solutions · Assignment I · Group 80**

| Member | BITS ID |
| --- | --- |
| Ravi Raj Ladha | ________ |
| A Yamuna Shivani | ________ |
| Aditya Anand | ________ |
| Ankita Priya | ________ |

Submitted: ________ · Demo video: ________ (Google Drive link) · Source code: https://github.com/ravirajladha/churnops-group80

---

## 1. Problem statement

A telecom operator loses customers every month. Keeping a customer costs much less than winning a new
one, so the retention team needs to know which customers are likely to leave (churn) and why, early
enough to act. We treat this as a binary classification problem: for every customer, predict
`Churn = Yes / No`, and explain which factors drive it.

## 2. Objectives

1. Ingest a public churn dataset and check its quality on every run.
2. Pre-process it: summary statistics, data types, missing values, imputation, duplicates, outliers, normalisation.
3. Explore it: correlations, category and number associations with churn, binning, encoding, feature importance, charts.
4. Train a baseline churn model and record its metrics on every run.
5. Automate steps 2 to 4 as a workflow that runs every 2 minutes on a cloud orchestrator, logging every activity and showing it on a cloud dashboard.
6. Read the application's details (flow, deployment, runs, logs, artifacts) back through the platform's built-in REST APIs, display them, and test the APIs with Postman.
7. Expose our own REST API for predictions and pipeline status, and run the tests in CI.

## 3. Architecture

The solution has five layers. The data steps are plain Python functions that know nothing about the
orchestrator; Prefect only wraps them. That keeps every step unit-testable offline and would let us
swap Prefect for another orchestrator by changing one file.

```
 PRESENTATION   churnops CLI          details page (3.2)        Swagger UI + Postman (3.3)
                     |                       |                            |
 API            own FastAPI service (/runs, /predict)   Prefect REST client (3.1)
                     |                                            |
 ORCHESTRATION  Prefect flow, 7 tasks  <---- schedule every 120 s ----  Prefect Cloud
                     |
 DATA STEPS     ingest -> quality -> pre-process -> EDA + charts -> train
                     |
 ARTIFACTS      artifacts/runs/<run_id>/ (json, charts, model)   + logs and artifacts on the dashboard
```

| Layer | What it does | Code |
| --- | --- | --- |
| Presentation | Commands people run; the details page; Swagger and Postman | `cli.py`, `api/report.py`, `postman/` |
| API | Our own REST service; a typed client over Prefect Cloud's REST API | `service.py`, `api/client.py` |
| Orchestration | One Prefect flow of 7 tasks, scheduled every 120 seconds by Prefect Cloud | `flow.py` |
| Data steps | Ingestion, quality gates, pre-processing, EDA, charts, model | `ingest.py`, `quality.py`, `preprocess.py`, `eda.py`, `charts.py`, `train.py` |
| Artifacts and observability | A folder per run; task logs and 4 artifacts per run on the dashboard | `runs.py`, `flow.py` |

## 4. End-to-end flow

1. Prefect Cloud triggers the deployment `churn-pipeline-every-2-min` every 120 seconds.
2. `churnops serve`, running on our machine, picks up the run and executes the flow `churn-pipeline`.
3. **ingest**: load the CSV (downloaded once, checksum verified) and select this run's batch.
4. **quality**: schema, completeness, validity and uniqueness gates. A missing column fails the run.
5. **preprocess**: describe, remove duplicates, impute, cap outliers, normalise.
6. **eda**: correlations, associations, binning, encoding, feature importance.
7. **charts**: 10 univariate and bivariate charts.
8. **train**: logistic regression with hold-out metrics; the model is saved.
9. **publish**: write the run manifest; publish a markdown summary and three tables to the dashboard.
10. The Prefect REST API and our FastAPI service read the results back.

To show data arriving over time, run *n* reads the first 1,000 + 250 × *n* rows ("growing batch").
From run 25 on, every run sees all 7,043 customers. `batch.mode: full` in the config turns this off.

## 5. Code and project structure

![Code in VS Code](screenshots/11-code-vscode.png)

The code is a Python 3.12 package driven by one configuration file, `configs/pipeline.yaml`. Column
roles, bins, batch size, the schedule and the model are all set there, so changing the dataset is a
configuration edit, not a code change.

![Project structure](screenshots/12-project-structure.png)

```
configs/pipeline.yaml   dataset contract, batch, schedule, model
src/churnops/           ingest, quality, preprocess, eda, charts, train, pipeline, flow, api/, service, cli
tests/                  130 automated tests (no network, no cloud)
docs/                   spec, plan, runbook, API notes, this report
postman/                Postman collection and environment template
.github/workflows/      CI: tests on every push
```

## 6. Data ingestion (step 1.2)

![The dataset](screenshots/01-dataset.png)

We use the **Telco Customer Churn** dataset (IBM sample data, also on Kaggle): **7,043 customers × 21
columns**. It has 3 numeric features (`tenure`, `MonthlyCharges`, `TotalCharges`), 16 categorical
features (demographics, phone and internet services, contract, billing, payment method), the target
`Churn` (1,869 Yes, 26.5%; 5,174 No) and the id `customerID`. With 1,869 positive examples it is large
enough for stable statistics and a baseline model.

`churnops fetch-data` downloads the file once and verifies its SHA-256 checksum. On load, the 11 blank
`TotalCharges` cells (a single space, for customers with `tenure = 0`) become proper missing values so
the column stays numeric.

## 7. Pre-processing (step 1.3)

![Summary statistics](screenshots/02-summary-stats.png)

**Summary statistics and data types.** `tenure` is int64; `MonthlyCharges` and `TotalCharges` are
float64; the other 18 columns are text. Means (standard deviations): tenure 32.37 months (24.56),
MonthlyCharges 64.76 (30.09), TotalCharges 2,283.30 (2,266.77, over 7,032 non-missing values).

**Quality gates.** Every run checks the data before cleaning it:

| Gate | Check | Full dataset |
| --- | --- | --- |
| Schema | All 21 configured columns present (else the run fails) | passed |
| Completeness | At least 5,000 rows; missing share per column | passed: 7,043 rows; TotalCharges 11 (0.16%) |
| Validity | Target is Yes/No only; minority class at least 5% | passed: Yes = 26.5% |
| Uniqueness | No repeated customerID | passed: 0 repeats |

![Missing values and imputation](screenshots/03-missing-imputation.png)

**Missing values and imputation.** 11 `TotalCharges` were missing. We fill numeric gaps with the
median, **1,397.475**. The mean (2,283.30) would be pulled up by the few very large totals and would
make a brand-new customer look like they had already paid over 2,000.

![Cleaning numbers](screenshots/04-cleaning-numbers.png)

**Cleaning numbers.** Rows in: **7,043**. Exact duplicate rows removed: **0**. Repeated ids removed:
**0**. Outliers capped with the 1.5 × IQR rule: **0** (fences: tenure −60 to 124, MonthlyCharges −46.0
to 171.4, TotalCharges −4,674 to 8,863). Rows out: **7,043**. This dataset is clean; the checks still
run every time so that bad data arriving later is caught and recorded.

![Normalisation](screenshots/05-normalisation.png)

**Normalisation.** Min-max scaling maps every numeric column to 0..1: tenure ÷ 72,
(MonthlyCharges − 18.25) ÷ 100.5, (TotalCharges − 18.8) ÷ 8,666. The scaled copy feeds the model; EDA
uses the clean data in original units.

## 8. Exploratory data analysis (step 1.4)

![Correlation heatmap](screenshots/06-correlation-heatmap.png)

**Correlation between numeric features (Pearson).** tenure and TotalCharges 0.83 (long-standing
customers have paid more in total), MonthlyCharges and TotalCharges 0.65, tenure and MonthlyCharges 0.25.

**Numeric features against churn (point-biserial).** tenure −0.352 (longer tenure, less churn),
MonthlyCharges +0.193, TotalCharges −0.199.

**Categorical features against churn (Cramér's V, 0 = no link, 1 = perfect).** Contract 0.410,
OnlineSecurity 0.347, TechSupport 0.343, InternetService 0.322, PaymentMethod 0.303, OnlineBackup 0.292.

![Univariate charts](screenshots/07-univariate.png)

**Univariate analysis.** Histograms and box plots for each numeric feature and count plots for every
categorical feature show the shape of the data: many short-tenure customers, a cluster of low monthly
charges, and month-to-month as the most common contract.

![Bivariate charts](screenshots/08-bivariate.png)

**Bivariate analysis and binning.** Churn rate per category value and per binned band:

| Feature | Churn rate |
| --- | --- |
| Contract | month-to-month 42.7%, one year 11.3%, two year 2.8% |
| Tenure band (binned) | 0–1 yr 47.4%, 1–2 yr 28.7%, 2–4 yr 20.4%, 4–6 yr 9.5% |
| MonthlyCharges band (binned) | low 10.9%, medium 23.9%, high 35.4% |
| InternetService | fibre optic 41.9%, DSL 19.0%, none 7.4% |
| PaymentMethod | electronic check 45.3%, others 15.2% to 19.1% |
| gender | 26.9% vs 26.2% (no effect) |

![Feature importance](screenshots/09-feature-importance.png)

**Encoding and feature importance.** Yes/No columns become 0/1 and multi-valued categories are one-hot
encoded, giving 40 numeric columns. A random forest ranks TotalCharges, MonthlyCharges and tenure
highest, then Contract = month-to-month and TechSupport = No. Random-forest importance favours
continuous columns (it even places `gender_Male` in its top 10), so we read it together with Cramér's V
and the model's weights. Together they tell one story: **short tenure, a month-to-month contract, no
online security or tech support, fibre internet and electronic-check payment** mark a high-risk customer.

## 9. Churn model

![Model metrics](screenshots/10-model-metrics.png)

A logistic regression with balanced class weights is trained on every run, on an 80/20 stratified split
(5,634 training rows, 1,409 test rows), and saved as `model.joblib` in the run folder.

| Accuracy | Precision | Recall | F1 | ROC-AUC |
| --- | --- | --- | --- | --- |
| 0.738 | 0.504 | **0.783** | 0.614 | 0.841 |

Confusion matrix (rows = actual No / Yes, columns = predicted No / Yes): [[747, 288], [81, 293]].
We judge the model mainly on recall: 73.5% of customers stay, so a model that always says "No" is
73.5% accurate and useless. Ours catches 293 of the 374 leavers in the test set. The largest weights
agree with the EDA: tenure −2.80, TotalCharges +1.06, two-year contract −0.73, month-to-month +0.73,
fibre optic +0.47. A random forest scored no better (ROC-AUC 0.836), so we keep the simpler, explainable model.

## 10. DataOps on Prefect Cloud (step 1.5)

![Deployment and schedule](screenshots/13-deployment-schedule.png)

Steps 1.3 and 1.4 (and the model) run as one Prefect **flow**, `churn-pipeline`, made of 7 **tasks**:
ingest, quality, preprocess, eda, charts, train, publish. `churnops serve` registers the **deployment**
`churn-pipeline-every-2-min` with a **120-second interval schedule** (tags `assignment-1`, `churn`,
`group-80`); Prefect Cloud triggers it and our machine executes it.

![Flow runs](screenshots/14-flow-runs.png)

The run history shows a new flow run every 2 minutes. Every scheduled run we observed completed
successfully in about 7 seconds, and each one read 250 more rows than the last.

![Task states](screenshots/15-task-states.png)

Each flow run shows its 7 task runs and their states. The ingest task retries twice (5 s apart) because
a download can fail briefly; the quality task does not retry, because a missing column is permanent.

![Task logs](screenshots/16-task-logs.png)

Every task logs its headline numbers with Prefect's run logger: rows in and out, each quality check,
values imputed, fill values, outliers capped, top features, model metrics and files written (about 24
log lines per run).

![Artifacts](screenshots/17-artifacts.png)

Every run also publishes 4 artifacts to the dashboard: a markdown run summary and tables of quality
checks, top features and model metrics. Locally, each run writes `artifacts/runs/<run_id>/` with
`ingest.json`, `quality.json`, `preprocess.json`, `eda.json`, 10 charts, `model.joblib`, `model.json`
and `manifest.json`.

## 11. API access (steps 3.1, 3.2, 3.3)

### 3.1 Retrieving application details through Prefect's built-in REST API

Base URL `https://api.prefect.cloud/api/accounts/<account>/workspaces/<workspace>`, header
`Authorization: Bearer <API key>`. We checked each call against the live workspace before coding it.

| Detail | Method and path | Status |
| --- | --- | --- |
| Workspace health | `GET /health` | 200 |
| Flows | `POST /flows/filter`, `GET /flows/{id}` | 200 |
| Deployment and schedule | `POST /deployments/filter`, `GET /deployments/{id}` | 200 |
| Flow runs | `POST /flow_runs/filter`, `GET /flow_runs/{id}` | 200 |
| Task runs | `POST /task_runs/filter` | 200 |
| Logs | `POST /logs/filter` | 200 |
| Artifacts | `POST /artifacts/filter` | 200 |

Typical response time was 330 to 560 ms.

### 3.2 Displaying the details

![API details page](screenshots/18-api-report-html.png)

`churnops api-report --html details.html` reads and displays **six** application details: (1) the flow,
(2) the deployment with its 120 s schedule, status and tags, (3) recent flow runs with state and
duration, (4) the success rate and mean duration, (5) the latest run's 7 tasks and its log lines, and
(6) the latest run's artifacts. The page also lists every API call made, with method, path, HTTP status
and time.

### Our own REST API (FastAPI)

![Swagger UI](screenshots/19-swagger.png)

`churnops api-serve` starts our service; Swagger UI at `/docs` documents it.

| Endpoint | Purpose | Status codes |
| --- | --- | --- |
| `GET /health` | Service, dataset, finished runs, model available | 200 |
| `GET /runs?limit=` | Run history, newest first | 200, 422 |
| `GET /runs/latest`, `GET /runs/{run_id}` | One run's manifest and metrics | 200, 404 |
| `GET /pipeline/status` | Deployment and latest runs, read from Prefect Cloud | 200, 502, 503 |
| `POST /predict` | Churn probability for raw customer records | 200, 409, 422 |

![POST /predict](screenshots/20-predict-post.png)

A new month-to-month customer on fibre internet paying by electronic check scores about **0.88**; a
customer of 70 months on a two-year contract scores about **0.04**.

![GET /runs](screenshots/21-runs-get.png)

### 3.3 Testing with Postman

![Postman 200](screenshots/22-postman-200.png)

The Postman collection (`postman/churnops.postman_collection.json`) has **20 requests** in two folders:
13 against Prefect Cloud and 7 against our service. Each request has tests for the status code, a JSON
body and the response time; earlier requests save ids (flow, deployment, flow run) for later ones. All 20
returned their expected status code against the live APIs.

![Postman 401](screenshots/23-postman-401.png)

Negative tests: a wrong API key returns **401** ("Invalid authentication credentials").

![Postman 404](screenshots/24-postman-404.png)

An unknown flow id returns **404** ("Flow not found"); a malformed filter body returns **422**, and so
does a `/predict` request with text in a numeric field.

## 12. Testing and CI

![GitHub Actions](screenshots/25-github-actions.png)

130 automated tests cover every step: ingestion, quality gates, pre-processing, EDA, charts, the model,
the Prefect flow (against a temporary local Prefect server), the REST client (against a mock transport),
the details page, the FastAPI service and the command line. None uses the network or Prefect Cloud.
A GitHub Actions workflow (`.github/workflows/ci.yaml`) runs them on every push and pull request,
with read-only permissions and no secrets.

## 13. Where each assignment step is

| Step | Section | Screenshots |
| --- | --- | --- |
| 1.1 Business understanding | 1, 2 | |
| 1.2 Data ingestion | 6 | 01 |
| 1.3 Pre-processing | 7 | 02, 03, 04, 05 |
| 1.4 EDA | 8 | 06, 07, 08, 09 |
| Model (class guidance) | 9 | 10 |
| 1.5 DataOps | 10 | 13, 14, 15, 16, 17 |
| 3.1 Retrieve details | 11 (3.1) | 18 |
| 3.2 Display details | 11 (3.2) | 18 |
| 3.3 Test and document | 11 (3.3) | 19, 20, 21, 22, 23, 24 |
| Code, structure, CI | 5, 12 | 11, 12, 25 |

## 14. Contributions

| Member | BITS ID | Workstream | Concrete pieces |
| --- | --- | --- | --- |
| Ravi Raj Ladha | ________ | ________ | ________ |
| A Yamuna Shivani | ________ | ________ | ________ |
| Aditya Anand | ________ | ________ | ________ |
| Ankita Priya | ________ | ________ | ________ |

The four workstreams are (1) problem, data and pre-processing, (2) EDA and model, (3) DataOps on
Prefect Cloud, (4) API access and testing; see `CONTRIBUTIONS.md`.

## 15. Conclusion and limitations

The pipeline runs unattended every 2 minutes on Prefect Cloud, checks and cleans the data, explains
churn (contract type and tenure matter most) and trains a model that catches 78% of leavers, while
every run is logged, published and readable through REST APIs.

Limitations: the flow runs on one laptop, so runs stop when it sleeps (a small VM or a Prefect managed
work pool would fix this); the "growing batch" simulates new data from a static file; the model is a
baseline without tuning; and the dataset needed little cleaning, so the cleaning steps were exercised
mainly by tests.
