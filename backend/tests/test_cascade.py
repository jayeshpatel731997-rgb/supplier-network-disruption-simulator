from __future__ import annotations

import pytest
from app.cascade import simulate_cascade
from app.models import CascadeRequest, NetworkDefinition, SupplierStatus


def request(linear_network, **overrides):
    values = {
        "network": NetworkDefinition(**linear_network),
        "disrupted_supplier_id": "tier_2",
        "max_days": 10,
    }
    values.update(overrides)
    return CascadeRequest(**values)


def event_day(result, supplier_id: str, status: SupplierStatus) -> int | None:
    for point in result.timeline:
        if any(
            event.supplier_id == supplier_id and event.status == status
            for event in point.events
        ):
            return point.day
    return None


def test_initial_supplier_is_disrupted_on_day_zero(linear_network):
    result = simulate_cascade(request(linear_network))

    assert event_day(result, "tier_2", SupplierStatus.DISRUPTED) == 0


def test_inventory_delays_downstream_disruption(linear_network):
    result = simulate_cascade(request(linear_network))

    assert event_day(result, "tier_1", SupplierStatus.DISRUPTED) == 2


def test_downstream_becomes_at_risk_before_disrupted(linear_network):
    result = simulate_cascade(request(linear_network))

    assert event_day(result, "tier_1", SupplierStatus.AT_RISK) == 1
    assert event_day(result, "tier_1", SupplierStatus.DISRUPTED) == 2


def test_cascade_propagates_one_level_after_inventory_exhaustion(linear_network):
    result = simulate_cascade(request(linear_network))

    assert event_day(result, "buyer", SupplierStatus.AT_RISK) == 3
    assert event_day(result, "buyer", SupplierStatus.DISRUPTED) == 3


def test_reports_buyer_impact_day(linear_network):
    result = simulate_cascade(request(linear_network))

    assert result.buyer_impacted is True
    assert result.buyer_impact_day == 3


def test_high_substitutability_prevents_impact(linear_network):
    linear_network["edges"][0].substitutability = 1.0
    result = simulate_cascade(request(linear_network))

    assert result.buyer_impacted is False
    assert result.buyer_impact_day is None
    assert event_day(result, "tier_1", SupplierStatus.AT_RISK) is None


def test_partial_volume_draws_inventory_more_slowly(linear_network):
    linear_network["edges"][0].volume_pct = 0.5
    result = simulate_cascade(request(linear_network))

    assert event_day(result, "tier_1", SupplierStatus.DISRUPTED) == 4


def test_demand_multiplier_accelerates_inventory_drawdown(linear_network):
    result = simulate_cascade(request(linear_network, demand_multiplier=2.0))

    assert event_day(result, "tier_1", SupplierStatus.DISRUPTED) == 1


def test_severity_reduces_supply_loss(linear_network):
    result = simulate_cascade(request(linear_network, disruption_severity=0.5))

    assert event_day(result, "tier_1", SupplierStatus.DISRUPTED) == 4


def test_recovery_before_inventory_exhaustion_avoids_cascade(linear_network):
    result = simulate_cascade(request(linear_network, recovery_days=1))

    assert result.buyer_impacted is False
    assert event_day(result, "tier_2", SupplierStatus.RECOVERED) == 1
    assert event_day(result, "tier_1", SupplierStatus.DISRUPTED) is None


def test_rejects_unknown_disrupted_supplier(linear_network):
    with pytest.raises(ValueError, match="not in the network"):
        simulate_cascade(request(linear_network, disrupted_supplier_id="missing"))


def test_timeline_contains_day_by_day_status_snapshots(linear_network):
    result = simulate_cascade(request(linear_network, max_days=4))

    assert [point.day for point in result.timeline] == [0, 1, 2, 3, 4]
    assert result.timeline[-1].statuses["buyer"] == SupplierStatus.DISRUPTED


def test_inventory_remaining_never_goes_negative(linear_network):
    result = simulate_cascade(request(linear_network))

    assert all(
        units >= 0
        for point in result.timeline
        for units in point.inventory_remaining.values()
    )
