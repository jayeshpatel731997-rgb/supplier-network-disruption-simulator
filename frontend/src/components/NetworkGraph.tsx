import type { KeyboardEvent } from 'react'

import type { NetworkDefinition, SupplierStatus } from '../types'
import { supplierCode } from '../format'

interface NetworkGraphProps {
  network: NetworkDefinition
  selectedId: string | null
  statuses: Partial<Record<string, SupplierStatus>>
  onSelect: (supplierId: string) => void
}

const tierX: Record<number, number> = { 3: 90, 2: 315, 1: 550, 0: 775 }
const tierName: Record<number, string> = { 3: 'TIER 3', 2: 'TIER 2', 1: 'TIER 1', 0: 'BUYER' }

function positions(network: NetworkDefinition) {
  return Object.fromEntries(
    [3, 2, 1, 0].flatMap((tier) => {
      const nodes = network.nodes.filter((node) => node.tier === tier)
      const spacing = 260 / Math.max(1, nodes.length)
      return nodes.map((node, index) => [
        node.supplier_id,
        { x: tierX[tier], y: 104 + spacing / 2 + index * spacing },
      ])
    }),
  ) as Record<string, { x: number; y: number }>
}

export function NetworkGraph({ network, selectedId, statuses, onSelect }: NetworkGraphProps) {
  const layout = positions(network)
  const activate = (event: KeyboardEvent<SVGGElement>, supplierId: string) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      onSelect(supplierId)
    }
  }

  return (
    <div className="network-canvas">
      <div className="legend" aria-label="Node status legend">
        {(['healthy', 'at_risk', 'disrupted'] as SupplierStatus[]).map((status) => (
          <span key={status}><i className={`status-dot status-dot--${status}`} />{status.replace('_', ' ')}</span>
        ))}
      </div>
      <div className="network-scroll" tabIndex={0} aria-label="Scrollable supplier network diagram">
        <svg viewBox="0 0 870 405" role="img" aria-label="Directed multi-tier supplier network">
          <defs>
            <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" className="flow-arrow" />
            </marker>
          </defs>
          {[3, 2, 1, 0].map((tier) => (
            <text key={tier} x={tierX[tier]} y="30" textAnchor="middle" className="tier-label">{tierName[tier]}</text>
          ))}
          {network.edges.map((edge) => {
            const source = layout[edge.source]
            const target = layout[edge.target]
            if (!source || !target) return null
            const startX = source.x + 56
            const endX = target.x - 56
            const bend = (startX + endX) / 2
            return (
              <path
                key={`${edge.source}-${edge.target}`}
                d={`M ${startX} ${source.y} C ${bend} ${source.y}, ${bend} ${target.y}, ${endX} ${target.y}`}
                className="flow-line"
                markerEnd="url(#arrow)"
              />
            )
          })}
          {network.nodes.map((node) => {
            const point = layout[node.supplier_id]
            const status = statuses[node.supplier_id] ?? node.status
            const selected = selectedId === node.supplier_id
            return (
              <g
                key={node.supplier_id}
                role="button"
                tabIndex={0}
                aria-label={`${node.name}, tier ${node.tier}, ${status.replace('_', ' ')}`}
                aria-pressed={selected}
                className={`supplier-node supplier-node--${status}${selected ? ' is-selected' : ''}`}
                transform={`translate(${point.x} ${point.y})`}
                onClick={() => onSelect(node.supplier_id)}
                onKeyDown={(event) => activate(event, node.supplier_id)}
              >
                {selected && <circle r="63" className="supplier-node__selected" />}
                <circle r="54" className="supplier-node__circle" />
                <text textAnchor="middle" y="-7" className="supplier-node__id">{supplierCode(node.supplier_id)}</text>
                <text textAnchor="middle" y="16" className="supplier-node__name">{node.name}</text>
                <text textAnchor="middle" y="37" className="supplier-node__status">{status.replace('_', ' ')}</text>
              </g>
            )
          })}
        </svg>
      </div>
    </div>
  )
}
