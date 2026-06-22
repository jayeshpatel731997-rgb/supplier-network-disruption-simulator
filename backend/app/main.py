from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .cascade import simulate_cascade
from .game_theory import recommend_response
from .models import (
    CascadeRequest,
    CascadeResult,
    GameTheoryRequest,
    GameTheoryResult,
    MonteCarloRequest,
    MonteCarloResult,
    NetworkDefinition,
    NewsAnalysisRequest,
    NewsAnalysisResult,
)
from .monte_carlo import run_monte_carlo
from .news import analyze_supplier_news
from .seed import sample_network

app = FastAPI(
    title="Supplier Network Disruption Simulator API",
    version="0.1.0",
    description="Transparent decision-support approximations for multi-tier supply risk.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/sample-network", response_model=NetworkDefinition)
def get_sample_network() -> NetworkDefinition:
    return sample_network()


@app.post("/simulate-cascade", response_model=CascadeResult)
def cascade(request: CascadeRequest) -> CascadeResult:
    try:
        return simulate_cascade(request)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/monte-carlo", response_model=MonteCarloResult)
def monte_carlo(request: MonteCarloRequest) -> MonteCarloResult:
    try:
        return run_monte_carlo(request)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/game-theory/recommend", response_model=GameTheoryResult)
def game_theory(request: GameTheoryRequest) -> GameTheoryResult:
    return recommend_response(request)


@app.post("/analyze-supplier-news", response_model=NewsAnalysisResult)
async def supplier_news(request: NewsAnalysisRequest) -> NewsAnalysisResult:
    return await analyze_supplier_news(request)
