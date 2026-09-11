"""
Unit Tests for Phase 3 — Hydrological Simulation
Validates rainfall-runoff water budget, SCS-CN mechanics, monsoon seasonality, and climate scenarios.
"""

import os
import json
import pytest
import numpy as np
import pandas as pd
from simulation.hydrology import HydrologicalModel, ClimateScenarioGenerator, HydrologicalSimulator

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIMATE_FILE = os.path.join(BASE_DIR, "data", "climate", "climate_scenarios.json")

def test_hydrological_model_zero_rain():
    model = HydrologicalModel(catchment_area_sqkm=1000.0, curve_number=70.0)
    runoff, aet, moisture = model.step(rainfall_mm=0.0, pet_mm=100.0)
    assert runoff >= 0.0
    # No rain means direct surface runoff is zero, only possible residual baseflow
    assert runoff <= 6.0

def test_hydrological_model_monotonicity():
    model1 = HydrologicalModel(catchment_area_sqkm=1000.0, curve_number=70.0)
    model2 = HydrologicalModel(catchment_area_sqkm=1000.0, curve_number=70.0)
    
    runoff_low, _, _ = model1.step(rainfall_mm=80.0, pet_mm=120.0)
    runoff_high, _, _ = model2.step(rainfall_mm=250.0, pet_mm=120.0)
    
    assert runoff_high > runoff_low, "Higher rainfall must yield higher runoff"

def test_runoff_coefficient_bundelkhand():
    # Bundelkhand clay-loam typically has 25% - 45% monsoon runoff efficiency
    model = HydrologicalModel(catchment_area_sqkm=10000.0, curve_number=70.0)
    runoff_mcm, _, _ = model.step(rainfall_mm=300.0, pet_mm=120.0)
    
    # 300 mm over 10,000 sqkm = 3,000 MCM precipitation volume
    total_precip_mcm = 300.0 * 10000.0 * 1e-3
    runoff_coeff = runoff_mcm / total_precip_mcm
    assert 0.20 <= runoff_coeff <= 0.65, f"Runoff coefficient {runoff_coeff} outside realistic physical range"

def test_climate_scenario_generator():
    normal = ClimateScenarioGenerator.generate_annual_series("NORMAL", years=1, seed=42)
    drought = ClimateScenarioGenerator.generate_annual_series("DROUGHT", years=1, seed=42)
    flood = ClimateScenarioGenerator.generate_annual_series("FLOOD", years=1, seed=42)

    assert len(normal["ken_rainfall_mm"]) == 12
    # Check monsoon peak in July/August (indices 6 and 7)
    jul_aug_normal = normal["ken_rainfall_mm"][6] + normal["ken_rainfall_mm"][7]
    jan_feb_normal = normal["ken_rainfall_mm"][0] + normal["ken_rainfall_mm"][1]
    assert jul_aug_normal > 10.0 * jan_feb_normal, "July-August monsoon must vastly exceed winter rainfall"

    # Compare total annual rainfall
    tot_norm = sum(normal["ken_rainfall_mm"])
    tot_dr = sum(drought["ken_rainfall_mm"])
    tot_fl = sum(flood["ken_rainfall_mm"])
    assert tot_dr < tot_norm < tot_fl, "Drought must be lower than normal, flood must be higher"

def test_precomputed_scenarios_file():
    assert os.path.exists(CLIMATE_FILE), "climate_scenarios.json not found"
    with open(CLIMATE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert "NORMAL" in data
    assert "DROUGHT" in data
    assert "FLOOD" in data
    assert len(data["NORMAL"]["inflows"]) == 36  # 3 years
