import sys
from pathlib import Path

import pytest

from poet.__main__ import run_poet


def test_clean_removes_stale_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    examples = Path(__file__).resolve().parents[1] / "examples"

    def generate(workload: str, *flags: str) -> None:
        args = ["poet", "-n", "-o", str(tmp_path), *flags, str(examples / workload)]
        monkeypatch.setattr(sys, "argv", args)
        with pytest.raises(SystemExit) as result:
            run_poet()
        assert result.value.code == 0

    generate("fp-edf.yaml", "-P")
    project = tmp_path / "_CoqProject"
    assert "./tsk03.v" in project.read_text()
    backup = tmp_path / "_CoqProject.bak"
    _ = backup.write_text("keep")

    generate("paper.yaml", "-c")
    assert not project.exists()
    assert not (tmp_path / "tsk03.v").exists()
    assert (tmp_path / "tsk01.v").exists()
    assert backup.read_text() == "keep"

    generate("paper.yaml", "-c", "-P")
    assert "./tsk01.v" in project.read_text()
    assert "./tsk03.v" not in project.read_text()
