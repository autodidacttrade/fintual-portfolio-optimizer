
import numpy as np
from scipy.optimize import minimize


TRADING_DAYS = 252


def optimize_portfolio(returns, risk_level, max_weight):
    """
    Maximize annualized expected portfolio return subject to:
    - Maximum annualized volatility.
    - Weights summing to 1.
    - Long-only positions.
    - Maximum weight per asset.
    """

    # 1. Validate input parameters
    try:
        risk_level = float(risk_level)
        max_weight = float(max_weight)
    except (TypeError, ValueError):
        raise ValueError("risk_level and max_weight must be numeric.")

    if not np.isfinite(risk_level) or risk_level <= 0:
        raise ValueError("risk_level must be a finite positive number.")

    if not np.isfinite(max_weight) or not 0 < max_weight <= 1:
        raise ValueError("max_weight must be greater than 0 and at most 1.")

    if returns.empty or len(returns) < 2:
        raise ValueError("At least two return observations are required.")

    if returns.shape[1] == 0:
        raise ValueError("At least one asset is required.")

    # 2. Convert returns to a NumPy array
    data = returns.to_numpy(dtype=float)

    if not np.isfinite(data).all():
        raise ValueError("Returns contain missing or infinite values.")

    n_assets = len(returns.columns)

    # Check whether the maximum weight allows a fully invested portfolio
    if n_assets * max_weight < 1 - 1e-10:
        raise ValueError(
            "No feasible portfolio: max_weight multiplied by "
            "the number of assets must be at least 1."
        )

    # 3. Calculate annualized expected returns and covariance
    expected_returns = np.mean(data, axis=0) * TRADING_DAYS

    covariance = np.cov(data, rowvar=False, ddof=1) * TRADING_DAYS

    # Ensure numerical symmetry
    covariance = (covariance + covariance.T) / 2

    # 4. Define portfolio constraints
    bounds = [(0, max_weight) for _ in range(n_assets)]

    #initial_weights = np.full(n_assets, 1 / n_assets)
    
    # Build a feasible initial portfolio respecting max_weight
    initial_weights = np.full(
        n_assets,
        min(1.0 / n_assets, max_weight)
    )

    remaining_weight = 1.0 - np.sum(initial_weights)

    for i in range(n_assets):
        allocation = min(
            remaining_weight,
            max_weight - initial_weights[i]
        )

        initial_weights[i] += allocation
        remaining_weight -= allocation

        if remaining_weight <= 1e-12:
            break

    equality_constraint = {
        "type": "eq",
        "fun": lambda weights: np.sum(weights) - 1,
        "jac": lambda weights: np.ones(n_assets),
    }

    # Variance cannot exceed the square of the volatility limit
    maximum_variance = risk_level ** 2

    def portfolio_variance(weights):
        return float(weights @ covariance @ weights)

    def variance_jacobian(weights):
        return 2 * covariance @ weights

    # 5. First find the minimum-variance feasible portfolio
    minimum_variance_result = minimize(
        fun=portfolio_variance,
        x0=initial_weights,
        jac=variance_jacobian,
        method="SLSQP",
        bounds=bounds,
        constraints=[equality_constraint],
        options={
            "maxiter": 2000,
            "ftol": 1e-12,
        },
    )

    if not minimum_variance_result.success:
        raise ValueError(
            "Could not determine the minimum-variance portfolio: "
            + minimum_variance_result.message
        )

    minimum_variance = portfolio_variance(
        minimum_variance_result.x
    )

    # 6. Check whether the requested risk level is achievable
    tolerance = 1e-9

    if minimum_variance > maximum_variance + tolerance:
        raise ValueError(
            "No feasible portfolio satisfies the requested risk_level."
        )

    # 7. Maximize expected return under the risk constraint
    risk_constraint = {
        "type": "ineq",
        "fun": lambda weights: (
            maximum_variance - portfolio_variance(weights)
        ),
        "jac": lambda weights: -variance_jacobian(weights),
    }

    result = minimize(
        fun=lambda weights: -float(expected_returns @ weights),
        x0=minimum_variance_result.x,
        jac=lambda weights: -expected_returns,
        method="SLSQP",
        bounds=bounds,
        constraints=[
            equality_constraint,
            risk_constraint,
        ],
        options={
            "maxiter": 2000,
            "ftol": 1e-12,
        },
    )

    if not result.success:
        raise ValueError(
            "Portfolio optimization failed: " + result.message
        )

    # 8. Validate the resulting weights
    weights = result.x

    if (
        not np.isfinite(weights).all()
        or abs(np.sum(weights) - 1) > 1e-6
        or np.any(weights < -1e-7)
        or np.any(weights > max_weight + 1e-7)
        or portfolio_variance(weights) > maximum_variance + tolerance
    ):
        raise ValueError("The optimizer returned an invalid portfolio.")

     # 9. Clean numerical residues and return asset weights
    return {
        ticker: (
            0.0 if abs(weight) < 1e-10 else float(weight)
        )
        for ticker, weight in zip(returns.columns, weights)
    }
