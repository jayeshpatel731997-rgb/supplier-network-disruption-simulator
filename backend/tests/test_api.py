from __future__ import annotations

import pytest
from app.main import app
from app.seed import sample_network
from httpx import ASGITransport, AsyncClient


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as test_client:
        yield test_client


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_sample_network_endpoint(client: AsyncClient):
    response = await client.get("/sample-network")

    assert response.status_code == 200
    assert len(response.json()["nodes"]) == 8


@pytest.mark.asyncio
async def test_cascade_endpoint_reports_buyer_timeline(client: AsyncClient):
    network = sample_network().model_dump(mode="json")
    response = await client.post(
        "/simulate-cascade",
        json={
            "network": network,
            "disrupted_supplier_id": "tier2_precision",
            "max_days": 60,
        },
    )

    assert response.status_code == 200
    assert "buyer_impact_day" in response.json()
    assert response.json()["timeline"]


@pytest.mark.asyncio
async def test_monte_carlo_endpoint_schema(client: AsyncClient):
    response = await client.post(
        "/monte-carlo",
        json={
            "network": sample_network().model_dump(mode="json"),
            "disrupted_supplier_id": "tier2_precision",
            "simulations": 20,
            "seed": 7,
        },
    )

    assert response.status_code == 200
    assert response.json()["simulations"] == 20
    assert "impact_probability" in response.json()


@pytest.mark.asyncio
async def test_game_theory_endpoint_schema(client: AsyncClient):
    response = await client.post(
        "/game-theory/recommend",
        json={
            "disruption_probability": 0.55,
            "alternative_capacity": 160,
            "our_required_volume": 100,
            "competitor_required_volume": 100,
            "premium_cost": 180000,
            "stockout_cost": 1500000,
            "rationing_penalty": 250000,
            "probability_competitors_act_early": 0.65,
        },
    )

    assert response.status_code == 200
    assert len(response.json()["payoff_matrix"]) == 4
    assert response.json()["recommendation"] in {"ACT_EARLY", "WAIT", "MIXED_TRIGGER"}


@pytest.mark.asyncio
async def test_news_endpoint_mock_behavior_without_key(client: AsyncClient, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    response = await client.post(
        "/analyze-supplier-news",
        json={"text": "Cash flow pressure has reduced capacity at the Mexico facility."},
    )

    assert response.status_code == 200
    assert response.json()["source"] == "mock"


@pytest.mark.asyncio
async def test_invalid_request_returns_422(client: AsyncClient):
    response = await client.post(
        "/game-theory/recommend",
        json={"disruption_probability": 2},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_unknown_supplier_returns_400(client: AsyncClient):
    response = await client.post(
        "/simulate-cascade",
        json={
            "network": sample_network().model_dump(mode="json"),
            "disrupted_supplier_id": "missing",
        },
    )

    assert response.status_code == 400
    assert "not in the network" in response.json()["detail"]
