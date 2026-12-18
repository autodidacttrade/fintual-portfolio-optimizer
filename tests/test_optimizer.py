
import numpy as np
import pandas as pd
import pytest

from portfolio.optimizer import optimize_portfolio


@pytest.fixture
def sample_returns():
    """
    Create sample daily returns for four assets.
    """
    np.random.seed(42)

    data = np.random.normal(
        loc=0.0005,
        scale=0.01,
        size=(252, 4)
    )

    return pd.DataFrame(
        data,
        columns=["ASSET_A", "ASSET_B", "ASSET_C", "ASSET_D"]
    )


def test_optimizer_returns_valid_weights(sample_returns):
    """
    The optimizer must return valid portfolio weights.
    """
    portfolio = optimize_portfolio(
        returns=sample_returns,
        risk_level=1.0,
        max_weight=0.30
    )

    weights = np.array(list(portfolio.values()))

    assert len(portfolio) == 4
    assert np.isclose(weights.sum(), 1.0, atol=1e-6)
    assert np.all(weights >= -1e-7)
    assert np.all(weights <= 0.30 + 1e-7)


def test_optimizer_respects_risk_limit(sample_returns):
    """
    The portfolio volatility must not exceed risk_level.
    """
    risk_level = 0.15

    portfolio = optimize_portfolio(
        returns=sample_returns,
        risk_level=risk_level,
        max_weight=0.30
    )

    weights = np.array([
        portfolio[asset] for asset in sample_returns.columns
    ])

    covariance = (
        np.cov(sample_returns.to_numpy(), rowvar=False) * 252
    )

    annual_volatility = np.sqrt(
        weights @ covariance @ weights
    )

    assert annual_volatility <= risk_level + 1e-6


def test_optimizer_rejects_impossible_max_weight(sample_returns):
    """
    The optimizer must reject an impossible maximum weight.
    """
    with pytest.raises(ValueError, match="No feasible portfolio"):
        optimize_portfolio(
            returns=sample_returns,
            risk_level=1.0,
            max_weight=0.20
        )


def test_optimizer_rejects_invalid_risk_level(sample_returns):
    """
    Risk level must be positive.
    """
    with pytest.raises(ValueError, match="risk_level"):
        optimize_portfolio(
            returns=sample_returns,
            risk_level=0,
            max_weight=0.30
        )


def test_optimizer_rejects_invalid_max_weight(sample_returns):
    """
    Maximum weight must be between 0 and 1.
    """
    with pytest.raises(ValueError, match="max_weight"):
        optimize_portfolio(
            returns=sample_returns,
            risk_level=1.0,
            max_weight=1.5
        )


def test_optimizer_rejects_missing_returns():
    """
    The optimizer must reject missing return observations.
    """
    returns = pd.DataFrame({
        "ASSET_A": [0.01, 0.02, np.nan],
        "ASSET_B": [0.02, 0.01, 0.03]
    })

    with pytest.raises(ValueError, match="missing or infinite"):
        optimize_portfolio(
            returns=returns,
            risk_level=1.0,
            max_weight=0.60
        )
