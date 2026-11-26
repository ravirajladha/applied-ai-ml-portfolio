# ChurnOps

Assignment I for AIMLCZG549 (API-driven Cloud Native Solutions): a telecom-churn data pipeline that
runs every 2 minutes on Prefect Cloud, and a REST client that reads the pipeline's own details back.

| Read this | For |
| --- | --- |
| `docs/SPEC.md` | The design: decisions, architecture, module contracts |
| `docs/PLAN.md` | The phased task list, current status and how to resume |
| `../Assignment 1.pdf` | The assignment text (not in git) |

## Setup (Windows)

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --only-binary=:all: -e ".[dev]"
.venv\Scripts\python.exe -m pytest
.venv\Scripts\churnops.exe doctor
```

`--only-binary=:all:` matters on a Windows-on-ARM laptop: without it pip tries to compile
`cryptography` from source and fails.

## Commands

| Command | What it does | Built in |
| --- | --- | --- |
| `churnops doctor` | Checks versions, config, dataset file and whether secrets are set | Phase 0 |
| `churnops fetch-data` | Downloads and verifies the dataset | Phase 1 |
| `churnops run-once` | Runs the whole pipeline once, locally | Phase 1 to 2 |
| `churnops serve` | Serves the flow; Prefect Cloud triggers it every 2 minutes | Phase 3 |
| `churnops api-report` | Reads flow, deployment, runs, logs through the REST API | Phase 4 |

## Layout

```
configs/pipeline.yaml   dataset contract, steps, schedule (the only place column names live)
src/churnops/           the package (see SPEC section 3 for the layers)
tests/                  unit tests; no network, no cloud
docs/                   SPEC, PLAN, business note, runbook, report
postman/                API collection (Phase 4)
data/, artifacts/       downloaded data and per-run outputs (git-ignored)
```

## Secrets

Copy `.env.example` to `.env` and fill it in. `.env` is git-ignored. Keep the API key out of
screenshots and the demo video.
