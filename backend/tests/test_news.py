from __future__ import annotations

import pytest
from app.models import NewsAnalysisRequest
from app.news import analyze_supplier_news
from pydantic import ValidationError

SAMPLE_NEWS = (
    "Precision Parts reports cash flow pressure and delayed lender talks. "
    "Flooding near its Mexico facility has reduced capacity and delayed shipments."
)


@pytest.mark.asyncio
async def test_without_key_uses_deterministic_mock(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    first = await analyze_supplier_news(NewsAnalysisRequest(text=SAMPLE_NEWS))
    second = await analyze_supplier_news(NewsAnalysisRequest(text=SAMPLE_NEWS))

    assert first == second
    assert first.source == "mock"


@pytest.mark.asyncio
async def test_mock_extracts_financial_signals(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    result = await analyze_supplier_news(NewsAnalysisRequest(text=SAMPLE_NEWS))

    assert result.financial_health_signals
    assert any("cash flow" in signal.lower() for signal in result.financial_health_signals)


@pytest.mark.asyncio
async def test_mock_extracts_capacity_and_geographic_signals(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    result = await analyze_supplier_news(NewsAnalysisRequest(text=SAMPLE_NEWS))

    assert result.capacity_risk_signals
    assert result.geographic_risk_signals


@pytest.mark.asyncio
async def test_mock_suggests_bounded_risk_updates(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    result = await analyze_supplier_news(NewsAnalysisRequest(text=SAMPLE_NEWS))

    assert result.suggested_node_risk_updates
    assert all(-1 <= update.delta <= 1 for update in result.suggested_node_risk_updates)


@pytest.mark.asyncio
async def test_no_key_never_calls_anthropic(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    async def fail_if_called(_):
        raise AssertionError("live provider should not be called")

    monkeypatch.setattr("app.news._analyze_with_anthropic", fail_if_called)
    result = await analyze_supplier_news(NewsAnalysisRequest(text="Routine operations continue."))

    assert result.source == "mock"


def test_empty_news_is_rejected():
    with pytest.raises(ValidationError):
        NewsAnalysisRequest(text="")

