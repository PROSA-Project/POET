from pathlib import Path

import pytest
from pydantic import ValidationError

from poet.model import Problem

ROOT = Path(__file__).resolve().parents[1]


def test_loads_all_test_cases(subtests: pytest.Subtests) -> None:
    test_cases_dir = ROOT / "examples"
    test_files = sorted(test_cases_dir.glob("*.yaml"))
    assert test_files, "No YAML input examples found."
    for path in test_files:
        with subtests.test(msg="YAML parser", path=path):
            assert Problem.from_yaml_file(path) is not None


@pytest.mark.parametrize("contents", ["", "[]", "42"])
def test_invalid_workload_root(tmp_path: Path, contents: str) -> None:
    workload = tmp_path / "invalid.yaml"
    _ = workload.write_text(contents)
    with pytest.raises(ValidationError):
        _ = Problem.from_yaml_file(workload)
