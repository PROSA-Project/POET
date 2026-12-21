"""
This module handles the generation of the Rocq proof file.
"""

from __future__ import annotations

from collections.abc import Sequence

from ..analysis import TaskAnalysisResults
from ..certificates import templates
from ..model import Problem, Task
from ..utils import conditional_cut_patch, patch


def generate_proof(
    problem_instance: Problem,
    tsk: Task,
    results: TaskAnalysisResults,
    bounded_tardiness_allowed: bool,
    split_declaration: bool,
) -> tuple[str, str]:
    ts = problem_instance.task_set
    proof = templates.get_main_certificate(problem_instance)
    proof = patch(
        proof, templates.WC_TASK_SET_DECLARATION, task_set_declaration(problem_instance)
    )
    proof = patch(proof, templates.WC_TASK_SET_LIST, task_set_list(ts))
    proof = patch(proof, templates.WC_TASK_UNDER_ANALYSIS, tsk.name())
    proof = patch(proof, templates.WC_MAX_BUSY_INTERVAL, f"{results.L}%N")
    proof = patch(proof, templates.WC_RESPONSE_TIME_BOUND, f"{results.R}%N")
    proof = patch(proof, templates.WC_SEARCH_SPACE, rocq_list(results.SS))
    proof = patch(proof, templates.WC_SEARCH_SPACE_SIZE, len(results.SS))
    proof = patch(proof, templates.WC_F_SOLUTIONS, get_F_solutions(results.Fs))

    use_tardiness_bound = bounded_tardiness_allowed and tsk.deadline < results.R
    if use_tardiness_bound:
        tbdec = f"Definition B := {results.R - tsk.deadline}%N\n."
    else:
        tbdec = ""
    proof = patch(proof, templates.WC_TARDINESS_BOUND_DECLARATION, tbdec)
    proof, _ = conditional_cut_patch(
        proof,
        templates.WC_DEADLINE_IS_RESPECTED_START,
        templates.WC_DEADLINE_IS_RESPECTED_END,
        use_tardiness_bound,
    )
    proof, _ = conditional_cut_patch(
        proof,
        templates.WC_TARDINESS_IS_BOUNDED_START,
        templates.WC_TARDINESS_IS_BOUNDED_END,
        not use_tardiness_bound,
    )
    proof, _ = conditional_cut_patch(
        proof,
        templates.WC_DEADLINE_IS_RESPECTED_PRINT_START,
        templates.WC_DEADLINE_IS_RESPECTED_PRINT_END,
        use_tardiness_bound,
    )
    proof, _ = conditional_cut_patch(
        proof,
        templates.WC_TARDINESS_IS_BOUNDED_PRINT_START,
        templates.WC_TARDINESS_IS_BOUNDED_PRINT_END,
        not use_tardiness_bound,
    )

    proof, declaration = conditional_cut_patch(
        proof,
        templates.WC_DECLARATION_START,
        templates.WC_CERTIFICATE_START,
        split_declaration,
    )
    if split_declaration:
        proof = f"Require Import {templates.TASK_SET_DECLARATION_FILE_NAME}.\n" + proof

    return proof, declaration


def get_F_solutions(Fs: Sequence[int]) -> str:
    return f"Let Fs : seq N := {rocq_list(Fs)}%N.\n"


def task_set_declaration(problem_instance: Problem) -> str:
    # Generates Rocq records from the given task set.
    # Syntax: `Let tsk1 := {| task_id := 1; task_deadline := 3; ... |}.`
    def task_declaration(t: Task) -> str:
        task_dec = templates.get_task_declaration(problem_instance, t)
        task_dec = patch(task_dec, templates.WC_TASK_NAME, t.name())
        task_dec = patch(task_dec, templates.WC_TASK_ID, f"{t.id}")
        task_dec = patch(task_dec, templates.WC_TASK_COST, f"{t.wcet}")
        task_dec = patch(task_dec, templates.WC_TASK_DEADLINE, f"{t.deadline}")

        if problem_instance.scheduling_policy.is_fp():
            task_dec = patch(task_dec, templates.WC_TASK_PRIORITY, f"{t.priority}")

        if t.period is not None:
            task_dec = patch(task_dec, templates.WC_TASK_ARRIVAL, f"{t.period}")
        elif t.mit is not None:
            task_dec = patch(task_dec, templates.WC_TASK_ARRIVAL, f"{t.mit}")
        elif t.arrival_curve is not None:
            curve = templates.TEMPLATE_CURVE
            curve = patch(
                curve, templates.WC_CURVE_HORIZON, f"{t.arrival_curve.horizon}"
            )
            curve = patch(
                curve, templates.WC_CURVE_STEPS, f"{rocq_list(t.arrival_curve.steps)}"
            )
            task_dec = patch(task_dec, templates.WC_TASK_ARRIVAL, curve)
        else:
            assert False  # unreachable
        return task_dec

    task_declarations = [task_declaration(t) for t in problem_instance.task_set]
    return "\n".join(task_declarations)


def rocq_list(items: Sequence[object]) -> str:
    # Generates a Rocq list declaration from the given list.
    # Syntax: `[:: el1; el2; ...]`.
    xs = "[:: " + "; ".join(map(str, items)) + "]"
    return xs


def task_set_list(task_set: Sequence[Task]) -> str:
    # Generates a Rocq list from the given task set.
    # Syntax: `[:: tsk1; tsk2; ...]`.
    return rocq_list([t.name() for t in task_set])
