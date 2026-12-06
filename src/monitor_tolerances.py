"""Tolerances of the live monitor's data-validation checks.

The tests (``test_monitor.py``) assert these and the script that builds the
validation exhibits (``validate_monitor.py``) imports them, so the table reports
exactly what the tests check. They live here rather than in the test file so that
production code never imports from tests.
"""

## E-mini realized measures against the replication's SPY panel
# These four were written before the E-mini realized measures were first compared with
# the SPY panel. SPY and the E-mini future track the same index over the same hours, so
# their daily realized variance should move together almost one-for-one; the allowance
# is for the different instruments, tick sizes, and the time-of-day factor and
# truncation constant (SPY's, applied to the future).
MIN_CV_CORRELATION = 0.90  # daily continuous variation, E-mini against SPY
CV_RATIO_BOUNDS = (0.80, 1.25)  # mean E-mini CV over mean SPY CV
MIN_OVERNIGHT_CORRELATION = 0.90  # daily overnight return, E-mini against SPY
MIN_OVERLAP_DAYS = 60

## Futures contracts
# Volume moves to the next quarterly contract in the week or so before the third-Friday
# expiry; the front contract's change must fall this many calendar days before it.
ROLL_DAYS_BEFORE_EXPIRY = (3, 14)
MAX_ABS_OVERNIGHT_RETURN = 0.10  # a larger one is a data error, not a market move

## Put-call parity against the traded future
# Where the options market is liquid, the forward implied by the quotes must match the
# future's price at the close.
MAX_PARITY_GAP = 0.0025  # relative gap between the parity forward and the future
MIN_SHARE_WITHIN_PARITY_GAP = 0.90  # of the usable days
