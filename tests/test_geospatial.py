"""
Unit Tests for Phase 1 — Geospatial Setup
Validates GeoJSON file formats, schema validity, CRS EPSG:4326, and topological integrity.
"""

import os
import json
import pytest
import geopandas as gpd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data", "geospatial")

def test_geospatial_files_exist():
    expected_files = [
        "basins.geojson",
        "reservoirs.geojson",
        "phase2_assets.geojson",
        "gauges.geojson",
        "rivers.geojson",
        "canals.geojson",
        "demands.geojson",
        "schema.sql"
    ]
    for fname in expected_files:
        fpath = os.path.join(DATA_DIR, fname)
        assert os.path.exists(fpath), f"Missing geospatial file: {fname}"

def test_basins_layer():
    gdf = gpd.read_file(os.path.join(DATA_DIR, "basins.geojson"))
    assert len(gdf) == 2, "Expected 2 basins (Ken and Betwa)"
    assert set(gdf["basin_id"]) == {"KEN_BASIN", "BETWA_BASIN"}
    assert gdf.crs.to_string() == "EPSG:4326"
    for geom in gdf.geometry:
        assert geom.is_valid, "Invalid basin polygon geometry"
        assert geom.geom_type == "Polygon"

def test_reservoirs_layer():
    gdf = gpd.read_file(os.path.join(DATA_DIR, "reservoirs.geojson"))
    assert len(gdf) >= 4, "Expected at least 4 reservoirs"
    assert "RES_DAUDHAN" in gdf["res_id"].values
    assert "RES_RAJGHAT" in gdf["res_id"].values
    assert "RES_MATATILA" in gdf["res_id"].values
    for geom in gdf.geometry:
        assert geom.is_valid
        assert geom.geom_type == "Point"
    
    # Check Daudhan capacity (official KBLPA / NWDA DPR)
    daudhan = gdf[gdf["res_id"] == "RES_DAUDHAN"].iloc[0]
    assert daudhan["gross_capacity_mcm"] == 2853.0
    assert daudhan["live_capacity_mcm"] == 2683.74

def test_canals_layer():
    gdf = gpd.read_file(os.path.join(DATA_DIR, "canals.geojson"))
    assert len(gdf) >= 1
    canal = gdf.iloc[0]
    assert canal["canal_id"] == "CANAL_KB_LINK"
    assert canal["design_discharge_m3s"] == 72.0
    assert canal.geometry.geom_type == "LineString"
    assert canal.geometry.length > 0

def test_demands_and_eflow():
    gdf = gpd.read_file(os.path.join(DATA_DIR, "demands.geojson"))
    assert "DEMAND_EFLOW_PANNA" in gdf["demand_id"].values
    eflow = gdf[gdf["demand_id"] == "DEMAND_EFLOW_PANNA"].iloc[0]
    assert eflow["priority_tier"] == 1
