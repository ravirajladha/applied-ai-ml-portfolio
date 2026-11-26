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
    [("fetch-data", 1), ("run-once", 1), ("serve", 3), ("api-report", 4)],
)
def test_unbuilt_commands_say_which_phase_builds_them(command, phase):
    result = runner.invoke(cli.app, [command])
    assert result.exit_code == 2
    assert f"Phase {phase}" in result.output
