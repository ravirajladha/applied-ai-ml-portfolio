"""The one entry point for humans: `churnops <command>`."""

from __future__ import annotations

import platform
from importlib import metadata

import typer

from churnops.config import ConfigError, load_config
from churnops.runs import count_runs
from churnops.settings import Settings

app = typer.Typer(add_completion=False, no_args_is_help=True, help="ChurnOps pipeline commands.")


def _not_built(phase: int) -> None:
    typer.echo(f"not built yet (Phase {phase}). See docs/PLAN.md.", err=True)
    raise typer.Exit(code=2)


def _load_config_or_exit():
    try:
        return load_config()
    except ConfigError as error:
        typer.echo(f"config: INVALID - {error}", err=True)
        raise typer.Exit(code=1) from error


@app.command()
def doctor() -> None:
    """Check the environment: versions, config, data, secrets (presence only, never values)."""
    typer.echo(f"python: {platform.python_version()} ({platform.machine()})")
    for package in ("prefect", "pandas", "scikit-learn", "httpx"):
        try:
            typer.echo(f"{package}: {metadata.version(package)}")
        except metadata.PackageNotFoundError:
            typer.echo(f"{package}: NOT INSTALLED")

    try:
        cfg = load_config()
    except ConfigError as error:
        typer.echo(f"config: INVALID - {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"config: ok (dataset={cfg.dataset.name}, every {cfg.schedule.interval_seconds}s, batch={cfg.batch.mode})")
    typer.echo(f"dataset file: {'present' if cfg.raw_path.is_file() else 'missing (run: churnops fetch-data)'}")
    typer.echo(f"finished runs: {count_runs(cfg.artifacts_dir)}")

    for variable, is_set in Settings().presence().items():
        typer.echo(f"{variable}: {'set' if is_set else 'missing'}")


@app.command("fetch-data")
def fetch_data() -> None:
    """Download the dataset once and verify it."""
    from churnops.ingest import DatasetError, ensure_dataset, load_raw, sha256_of

    cfg = _load_config_or_exit()
    try:
        path = ensure_dataset(cfg)
        df = load_raw(path, cfg)
    except DatasetError as error:
        typer.echo(f"dataset: FAILED - {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"dataset: {path}")
    typer.echo(f"rows: {len(df)}  columns: {df.shape[1]}")
    typer.echo(f"sha256: {sha256_of(path)}")


@app.command("run-once")
def run_once() -> None:
    """Run the whole pipeline one time, locally (no Prefect). Writes one run folder."""
    from churnops.charts import all_charts
    from churnops.eda import run_eda
    from churnops.ingest import DatasetError, ingest
    from churnops.preprocess import run_preprocess
    from churnops.quality import DataContractError, check_quality
    from churnops.runs import RunContext, new_run_id
    from churnops.train import train_model

    cfg = _load_config_or_exit()
    run_index = count_runs(cfg.artifacts_dir)
    try:
        df, ingest_result = ingest(cfg, run_index=run_index)
        quality = check_quality(df, cfg)
    except (DatasetError, DataContractError) as error:
        typer.echo(f"run: FAILED - {error}", err=True)
        raise typer.Exit(code=1) from error
    clean, _scaled, prep = run_preprocess(df, cfg)
    eda = run_eda(clean, cfg)
    bundle, trained = train_model(clean, cfg, prep)

    run = RunContext(run_id=new_run_id(), root=cfg.artifacts_dir)
    run.save_json("ingest", ingest_result)
    run.save_json("quality", quality)
    run.save_json("preprocess", prep)
    run.save_json("eda", eda)
    for name, figure in all_charts(clean, cfg, eda).items():
        run.save_figure(name, figure)
    run.save_json("model", trained)
    if bundle is not None:
        run.save_joblib("model", bundle)
    run.write_manifest(
        {
            "run_index": run_index,
            "rows_in": prep.rows_in,
            "rows_out": prep.rows_out,
            "quality_passed": quality.passed,
            "model_trained": not trained.skipped,
            "model_metrics": trained.metrics,
        }
    )

    typer.echo(f"run {run.run_id} (index {run_index}, batch {cfg.batch.mode})")
    typer.echo(f"ingest: {ingest_result.rows} of {ingest_result.total_rows} rows, {ingest_result.columns} columns")
    status = "passed" if quality.passed else f"{len(quality.failed)} failed: " + ", ".join(c.name for c in quality.failed)
    typer.echo(f"quality: {status}")
    filled = {c: m.count for c, m in prep.missing_before.items() if m.count and c in prep.fill_values}
    capped = sum(o.capped for o in prep.outliers.values())
    typer.echo(
        f"preprocess: {prep.rows_in} -> {prep.rows_out} rows "
        f"({prep.duplicates.exact_rows} duplicate rows, {prep.duplicates.repeated_ids} repeated ids removed); "
        f"imputed {filled or 'nothing'}; {capped} outliers capped"
    )
    top = ", ".join(f"{s.name} {s.score:.3f}" for s in eda.feature_importance[:5]) or "n/a (one target class)"
    typer.echo(f"eda: churn rate {eda.target_rate:.1%}; top features: {top}")
    if trained.skipped:
        typer.echo(f"model: skipped ({trained.reason})")
    else:
        m = trained.metrics
        auc = f"{m['roc_auc']:.3f}" if m["roc_auc"] is not None else "n/a"
        typer.echo(
            f"model: {trained.algorithm} on {trained.rows_train} rows, tested on {trained.rows_test}: "
            f"accuracy {m['accuracy']:.3f}, recall {m['recall']:.3f}, precision {m['precision']:.3f}, ROC-AUC {auc}"
        )
    typer.echo(f"saved: {run.dir}")


@app.command()
def serve() -> None:
    """Serve the flow so Prefect Cloud runs it on the configured interval."""
    _not_built(3)


@app.command("api-report")
def api_report(html: str = typer.Option(None, "--html", help="Also write an HTML page to this path.")) -> None:
    """Read the application's details back through the Prefect Cloud REST API."""
    _not_built(4)


if __name__ == "__main__":
    app()
