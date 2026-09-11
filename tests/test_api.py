"""
Unit Tests for Phase 6 — Visualization Dashboard & FastAPI Backend
Validates REST endpoints for status, geospatial assets, simulation execution, Pareto data, and RL dispatch.
"""

import pytest
from fastapi.testclient import TestClient
from dashboard.backend.main import app

client = TestClient(app)

def test_api_status():
    res = client.get("/api/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "OPERATIONAL"
    assert "capabilities" in data
    assert data["capabilities"]["geospatial_layers"] is True

def test_geospatial_network_endpoint():
    res = client.get("/api/geospatial/network")
    assert res.status_code == 200
    data = res.json()
    assert "basins" in data
    assert "reservoirs" in data
    assert "canals" in data
    assert len(data["reservoirs"]["features"]) >= 4

def test_simulation_run_endpoint():
    res = client.get("/api/simulation/run?scenario=NORMAL&policy=NSGA2&rainfall_scale=1.0")
    assert res.status_code == 200
    data = res.json()
    assert data["scenario"] == "NORMAL"
    assert data["policy"] == "NSGA2"
    assert "summary" in data
    assert "time_series" in data
    assert len(data["time_series"]) == 12
    assert data["summary"]["total_water_transferred_mcm"] >= 0.0

def test_optimization_pareto_endpoint():
    res = client.get("/api/optimization/pareto?scenario=NORMAL")
    assert res.status_code == 200
    data = res.json()
    assert "pareto_front" in data
    assert "knee_solution" in data
    assert len(data["pareto_front"]) > 0

def test_rl_benchmarks_endpoint():
    res = client.get("/api/rl/benchmarks")
    assert res.status_code == 200
    data = res.json()
    assert "NORMAL" in data
    assert "ppo_adaptive" in data["NORMAL"]

def test_rl_dispatch_endpoint():
    payload = {
        "daudhan_fill": 0.85,
        "rajghat_fill": 0.40,
        "matatila_fill": 0.40,
        "parichha_fill": 0.50,
        "month_of_year": 8,
        "forecast_inflow": 0.75,
        "recent_inflow": 0.80,
        "demand_intensity": 0.60
    }
    res = client.post("/api/rl/dispatch", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "DISPATCH_RECOMMENDED"
    assert 0.0 <= data["action_canal_fraction"] <= 1.0
    assert data["recommended_transfer_mcm"] >= 0.0
