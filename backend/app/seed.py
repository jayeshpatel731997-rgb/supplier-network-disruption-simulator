from __future__ import annotations

from .models import ContractType, NetworkDefinition, SupplierNode, SupplyEdge


def _supplier(
    supplier_id: str,
    name: str,
    tier: int,
    capacity: float,
    lead_time_days: float,
    inventory_days: float,
    daily_consumption: float,
    financial_health_score: float,
    geographic_risk_score: float,
) -> SupplierNode:
    return SupplierNode(
        supplier_id=supplier_id,
        name=name,
        tier=tier,
        capacity=capacity,
        lead_time_days=lead_time_days,
        inventory_days=inventory_days,
        daily_consumption=daily_consumption,
        financial_health_score=financial_health_score,
        geographic_risk_score=geographic_risk_score,
    )


def _edge(
    source: str,
    target: str,
    volume_pct: float,
    substitutability: float,
    contract_type: ContractType = ContractType.LONG_TERM,
) -> SupplyEdge:
    return SupplyEdge(
        source=source,
        target=target,
        volume_pct=volume_pct,
        substitutability=substitutability,
        contract_type=contract_type,
    )


def sample_network() -> NetworkDefinition:
    """Return a deterministic 8-node electronics supply network with a shared dependency."""
    nodes = [
        _supplier("buyer", "Northstar Mobility Plant", 0, 520, 2, 3, 460, 0.92, 0.12),
        _supplier("tier1_assembly", "Apex Assembly Works", 1, 310, 8, 6, 250, 0.79, 0.28),
        _supplier("tier1_controls", "Vector Control Modules", 1, 275, 10, 5, 210, 0.74, 0.22),
        _supplier("tier2_precision", "Precision Parts México", 2, 245, 14, 8, 185, 0.48, 0.44),
        _supplier("tier2_electro", "Electro Systems", 2, 290, 12, 10, 220, 0.83, 0.19),
        _supplier("tier2_polymer", "Polymer Components", 2, 190, 16, 7, 145, 0.71, 0.31),
        _supplier("tier3_alloy", "Kestrel Alloy Co.", 3, 360, 21, 12, 280, 0.77, 0.37),
        _supplier("tier3_resin", "Meridian Resins", 3, 330, 24, 14, 250, 0.69, 0.41),
    ]
    edges = [
        _edge("tier3_alloy", "tier2_precision", 0.75, 0.15),
        _edge("tier3_alloy", "tier2_electro", 0.35, 0.35),
        _edge("tier3_resin", "tier2_polymer", 0.80, 0.20),
        _edge("tier3_resin", "tier2_electro", 0.25, 0.45, ContractType.FRAMEWORK),
        _edge("tier2_precision", "tier1_assembly", 0.55, 0.20),
        _edge("tier2_precision", "tier1_controls", 0.45, 0.20),
        _edge("tier2_electro", "tier1_assembly", 0.30, 0.45),
        _edge("tier2_electro", "tier1_controls", 0.35, 0.40),
        _edge("tier2_polymer", "tier1_assembly", 0.15, 0.60, ContractType.SPOT),
        _edge("tier1_assembly", "buyer", 0.55, 0.15),
        _edge("tier1_controls", "buyer", 0.45, 0.10),
    ]
    return NetworkDefinition(nodes=nodes, edges=edges)

