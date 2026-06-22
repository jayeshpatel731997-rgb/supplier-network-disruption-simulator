export type SupplierStatus = 'healthy' | 'at_risk' | 'disrupted' | 'recovered'
export type ContractType = 'long_term' | 'spot' | 'framework'

export interface SupplierNode {
  supplier_id: string
  name: string
  tier: number
  capacity: number
  lead_time_days: number
  inventory_days: number
  daily_consumption: number
  financial_health_score: number
  geographic_risk_score: number
  status: SupplierStatus
}

export interface SupplyEdge {
  source: string
  target: string
  volume_pct: number
  substitutability: number
  contract_type: ContractType
}

export interface NetworkDefinition {
  nodes: SupplierNode[]
  edges: SupplyEdge[]
}

export interface CascadeEvent {
  supplier_id: string
  status: SupplierStatus
  reason: string
}

export interface TimelinePoint {
  day: number
  events: CascadeEvent[]
  statuses: Record<string, SupplierStatus>
  inventory_remaining: Record<string, number>
}

export interface CascadeResult {
  timeline: TimelinePoint[]
  buyer_impacted: boolean
  buyer_impact_day: number | null
  disrupted_supplier_ids: string[]
}

export interface HistogramBin {
  start_day: number
  end_day: number
  count: number
}

export interface MonteCarloResult {
  simulations: number
  impact_probability: number
  expected_days_until_impact: number | null
  p10_days_until_impact: number | null
  p50_days_until_impact: number | null
  p90_days_until_impact: number | null
  expected_disruption_cost: number
  expected_premium_cost: number
  recommendation_threshold: number
  early_action_expected_value: number
  histogram: HistogramBin[]
}

export interface PayoffOutcome {
  our_payoff: number
  competitor_payoff: number
  explanation: string
}

export interface GameTheoryResult {
  payoff_matrix: Record<'act_act' | 'act_wait' | 'wait_act' | 'wait_wait', PayoffOutcome>
  expected_payoffs: { act_early: number; wait: number }
  pure_nash_equilibria: string[]
  mixed_strategy: {
    our_probability_act_early: number
    competitor_probability_act_early: number
  } | null
  recommendation: 'ACT_EARLY' | 'WAIT' | 'MIXED_TRIGGER'
  explanation: string
}

export interface RiskUpdate {
  field: string
  delta: number
  rationale: string
}

export interface NewsAnalysisResult {
  financial_health_signals: string[]
  capacity_risk_signals: string[]
  geographic_risk_signals: string[]
  disruption_event_type: string
  confidence_score: number
  suggested_node_risk_updates: RiskUpdate[]
  source: string
}

