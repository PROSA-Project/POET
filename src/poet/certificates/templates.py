from importlib.resources import files

from ..model import Problem, Task

TASK_SET_DECLARATION_FILE_NAME = "task_set"

CERTIFICATE_TEMPLATES = files("poet.certificates").joinpath("templates")

# ********** Standard wildcards names **********

WC_TASK_SET_LIST = "$TASK_SET_LIST$"
WC_TASK_UNDER_ANALYSIS = "$TASK_UNDER_ANALYSIS$"
WC_TASK_UNDER_ANALYSIS_PERIOD = "$TASK_UNDER_ANALYSIS_PERIOD$"
WC_RESPONSE_TIME_BOUND = "$RESPONSE_TIME_BOUND$"
WC_MAX_BUSY_INTERVAL = "$MAX_BUSY_INTERVAL$"
WC_SEARCH_SPACE = "$SEARCH_SPACE$"
WC_SEARCH_SPACE_SIZE = "$SEARCH_SPACE_SIZE$"
WC_DEADLINE_IS_RESPECTED_START = "$DEADLINE_IS_RESPECTED_START$"
WC_DEADLINE_IS_RESPECTED_END = "$DEADLINE_IS_RESPECTED_END$"
WC_DEADLINE_IS_RESPECTED_PRINT_START = "$DEADLINE_IS_RESPECTED_PRINT_START$"
WC_DEADLINE_IS_RESPECTED_PRINT_END = "$DEADLINE_IS_RESPECTED_PRINT_END$"
WC_TARDINESS_IS_BOUNDED_START = "$TARDINESS_IS_BOUNDED_START$"
WC_TARDINESS_IS_BOUNDED_END = "$TARDINESS_IS_BOUNDED_END$"
WC_TARDINESS_IS_BOUNDED_PRINT_START = "$TARDINESS_IS_BOUNDED_PRINT_START$"
WC_TARDINESS_IS_BOUNDED_PRINT_END = "$TARDINESS_IS_BOUNDED_PRINT_END$"
WC_DECLARATION_START = "$DECLARATION_START$"
WC_CERTIFICATE_START = "$CERTIFICATE_START$"

WC_TARDINESS_BOUND_DECLARATION = "$TARDINESS_BOUND_DECLARATION$"
WC_TASK_SET_DECLARATION = "$TASK_SET_DECLARATION$"
WC_TASK_NAME = "$TASK_NAME$"
WC_TASK_ID = "$TASK_ID$"
WC_TASK_COST = "$TASK_COST$"
WC_TASK_DEADLINE = "$TASK_DEADLINE$"
WC_TASK_PRIORITY = "$TASK_PRIORITY$"
WC_TASK_PERIOD = "$TASK_PERIOD$"
WC_TASK_ARRIVAL = "$TASK_ARRIVAL$"
WC_CURVE_HORIZON = "$HORIZON$"
WC_CURVE_STEPS = "$STEPS$"

WC_F_SOLUTIONS = "$F_SOLUTIONS$"

WC_TASK_MAX_ARRIVALS_DECLARATION = "$TASK_MAX_ARRIVALS_DECLARATION$"
WC_TASK_MAX_ARRIVALS_IF = "$TASK_MAX_ARRIVALS_IF$"

WC_PROSA_PATH = "$PROSA_PATH$"

# **********************************************


def get_main_certificate(problem_instance: Problem) -> str:
    """Load the proof template for this preemption model and scheduling policy."""
    preemption = "fp" if problem_instance.preemption_model.is_fp() else "np"
    policy = "fp" if problem_instance.scheduling_policy.is_fp() else "edf"
    return CERTIFICATE_TEMPLATES.joinpath(f"{preemption}_{policy}.v").read_text(
        encoding="utf-8"
    )


def get_task_declaration(problem_instance: Problem, t: Task):
    if problem_instance.scheduling_policy.is_edf():
        if t.period is not None:
            return TEMPLATE_PERIODIC_TASK_DECLARATION_NO_PRIORITY
        elif t.mit is not None:
            return TEMPLATE_SPORADIC_TASK_DECLARATION_NO_PRIORITY
        else:
            return TEMPLATE_TASK_DECLARATION_NO_PRIORITY
    else:
        if t.period is not None:
            return TEMPLATE_PERIODIC_TASK_DECLARATION_PRIORITY
        elif t.mit is not None:
            return TEMPLATE_SPORADIC_TASK_DECLARATION_PRIORITY
        else:
            return TEMPLATE_TASK_DECLARATION_PRIORITY


########## Patches
TEMPLATE_TASK_DECLARATION_PRIORITY = """Definition $TASK_NAME$ :=
  [TASK id: $TASK_ID$
        cost: $TASK_COST$
        deadline: $TASK_DEADLINE$
        arrival: $TASK_ARRIVAL$
        priority: $TASK_PRIORITY$].
        """
TEMPLATE_TASK_DECLARATION_NO_PRIORITY = """Definition $TASK_NAME$ :=
  [TASK id: $TASK_ID$
        cost: $TASK_COST$
        deadline: $TASK_DEADLINE$
        arrival: $TASK_ARRIVAL$].
        """
TEMPLATE_PERIODIC_TASK_DECLARATION_PRIORITY = """Definition $TASK_NAME$ :=
  [PERIODIC-TASK id: $TASK_ID$
        cost: $TASK_COST$
        deadline: $TASK_DEADLINE$
        period: $TASK_ARRIVAL$
        priority: $TASK_PRIORITY$].
        """
TEMPLATE_PERIODIC_TASK_DECLARATION_NO_PRIORITY = """Definition $TASK_NAME$ :=
  [PERIODIC-TASK id: $TASK_ID$
        cost: $TASK_COST$
        deadline: $TASK_DEADLINE$
        period: $TASK_ARRIVAL$].
        """
TEMPLATE_SPORADIC_TASK_DECLARATION_PRIORITY = """Definition $TASK_NAME$ :=
  [SPORADIC-TASK id: $TASK_ID$
        cost: $TASK_COST$
        deadline: $TASK_DEADLINE$
        separation: $TASK_ARRIVAL$
        priority: $TASK_PRIORITY$].
        """
TEMPLATE_SPORADIC_TASK_DECLARATION_NO_PRIORITY = """Definition $TASK_NAME$ :=
  [SPORADIC-TASK id: $TASK_ID$
        cost: $TASK_COST$
        deadline: $TASK_DEADLINE$
        separation: $TASK_ARRIVAL$].
        """

TEMPLATE_CURVE = "[CURVE horizon: $HORIZON$ steps: $STEPS$]"
