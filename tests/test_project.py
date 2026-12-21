import sys
from pathlib import Path

import pytest

from poet.__main__ import run_poet, save_certificate


def test_certificate_write_failure_stops_generation(tmp_path: Path) -> None:
    missing = tmp_path / "missing" / "task_set.v"
    with pytest.raises(SystemExit, match="Error while saving certificate"):
        save_certificate(str(missing), "proof")


@pytest.mark.parametrize(
    ("example", "theorem"),
    [
        ("fp-edf", "fully_preemptive_edf"),
        ("fp-fp", "fully_preemptive_fp"),
        ("np-edf", "fully_nonpreemptive_edf"),
        ("np-fp", "fully_nonpreemptive_fp"),
    ],
)
def test_generate_project(
    example: str, theorem: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workload = Path(__file__).resolve().parents[1] / "examples" / f"{example}.yaml"
    monkeypatch.chdir(tmp_path)
    args = ["poet", "-n", "-P", "-p", "Prosa root", "-o", "proofs", str(workload)]
    monkeypatch.setattr(sys, "argv", args)

    with pytest.raises(SystemExit) as result:
        run_poet()
    assert result.value.code == 0

    output = tmp_path / "proofs"
    project = (output / "_CoqProject").read_text().splitlines()
    assert f'-R "{Path.cwd() / "Prosa root"}" prosa' in project
    proof = (output / "tsk01.v").read_text()
    assert f"Theorem uniprocessor_response_time_bound_{theorem}_inst:" in proof
