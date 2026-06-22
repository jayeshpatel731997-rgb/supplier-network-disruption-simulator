# Supplier Network Disruption Simulator

**A decision-support simulator that shows how hidden Tier-2/Tier-3 supply failures consume downstream inventory, quantifies buyer risk, and recommends when to reserve alternative capacity.**

This portfolio project combines a directed multi-tier supply graph, inventory physics, Monte Carlo uncertainty, and a transparent two-player timing game. It is deliberately an approximation—not a production planning or optimization system.

![Supplier Network Disruption Simulator dashboard](docs/design/dashboard-desktop-implementation.png)

## What the MVP does

- Models an 8-node electronics supply network with a shared Tier-2 dependency.
- Lets the user select any supplier and mark it disrupted.
- Propagates supply loss day by day as downstream inventory is consumed.
- Runs 1,000 configurable Monte Carlo scenarios by default.
- Compares **Act Early** versus **Wait** under competitor capacity pressure.
- Extracts supplier-risk signals from pasted news with Claude when configured, or deterministic demo logic without a key.

## Architecture

```text
React + TypeScript (Vite)
  ├─ custom accessible SVG network graph
  ├─ cascade timeline and KPI rail
  ├─ Recharts impact-day distribution
  └─ payoff matrix + supplier-news workflow
                 │ /api proxy
                 ▼
FastAPI + Pydantic
  ├─ NetworkX graph validation and seed network
  ├─ discrete-day inventory cascade engine
  ├─ NumPy Monte Carlo engine
  ├─ two-player game-theory response engine
  └─ optional Anthropic extraction adapter
```

The frontend keeps only transient scenario state. There is no authentication, database, payment, or deployment layer in this MVP.

## Run locally

Prerequisites: Python 3.11+, [uv](https://docs.astral.sh/uv/), Node.js 20+, and npm.

### 1. Backend

From the repository root:

```powershell
uv sync --dev
uv run uvicorn app.main:app --app-dir backend --reload --port 8000
```

The API is available at `http://127.0.0.1:8000`; interactive OpenAPI documentation is at `http://127.0.0.1:8000/docs`.

### 2. Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`. Vite proxies `/api` requests to the FastAPI server.

### Optional Claude extraction

Claude is used only when `ANTHROPIC_API_KEY` is present in the backend process:

```powershell
$env:ANTHROPIC_API_KEY = "your-key-here"
```

Do not commit a real key. Without one, `/analyze-supplier-news` returns stable mock results and the UI labels them **Demo extraction**. Tests never make a live provider call.

## API examples

Health and sample data:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
$network = Invoke-RestMethod http://127.0.0.1:8000/sample-network
```

Run a cascade:

```powershell
$body = @{
  network = $network
  disrupted_supplier_id = "tier2_precision"
  max_days = 60
  recovery_days = 35
} | ConvertTo-Json -Depth 12

Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/simulate-cascade `
  -ContentType "application/json" `
  -Body $body
```

Endpoints:

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Readiness check |
| `GET` | `/sample-network` | Realistic 8-node seed network |
| `POST` | `/simulate-cascade` | Day-by-day inventory cascade |
| `POST` | `/monte-carlo` | Impact probability, percentiles, cost, and histogram |
| `POST` | `/game-theory/recommend` | Payoff matrix, equilibria, and buyer response |
| `POST` | `/analyze-supplier-news` | Claude or deterministic risk-signal extraction |

## Inventory cascade model

Edges point from an upstream supplier to its downstream customer. For target node `i` on day `t`, the modeled missing-supply fraction is:

```text
loss_i(t) = min(1, Σ[volume_pct × (1 - substitutability) × severity])
```

The sum covers inbound edges whose source is disrupted at the start of the day. Inventory then changes by:

```text
inventory_i(t+1) = max(0,
  inventory_i(t) - daily_consumption_i × demand_multiplier × loss_i(t)
)
```

A node becomes `at_risk` when it first draws inventory against missing supply and `disrupted` when effective inventory reaches zero. A newly disrupted node affects its customers on the next simulated day. If supply recovers before inventory is exhausted, an at-risk node becomes `recovered`.

This keeps the mechanism explainable: edge dependence, substitution, demand, inventory, and recovery are all visible inputs. Lead time is retained in node data for scenario context but is not yet a replenishment-order pipeline.

## Monte Carlo model

Each run samples:

- disruption severity from a bounded beta distribution;
- recovery duration from a clipped log-normal distribution;
- demand drawdown from a clipped normal multiplier.

The engine reports buyer-impact probability, conditional impact-day mean and p10/p50/p90, expected disruption cost, expected alternative premium, and the premium threshold where modeled early-action value becomes positive. A random seed makes demos and tests reproducible.

## Game-theory response model

The two players are **Our Buyer** and **Competitor Buyers**. Each can:

- **Act Early:** reserve alternative capacity now and pay the premium whether or not disruption occurs.
- **Wait:** avoid the premium, but receive only remaining/rationed capacity if disruption occurs.

Alternative capacity is allocated to early actors first; simultaneous claims are proportional. Payoff is negative expected cost:

```text
payoff = -early_premium
         - disruption_probability × (stockout_loss + waiting_rationing_penalty)
```

The engine builds all four outcomes, computes each strategy's expected payoff using the assumed probability competitors act early, identifies pure-strategy Nash equilibria, and solves 2×2 indifference probabilities when a valid mixed strategy exists. The result is `ACT_EARLY`, `WAIT`, or `MIXED_TRIGGER`, with a plain-English explanation.

## Quality checks

```powershell
# Backend
uv run pytest
uv run ruff check backend
uv run python -m compileall -q backend

# Frontend
cd frontend
npm test
npm run lint
npm run typecheck
npm run build
```

The tests cover graph validation, inventory delay, substitution, buyer timing, Monte Carlo schema/reproducibility, payoff matrices, Nash and mixed strategies, mock extraction, endpoint validation, graph interaction, timeline output, KPI formatting, recommendations, and news workflow behavior.

## Limitations and assumptions

- This is scenario analysis, not a calibrated forecast or digital twin.
- Daily time steps ignore intra-day ordering, shipment batching, and partial order pipelines.
- A node's inbound dependencies are additive fractions; real bills of material may contain minimum/AND constraints.
- Downstream disruptions do not yet restart production through a ramp curve after upstream recovery.
- Costs are simplified exposure estimates and omit contracts, expediting tiers, margin, and customer prioritization.
- Monte Carlo distributions are reasonable demo priors, not fitted supplier histories.
- The game has two aggregated players, symmetric cost parameters, and one alternative-capacity pool.
- News extraction suggests risk updates for analyst review; it does not mutate the network automatically.

## Portfolio screenshot checklist

- [ ] Full desktop dashboard with the 8-node network, KPI rail, and **ACT EARLY** response.
- [ ] Selected Tier-2 node in disrupted orange with downstream amber/red states.
- [ ] Timeline clearly showing “Buyer impacted on day X.”
- [ ] Monte Carlo histogram with p10/p50/p90 and expected cost visible.
- [ ] Complete 2×2 payoff matrix and recommendation explanation.
- [ ] Supplier News Extraction showing the **Demo extraction** label.
- [ ] Mobile portrait view with the network canvas, touch controls, and response block.

Design references are retained in [`docs/design`](docs/design) for implementation comparison.
