from __future__ import annotations

import networkx as nx
import pytest
from app.graph_engine import build_supply_graph, graph_to_network
from app.models import SupplierStatus
from app.seed import sample_network
from pydantic import ValidationError


def test_builds_directed_supply_graph(linear_network):
    graph = build_supply_graph(**linear_network)

    assert isinstance(graph, nx.DiGraph)
    assert list(graph.successors("tier_2")) == ["tier_1"]


def test_preserves_node_attributes(linear_network):
    graph = build_supply_graph(**linear_network)

    assert graph.nodes["tier_1"]["inventory_days"] == 2
    assert graph.nodes["tier_1"]["status"] == SupplierStatus.HEALTHY


def test_preserves_edge_attributes(linear_network):
    graph = build_supply_graph(**linear_network)

    assert graph.edges["tier_2", "tier_1"]["volume_pct"] == 1.0
    assert graph.edges["tier_2", "tier_1"]["contract_type"] == "long_term"


def test_rejects_edge_with_unknown_source(linear_network, edge):
    linear_network["edges"].append(edge("missing", "buyer"))

    with pytest.raises(ValueError, match="unknown supplier"):
        build_supply_graph(**linear_network)


def test_rejects_cycles(linear_network, edge):
    linear_network["edges"].append(edge("buyer", "tier_2"))

    with pytest.raises(ValueError, match="acyclic"):
        build_supply_graph(**linear_network)


def test_node_scores_are_bounded(node):
    payload = node("bad", 2).model_dump()
    payload["financial_health_score"] = 1.1

    with pytest.raises(ValidationError):
        node("bad", 2).__class__(**payload)


def test_edge_percentages_are_bounded(edge):
    payload = edge("a", "b").model_dump()
    payload["volume_pct"] = 1.01

    with pytest.raises(ValidationError):
        edge("a", "b").__class__(**payload)


def test_sample_network_has_required_shape():
    network = sample_network()
    tiers = [supplier.tier for supplier in network.nodes]

    assert len(network.nodes) == 8
    assert len(network.edges) >= 8
    assert tiers.count(0) == 1
    assert tiers.count(1) == 2
    assert tiers.count(2) == 3
    assert tiers.count(3) == 2


def test_sample_network_contains_shared_tier_two_dependency():
    graph = build_supply_graph(sample_network().nodes, sample_network().edges)
    shared_tier_two = [
        node_id
        for node_id, attrs in graph.nodes(data=True)
        if attrs["tier"] == 2 and graph.out_degree(node_id) > 1
    ]

    assert shared_tier_two


def test_graph_round_trip_preserves_schema():
    network = sample_network()
    restored = graph_to_network(build_supply_graph(network.nodes, network.edges))

    assert restored == network

