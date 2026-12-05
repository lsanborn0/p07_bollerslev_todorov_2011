"""
Unit tests for reading the Bollerslev-Patton-Quaedvlieg (2016) data (pull_bpq.py).

The package is a zip inside a zip; these tests build a small one in memory, so
they need no network and run in CI.
"""

import io
import zipfile

import pandas as pd

from pull_bpq import INNER_ZIP, WORKBOOK, read_package


def zip_bytes(members: dict[str, bytes]) -> bytes:
    """
    A zip archive holding the given files.

    Inputs:
        members (dict[str, bytes]): path inside the archive -> file contents

    Returns (bytes): the archive.
    """
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    return buffer.getvalue()


def fake_package() -> bytes:
    """
    A BPQ-like package: the workbook (two days) inside the data zip inside the outer zip.

    Returns (bytes): the outer zip.
    """
    sheet = pd.DataFrame(
        {
            "Date": [20030910, 20030911],
            "RV": [0.5, 0.8],
            "RQ": [0.001, 0.002],
            "RJ": [0.1, 0.0],
            "BPV": [0.4, 0.9],
        }
    )
    workbook = io.BytesIO()
    sheet.to_excel(workbook, sheet_name="1", index=False)
    inner = zip_bytes({WORKBOOK: workbook.getvalue(), "BPQ2016_Data/other.txt": b""})
    return zip_bytes({INNER_ZIP: inner, "BPQ_replication_code_data/readme.txt": b""})


def test_package_gives_daily_rv_bpv_and_jumps_by_date() -> None:
    """
    The S&P 500 workbook comes out with dates parsed and lower-case measures.

    Returns (None): asserts; fails the test otherwise.
    """
    bpq = read_package(fake_package())
    assert bpq.columns.tolist() == ["date", "rv", "bpv", "rj"]
    assert bpq["date"].tolist() == [
        pd.Timestamp("2003-09-10"),
        pd.Timestamp("2003-09-11"),
    ]
    assert bpq["rv"].tolist() == [0.5, 0.8]
    assert bpq["bpv"].tolist() == [0.4, 0.9]
    assert bpq["rj"].tolist() == [0.1, 0.0]
