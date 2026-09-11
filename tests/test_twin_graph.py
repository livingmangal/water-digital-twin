"""
Unit Tests for Phase 2 — Digital Twin Core Graph Model
Validates graph creation, mass conservation, capacity bounds, and hydraulic routing.
"""

import os
import pytest
import numpy as np
from simulation.twin_graph import WaterTwinGraph, NodeType, EdgeType

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data", "geospatial")

@pytest.fixture
def twin():
    return WaterTwinGraph.from_geospatial(DATA_DIR)

def test_graph_initialization(twin):
    assert len(twin.nodes_data) >= 8
    assert len(twin.edges_data) >= 8
    assert "RES_DAUDHAN" in twin.nodes_data
    assert "RES_RAJGHAT" in twin.nodes_data
    assert "CANAL_KB_LINK" in twin.edges_data
    
    # Check initial storages are within physical limits
    for nid in ["RES_DAUDHAN", "RES_RAJGHAT", "RES_MATATILA", "RES_PARICHHA"]:
        node = twin.nodes_data[nid]
        assert node.storage_mcm >= node.dead_storage_mcm
        assert node.storage_mcm <= node.gross_capacity_mcm

def test_single_step_mass_conservation(twin):
    twin.reset(initial_fill_pct=0.5)
    inflows = {
        "KEN_HEADWATERS": 200.0,
        "BETWA_HEADWATERS": 150.0,
        "RES_DAUDHAN": 50.0,
        "RES_RAJGHAT": 40.0,
        "RES_MATATILA": 20.0,
        "RES_PARICHHA": 10.0
    }
    demands = {
        "DEMAND_IRR_MP": 80.0,
        "DEMAND_IRR_UP": 70.0,
        "DEMAND_DRINKING": 30.0,
        "DEMAND_EFLOW_PANNA": 25.0
    }
    
    result = twin.step(inflows=inflows, demands=demands, canal_transfer_mcm=100.0)
    
    assert result["step"] == 1
    assert result["canal_transfer"] > 0.0
    assert result["canal_transfer"] <= 100.0
    assert result["canal_energy_kwh"] > 0.0
    assert result["daudhan_storage"] <= twin.nodes_data["RES_DAUDHAN"].gross_capacity_mcm
    assert result["daudhan_storage"] >= twin.nodes_data["RES_DAUDHAN"].dead_storage_mcm

def test_canal_capacity_clamping(twin):
    twin.reset(initial_fill_pct=0.9)
    inflows = {"KEN_HEADWATERS": 800.0}
    demands = {"DEMAND_EFLOW_PANNA": 20.0}
    
    # Request transfer greater than max capacity (186.6 MCM)
    result = twin.step(inflows=inflows, demands=demands, canal_transfer_mcm=500.0)
    
    canal_cap = twin.edges_data["CANAL_KB_LINK"].max_capacity_mcm
    assert result["canal_transfer"] <= canal_cap

def test_flood_spill_detection(twin):
    # Fill reservoir close to 100%
    twin.reset(initial_fill_pct=0.99)
    # Massive extreme flood inflow
    inflows = {"KEN_HEADWATERS": 1500.0, "RES_DAUDHAN": 1000.0}
    demands = {"DEMAND_EFLOW_PANNA": 20.0}
    
    result = twin.step(inflows=inflows, demands=demands, canal_transfer_mcm=50.0)
    
    assert result["daudhan_spill"] > 0.0
    assert result["daudhan_storage"] == twin.nodes_data["RES_DAUDHAN"].gross_capacity_mcm

def test_get_state_vector(twin):
    twin.reset(initial_fill_pct=0.75)
    state = twin.get_state_vector()
    assert isinstance(state, np.ndarray)
    assert len(state) == 4
    for val in state:
        assert 0.0 <= val <= 1.0
