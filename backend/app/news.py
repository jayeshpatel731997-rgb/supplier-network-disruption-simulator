from __future__ import annotations

import json
import os
import re

from .models import NewsAnalysisRequest, NewsAnalysisResult, RiskUpdate


def _matching_signals(text: str, terms: dict[str, str]) -> list[str]:
    lowered = text.lower()
    return [label for term, label in terms.items() if term in lowered]


def _mock_analysis(request: NewsAnalysisRequest, source: str = "mock") -> NewsAnalysisResult:
    financial = _matching_signals(
        request.text,
        {
            "cash flow": "Cash flow pressure reported",
            "lender": "Lender or refinancing discussions reported",
            "bankrupt": "Bankruptcy risk language detected",
            "credit downgrade": "Credit downgrade reported",
            "loss": "Operating loss language detected",
        },
    )
    capacity = _matching_signals(
        request.text,
        {
            "reduced capacity": "Reduced production capacity reported",
            "shutdown": "Facility shutdown reported",
            "delayed shipment": "Shipment delays reported",
            "strike": "Labor disruption reported",
            "shortage": "Material shortage reported",
        },
    )
    geographic = _matching_signals(
        request.text,
        {
            "flood": "Flood exposure reported",
            "earthquake": "Earthquake exposure reported",
            "mexico": "Mexico operating exposure identified",
            "port closure": "Port closure exposure reported",
            "sanction": "Sanctions exposure reported",
        },
    )

    lowered = request.text.lower()
    if "flood" in lowered or "earthquake" in lowered:
        event_type = "natural_hazard"
    elif "strike" in lowered:
        event_type = "labor_disruption"
    elif financial:
        event_type = "financial_distress"
    elif capacity:
        event_type = "capacity_disruption"
    else:
        event_type = "no_material_disruption"

    updates: list[RiskUpdate] = []
    if financial:
        updates.append(
            RiskUpdate(
                field="financial_health_score",
                delta=-min(0.3, 0.08 * len(financial)),
                rationale="Negative financial signals reduce modeled supplier resilience.",
            )
        )
    if geographic:
        updates.append(
            RiskUpdate(
                field="geographic_risk_score",
                delta=min(0.3, 0.08 * len(geographic)),
                rationale="Location-linked disruption signals increase geographic exposure.",
            )
        )
    if capacity:
        updates.append(
            RiskUpdate(
                field="capacity",
                delta=-min(0.4, 0.1 * len(capacity)),
                rationale="Capacity and shipment signals imply a temporary supply reduction.",
            )
        )

    signal_count = len(financial) + len(capacity) + len(geographic)
    return NewsAnalysisResult(
        financial_health_signals=financial,
        capacity_risk_signals=capacity,
        geographic_risk_signals=geographic,
        disruption_event_type=event_type,
        confidence_score=min(0.92, 0.35 + signal_count * 0.1),
        suggested_node_risk_updates=updates,
        source=source,
    )


async def _analyze_with_anthropic(request: NewsAnalysisRequest) -> NewsAnalysisResult:
    from anthropic import AsyncAnthropic

    client = AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    response = await client.messages.create(
        model="claude-3-5-haiku-latest",
        max_tokens=900,
        temperature=0,
        system=(
            "Extract supplier-risk signals. Return JSON only with keys "
            "financial_health_signals, capacity_risk_signals, geographic_risk_signals, "
            "disruption_event_type, confidence_score, suggested_node_risk_updates. "
            "Each update has field, delta, rationale. Do not invent facts."
        ),
        messages=[{"role": "user", "content": request.text}],
    )
    raw = "".join(block.text for block in response.content if hasattr(block, "text"))
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE)
    payload = json.loads(raw)
    payload["source"] = "claude"
    return NewsAnalysisResult(**payload)


async def analyze_supplier_news(request: NewsAnalysisRequest) -> NewsAnalysisResult:
    """Use Claude only with an explicit key; otherwise return stable demo output."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        return _mock_analysis(request)
    try:
        return await _analyze_with_anthropic(request)
    except Exception:
        # Keep the demo usable during provider/network errors without exposing secrets.
        return _mock_analysis(request, source="mock_fallback")

