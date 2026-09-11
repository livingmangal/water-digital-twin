"""
FastAPI Backend for AI-Driven Water Transfer Digital Twin Dashboard
Exposes geospatial network layers, simulation runs, NSGA-II Pareto trade-offs, and PPO agent dispatch.
"""

import os
import sys
import json
import numpy as np
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from simulation.twin_graph import WaterTwinGraph
from simulation.hydrology import ClimateScenarioGenerator, HydrologicalSimulator
from stable_baselines3 import PPO

app = FastAPI(
    title="AI-Driven Water Transfer Digital Twin API",
    description="Digital Twin and Multi-Objective Optimization Framework for Ken-Betwa River Link",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = os.path.join(PROJECT_ROOT, "data")
GEOSPATIAL_DIR = os.path.join(DATA_DIR, "geospatial")
CLIMATE_DIR = os.path.join(DATA_DIR, "climate")
MODELS_DIR = os.path.join(DATA_DIR, "models")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

# Load PPO Model
_ppo_model = None
def get_ppo_model():
    global _ppo_model
    model_path = os.path.join(MODELS_DIR, "ppo_water_agent.zip")
    if _ppo_model is None and os.path.exists(model_path):
        _ppo_model = PPO.load(model_path)
    return _ppo_model


class RLDispatchRequest(BaseModel):
    daudhan_fill: float = Field(0.70, ge=0.0, le=1.0)
    rajghat_fill: float = Field(0.50, ge=0.0, le=1.0)
    matatila_fill: float = Field(0.40, ge=0.0, le=1.0)
    parichha_fill: float = Field(0.60, ge=0.0, le=1.0)
    month_of_year: int = Field(7, ge=1, le=12)
    forecast_inflow: float = Field(0.65, ge=0.0, le=1.0)
    recent_inflow: float = Field(0.55, ge=0.0, le=1.0)
    demand_intensity: float = Field(0.80, ge=0.0, le=1.0)


@app.get("/api/status")
def get_system_status():
    """Returns overall digital twin operational health and loaded modules."""
    model_exists = os.path.exists(os.path.join(MODELS_DIR, "ppo_water_agent.zip"))
    pareto_exists = os.path.exists(os.path.join(DATA_DIR, "optimization_pareto_normal.json"))
    climate_exists = os.path.exists(os.path.join(CLIMATE_DIR, "climate_scenarios.json"))
    
    return {
        "status": "OPERATIONAL",
        "system": "Ken-Betwa Inter-Basin Water Transfer Twin",
        "version": "1.0.0",
        "reference_basin": "Ken-Betwa Link Project (KBRP), MP & UP, India",
        "capabilities": {
            "geospatial_layers": True,
            "hydraulic_graph": True,
            "hydrological_simulation": climate_exists,
            "nsga2_optimization": pareto_exists,
            "ppo_reinforcement_learning": model_exists
        }
    }


@app.get("/api/geospatial/network")
def get_geospatial_network():
    """Returns all GeoJSON spatial features for interactive map rendering."""
    layers = {}
    for layer_name in ["basins", "reservoirs", "rivers", "canals", "demands"]:
        fpath = os.path.join(GEOSPATIAL_DIR, f"{layer_name}.geojson")
        if os.path.exists(fpath):
            with open(fpath, "r", encoding="utf-8") as f:
                layers[layer_name] = json.load(f)
        else:
            layers[layer_name] = {"type": "FeatureCollection", "features": []}
    return layers


@app.get("/api/simulation/run")
def run_simulation(
    scenario: str = Query("NORMAL", enum=["NORMAL", "DROUGHT", "FLOOD"]),
    policy: str = Query("NSGA2", enum=["NO_TRANSFER", "RULE_CURVE", "NSGA2", "PPO"]),
    rainfall_scale: float = Query(1.0, ge=0.3, le=2.0)
):
    """
    Executes 12-month digital twin simulation under chosen climate and operational policy.
    Returns synchronized hydrographs, transfers, deficits, and KPIs.
    """
    # 1. Generate Climate and Inflows
    clim = ClimateScenarioGenerator.generate_annual_series(scenario=scenario, years=1, seed=123)
    # Apply user rainfall scale
    clim["ken_rainfall_mm"] = [round(v * rainfall_scale, 1) for v in clim["ken_rainfall_mm"]]
    clim["betwa_rainfall_mm"] = [round(v * rainfall_scale, 1) for v in clim["betwa_rainfall_mm"]]
    
    sim = HydrologicalSimulator()
    inflow_df = sim.run_inflows(clim)
    inflow_records = inflow_df.to_dict(orient="records")

    # 2. Setup Digital Twin
    twin = WaterTwinGraph.from_geospatial(GEOSPATIAL_DIR)
    twin.reset(initial_fill_pct=0.55 if scenario != "DROUGHT" else 0.40)

    # 3. Load Schedule / Models for chosen policy
    ppo_agent = get_ppo_model() if policy == "PPO" else None
    
    nsga_schedule = [0.05, 0.40, 0.70, 0.70, 0.40, 0.20, 0.0, 0.60, 0.55, 0.15, 0.10, 0.15]
    pareto_file = os.path.join(DATA_DIR, "optimization_pareto_normal.json")
    if os.path.exists(pareto_file):
        with open(pareto_file, "r") as f:
            nsga_data = json.load(f)
            nsga_schedule = nsga_data["knee_solution"]["transfer_schedule_fraction"]

    demands = {
        "DEMAND_IRR_MP": 95.8,
        "DEMAND_IRR_UP": 79.2,
        "DEMAND_DRINKING": 29.2,
        "DEMAND_EFLOW_PANNA": 35.0
    }

    hydrographs = []
    tot_transfer = 0.0
    tot_deficit = 0.0
    tot_spill = 0.0
    tot_energy = 0.0
    eflow_violations = 0

    canal_cap = twin.edges_data["CANAL_KB_LINK"].max_capacity_mcm

    for step_idx, row in enumerate(inflow_records):
        m_of_year = row["month_of_year"]
        
        # Determine commanded canal transfer
        if policy == "NO_TRANSFER":
            cmd_transfer = 0.0
        elif policy == "RULE_CURVE":
            cmd_transfer = (0.75 * canal_cap) if m_of_year in [7, 8, 9, 10] else (0.05 * canal_cap)
        elif policy == "NSGA2":
            cmd_transfer = nsga_schedule[m_of_year - 1] * canal_cap
        elif policy == "PPO" and ppo_agent is not None:
            # Build observation
            res_fill = twin.get_state_vector()
            month_sin = float(0.5 + 0.5 * np.sin(2.0 * np.pi * (m_of_year - 1) / 12.0))
            forecast_inflow = min(1.0, (row["KEN_HEADWATERS"] + row["BETWA_HEADWATERS"]) / 800.0)
            recent_inflow = min(1.0, (row["KEN_HEADWATERS"] + row["RES_DAUDHAN"]) / 600.0)
            demand_int = 0.90 if m_of_year not in [7, 8, 9] else 0.40
            obs = np.array([
                res_fill[0], res_fill[1], res_fill[2], res_fill[3],
                month_sin, forecast_inflow, recent_inflow, demand_int
            ], dtype=np.float32)
            action, _ = ppo_agent.predict(obs, deterministic=True)
            cmd_transfer = float(action[0]) * canal_cap
        else:
            cmd_transfer = 0.5 * canal_cap

        inflows = {
            "KEN_HEADWATERS": row["KEN_HEADWATERS"],
            "RES_DAUDHAN": row["RES_DAUDHAN"],
            "BETWA_HEADWATERS": row["BETWA_HEADWATERS"],
            "RES_RAJGHAT": row["RES_RAJGHAT"],
            "RES_MATATILA": row["RES_MATATILA"],
            "RES_PARICHHA": row["RES_PARICHHA"]
        }

        step_res = twin.step(inflows=inflows, demands=demands, canal_transfer_mcm=cmd_transfer)

        tot_transfer += step_res["canal_transfer"]
        tot_deficit += step_res["total_water_deficit"]
        tot_spill += step_res["total_flood_spill"]
        tot_energy += step_res["canal_energy_kwh"]
        if step_res["panna_eflow_deficit"] > 0.5:
            eflow_violations += 1

        hydrographs.append({
            "month": m_of_year,
            "month_name": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m_of_year - 1],
            "rainfall_ken_mm": row["ken_rainfall_mm"],
            "rainfall_betwa_mm": row["betwa_rainfall_mm"],
            "ken_inflow_mcm": row["KEN_HEADWATERS"] + row["RES_DAUDHAN"],
            "betwa_inflow_mcm": row["BETWA_HEADWATERS"] + row["RES_RAJGHAT"],
            "daudhan_storage": round(step_res["daudhan_storage"], 1),
            "rajghat_storage": round(step_res["rajghat_storage"], 1),
            "matatila_storage": round(step_res["matatila_storage"], 1),
            "parichha_storage": round(step_res["parichha_storage"], 1),
            "canal_transfer_mcm": round(step_res["canal_transfer"], 1),
            "panna_eflow_mcm": round(twin.edges_data["KEN_MIDDLE_PANNA"].flow_mcm, 1),
            "panna_eflow_deficit_mcm": round(step_res["panna_eflow_deficit"], 1),
            "water_deficit_mcm": round(step_res["total_water_deficit"], 1),
            "flood_spill_mcm": round(step_res["total_flood_spill"], 1),
            "canal_energy_kwh": round(step_res["canal_energy_kwh"], 0)
        })

    return {
        "scenario": scenario,
        "policy": policy,
        "rainfall_scale": rainfall_scale,
        "summary": {
            "total_water_transferred_mcm": round(tot_transfer, 1),
            "total_deficit_mcm": round(tot_deficit, 1),
            "total_spill_mcm": round(tot_spill, 1),
            "total_energy_mwh": round(tot_energy / 1000.0, 1),
            "eflow_violations_count": eflow_violations
        },
        "time_series": hydrographs
    }


