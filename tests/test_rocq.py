import subprocess
import sys
from pathlib import Path

import pytest

from poet.__main__ import run_poet


def test_rocq_commands_and_timings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    commands: list[list[str]] = []

    def record_command(cmd: list[str], *, cwd: str) -> int:
        assert Path(cwd) == tmp_path
        commands.append(cmd)
        return 0

    workload = Path(__file__).resolve().parents[1] / "examples" / "paper.yaml"
    args = ["poet", "-i", "1", "-v", "-s", "-o", str(tmp_path), str(workload)]
    monkeypatch.setattr(sys, "argv", args)
    monkeypatch.setattr(subprocess, "call", record_command)
    run_poet()

    declaration, task, check = commands
    assert declaration[:2] == task[:2] == ["rocq", "compile"]
    assert declaration[-1] == "task_set.v"
    assert task[-1] == "tsk01.v"
    assert check == ["rocq", "check", "-o", "-silent", "-norec", "tsk01.vo"]

    stats = (tmp_path / "stats.yaml").read_text()
    for field in ("rocq_compile_time", "rocq_check_time"):
        assert f"total_{field}: " in stats
        assert f"  {field}: " in stats
