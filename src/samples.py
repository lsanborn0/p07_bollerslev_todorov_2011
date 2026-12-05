"""
The two samples every script can run on: the replication and the update.

The replication is the paper's sample (through END_DATE). The update is the data
after it (through UPDATE_END_DATE). A script builds the replication by default
and the update when run as ``python script.py update``, the convention of
clean_taq.py and realized_measures.py. Update files sit next to the replication's
under a ``_update`` suffix, so building the update never touches the replication.

Moving the update to a later date is one change: UPDATE_END_DATE in settings.py.
"""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from settings import config

START_DATE = pd.Timestamp(config("START_DATE"))
END_DATE = pd.Timestamp(config("END_DATE"))
UPDATE_END_DATE = pd.Timestamp(config("UPDATE_END_DATE"))
ESTIMATION_END_DATE = pd.Timestamp(config("ESTIMATION_END_DATE"))
P_ESTIMATION_START_DATE = pd.Timestamp(config("P_ESTIMATION_START_DATE"))
P_ESTIMATION_END_DATE = pd.Timestamp(config("P_ESTIMATION_END_DATE"))


@dataclass(frozen=True)
class Sample:
    """
    One sample: the files it writes, its own data, and its estimation windows.

    ``data_start``/``data_end`` bound the data the sample adds; an exhibit over
    the whole span joins the replication's files with the update's. The Q tails
    are estimated from the start of the options through ``q_estimation_end``,
    the P tails on ``p_estimation_start`` - ``p_estimation_end``.
    """

    name: str
    suffix: str
    data_start: pd.Timestamp
    data_end: pd.Timestamp
    q_estimation_end: pd.Timestamp
    p_estimation_start: pd.Timestamp
    p_estimation_end: pd.Timestamp

    def path(self, directory: Path, stem: str, extension: str) -> Path:
        """
        The file this sample writes for a given stem.

        Inputs:
            directory (Path): the folder of the file
            stem (str): the file's name in the replication, without extension
            extension (str): the extension, without the dot

        Returns (Path): directory / "{stem}{suffix}.{extension}".
        """
        return Path(directory) / f"{stem}{self.suffix}.{extension}"


REPLICATION = Sample(
    name="replication",
    suffix="",
    data_start=START_DATE,
    data_end=END_DATE,
    q_estimation_end=ESTIMATION_END_DATE,
    p_estimation_start=P_ESTIMATION_START_DATE,
    p_estimation_end=P_ESTIMATION_END_DATE,
)
# Re-estimation on expanding windows: same starts, through the update's end.
UPDATE = Sample(
    name="update",
    suffix="_update",
    data_start=END_DATE + pd.Timedelta(days=1),
    data_end=UPDATE_END_DATE,
    q_estimation_end=UPDATE_END_DATE,
    p_estimation_start=P_ESTIMATION_START_DATE,
    p_estimation_end=UPDATE_END_DATE,
)
