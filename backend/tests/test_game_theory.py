from __future__ import annotations

import pytest
from app.game_theory import (
    build_payoff_matrix,
    find_pure_nash_equilibria,
    mixed_strategy_for_matrix,
    recommend_response,
)
from app.models import GameTheoryRequest, PayoffOutcome


def game_request(**overrides):
    values = {
        "disruption_probability": 0.55,
        "alternative_capacity": 160,
        "our_required_volume": 100,
        "competitor_required_volume": 100,
        "premium_cost": 180_000,
        "stockout_cost": 1_500_000,
        "rationing_penalty": 250_000,
        "probability_competitors_act_early": 0.65,
    }
    values.update(overrides)
    return GameTheoryRequest(**values)


def outcome(our: float, competitor: float) -> PayoffOutcome:
    return PayoffOutcome(our_payoff=our, competitor_payoff=competitor, explanation="test")


def test_builds_all_four_payoff_cells():
    matrix = build_payoff_matrix(game_request())

    assert set(matrix) == {"act_act", "act_wait", "wait_act", "wait_wait"}


def test_early_action_always_includes_premium():
    matrix = build_payoff_matrix(game_request(disruption_probability=0))

    assert matrix["act_wait"].our_payoff == -180_000
    assert matrix["wait_wait"].our_payoff == 0


def test_capacity_competition_makes_waiting_worse():
    matrix = build_payoff_matrix(game_request())

    assert matrix["wait_act"].our_payoff < matrix["act_wait"].our_payoff


def test_pure_nash_equilibrium_is_detected():
    matrix = {
        "act_act": outcome(3, 3),
        "act_wait": outcome(4, 1),
        "wait_act": outcome(1, 4),
        "wait_wait": outcome(2, 2),
    }

    assert find_pure_nash_equilibria(matrix) == ["act_act"]


def test_multiple_pure_equilibria_are_reported():
    matrix = {
        "act_act": outcome(0, 0),
        "act_wait": outcome(3, 3),
        "wait_act": outcome(3, 3),
        "wait_wait": outcome(1, 1),
    }

    assert set(find_pure_nash_equilibria(matrix)) == {"act_wait", "wait_act"}


def test_matching_pennies_has_no_pure_equilibrium():
    matrix = {
        "act_act": outcome(1, -1),
        "act_wait": outcome(-1, 1),
        "wait_act": outcome(-1, 1),
        "wait_wait": outcome(1, -1),
    }

    assert find_pure_nash_equilibria(matrix) == []


def test_mixed_strategy_fallback_for_matching_pennies():
    matrix = {
        "act_act": outcome(1, -1),
        "act_wait": outcome(-1, 1),
        "wait_act": outcome(-1, 1),
        "wait_wait": outcome(1, -1),
    }

    mixed = mixed_strategy_for_matrix(matrix)

    assert mixed is not None
    assert mixed.our_probability_act_early == pytest.approx(0.5)
    assert mixed.competitor_probability_act_early == pytest.approx(0.5)


def test_degenerate_matrix_has_no_mixed_solution():
    matrix = {key: outcome(0, 0) for key in ("act_act", "act_wait", "wait_act", "wait_wait")}

    assert mixed_strategy_for_matrix(matrix) is None


def test_expected_payoffs_use_competitor_probability():
    result = recommend_response(game_request(probability_competitors_act_early=1))

    assert result.expected_payoffs.act_early == result.payoff_matrix["act_act"].our_payoff
    assert result.expected_payoffs.wait == result.payoff_matrix["wait_act"].our_payoff


def test_recommendation_is_valid_and_explained():
    result = recommend_response(game_request())

    assert result.recommendation in {"ACT_EARLY", "WAIT", "MIXED_TRIGGER"}
    assert "capacity" in result.explanation.lower() or "expected" in result.explanation.lower()
