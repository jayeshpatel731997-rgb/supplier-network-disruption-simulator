from __future__ import annotations

import pytest
from app.models import MonteCarloRequest, NetworkDefinition
from app.monte_carlo import run_monte_carlo


def mc_request(linear_network, **overrides):
    values = {
        "network": NetworkDefinition(**linear_network),
        "disrupted_supplier_id": "tier_2",
        "simulations": 120,
        "max_days": 20,
        "seed": 42,
    }
    values.update(overrides)
    return MonteCarloRequest(**values)


def test_monte_carlo_returns_requested_simulation_count(linear_network):
    result = run_monte_carlo(mc_request(linear_network))

    assert result.simulations == 120


def test_monte_carlo_is_reproducible_with_seed(linear_network):
    first = run_monte_carlo(mc_request(linear_network))
    second = run_monte_carlo(mc_request(linear_network))

    assert first == second


def test_probability_is_bounded(linear_network):
    result = run_monte_carlo(mc_request(linear_network))

    assert 0 <= result.impact_probability <= 1


def test_impact_percentiles_are_ordered(linear_network):
    result = run_monte_carlo(mc_request(linear_network))

    assert result.p10_days_until_impact is not None
    assert result.p10_days_until_impact <= result.p50_days_until_impact
    assert result.p50_days_until_impact <= result.p90_days_until_impact


def test_histogram_counts_impacted_runs(linear_network):
    result = run_monte_carlo(mc_request(linear_network))

    impacted_runs = round(result.impact_probability * result.simulations)
    assert sum(bin_.count for bin_ in result.histogram) == impacted_runs


def test_expected_cost_outputs_are_non_negative(linear_network):
    result = run_monte_carlo(mc_request(linear_network))

    assert result.expected_disruption_cost >= 0
    assert result.expected_premium_cost >= 0
    assert result.recommendation_threshold >= 0


def test_full_substitutability_removes_buyer_impact(linear_network):
    linear_network["edges"][0].substitutability = 1
    result = run_monte_carlo(mc_request(linear_network))

    assert result.impact_probability == 0
    assert result.expected_days_until_impact is None
    assert result.histogram == []


def test_unknown_supplier_is_rejected(linear_network):
    with pytest.raises(ValueError, match="not in the network"):
        run_monte_carlo(mc_request(linear_network, disrupted_supplier_id="missing"))

