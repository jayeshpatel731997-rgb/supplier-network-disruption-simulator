from __future__ import annotations

import networkx as nx

from .models import NetworkDefinition, SupplierNode, SupplyEdge


def build_supply_graph(
    nodes: list[SupplierNode], edges: list[SupplyEdge]
) -> nx.DiGraph:
    """Build an upstream-to-downstream DAG and reject ambiguous network input."""
    graph = nx.DiGraph()
    for node in nodes:
        if node.supplier_id in graph:
            raise ValueError(f"Duplicate supplier_id: {node.supplier_id}")
        graph.add_node(node.supplier_id, **node.model_dump())

    for edge_order, edge in enumerate(edges):
        if edge.source not in graph or edge.target not in graph:
            raise ValueError(
                f"Edge {edge.source}->{edge.target} references an unknown supplier"
            )
        graph.add_edge(
            edge.source,
            edge.target,
            **edge.model_dump(exclude={"source", "target"}),
            _order=edge_order,
        )

    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("Supply network must be acyclic")
    return graph


def graph_to_network(graph: nx.DiGraph) -> NetworkDefinition:
    nodes = [SupplierNode(**attributes) for _, attributes in graph.nodes(data=True)]
    ordered_edges = sorted(
        graph.edges(data=True), key=lambda item: int(item[2].get("_order", 0))
    )
    edges = []
    for source, target, attributes in ordered_edges:
        edge_attributes = {key: value for key, value in attributes.items() if key != "_order"}
        edges.append(SupplyEdge(source=source, target=target, **edge_attributes))
    return NetworkDefinition(nodes=nodes, edges=edges)
