# Demo video: shot list (target 9 to 10 minutes)

Group 80 · ChurnOps · Assignment I, AIMLCZG549. Due 8 Dec 2026. Upload to Google Drive (anyone with the
link can view), put the link on the report's cover page, and every member uploads the report.

Each member presents the part they own (from `docs/report/CONTRIBUTIONS.md`). Speakers below are
workstream numbers: **W1** data and pre-processing, **W2** EDA and model, **W3** DataOps, **W4** API access.

## Before recording (10 minutes of set-up)

- [ ] Close or hide `.env`. In VS Code, close every tab that shows it; the Explorer may list the file name, never its content.
- [ ] Start the schedule at least 15 minutes earlier so the dashboard has a full page of green runs: `.venv\Scripts\churnops.exe serve`.
- [ ] Start the service in a second terminal: `.venv\Scripts\churnops.exe api-serve`.
- [ ] Postman: open the collection, select the environment, and **hide the `api_key` value** (it is a secret type; never click the eye icon on camera).
- [ ] Browser tabs ready: Prefect Cloud Deployments page, one flow run, Artifacts page, `http://127.0.0.1:8000/docs`, the GitHub Actions page.
- [ ] Screen at 1920 x 1080, terminal font 16+, notifications off.

## Shot list

| # | Time | Speaker | Show on screen | Say (in your own words) |
| --- | --- | --- | --- | --- |
| 1 | 0:00 to 0:40 | W1 | Title slide or `README.md`: group, members | Problem: a telecom company wants to know which customers will leave and why, so the retention team can act. Binary classification on 7,043 customers. |
| 2 | 0:40 to 1:30 | W1 | `docs/report/REPORT.md` architecture section | Five layers: data steps, artifacts, orchestration on Prefect Cloud, API layer, presentation. Data steps are plain Python; Prefect wraps them. |
| 3 | 1:30 to 2:30 | W1 | VS Code: `configs/pipeline.yaml`, then terminal `churnops fetch-data` | One config file drives everything. Dataset downloaded once and checksum-verified: 7,043 rows, 21 columns. 11 blank TotalCharges become missing values. |
| 4 | 2:30 to 3:30 | W1 | Terminal `churnops run-once`; open the run folder and `preprocess.json` | Quality gates (schema, completeness, validity, uniqueness). Cleaning: 0 duplicates, median 1,397.48 fills the 11 blanks, 0 outliers, min-max scaling. The data was clean; the checks keep future data safe. |
| 5 | 3:30 to 4:45 | W2 | Chart PNGs: churn rate by category, correlation heatmap, feature importance | Contract is the strongest link (Cramer's V 0.41): month-to-month 42.7% vs two-year 2.8%. New customers churn 47% in year one. Random-forest importance favours numeric columns, so we read it with care. |
| 6 | 4:45 to 5:30 | W2 | `model.json` in the run folder | Logistic regression, judged on recall because 73.5% of customers stay: it catches 78% of leavers, ROC-AUC 0.84. |
| 7 | 5:30 to 7:00 | W3 | Terminal running `serve`; Prefect Cloud: deployment (every 2 minutes, tags incl. group-80), Runs list, one run's 7 tasks, its logs, the Artifacts page | Each step is a Prefect task in one flow. Prefect Cloud triggers it every 120 seconds; every run logs its numbers and publishes 4 artifacts. A run folder grows by 250 rows each run so the metrics move. |
| 8 | 7:00 to 8:00 | W4 | Terminal `churnops api-report --html ...`; open the HTML page | Built-in Prefect REST API: flow, deployment and schedule, recent runs, success rate, latest logs and artifacts, and the call table with method, path, status and time. |
| 9 | 8:00 to 9:00 | W4 | Postman: run the collection; show one 200, then the 401 (wrong key), 404 (unknown flow), 422 (bad body) | 20 requests, each with a status-code test. Wrong key gives 401, unknown id 404, bad body 422. |
| 10 | 9:00 to 9:40 | W4 | Swagger at `/docs`: try `POST /predict` with the example customer; then `GET /runs/latest` | Our own REST API. A new month-to-month fibre customer scores about 0.88; a loyal two-year customer about 0.04. |
| 11 | 9:40 to 10:00 | any | GitHub Actions page with a green run | Tests run on every push: 130 tests, no cloud needed. Thank you. |

## After recording

- [ ] Watch it once at 1.5x: is the API key visible anywhere? If yes, cut or blur that part.
- [ ] Upload to Google Drive, share as "Anyone with the link: Viewer", paste the link on the report's cover page.
- [ ] Export the report, then every member uploads the same file on the portal before 8 Dec.
