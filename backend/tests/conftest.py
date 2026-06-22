from __future__ import annotations

import pytest
from app.models import ContractType, SupplierNode, SupplierStatus, SupplyEdge


def make_node(
    supplier_id: str,
    tier: int,
    *,
    inventory_days: float = 2,
    daily_consumption: float = 100,
    status: SupplierStatus = SupplierStatus.HEALTHY,
) -> SupplierNode:
    return SupplierNode(
        supplier_id=supplier_id,
        name=supplier_id.replace("_", " ").title(),
        tier=tier,
        capacity=150,
        lead_time_days=7,
        inventory_days=inventory_days,
        daily_consumption=daily_consumption,
        financial_health_score=0.8,
        geographic_risk_score=0.2,
        status=status,
    )


def make_edge(
    source: str,
    target: str,
    *,
    volume_pct: float = 1.0,
    substitutability: float = 0.0,
) -> SupplyEdge:
    return SupplyEdge(
        source=source,
        target=target,
        volume_pct=volume_pct,
        substitutability=substitutability,
        contract_type=ContractType.LONG_TERM,
    )


@pytest.fixture
def node():
    return make_node


@pytest.fixture
def edge():
    return make_edge


@pytest.fixture
def linear_network(node, edge):
    return {
        "nodes": [
            node("tier_2", 2, inventory_days=0),
            node("tier_1", 1, inventory_days=2),
            node("buyer", 0, inventory_days=1),
        ],
        "edges": [edge("tier_2", "tier_1"), edge("tier_1", "buyer")],
    }
