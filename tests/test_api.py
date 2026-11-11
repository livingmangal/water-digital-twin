"""
Unit Tests for Phase 6 — Visualization Dashboard & FastAPI Backend
Validates REST endpoints for status, geospatial assets, simulation execution, Pareto data, and RL dispatch.
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_api_root():
    res = client.get("/")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "OPERATIONAL"
    assert data["docs"] == "/docs"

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
    assert "phase2_assets" in data
    assert "gauges" in data
    assert "canals" in data
    assert len(data["reservoirs"]["features"]) >= 4
    assert len(data["gauges"]["features"]) >= 5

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


def test_maps_config_endpoint():
    res = client.get("/api/maps/config")
    assert res.status_code == 200
    data = res.json()
    assert "providers" in data
    assert "esri_satellite" in data["providers"]
    assert "key_places" in data and len(data["key_places"]) >= 5


def test_historical_climate_and_research_endpoints():
    res_clim = client.get("/api/climate/historical")
    assert res_clim.status_code == 200
    clim_data = res_clim.json()
    assert len(clim_data["years"]) == 24

    res_sim = client.get("/api/simulation/run?scenario=HIST_2015&policy=PPO")
    assert res_sim.status_code == 200
    sim_data = res_sim.json()
    assert sim_data["scenario"] == "HIST_2015"
    assert "baseline_deficit_mcm" in sim_data["summary"]
    assert sim_data["summary"]["max_mass_balance_error_mcm"] < 1e-3

    res_res = client.get("/api/research/index")
    assert res_res.status_code == 200
    res_data = res_res.json()
    assert len(res_data["categories"]["govt_of_india"]) >= 4
    assert len(res_data["categories"]["academic_papers"]) >= 3
