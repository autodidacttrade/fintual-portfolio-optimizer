
from io import StringIO

import pandas as pd
import pytest

from portfolio.data_processor import load_returns_csv


def test_load_valid_csv():
    csv = StringIO(
        "date,ASSET_A,ASSET_B\n"
        "2024-01-01,0.01,0.02\n"
        "2024-01-02,0.03,0.01\n"
        "2024-01-03,0.02,0.04\n"
    )

    returns = load_returns_csv(csv)

    assert isinstance(returns, pd.DataFrame)
    assert len(returns) == 3
    assert list(returns.columns) == ["ASSET_A", "ASSET_B"]
    assert returns.index.is_monotonic_increasing
    assert returns.isna().sum().sum() == 0


def test_load_csv_removes_fully_missing_rows():
    csv = StringIO(
        "date,ASSET_A,ASSET_B\n"
        "2024-01-01,,\n"
        "2024-01-02,0.01,0.02\n"
        "2024-01-03,0.03,0.04\n"
    )

    returns = load_returns_csv(csv)

    assert len(returns) == 2
    assert returns.isna().sum().sum() == 0


def test_rejects_invalid_dates():
    csv = StringIO(
        "date,ASSET_A\n"
        "invalid-date,0.01\n"
        "2024-01-02,0.02\n"
    )

    with pytest.raises(ValueError, match="invalid or missing dates"):
        load_returns_csv(csv)


def test_rejects_non_numeric_returns():
    csv = StringIO(
        "date,ASSET_A\n"
        "2024-01-01,abc\n"
        "2024-01-02,0.02\n"
    )

    with pytest.raises(ValueError, match="non-numeric"):
        load_returns_csv(csv)


def test_rejects_partially_missing_returns():
    csv = StringIO(
        "date,ASSET_A,ASSET_B\n"
        "2024-01-01,0.01,\n"
        "2024-01-02,0.02,0.03\n"
    )

    with pytest.raises(ValueError, match="partially missing"):
        load_returns_csv(csv)


def test_rejects_duplicate_dates():
    csv = StringIO(
        "date,ASSET_A\n"
        "2024-01-01,0.01\n"
        "2024-01-01,0.02\n"
    )

    with pytest.raises(ValueError, match="Duplicate dates"):
        load_returns_csv(csv)


def test_rejects_infinite_returns():
    csv = StringIO(
        "date,ASSET_A\n"
        "2024-01-01,inf\n"
        "2024-01-02,0.02\n"
    )

    with pytest.raises(ValueError, match="infinite"):
        load_returns_csv(csv)


def test_requires_at_least_two_observations():
    csv = StringIO(
        "date,ASSET_A\n"
        "2024-01-01,0.01\n"
    )

    with pytest.raises(ValueError, match="At least two observations"):
        load_returns_csv(csv)
