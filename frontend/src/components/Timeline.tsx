import { AlertTriangle, CheckCircle2, XCircle } from 'lucide-react'

import type { CascadeResult, NetworkDefinition, SupplierStatus } from '../types'
import { Panel } from './Panel'

const icons: Record<SupplierStatus, typeof AlertTriangle> = {
  healthy: CheckCircle2,
  at_risk: AlertTriangle,
  disrupted: XCircle,
  recovered: CheckCircle2,
}

export function Timeline({ result, network }: { result: CascadeResult | null; network: NetworkDefinition }) {
  const names = Object.fromEntries(network.nodes.map((node) => [node.supplier_id, node.name]))
  const eventPoints = result?.timeline.filter((point) => point.events.length) ?? []

  return (
    <Panel id="timeline" title="Disruption Timeline" className="timeline-panel">
      {result ? (
        <>
          <p className={`impact-callout ${result.buyer_impacted ? 'is-alert' : 'is-safe'}`} role="status">
            {result.buyer_impacted
              ? `Buyer impacted on day ${result.buyer_impact_day}`
              : 'Buyer remains protected through the modeled horizon'}
          </p>
          <ol className="timeline">
            {eventPoints.map((point) => (
              <li key={point.day}>
                <time>Day {point.day}</time>
                <div className="timeline__events">
                  {point.events.map((event) => {
                    const Icon = icons[event.status]
                    return (
                      <article key={`${event.supplier_id}-${event.status}`} className={`event event--${event.status}`}>
                        <Icon aria-hidden="true" />
                        <div><strong>{names[event.supplier_id] ?? event.supplier_id}</strong><span>{event.reason}</span></div>
                      </article>
                    )
                  })}
                </div>
              </li>
            ))}
          </ol>
        </>
      ) : <p className="empty-state">Select a supplier and run the disruption to build the cascade timeline.</p>}
    </Panel>
  )
}

