import json

from hepoptima import __version__
from hepoptima.cli import main
from hepoptima.environment import capture_environment


def test_capture_environment_has_required_sections():
    env = capture_environment(include_root=False)
    for key in ("captured_at_utc", "python", "os", "hardware", "packages"):
        assert key in env
    assert env["hardware"]["logical_cpus"] >= 1
    assert env["packages"]["numpy"] is not None


def test_capture_environment_is_json_serialisable():
    json.dumps(capture_environment(include_root=False))


def test_cli_env_prints_json(capsys):
    assert main(["env", "--no-root"]) == 0
    parsed = json.loads(capsys.readouterr().out)
    assert parsed["python"]["version"]


def test_version_string():
    assert __version__ == "0.0.1"
