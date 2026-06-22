import { CalendarDays, CircleDollarSign, ShieldCheck } from 'lucide-react'

import type { MonteCarloResult } from '../types'

interface KpiRailProps {
  result: MonteCarloResult | null
}

function money(value: number | undefined) {
  if (value === undefined) return '—'
  if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(2)}M`
  return `$${Math.round(value / 1000)}K`
}

export function KpiRail({ result }: KpiRailProps) {
  const items = [
    {
      label: 'Buyer impact probability',
      value: result ? `${Math.round(result.impact_probability * 100)}%` : '—',
      detail: result ? `${result.simulations.toLocaleString()} simulations` : 'Awaiting scenario',
      icon: ShieldCheck,
    },
    {
      label: 'Expected impact day',
      value: result?.expected_days_until_impact?.toFixed(1) ?? '—',
      detail: 'days',
      icon: CalendarDays,
    },
    {
      label: 'P90 impact day',
      value: result?.p90_days_until_impact?.toFixed(0) ?? '—',
      detail: 'days',
      icon: CalendarDays,
    },
    {
      label: 'Expected disruption cost',
      value: money(result?.expected_disruption_cost),
      detail: 'modeled exposure',
      icon: CircleDollarSign,
    },
  ]

  return (
    <section className="kpi-rail" aria-label="Scenario summary">
      {items.map(({ label, value, detail, icon: Icon }) => (
        <article className="kpi" key={label}>
          <Icon aria-hidden="true" />
          <div>
            <span className="kpi__label">{label}</span>
            <strong>{value}</strong>
            <small>{detail}</small>
          </div>
        </article>
      ))}
    </section>
  )
}

