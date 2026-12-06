"""Tests of the doit task graph in ``dodo.py``.

Plain ``doit`` runs the default tasks and everything they depend on, and doit counts a
task as a dependency in two ways: through ``task_dep``, and implicitly when one of its
targets is another task's ``file_dep``. The second way is easy to miss, so these tests
walk the graph the way doit does, from the tasks ``dodo.py`` itself defines.
"""

import importlib.util
from pathlib import Path

import pytest
from doit.loader import load_tasks

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def dodo_tasks() -> tuple[object, dict]:
    """
    Load dodo.py and its tasks the way the doit command does.

    Returns (tuple[object, dict]): the dodo module and its tasks by name.
    """
    with pytest.MonkeyPatch.context() as mp:
        mp.chdir(ROOT)  # dodo.py's paths are relative to the repo root
        spec = importlib.util.spec_from_file_location("dodo", ROOT / "dodo.py")
        dodo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(dodo)
        tasks = load_tasks(vars(dodo))
    return dodo, {t.name: t for t in tasks}


def tasks_plain_doit_runs(tasks: dict, default_tasks: list[str]) -> set[str]:
    """
    Every task plain ``doit`` would run: the defaults and all their dependencies.

    Inputs:
        tasks (dict): task name -> doit Task
        default_tasks (list[str]): DOIT_CONFIG["default_tasks"]

    Returns (set[str]): the names of the tasks reached.
    """
    owner = {str(Path(t)): name for name, task in tasks.items() for t in task.targets}
    reached, todo = set(), list(default_tasks)
    while todo:
        name = todo.pop()
        if name in reached:
            continue
        reached.add(name)
        task = tasks[name]
        todo.extend(task.task_dep)
        todo.extend(owner[str(Path(f))] for f in task.file_dep if str(Path(f)) in owner)
    return reached


def test_plain_doit_never_runs_a_by_name_only_task(dodo_tasks):
    """``monitor_parameters`` rewrites a tracked file and ``update_monitor`` pulls the
    latest sessions, so neither may run in plain ``doit``, directly or because another
    task needs one of its targets."""
    dodo, tasks = dodo_tasks
    by_name = {name[len("task_") :] for name in dodo.BY_NAME_ONLY}
    reached = tasks_plain_doit_runs(tasks, dodo.DOIT_CONFIG["default_tasks"])
    reached_by_name = {n for n in reached if n.split(":")[0] in by_name}
    assert not reached_by_name, f"plain doit runs {sorted(reached_by_name)}"


def test_by_name_only_tasks_still_exist(dodo_tasks):
    """Leaving them out of plain ``doit`` must not remove them: ``doit monitor_parameters``
    and ``doit update_monitor`` still run."""
    dodo, tasks = dodo_tasks
    for name in dodo.BY_NAME_ONLY:
        assert name[len("task_") :] in tasks