@app.get("/api/optimization/pareto")
def get_optimization_pareto(scenario: str = "NORMAL"):
    """Returns NSGA-II Pareto front, Knee compromise solution, and baseline comparison."""
    fpath = os.path.join(DATA_DIR, f"optimization_pareto_{scenario.lower()}.json")
    if not os.path.exists(fpath):
        fpath = os.path.join(DATA_DIR, "optimization_pareto_normal.json")
    if os.path.exists(fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            return json.load(f)
    raise HTTPException(status_code=404, detail="Optimization results not found. Run optimization first.")


@app.get("/api/rl/benchmarks")
def get_rl_benchmarks():
    """Returns comparative performance across No-Transfer, Rule-Curve, NSGA-II, and PPO."""
    fpath = os.path.join(DATA_DIR, "rl_evaluation_results.json")
    if os.path.exists(fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            return json.load(f)
    raise HTTPException(status_code=404, detail="RL evaluation results not found.")


@app.post("/api/rl/dispatch")
def dispatch_rl_action(req: RLDispatchRequest):
    """
    Online inference endpoint for PPO agent: takes current sensor telemetry
    and 7-day weather forecast, and outputs optimal real-time canal diversion action.
    """
    agent = get_ppo_model()
    if agent is None:
        raise HTTPException(status_code=503, detail="PPO agent model not loaded.")
    
    month_sin = float(0.5 + 0.5 * np.sin(2.0 * np.pi * (req.month_of_year - 1) / 12.0))
    obs = np.array([
        req.daudhan_fill,
        req.rajghat_fill,
        req.matatila_fill,
        req.parichha_fill,
        month_sin,
        req.forecast_inflow,
        req.recent_inflow,
        req.demand_intensity
    ], dtype=np.float32)

    action, _ = agent.predict(obs, deterministic=True)
    canal_fraction = float(np.clip(action[0], 0.0, 1.0))
    release_fraction = float(np.clip(action[1], 0.0, 1.0))
    max_canal_cap = 186.6  # MCM/month

    return {
        "status": "DISPATCH_RECOMMENDED",
        "action_canal_fraction": round(canal_fraction, 3),
        "action_release_fraction": round(release_fraction, 3),
        "recommended_transfer_mcm": round(canal_fraction * max_canal_cap, 1),
        "confidence": "HIGH",
        "reasoning": f"Based on Daudhan fill of {req.daudhan_fill*100:.0f}% and upcoming forecast of {req.forecast_inflow*100:.0f}%"
    }

# Mount frontend static files
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/")
    def serve_frontend_root():
        index_file = os.path.join(FRONTEND_DIR, "index.html")
        if os.path.exists(index_file):
            return FileResponse(index_file)
        return {"message": "Frontend not found."}
