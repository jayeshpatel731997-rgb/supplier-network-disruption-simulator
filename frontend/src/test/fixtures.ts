import type {
  CascadeResult,
  GameTheoryResult,
  MonteCarloResult,
  NetworkDefinition,
  NewsAnalysisResult,
} from '../types'

export const network: NetworkDefinition = {
  nodes: [
    { supplier_id: 'raw', name: 'Kestrel Alloy', tier: 3, capacity: 200, lead_time_days: 10, inventory_days: 5, daily_consumption: 100, financial_health_score: 0.8, geographic_risk_score: 0.2, status: 'healthy' },
    { supplier_id: 'precision', name: 'Precision Parts México', tier: 2, capacity: 180, lead_time_days: 14, inventory_days: 4, daily_consumption: 100, financial_health_score: 0.48, geographic_risk_score: 0.44, status: 'healthy' },
    { supplier_id: 'assembly', name: 'Apex Assembly Works', tier: 1, capacity: 160, lead_time_days: 8, inventory_days: 3, daily_consumption: 100, financial_health_score: 0.75, geographic_risk_score: 0.2, status: 'healthy' },
    { supplier_id: 'buyer', name: 'Northstar Plant', tier: 0, capacity: 150, lead_time_days: 2, inventory_days: 2, daily_consumption: 100, financial_health_score: 0.9, geographic_risk_score: 0.1, status: 'healthy' },
  ],
  edges: [
    { source: 'raw', target: 'precision', volume_pct: 1, substitutability: 0.2, contract_type: 'long_term' },
    { source: 'precision', target: 'assembly', volume_pct: 1, substitutability: 0.2, contract_type: 'long_term' },
    { source: 'assembly', target: 'buyer', volume_pct: 1, substitutability: 0.1, contract_type: 'long_term' },
  ],
}

export const cascade: CascadeResult = {
  buyer_impacted: true,
  buyer_impact_day: 12,
  disrupted_supplier_ids: ['precision', 'assembly', 'buyer'],
  timeline: [
    { day: 0, events: [{ supplier_id: 'precision', status: 'disrupted', reason: 'Selected initiating disruption' }], statuses: { raw: 'healthy', precision: 'disrupted', assembly: 'healthy', buyer: 'healthy' }, inventory_remaining: { raw: 500, precision: 400, assembly: 300, buyer: 200 } },
    { day: 5, events: [{ supplier_id: 'assembly', status: 'at_risk', reason: 'Drawing inventory' }], statuses: { raw: 'healthy', precision: 'disrupted', assembly: 'at_risk', buyer: 'healthy' }, inventory_remaining: { raw: 500, precision: 400, assembly: 120, buyer: 200 } },
    { day: 12, events: [{ supplier_id: 'buyer', status: 'disrupted', reason: 'Effective inventory exhausted' }], statuses: { raw: 'healthy', precision: 'disrupted', assembly: 'disrupted', buyer: 'disrupted' }, inventory_remaining: { raw: 500, precision: 400, assembly: 0, buyer: 0 } },
  ],
}

export const monteCarlo: MonteCarloResult = {
  simulations: 1000,
  impact_probability: 0.37,
  expected_days_until_impact: 24.3,
  p10_days_until_impact: 12,
  p50_days_until_impact: 24,
  p90_days_until_impact: 41,
  expected_disruption_cost: 2840000,
  expected_premium_cost: 980000,
  recommendation_threshold: 1988000,
  early_action_expected_value: 1008000,
  histogram: [
    { start_day: 10, end_day: 14, count: 34 },
    { start_day: 15, end_day: 19, count: 77 },
    { start_day: 20, end_day: 24, count: 109 },
    { start_day: 25, end_day: 29, count: 81 },
    { start_day: 30, end_day: 34, count: 45 },
    { start_day: 35, end_day: 44, count: 24 },
  ],
}

export const gameTheory: GameTheoryResult = {
  payoff_matrix: {
    act_act: { our_payoff: -380000, competitor_payoff: -380000, explanation: 'Both reserve early.' },
    act_wait: { our_payoff: -180000, competitor_payoff: -560000, explanation: 'We reserve first.' },
    wait_act: { our_payoff: -647500, competitor_payoff: -180000, explanation: 'Competitor reserves first.' },
    wait_wait: { our_payoff: -442500, competitor_payoff: -442500, explanation: 'Capacity is rationed.' },
  },
  expected_payoffs: { act_early: -310000, wait: -575750 },
  pure_nash_equilibria: ['act_act'],
  mixed_strategy: null,
  recommendation: 'ACT_EARLY',
  explanation: 'Acting early has the higher expected payoff because reserving alternative capacity reduces exposure to competitor rationing.',
}

export const newsResult: NewsAnalysisResult = {
  financial_health_signals: ['Cash flow pressure reported'],
  capacity_risk_signals: ['Shipment delays reported'],
  geographic_risk_signals: ['Mexico operating exposure identified'],
  disruption_event_type: 'financial_distress',
  confidence_score: 0.76,
  suggested_node_risk_updates: [{ field: 'financial_health_score', delta: -0.16, rationale: 'Negative signals reduce resilience.' }],
  source: 'mock',
}

