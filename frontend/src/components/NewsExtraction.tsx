import { FormEvent, useState } from 'react'
import { CheckCircle2, LoaderCircle, Play } from 'lucide-react'

import type { NewsAnalysisResult } from '../types'
import { Panel } from './Panel'

const demoText = 'Precision Parts reports cash flow constraints and delayed shipments from its Mexico facility. Operations may continue at reduced capacity while bridge financing is negotiated.'

export function NewsExtraction({ analyze }: { analyze: (text: string) => Promise<NewsAnalysisResult> }) {
  const [text, setText] = useState(demoText)
  const [result, setResult] = useState<NewsAnalysisResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (!text.trim()) return
    setLoading(true)
    setError(null)
    try {
      setResult(await analyze(text.trim()))
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  const signals = result
    ? [...result.financial_health_signals, ...result.capacity_risk_signals, ...result.geographic_risk_signals]
    : []

  return (
    <Panel id="news" title="Supplier News Extraction" className="news-panel">
      <form onSubmit={submit}>
        <label htmlFor="supplier-news">Paste supplier news or updates to extract risk signals.</label>
        <textarea id="supplier-news" value={text} onChange={(event) => setText(event.target.value)} rows={5} />
        <div className="form-actions">
          <button className="button button--secondary" type="submit" disabled={loading || !text.trim()}>
            {loading ? <LoaderCircle className="spin" aria-hidden="true" /> : <Play aria-hidden="true" />}
            {loading ? 'Analyzing…' : 'Analyze news'}
          </button>
          {result?.source.startsWith('mock') && <span className="demo-label"><CheckCircle2 aria-hidden="true" />Demo extraction</span>}
        </div>
      </form>
      {error && <p className="form-error" role="alert">{error}</p>}
      {result && (
        <div className="extraction-result" aria-live="polite">
          <div><span>Event type</span><strong>{result.disruption_event_type.replaceAll('_', ' ')}</strong></div>
          <div><span>Confidence</span><strong>{Math.round(result.confidence_score * 100)}%</strong></div>
          <ul>{signals.map((signal) => <li key={signal}><CheckCircle2 aria-hidden="true" />{signal}</li>)}</ul>
        </div>
      )}
    </Panel>
  )
}

