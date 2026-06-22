import type {
  CascadeResult,
  GameTheoryResult,
  MonteCarloResult,
  NetworkDefinition,
  NewsAnalysisResult,
} from './types'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  })
  if (!response.ok) {
    const payload = (await response.json().catch(() => null)) as { detail?: string } | null
    throw new Error(payload?.detail ?? `Request failed (${response.status})`)
  }
  return response.json() as Promise<T>
}

export function getSampleNetwork(): Promise<NetworkDefinition> {
  return request('/sample-network')
}

export function simulateCascade(
  network: NetworkDefinition,
  disruptedSupplierId: string,
): Promise<CascadeResult> {
  return request('/simulate-cascade', {
    method: 'POST',
    body: JSON.stringify({
      network,
      disrupted_supplier_id: disruptedSupplierId,
      max_days: 60,
    }),
  })
}

export function runMonteCarlo(
  network: NetworkDefinition,
  disruptedSupplierId: string,
): Promise<MonteCarloResult> {
  return request('/monte-carlo', {
    method: 'POST',
    body: JSON.stringify({
      network,
      disrupted_supplier_id: disruptedSupplierId,
      simulations: 1000,
      max_days: 90,
      seed: 23,
    }),
  })
}

export function getRecommendation(disruptionProbability = 0.37): Promise<GameTheoryResult> {
  return request('/game-theory/recommend', {
    method: 'POST',
    body: JSON.stringify({
      disruption_probability: disruptionProbability,
      alternative_capacity: 160,
      our_required_volume: 100,
      competitor_required_volume: 100,
      premium_cost: 180000,
      stockout_cost: 1500000,
      rationing_penalty: 250000,
      probability_competitors_act_early: 0.65,
    }),
  })
}

export function analyzeNews(text: string): Promise<NewsAnalysisResult> {
  return request('/analyze-supplier-news', {
    method: 'POST',
    body: JSON.stringify({ text }),
  })
}
