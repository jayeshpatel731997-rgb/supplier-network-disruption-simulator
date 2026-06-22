from __future__ import annotations

from .models import (
    GameTheoryRequest,
    GameTheoryResult,
    MixedStrategy,
    PayoffOutcome,
    StrategyPayoffs,
)


def _proportional_capacity(capacity: float, ours: float, competitor: float) -> tuple[float, float]:
    total = ours + competitor
    if total <= capacity:
        return ours, competitor
    if total == 0:
        return 0.0, 0.0
    return capacity * ours / total, capacity * competitor / total


def _payoff(
    *,
    required: float,
    secured: float,
    acts_early: bool,
    disruption_probability: float,
    premium_cost: float,
    stockout_cost: float,
    rationing_penalty: float,
) -> float:
    shortage_fraction = max(0.0, required - secured) / required
    disruption_loss = shortage_fraction * stockout_cost
    if shortage_fraction > 0 and not acts_early:
        disruption_loss += rationing_penalty
    return -(premium_cost if acts_early else 0.0) - disruption_probability * disruption_loss


def build_payoff_matrix(request: GameTheoryRequest) -> dict[str, PayoffOutcome]:
    """Build the two-player cost matrix from alternative-capacity allocations.

    Early actors reserve capacity before the disruption is known and always pay
    the premium. Waiters pay only in the disruption state, but receive whatever
    capacity remains and incur a rationing penalty when short. Payoffs are the
    negative expected cost, so a larger (less negative) number is preferred.
    """
    capacity = request.alternative_capacity
    ours = request.our_required_volume
    competitor = request.competitor_required_volume

    both_ours, both_competitor = _proportional_capacity(capacity, ours, competitor)
    ours_reserved = min(ours, capacity)
    competitor_after_ours = min(competitor, max(0.0, capacity - ours_reserved))
    competitor_reserved = min(competitor, capacity)
    ours_after_competitor = min(ours, max(0.0, capacity - competitor_reserved))

    allocations = {
        "act_act": (both_ours, both_competitor, True, True),
        "act_wait": (ours_reserved, competitor_after_ours, True, False),
        "wait_act": (ours_after_competitor, competitor_reserved, False, True),
        "wait_wait": (both_ours, both_competitor, False, False),
    }
    explanations = {
        "act_act": "Both buyers reserve early and share constrained alternative capacity.",
        "act_wait": "Our buyer reserves first; the competitor receives residual capacity.",
        "wait_act": "The competitor reserves first; our buyer faces residual capacity.",
        "wait_wait": "Both buyers wait and capacity is rationed if disruption occurs.",
    }

    matrix: dict[str, PayoffOutcome] = {}
    for key, (our_secured, competitor_secured, our_early, competitor_early) in allocations.items():
        matrix[key] = PayoffOutcome(
            our_payoff=_payoff(
                required=ours,
                secured=our_secured,
                acts_early=our_early,
                disruption_probability=request.disruption_probability,
                premium_cost=request.premium_cost,
                stockout_cost=request.stockout_cost,
                rationing_penalty=request.rationing_penalty,
            ),
            competitor_payoff=_payoff(
                required=competitor,
                secured=competitor_secured,
                acts_early=competitor_early,
                disruption_probability=request.disruption_probability,
                premium_cost=request.premium_cost,
                stockout_cost=request.stockout_cost,
                rationing_penalty=request.rationing_penalty,
            ),
            explanation=explanations[key],
        )
    return matrix


