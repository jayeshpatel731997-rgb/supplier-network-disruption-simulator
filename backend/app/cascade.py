from __future__ import annotations

from .graph_engine import build_supply_graph
from .models import (
    CascadeEvent,
    CascadeRequest,
    CascadeResult,
    SupplierStatus,
    TimelinePoint,
)


def simulate_cascade(request: CascadeRequest) -> CascadeResult:
    """Simulate supply loss and finite inventory, one discrete day at a time.

    An unavailable upstream edge removes ``volume_pct * (1 - substitutability)``
    of the target's daily supply. The target consumes inventory against only that
    missing fraction. A newly disrupted target affects its customers on the next
    simulated day. This is intentionally a transparent decision-support
    approximation, not a production planning optimizer.
    """
    graph = build_supply_graph(request.network.nodes, request.network.edges)
    initial = request.disrupted_supplier_id
    if initial not in graph:
        raise ValueError(f"Disrupted supplier {initial!r} is not in the network")

    statuses = {
        node_id: SupplierStatus(attributes["status"])
        for node_id, attributes in graph.nodes(data=True)
    }
    inventory = {
        node_id: float(attributes["inventory_days"] * attributes["daily_consumption"])
        for node_id, attributes in graph.nodes(data=True)
    }
    statuses[initial] = SupplierStatus.DISRUPTED

    timeline = [
        TimelinePoint(
            day=0,
            events=[
                CascadeEvent(
                    supplier_id=initial,
                    status=SupplierStatus.DISRUPTED,
                    reason="Selected initiating disruption",
                )
            ],
            statuses=statuses.copy(),
            inventory_remaining=inventory.copy(),
        )
    ]

    for day in range(1, request.max_days + 1):
        events: list[CascadeEvent] = []
        if request.recovery_days == day and statuses[initial] == SupplierStatus.DISRUPTED:
            statuses[initial] = SupplierStatus.RECOVERED
            events.append(
                CascadeEvent(
                    supplier_id=initial,
                    status=SupplierStatus.RECOVERED,
                    reason=f"Initiating supplier recovered after {day} days",
                )
            )

        unavailable_at_day_start = {
            node_id
            for node_id, status in statuses.items()
            if status == SupplierStatus.DISRUPTED
        }

        for node_id in graph.nodes:
            if node_id in unavailable_at_day_start:
                continue

            lost_fraction = sum(
                float(graph.edges[source, node_id]["volume_pct"])
                * (1 - float(graph.edges[source, node_id]["substitutability"]))
                * request.disruption_severity
                for source in graph.predecessors(node_id)
                if source in unavailable_at_day_start
            )
            lost_fraction = min(1.0, lost_fraction)

            if lost_fraction <= 0:
                if statuses[node_id] == SupplierStatus.AT_RISK:
                    statuses[node_id] = SupplierStatus.RECOVERED
                    events.append(
                        CascadeEvent(
                            supplier_id=node_id,
                            status=SupplierStatus.RECOVERED,
                            reason="Upstream supply restored before inventory was exhausted",
                        )
                    )
                continue

            if statuses[node_id] in {SupplierStatus.HEALTHY, SupplierStatus.RECOVERED}:
                statuses[node_id] = SupplierStatus.AT_RISK
                events.append(
                    CascadeEvent(
                        supplier_id=node_id,
                        status=SupplierStatus.AT_RISK,
                        reason=f"Drawing inventory against {lost_fraction:.0%} supply shortfall",
                    )
                )

            daily_need = float(graph.nodes[node_id]["daily_consumption"])
            drawdown = daily_need * request.demand_multiplier * lost_fraction
            inventory[node_id] = max(0.0, inventory[node_id] - drawdown)
            if inventory[node_id] <= 1e-9:
                statuses[node_id] = SupplierStatus.DISRUPTED
                events.append(
                    CascadeEvent(
                        supplier_id=node_id,
                        status=SupplierStatus.DISRUPTED,
                        reason="Effective inventory exhausted",
                    )
                )

        timeline.append(
            TimelinePoint(
                day=day,
                events=events,
                statuses=statuses.copy(),
                inventory_remaining=inventory.copy(),
            )
        )

    buyer_ids = [node.supplier_id for node in request.network.nodes if node.tier == 0]
    buyer_impact_days = [
        point.day
        for point in timeline
        for event in point.events
        if event.supplier_id in buyer_ids and event.status == SupplierStatus.DISRUPTED
    ]
    buyer_impact_day = min(buyer_impact_days) if buyer_impact_days else None
    disrupted_ids = sorted(
        node_id for node_id, status in statuses.items() if status == SupplierStatus.DISRUPTED
    )
    return CascadeResult(
        timeline=timeline,
        buyer_impacted=buyer_impact_day is not None,
        buyer_impact_day=buyer_impact_day,
        disrupted_supplier_ids=disrupted_ids,
    )
