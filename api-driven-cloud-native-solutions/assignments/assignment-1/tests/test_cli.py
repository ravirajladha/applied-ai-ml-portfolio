import pytest
from typer.testing import CliRunner

from churnops import cli, settings as settings_module

runner = CliRunner()
KEY = "pnu_THIS_IS_A_FAKE_KEY_0123456789"


@pytest.fixture(autouse=True)
def _ignore_real_env_file(monkeypatch):
    """The developer's real .env must not be read by CLI tests."""
    monkeypatch.setitem(settings_module.Settings.model_config, "env_file", None)


def test_doctor_reports_missing_secrets_without_failing():
    result = runner.invoke(cli.app, ["doctor"])
    assert result.exit_code == 0, result.output
    assert "config: ok" in result.output
    assert "every 120s" in result.output
    assert "PREFECT_API_KEY: missing" in result.output


def test_doctor_says_set_but_never_prints_the_key(monkeypatch):
    monkeypatch.setenv("PREFECT_API_KEY", KEY)
    result = runner.invoke(cli.app, ["doctor"])
    assert result.exit_code == 0, result.output
    assert "PREFECT_API_KEY: set" in result.output
    assert KEY not in result.output


@pytest.mark.parametrize(
    ("command", "phase"),
    [("run-once", 1), ("serve", 3), ("api-report", 4)],
)
def test_unbuilt_commands_say_which_phase_builds_them(command, phase):
    result = runner.invoke(cli.app, [command])
    assert result.exit_code == 2
    assert f"Phase {phase}" in result.output


@pytest.fixture
def local_cfg(monkeypatch, tmp_path):
    """Point the CLI at a temp project with the tiny dataset already downloaded."""
    from conftest import make_config_dict, make_tiny_df

    from churnops.config import parse_config

    cfg = parse_config(make_config_dict(), root=tmp_path)
    cfg.raw_dir.mkdir(parents=True)
    make_tiny_df(rows=300).to_csv(cfg.raw_path, index=False)
    monkeypatch.setattr(cli, "load_config", lambda *a, **k: cfg)
    return cfg


def test_fetch_data_prints_rows_columns_and_hash(local_cfg):
    result = runner.invoke(cli.app, ["fetch-data"])
    assert result.exit_code == 0, result.output
    assert "rows: 300  columns: 7" in result.output
    assert "sha256: " in result.output


def test_fetch_data_reports_a_bad_file_in_one_line(local_cfg):
    local_cfg.raw_path.write_text("id,months,bill,total,plan,paperless,left\nc1,x,1,1,a,b,No\n", encoding="utf-8")
    result = runner.invoke(cli.app, ["fetch-data"])
    assert result.exit_code == 1
    assert "dataset: FAILED" in result.output
    assert "Traceback" not in result.output
