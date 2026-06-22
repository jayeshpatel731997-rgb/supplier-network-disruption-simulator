import { Bar, BarChart, CartesianGrid, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

import type { MonteCarloResult } from '../types'
import { Panel } from './Panel'

export function RiskDistribution({ result }: { result: MonteCarloResult | null }) {
  const data = result?.histogram.map((bin) => ({
    day: `${bin.start_day}–${bin.end_day}`,
    midpoint: (bin.start_day + bin.end_day) / 2,
    count: bin.count,
  })) ?? []

  return (
    <Panel id="risk" title="Monte Carlo Risk Distribution" className="risk-panel">
      {result && data.length ? (
        <>
          <div className="chart" aria-label="Distribution of simulated buyer impact days">
            <ResponsiveContainer width="100%" height="100%" minWidth={0} minHeight={210} initialDimension={{ width: 800, height: 210 }}>
              <BarChart data={data} margin={{ top: 15, right: 12, left: -20, bottom: 0 }}>
                <CartesianGrid stroke="#203843" vertical={false} />
                <XAxis dataKey="day" stroke="#78909a" tick={{ fill: '#9bb0b8', fontSize: 11 }} />
                <YAxis stroke="#78909a" tick={{ fill: '#9bb0b8', fontSize: 11 }} />
                <Tooltip cursor={{ fill: '#122733' }} contentStyle={{ background: '#0b1b24', border: '1px solid #31505d' }} />
                <ReferenceLine x={data.find((point) => point.midpoint >= (result.p50_days_until_impact ?? 0))?.day} stroke="#f7a51a" strokeDasharray="4 4" label={{ value: 'P50', fill: '#f7a51a', fontSize: 11 }} />
                <Bar dataKey="count" fill="#32b8aa" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <dl className="percentiles">
            <div><dt>P10</dt><dd>{result.p10_days_until_impact?.toFixed(0) ?? '—'} days</dd></div>
            <div><dt>P50 median</dt><dd>{result.p50_days_until_impact?.toFixed(0) ?? '—'} days</dd></div>
            <div><dt>P90</dt><dd>{result.p90_days_until_impact?.toFixed(0) ?? '—'} days</dd></div>
            <div><dt>Mean</dt><dd>{result.expected_days_until_impact?.toFixed(1) ?? '—'} days</dd></div>
          </dl>
        </>
      ) : <p className="empty-state">The impact-day distribution appears after a scenario run.</p>}
    </Panel>
  )
}
