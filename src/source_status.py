"""Retry flaky data-source calls, and record when a source stays down.

The pull scripts retry server and network errors with backoff. If a source is
still down after the last retry, the script records an outage in a marker file
(``_output/SOURCE_UNAVAILABLE``) and fails. The marker tells an outage from a bug
for whoever reads the failed run's log; no workflow reads it. The nightly update
(``update_monitor.py``) saves nothing when a pull fails, so the failed run leaves
the history on the ``monitor_history`` branch as it was, and the next run starts
from the last saved session and fills the gap.

Adapted from the SVIX monitor repository's ``source_status.py``.
"""

import time
from pathlib import Path

from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
MARKER = OUTPUT_DIR / "SOURCE_UNAVAILABLE"

MAX_TRIES = 6  # waits of 15, 30, 60, 120, and 240 seconds between them


def clear():
    """Remove a marker left by an earlier run."""
    MARKER.unlink(missing_ok=True)


def mark_unavailable(source, error):
    """Record that ``source`` was still down after the last retry."""
    MARKER.parent.mkdir(parents=True, exist_ok=True)
    with open(MARKER, "a") as f:
        f.write(
            f"{source} was unavailable after {MAX_TRIES} tries: {str(error)[:200]}\n"
        )


def is_transient(error, transient):
    """Whether ``error`` is worth retrying.

    ``transient`` is an exception class, a tuple of them, or a function that
    takes the error and returns True or False.

    >>> is_transient(ValueError("x"), ValueError)
    True
    >>> is_transient(ValueError("x"), lambda e: False)
    False
    """
    if isinstance(transient, (type, tuple)):
        return isinstance(error, transient)
    return bool(transient(error))


def retry(
    call, *args, source, transient, max_tries=MAX_TRIES, sleep=time.sleep, **kwargs
):
    """Call ``call(*args, **kwargs)``, retrying the errors ``transient`` names.

    Waits 15 seconds before the second try and doubles each time. If the last
    try fails too, records the outage with ``mark_unavailable`` and re-raises.
    Any other exception, an authentication error or a bug, is raised at once.
    ``sleep`` is a parameter so tests need not wait.
    """
    for attempt in range(max_tries):
        try:
            return call(*args, **kwargs)
        except Exception as error:
            if not is_transient(error, transient):
                raise
            if attempt == max_tries - 1:
                mark_unavailable(source, error)
                raise
            wait = 15 * 2**attempt
            print(
                f"  {source}: retrying in {wait}s after {type(error).__name__}: {str(error)[:80]}"
            )
            sleep(wait)
