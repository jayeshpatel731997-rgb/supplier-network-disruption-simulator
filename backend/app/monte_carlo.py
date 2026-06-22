from __future__ import annotations

import math

import numpy as np

from .cascade import simulate_cascade
from .models import CascadeRequest, HistogramBin, MonteCarloRequest, MonteCarloResult


def _histogram(days: list[int], bin_width: int = 5) -> list[HistogramBin]:
    if not days:
        return []
    first = (min(days) // bin_width) * bin_width
    last = math.ceil((max(days) + 1) / bin_width) * bin_width
    bins = []
    for start in range(first, last, bin_width):
        end = start + bin_width - 1
        bins.append(
            HistogramBin(
                start_day=start,
                end_day=end,
                count=sum(start <= day <= end for day in days),
            )
        )
    return bins


def run_monte_carlo(request: MonteCarloRequest) -> MonteCarloResult:
    """Sample transparent uncertainty around the deterministic cascade model.

    Severity uses a beta distribution (bounded 0..1), recovery uses a clipped
    log-normal distribution, and demand uses a clipped normal multiplier. These
    are scenario distributions for decision support—not calibrated forecasts.
    """
    supplier_ids = {node.supplier_id for node in request.network.nodes}
    if request.disrupted_supplier_id not in supplier_ids:
        raise ValueError(
            f"Disrupted supplier {request.disrupted_supplier_id!r} is not in the network"
        )

    rng = np.random.default_rng(request.seed)
    impact_days: list[int] = []
    disruption_costs: list[float] = []
    premium_costs: list[float] = []

    for _ in range(request.simulations):
        severity = float(np.clip(rng.beta(3.0, 1.5), 0.2, 1.0))
        recovery_days = int(
            np.clip(rng.lognormal(mean=np.log(28), sigma=0.35), 3, request.max_days)
        )
        demand_multiplier = float(np.clip(rng.normal(1.0, 0.12), 0.7, 1.35))
        cascade = simulate_cascade(
            CascadeRequest(
                network=request.network,
                disrupted_supplier_id=request.disrupted_supplier_id,
                max_days=request.max_days,
                recovery_days=recovery_days,
                disruption_severity=severity,
                demand_multiplier=demand_multiplier,
            )
        )
        premium_costs.append(recovery_days * request.alternative_premium_per_day)
        if cascade.buyer_impact_day is None:
            disruption_costs.append(0.0)
            continue
        impact_days.append(cascade.buyer_impact_day)
        impacted_days = request.max_days - cascade.buyer_impact_day + 1
        disruption_costs.append(impacted_days * request.cost_per_buyer_day)

    impact_probability = len(impact_days) / request.simulations
    expected_disruption_cost = float(np.mean(disruption_costs))
    expected_premium_cost = float(np.mean(premium_costs))
    threshold = expected_disruption_cost * request.alternative_risk_reduction

    if impact_days:
        percentile_values = np.percentile(impact_days, [10, 50, 90])
        expected_days = float(np.mean(impact_days))
        p10, p50, p90 = (float(value) for value in percentile_values)
    else:
        expected_days = p10 = p50 = p90 = None

    return MonteCarloResult(
        simulations=request.simulations,
        impact_probability=impact_probability,
        expected_days_until_impact=expected_days,
        p10_days_until_impact=p10,
        p50_days_until_impact=p50,
        p90_days_until_impact=p90,
        expected_disruption_cost=expected_disruption_cost,
        expected_premium_cost=expected_premium_cost,
        recommendation_threshold=threshold,
        early_action_expected_value=threshold - expected_premium_cost,
        histogram=_histogram(impact_days),
    )

