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
    _not_built(1)


@app.command("run-once")
def run_once() -> None:
    """Run the whole pipeline one time, locally."""
    _not_built(1)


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
