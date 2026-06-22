import { useCallback, useEffect, useMemo, useState } from 'react'
import { Activity, CheckCircle2, FileText, LoaderCircle, Network, Play, RotateCcw, Target, Waves } from 'lucide-react'

import * as api from './api'
import { KpiRail } from './components/KpiRail'
import { NetworkGraph } from './components/NetworkGraph'
import { NewsExtraction } from './components/NewsExtraction'
import { Panel } from './components/Panel'
import { ResponsePanel } from './components/ResponsePanel'
import { RiskDistribution } from './components/RiskDistribution'
import { Timeline } from './components/Timeline'
import type { CascadeResult, GameTheoryResult, MonteCarloResult, NetworkDefinition, SupplierStatus } from './types'
import { supplierCode } from './format'

const nav = [
  ['network', 'Network', Network],
  ['timeline', 'Timeline', Activity],
  ['risk', 'Risk', Waves],
  ['response', 'Response', Target],
  ['news', 'News', FileText],
] as const

export default function App() {
  const [network, setNetwork] = useState<NetworkDefinition | null>(null)
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [cascade, setCascade] = useState<CascadeResult | null>(null)
  const [monteCarlo, setMonteCarlo] = useState<MonteCarloResult | null>(null)
  const [recommendation, setRecommendation] = useState<GameTheoryResult | null>(null)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const executeScenario = useCallback(async (definition: NetworkDefinition, supplierId: string) => {
    setRunning(true)
    setError(null)
    try {
      const [cascadeResult, monteCarloResult] = await Promise.all([
        api.simulateCascade(definition, supplierId),
        api.runMonteCarlo(definition, supplierId),
      ])
      const gameResult = await api.getRecommendation(monteCarloResult.impact_probability)
      setCascade(cascadeResult)
      setMonteCarlo(monteCarloResult)
      setRecommendation(gameResult)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'The simulation could not be completed.')
    } finally {
      setRunning(false)
    }
  }, [])

  useEffect(() => {
    let active = true
    api.getSampleNetwork()
      .then((definition) => {
        if (!active) return
        setNetwork(definition)
        const defaultRiskNode = definition.nodes.find((node) => node.tier === 2)
        if (defaultRiskNode) void executeScenario(definition, defaultRiskNode.supplier_id)
      })
      .catch((cause: unknown) => {
        if (active) setError(cause instanceof Error ? cause.message : 'Could not load the network.')
      })
    return () => { active = false }
  }, [executeScenario])

  const statuses = useMemo(() => {
    if (!cascade?.timeline.length) return {}
    return cascade.timeline[cascade.timeline.length - 1].statuses
  }, [cascade])
  const selected = network?.nodes.find((node) => node.supplier_id === selectedId) ?? null
  const selectedStatus: SupplierStatus = selectedId ? statuses[selectedId] ?? selected?.status ?? 'healthy' : 'healthy'

  const reset = () => {
    setSelectedId(null)
    setCascade(null)
    setMonteCarlo(null)
    setRecommendation(null)
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#network" aria-label="Nexus supply risk home"><span>N</span><strong>NEXUS</strong><i>/</i>SUPPLY RISK</a>
        <h1>Supplier Network Disruption Simulator</h1>
        <div className="simulation-state" aria-live="polite">
          <i className={running ? 'is-running' : ''} />
          <span>Simulation: <strong>{running ? 'RUNNING' : 'READY'}</strong></span>
          <button type="button" onClick={reset} aria-label="Reset simulation"><RotateCcw aria-hidden="true" /></button>
        </div>
      </header>

      <KpiRail result={monteCarlo} />

      <nav className="section-nav" aria-label="Dashboard sections">
        {nav.map(([id, label, Icon], index) => <a key={id} href={`#${id}`} className={index === 0 ? 'is-active' : ''}><Icon aria-hidden="true" />{label}</a>)}
      </nav>

      {error && <div className="global-error" role="alert">{error}</div>}

      <main className="dashboard">
        <Panel id="network" title="Network Graph" className="network-panel">
          {network ? (
            <>
              <NetworkGraph network={network} selectedId={selectedId} statuses={statuses} onSelect={setSelectedId} />
              <div className="node-details">
                <div className="node-details__summary">
                  <span>Selected node details</span>
                  {selected ? (
                    <>
                      <h3><strong>{supplierCode(selected.supplier_id)}</strong>{selected.name}</h3>
                      <dl>
                        <div><dt>Tier</dt><dd>{selected.tier || 'Buyer'}</dd></div>
                        <div><dt>Inventory</dt><dd>{selected.inventory_days} days</dd></div>
                        <div><dt>Lead time</dt><dd>{selected.lead_time_days} days</dd></div>
                        <div><dt>Financial health</dt><dd>{Math.round(selected.financial_health_score * 100)}/100</dd></div>
                      </dl>
                    </>
                  ) : <p>Select a supplier node to inspect its exposure and start a scenario.</p>}
                </div>
                <div className="node-details__status">
                  <span>Status</span><strong className={`status-text status-text--${selectedStatus}`}><CheckCircle2 aria-hidden="true" />{selectedStatus.replace('_', ' ')}</strong>
                </div>
                <div className="node-details__actions">
                  <button
                    type="button"
                    className="button button--primary"
                    disabled={!network || !selectedId || running}
                    onClick={() => network && selectedId && void executeScenario(network, selectedId)}
                  >
                    {running ? <LoaderCircle className="spin" aria-hidden="true" /> : <Play aria-hidden="true" />}
                    {running ? 'Simulating…' : 'Mark disrupted'}
                  </button>
                </div>
              </div>
            </>
          ) : <p className="empty-state">Loading the sample supplier network…</p>}
        </Panel>

        <ResponsePanel result={recommendation} />
        {network && <Timeline result={cascade} network={network} />}
        <RiskDistribution result={monteCarlo} />
        <NewsExtraction analyze={api.analyzeNews} />
      </main>

      <footer className="footer"><span>All times in days</span><span>Currency: USD</span><span>Decision-support approximation</span><span>Model v0.1.0</span></footer>
    </div>
  )
}
