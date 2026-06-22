from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class SupplierStatus(StrEnum):
    HEALTHY = "healthy"
    AT_RISK = "at_risk"
    DISRUPTED = "disrupted"
    RECOVERED = "recovered"


class ContractType(StrEnum):
    LONG_TERM = "long_term"
    SPOT = "spot"
    FRAMEWORK = "framework"


class SupplierNode(BaseModel):
    model_config = ConfigDict(extra="forbid")

    supplier_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    tier: int = Field(ge=0, le=9)
    capacity: float = Field(gt=0)
    lead_time_days: float = Field(ge=0)
    inventory_days: float = Field(ge=0)
    daily_consumption: float = Field(gt=0)
    financial_health_score: float = Field(ge=0, le=1)
    geographic_risk_score: float = Field(ge=0, le=1)
    status: SupplierStatus = SupplierStatus.HEALTHY


class SupplyEdge(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str = Field(min_length=1)
    target: str = Field(min_length=1)
    volume_pct: float = Field(gt=0, le=1)
    substitutability: float = Field(ge=0, le=1)
    contract_type: ContractType


class NetworkDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nodes: list[SupplierNode]
    edges: list[SupplyEdge]


class CascadeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    network: NetworkDefinition
    disrupted_supplier_id: str
    max_days: int = Field(default=60, ge=1, le=365)
    recovery_days: int | None = Field(default=None, ge=1, le=365)
    disruption_severity: float = Field(default=1.0, gt=0, le=1)
    demand_multiplier: float = Field(default=1.0, gt=0, le=3)


class CascadeEvent(BaseModel):
    supplier_id: str
    status: SupplierStatus
    reason: str


class TimelinePoint(BaseModel):
    day: int
    events: list[CascadeEvent]
    statuses: dict[str, SupplierStatus]
    inventory_remaining: dict[str, float]


class CascadeResult(BaseModel):
    timeline: list[TimelinePoint]
    buyer_impacted: bool
    buyer_impact_day: int | None
    disrupted_supplier_ids: list[str]


class NewsAnalysisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)


class RiskUpdate(BaseModel):
    field: str
    delta: float = Field(ge=-1, le=1)
    rationale: str


class NewsAnalysisResult(BaseModel):
    financial_health_signals: list[str]
    capacity_risk_signals: list[str]
    geographic_risk_signals: list[str]
    disruption_event_type: str
    confidence_score: float = Field(ge=0, le=1)
    suggested_node_risk_updates: list[RiskUpdate]
    source: str


class GameTheoryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    disruption_probability: float = Field(ge=0, le=1)
    alternative_capacity: float = Field(ge=0)
    our_required_volume: float = Field(gt=0)
    competitor_required_volume: float = Field(gt=0)
    premium_cost: float = Field(ge=0)
    stockout_cost: float = Field(ge=0)
    rationing_penalty: float = Field(ge=0)
    probability_competitors_act_early: float = Field(ge=0, le=1)


class PayoffOutcome(BaseModel):
    our_payoff: float
    competitor_payoff: float
    explanation: str


class StrategyPayoffs(BaseModel):
    act_early: float
    wait: float


class MixedStrategy(BaseModel):
    our_probability_act_early: float
    competitor_probability_act_early: float


class GameTheoryResult(BaseModel):
    payoff_matrix: dict[str, PayoffOutcome]
    expected_payoffs: StrategyPayoffs
    pure_nash_equilibria: list[str]
    mixed_strategy: MixedStrategy | None
    recommendation: str
    explanation: str


class MonteCarloRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    network: NetworkDefinition
    disrupted_supplier_id: str
    simulations: int = Field(default=1000, ge=10, le=50_000)
    max_days: int = Field(default=90, ge=1, le=365)
    seed: int | None = None
    cost_per_buyer_day: float = Field(default=250_000, ge=0)
    alternative_premium_per_day: float = Field(default=35_000, ge=0)
    alternative_risk_reduction: float = Field(default=0.7, ge=0, le=1)


class HistogramBin(BaseModel):
    start_day: int
    end_day: int
    count: int


class MonteCarloResult(BaseModel):
    simulations: int
    impact_probability: float
    expected_days_until_impact: float | None
    p10_days_until_impact: float | None
    p50_days_until_impact: float | None
    p90_days_until_impact: float | None
    expected_disruption_cost: float
    expected_premium_cost: float
    recommendation_threshold: float
    early_action_expected_value: float
    histogram: list[HistogramBin]
