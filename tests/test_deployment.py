"""Deployment dependency and repository hygiene acceptance checks."""
from pathlib import Path
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def test_project_dependencies_match_root_deployment_pins():
    pins = ROOT.joinpath("requirements.txt").read_text().splitlines()
    project = tomllib.loads(ROOT.joinpath("pyproject.toml").read_text())
    assert set(project["project"]["dependencies"]) == set(pins)
    assert len(pins) == 9 and all("==" in pin for pin in pins)


def test_legacy_requirements_delegate_to_root():
    lines = ROOT.joinpath("app/requirements.txt").read_text().splitlines()
    assert [line for line in lines if line and not line.startswith("#")] == [
        "-r ../requirements.txt"
    ]


def test_local_secrets_and_generated_evidence_are_ignored():
    paths = [".env.local", ".env.production", ".streamlit/secrets.toml",
             "credentials.json", "private.pem", "private.key", ".venv/test",
             "reports/verification.json", "reports/results.xml"]
    result = subprocess.run(
        ["git", "check-ignore", "-z", "--stdin"],
        input=("\0".join(paths) + "\0").encode(),
        cwd=ROOT, capture_output=True, check=True,
    )
    assert set(result.stdout.decode().rstrip("\0").split("\0")) == set(paths)


def test_source_and_documentation_are_not_ignored():
    paths = [".env.example", "students/student_c.py", "tests/test_student_c.py",
             "reports/STAGE4.md", "requirements.txt", "streamlit_app.py"]
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "-z", "--stdin"],
        input=("\0".join(paths) + "\0").encode(), cwd=ROOT, capture_output=True,
    )
    assert result.returncode == 1 and not result.stdout