def find_pure_nash_equilibria(matrix: dict[str, PayoffOutcome]) -> list[str]:
    """Return cells where neither player can improve by changing alone."""
    checks = {
        "act_act": (
            matrix["act_act"].our_payoff >= matrix["wait_act"].our_payoff,
            matrix["act_act"].competitor_payoff >= matrix["act_wait"].competitor_payoff,
        ),
        "act_wait": (
            matrix["act_wait"].our_payoff >= matrix["wait_wait"].our_payoff,
            matrix["act_wait"].competitor_payoff >= matrix["act_act"].competitor_payoff,
        ),
        "wait_act": (
            matrix["wait_act"].our_payoff >= matrix["act_act"].our_payoff,
            matrix["wait_act"].competitor_payoff >= matrix["wait_wait"].competitor_payoff,
        ),
        "wait_wait": (
            matrix["wait_wait"].our_payoff >= matrix["act_wait"].our_payoff,
            matrix["wait_wait"].competitor_payoff >= matrix["wait_act"].competitor_payoff,
        ),
    }
    return [
        key
        for key, (our_best, competitor_best) in checks.items()
        if our_best and competitor_best
    ]


def mixed_strategy_for_matrix(matrix: dict[str, PayoffOutcome]) -> MixedStrategy | None:
    """Solve each player's indifference probability for a 2x2 game."""
    u_aa = matrix["act_act"].our_payoff
    u_aw = matrix["act_wait"].our_payoff
    u_wa = matrix["wait_act"].our_payoff
    u_ww = matrix["wait_wait"].our_payoff
    v_aa = matrix["act_act"].competitor_payoff
    v_aw = matrix["act_wait"].competitor_payoff
    v_wa = matrix["wait_act"].competitor_payoff
    v_ww = matrix["wait_wait"].competitor_payoff

    our_denominator = v_aa - v_aw - v_wa + v_ww
    competitor_denominator = u_aa - u_aw - u_wa + u_ww
    if abs(our_denominator) < 1e-12 or abs(competitor_denominator) < 1e-12:
        return None

    our_probability = (v_ww - v_wa) / our_denominator
    competitor_probability = (u_ww - u_aw) / competitor_denominator
    if not (0 <= our_probability <= 1 and 0 <= competitor_probability <= 1):
        return None
    return MixedStrategy(
        our_probability_act_early=our_probability,
        competitor_probability_act_early=competitor_probability,
    )


def recommend_response(request: GameTheoryRequest) -> GameTheoryResult:
    matrix = build_payoff_matrix(request)
    competitor_early = request.probability_competitors_act_early
    early_payoff = (
        competitor_early * matrix["act_act"].our_payoff
        + (1 - competitor_early) * matrix["act_wait"].our_payoff
    )
    wait_payoff = (
        competitor_early * matrix["wait_act"].our_payoff
        + (1 - competitor_early) * matrix["wait_wait"].our_payoff
    )
    equilibria = find_pure_nash_equilibria(matrix)
    mixed = mixed_strategy_for_matrix(matrix)

    materiality = max(1.0, request.stockout_cost * 0.01)
    if not equilibria and mixed is not None:
        recommendation = "MIXED_TRIGGER"
        explanation = (
            "No pure response is stable. Act early at the mixed-strategy trigger "
            f"of {mixed.our_probability_act_early:.0%} as capacity signals change."
        )
    elif early_payoff - wait_payoff > materiality:
        recommendation = "ACT_EARLY"
        explanation = (
            "Acting early has the higher expected payoff because reserving alternative "
            "capacity reduces exposure to competitor rationing."
        )
    elif wait_payoff - early_payoff > materiality:
        recommendation = "WAIT"
        explanation = (
            "Waiting has the higher expected payoff: the early premium exceeds the "
            "modeled benefit of reserving capacity now."
        )
    else:
        recommendation = "MIXED_TRIGGER"
        explanation = (
            "Expected payoffs are close; use a trigger tied to competitor action and "
            "remaining alternative capacity."
        )

    return GameTheoryResult(
        payoff_matrix=matrix,
        expected_payoffs=StrategyPayoffs(act_early=early_payoff, wait=wait_payoff),
        pure_nash_equilibria=equilibria,
        mixed_strategy=mixed,
        recommendation=recommendation,
        explanation=explanation,
    )
