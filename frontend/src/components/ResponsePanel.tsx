import { Crosshair } from 'lucide-react'

import type { GameTheoryResult } from '../types'
import { Panel } from './Panel'

const cells = [
  ['act_act', 'Act early / Act early'],
  ['act_wait', 'Act early / Wait'],
  ['wait_act', 'Wait / Act early'],
  ['wait_wait', 'Wait / Wait'],
] as const

function payoff(value: number) {
  const sign = value >= 0 ? '+' : '−'
  return `${sign}$${Math.abs(value / 1000).toFixed(0)}K`
}

export function ResponsePanel({ result }: { result: GameTheoryResult | null }) {
  return (
    <Panel id="response" title="Response Recommendation" className="response-panel">
      {result ? (
        <>
          <div className={`recommendation recommendation--${result.recommendation.toLowerCase()}`}>
            <Crosshair aria-hidden="true" />
            <div>
              <strong>{result.recommendation.replace('_', ' ')}</strong>
              <p>{result.explanation}</p>
            </div>
          </div>
          <div className="payoff-table-wrap">
            <table className="payoff-table">
              <caption>Expected payoff by strategic timing choice</caption>
              <thead><tr><th>Our action</th><th>Our Buyer</th><th>Competitor Buyers</th></tr></thead>
              <tbody>
                {cells.map(([key, label]) => {
                  const cell = result.payoff_matrix[key]
                  return (
                    <tr key={key} data-testid="payoff-cell">
                      <th scope="row">{label}</th>
                      <td>{payoff(cell.our_payoff)}</td>
                      <td>{payoff(cell.competitor_payoff)}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          <div className="equilibrium">
            <span>Stable responses</span>
            <strong>{result.pure_nash_equilibria.length ? result.pure_nash_equilibria.map((item) => item.replace('_', ' / ')).join(', ') : 'No pure equilibrium'}</strong>
          </div>
        </>
      ) : <p className="empty-state">Run a disruption scenario to compare strategic response timing.</p>}
    </Panel>
  )
}

