import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parents[1]


def run(tmp_path, reports, exceptions=()):
    for name, data in reports.items():
        (tmp_path / f"{name}.json").write_text(json.dumps(data))
    (tmp_path / "p.json").write_text(json.dumps(
        {"mode": "block", "block_on": ["HIGH"], "always_block_tools": [], "required_reports": ["hadolint"]}))
    (tmp_path / "e.json").write_text(json.dumps(list(exceptions)))
    return subprocess.run([sys.executable, str(ROOT / "scripts/gate.py"), str(tmp_path),
                           "--policy", str(tmp_path / "p.json"), "--exceptions", str(tmp_path / "e.json")],
                          capture_output=True).returncode


BAD = [{"code": "DL3002", "level": "error", "file": "Dockerfile", "line": 1}]


def test_clean_report_passes(tmp_path):
    assert run(tmp_path, {"hadolint": []}) == 0


def test_high_finding_blocks(tmp_path):
    assert run(tmp_path, {"hadolint": BAD}) == 1


def test_missing_report_blocks(tmp_path):
    assert run(tmp_path, {}) == 1


def test_exception_and_expiry(tmp_path):
    exc = {"tool": "hadolint", "id": "DL3002", "reason": "test", "expires": "2999-01-01"}
    assert run(tmp_path, {"hadolint": BAD}, [exc]) == 0
    assert run(tmp_path, {"hadolint": BAD}, [{**exc, "expires": "2000-01-01"}]) == 1
