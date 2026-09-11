"""
Geospatial Data Builder for Ken-Betwa River Link Prototype
Creates GeoJSON spatial assets and PostGIS schema definitions.
"""

import os
import json
from shapely.geometry import Polygon, LineString, Point, mapping
import geopandas as gpd

# Directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data", "geospatial")
os.makedirs(DATA_DIR, exist_ok=True)

CRS_WGS84 = "EPSG:4326"

def build_catchment_basins() -> gpd.GeoDataFrame:
    """
    Creates watershed boundary polygons for Ken and Betwa sub-basins.
    Coordinates calibrated to realistic geographic extents in MP and UP.
    """
    # Ken Basin Polygon (~28,058 km2, elongated N-NE)
    ken_coords = [
        (80.15, 23.85),  # Jabalpur origin
        (79.75, 24.10),  # Damoh hills
        (79.50, 24.50),  # Chhatarpur border
        (79.80, 24.95),  # Panna north
        (80.35, 25.40),  # Banda plain
        (80.55, 25.80),  # Yamuna confluence near Chilla
        (80.70, 25.45),  # Eastern divide
        (80.50, 24.80),  # Satna divide
        (80.40, 24.20),  # Katni divide
        (80.15, 23.85)
    ]
    
    # Betwa Basin Polygon (~43,895 km2, Vindhyan range to Yamuna)
    betwa_coords = [
        (77.35, 23.00),  # Raisen origin
        (77.20, 23.50),  # Bhopal / Vidisha west
        (77.50, 24.10),  # Guna divide
        (77.90, 24.50),  # Lalitpur west
        (78.20, 25.20),  # Jhansi west
        (79.10, 25.75),  # Hamirpur border
        (80.20, 26.00),  # Yamuna confluence near Hamirpur
        (79.60, 25.30),  # Mahoba divide
        (78.80, 24.70),  # Lalitpur east
        (78.50, 23.80),  # Sagar divide
        (77.80, 23.10),  # Raisen south
        (77.35, 23.00)
    ]

    basins = [
        {
            "basin_id": "KEN_BASIN",
            "basin_name": "Ken River Sub-Basin",
            "role": "Donor Basin",
            "area_sqkm": 28058.0,
            "mean_annual_rainfall_mm": 1100.0,
            "monsoon_share_pct": 88.0,
            "geometry": Polygon(ken_coords)
        },
        {
            "basin_id": "BETWA_BASIN",
            "basin_name": "Betwa River Sub-Basin",
            "role": "Recipient Basin",
            "area_sqkm": 43895.0,
            "mean_annual_rainfall_mm": 840.0,
            "monsoon_share_pct": 82.0,
            "geometry": Polygon(betwa_coords)
        }
    ]
    return gpd.GeoDataFrame(basins, crs=CRS_WGS84)


def build_reservoirs() -> gpd.GeoDataFrame:
    """
    Creates points/metadata for key storage reservoirs on Ken and Betwa rivers.
    """
    reservoirs = [
        {
            "res_id": "RES_DAUDHAN",
            "name": "Daudhan Dam",
            "river": "Ken",
            "basin_id": "KEN_BASIN",
            "gross_capacity_mcm": 2853.0,
            "live_capacity_mcm": 2775.0,
            "dead_storage_mcm": 78.0,
            "full_reservoir_level_m": 288.0,
            "dead_storage_level_m": 255.0,
            "catchment_area_sqkm": 19500.0,
            "purpose": "Inter-basin transfer, Irrigation, Hydropower, Flood control",
            "geometry": Point(79.865, 24.600)
        },
        {
            "res_id": "RES_RAJGHAT",
            "name": "Rajghat Dam",
            "river": "Betwa",
            "basin_id": "BETWA_BASIN",
            "gross_capacity_mcm": 2170.0,
            "live_capacity_mcm": 1945.0,
            "dead_storage_mcm": 225.0,
            "full_reservoir_level_m": 371.0,
            "dead_storage_level_m": 353.0,
            "catchment_area_sqkm": 17000.0,
            "purpose": "Interstate MP-UP irrigation and municipal supply",
            "geometry": Point(78.233, 24.433)
        },
        {
            "res_id": "RES_MATATILA",
            "name": "Matatila Dam",
            "river": "Betwa",
            "basin_id": "BETWA_BASIN",
            "gross_capacity_mcm": 1132.0,
            "live_capacity_mcm": 1019.0,
            "dead_storage_mcm": 113.0,
            "full_reservoir_level_m": 308.5,
            "dead_storage_level_m": 295.0,
            "catchment_area_sqkm": 20720.0,
            "purpose": "Hydropower and downstream irrigation supply",
            "geometry": Point(78.383, 25.100)
        },
        {
            "res_id": "RES_PARICHHA",
            "name": "Parichha Weir",
            "river": "Betwa",
            "basin_id": "BETWA_BASIN",
            "gross_capacity_mcm": 150.0,
            "live_capacity_mcm": 130.0,
            "dead_storage_mcm": 20.0,
            "full_reservoir_level_m": 213.0,
            "dead_storage_level_m": 205.0,
            "catchment_area_sqkm": 22500.0,
            "purpose": "Jhansi city drinking supply and thermal power cooling",
            "geometry": Point(78.750, 25.510)
        }
    ]
    return gpd.GeoDataFrame(reservoirs, crs=CRS_WGS84)


def build_river_reaches() -> gpd.GeoDataFrame:
    """
    Creates LineString reaches representing natural drainage channels.
    """
    reaches = [
        {
            "reach_id": "KEN_UPPER",
            "river": "Ken",
            "name": "Upper Ken Reach",
            "from_node": "KEN_HEADWATERS",
            "to_node": "RES_DAUDHAN",
            "length_km": 180.0,
            "max_capacity_m3s": 3500.0,
            "manning_n": 0.035,
            "geometry": LineString([
                (80.150, 23.850),
                (80.050, 24.100),
                (79.950, 24.350),
                (79.865, 24.600)
            ])
        },
        {
            "reach_id": "KEN_MIDDLE_PANNA",
            "river": "Ken",
            "name": "Ken Panna Reserve Reach",
            "from_node": "RES_DAUDHAN",
            "to_node": "GAUGE_PANNA",
            "length_km": 65.0,
            "max_capacity_m3s": 2800.0,
            "manning_n": 0.040,
            "geometry": LineString([
                (79.865, 24.600),
                (79.950, 24.650),
                (80.050, 24.720)
            ])
        },
        {
            "reach_id": "KEN_LOWER",
            "river": "Ken",
            "name": "Lower Ken Reach",
            "from_node": "GAUGE_PANNA",
            "to_node": "YAMUNA_KEN_CONFLUENCE",
            "length_km": 140.0,
            "max_capacity_m3s": 4500.0,
            "manning_n": 0.030,
            "geometry": LineString([
                (80.050, 24.720),
                (80.200, 25.100),
                (80.400, 25.500),
                (80.550, 25.800)
            ])
        },
        {
            "reach_id": "BETWA_UPPER",
            "river": "Betwa",
            "name": "Upper Betwa Reach",
            "from_node": "BETWA_HEADWATERS",
            "to_node": "RES_RAJGHAT",
            "length_km": 210.0,
            "max_capacity_m3s": 2500.0,
            "manning_n": 0.035,
            "geometry": LineString([
                (77.350, 23.000),
                (77.600, 23.500),
                (77.900, 24.000),
                (78.233, 24.433)
            ])
        },
        {
            "reach_id": "BETWA_RAJGHAT_MATATILA",
            "river": "Betwa",
            "name": "Rajghat to Matatila Reach",
            "from_node": "RES_RAJGHAT",
            "to_node": "RES_MATATILA",
            "length_km": 95.0,
            "max_capacity_m3s": 3200.0,
            "manning_n": 0.032,
            "geometry": LineString([
                (78.233, 24.433),
                (78.280, 24.750),
                (78.383, 25.100)
            ])
        },
        {
            "reach_id": "BETWA_MATATILA_PARICHHA",
            "river": "Betwa",
            "name": "Matatila to Parichha Reach",
            "from_node": "RES_MATATILA",
            "to_node": "RES_PARICHHA",
            "length_km": 60.0,
            "max_capacity_m3s": 3000.0,
            "manning_n": 0.030,
            "geometry": LineString([
                (78.383, 25.100),
                (78.550, 25.300),
                (78.750, 25.510)
            ])
        },
        {
            "reach_id": "BETWA_LOWER",
            "river": "Betwa",
            "name": "Lower Betwa Reach",
            "from_node": "RES_PARICHHA",
            "to_node": "YAMUNA_BETWA_CONFLUENCE",
            "length_km": 150.0,
            "max_capacity_m3s": 4000.0,
            "manning_n": 0.028,
            "geometry": LineString([
                (78.750, 25.510),
                (79.200, 25.700),
                (79.800, 25.900),
                (80.200, 26.000)
            ])
        }
    ]
    return gpd.GeoDataFrame(reaches, crs=CRS_WGS84)


def build_link_canals() -> gpd.GeoDataFrame:
    """
    Creates LineString representation of the Ken-Betwa Inter-Basin Link Canal.
    Length ~221 km, design discharge ~72 m3/s (~187 MCM/month capacity).
    """
    canal_waypoints = [
        (79.865, 24.600),  # Daudhan Dam headworks
        (79.600, 24.750),  # Chhatarpur North bypass
        (79.300, 24.900),  # Nowgong / Mauranipur ridge crossing
        (79.000, 25.100),  # Tikamgarh East corridor
        (78.850, 25.250),  # Barwa Sagar approach
        (78.700, 25.350)   # Barwa Sagar Outfall / Betwa tributary junction
    ]
    
    canals = [
        {
            "canal_id": "CANAL_KB_LINK",
            "name": "Ken-Betwa Link Canal",
            "type": "Inter-Basin Link Canal",
            "from_node": "RES_DAUDHAN",
            "to_node": "JUNCTION_BARWA_SAGAR",
            "length_km": 221.0,
            "design_discharge_m3s": 72.0,
            "monthly_capacity_mcm": 186.6,
            "lining_type": "Concrete Lined Trapezoidal",
            "loss_rate_pct": 5.0,
            "geometry": LineString(canal_waypoints)
        }
    ]
    return gpd.GeoDataFrame(canals, crs=CRS_WGS84)


def build_demand_centers() -> gpd.GeoDataFrame:
    """
    Creates demand zones (irrigation, drinking, ecological flow) across Bundelkhand.
    """
    demands = [
        {
            "demand_id": "DEMAND_IRR_MP",
            "name": "Bundelkhand MP Irrigation Command (Chhatarpur & Tikamgarh)",
            "sector": "Irrigation",
            "annual_demand_mcm": 1150.0,
            "priority_tier": 2,
            "served_by": "CANAL_KB_LINK",
            "geometry": Point(79.350, 24.950)
        },
        {
            "demand_id": "DEMAND_IRR_UP",
            "name": "Bundelkhand UP Irrigation Command (Jhansi & Lalitpur)",
            "sector": "Irrigation",
            "annual_demand_mcm": 950.0,
            "priority_tier": 2,
            "served_by": "RES_MATATILA",
            "geometry": Point(78.650, 25.250)
        },
        {
            "demand_id": "DEMAND_DRINKING",
            "name": "Bundelkhand Urban & Rural Drinking Water Supply",
            "sector": "Domestic",
            "annual_demand_mcm": 350.0,
            "priority_tier": 1,
            "served_by": "RES_PARICHHA",
            "geometry": Point(78.580, 25.450)
        },
        {
            "demand_id": "DEMAND_EFLOW_PANNA",
            "name": "Panna Tiger Reserve E-Flow Checkpoint",
            "sector": "Ecology",
            "annual_demand_mcm": 420.0,
            "min_monsoon_flow_m3s": 25.0,
            "min_lean_flow_m3s": 6.0,
            "priority_tier": 1,
            "served_by": "RES_DAUDHAN",
            "geometry": Point(80.050, 24.720)
        }
    ]
    return gpd.GeoDataFrame(demands, crs=CRS_WGS84)


def build_postgis_schema_sql() -> str:
    """
    Generates SQL DDL script for PostgreSQL/PostGIS spatial database.
    """
    return """-- PostGIS Spatial Schema for Ken-Betwa Inter-Basin Water Transfer Twin
-- Compatible with PostgreSQL >= 14 with PostGIS >= 3.0 or SpatiaLite

CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. Catchment Basins Table
CREATE TABLE IF NOT EXISTS basins (
    basin_id VARCHAR(32) PRIMARY KEY,
    basin_name VARCHAR(100) NOT NULL,
    role VARCHAR(32) CHECK (role IN ('Donor Basin', 'Recipient Basin')),
    area_sqkm DOUBLE PRECISION NOT NULL,
    mean_annual_rainfall_mm DOUBLE PRECISION NOT NULL,
    monsoon_share_pct DOUBLE PRECISION NOT NULL,
    geom GEOMETRY(Polygon, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_basins_geom ON basins USING GIST (geom);

-- 2. Reservoirs Table
CREATE TABLE IF NOT EXISTS reservoirs (
    res_id VARCHAR(32) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    river VARCHAR(50) NOT NULL,
    basin_id VARCHAR(32) REFERENCES basins(basin_id),
    gross_capacity_mcm DOUBLE PRECISION NOT NULL,
    live_capacity_mcm DOUBLE PRECISION NOT NULL,
    dead_storage_mcm DOUBLE PRECISION NOT NULL,
    full_reservoir_level_m DOUBLE PRECISION NOT NULL,
    dead_storage_level_m DOUBLE PRECISION NOT NULL,
    catchment_area_sqkm DOUBLE PRECISION NOT NULL,
    purpose TEXT,
    geom GEOMETRY(Point, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reservoirs_geom ON reservoirs USING GIST (geom);

-- 3. River Reaches Table
CREATE TABLE IF NOT EXISTS river_reaches (
    reach_id VARCHAR(32) PRIMARY KEY,
    river VARCHAR(50) NOT NULL,
    name VARCHAR(100) NOT NULL,
    from_node VARCHAR(50) NOT NULL,
    to_node VARCHAR(50) NOT NULL,
    length_km DOUBLE PRECISION NOT NULL,
    max_capacity_m3s DOUBLE PRECISION NOT NULL,
    manning_n DOUBLE PRECISION DEFAULT 0.035,
    geom GEOMETRY(LineString, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reaches_geom ON river_reaches USING GIST (geom);

-- 4. Canals Table
CREATE TABLE IF NOT EXISTS canals (
    canal_id VARCHAR(32) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL,
    from_node VARCHAR(50) NOT NULL,
    to_node VARCHAR(50) NOT NULL,
    length_km DOUBLE PRECISION NOT NULL,
    design_discharge_m3s DOUBLE PRECISION NOT NULL,
    monthly_capacity_mcm DOUBLE PRECISION NOT NULL,
    lining_type VARCHAR(50),
    loss_rate_pct DOUBLE PRECISION DEFAULT 5.0,
    geom GEOMETRY(LineString, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_canals_geom ON canals USING GIST (geom);

-- 5. Demand Centers & Ecological Flow Table
CREATE TABLE IF NOT EXISTS demand_centers (
    demand_id VARCHAR(32) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    sector VARCHAR(50) NOT NULL,
    annual_demand_mcm DOUBLE PRECISION NOT NULL,
    priority_tier INTEGER NOT NULL,
    served_by VARCHAR(50) NOT NULL,
    geom GEOMETRY(Point, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_demands_geom ON demand_centers USING GIST (geom);
"""


def generate_all_geospatial_assets():
    """Generates and writes all GeoJSON and SQL files to disk."""
    print("[1/5] Generating catchment basin polygons...")
    basins_gdf = build_catchment_basins()
    basins_gdf.to_file(os.path.join(DATA_DIR, "basins.geojson"), driver="GeoJSON")

    print("[2/5] Generating reservoir assets...")
    res_gdf = build_reservoirs()
    res_gdf.to_file(os.path.join(DATA_DIR, "reservoirs.geojson"), driver="GeoJSON")

    print("[3/5] Generating river channel reaches...")
    reaches_gdf = build_river_reaches()
    reaches_gdf.to_file(os.path.join(DATA_DIR, "rivers.geojson"), driver="GeoJSON")

    print("[4/5] Generating link canals...")
    canals_gdf = build_link_canals()
    canals_gdf.to_file(os.path.join(DATA_DIR, "canals.geojson"), driver="GeoJSON")

    print("[5/5] Generating demand centers & e-flow points...")
    demands_gdf = build_demand_centers()
    demands_gdf.to_file(os.path.join(DATA_DIR, "demands.geojson"), driver="GeoJSON")

    # Generate SQL schema
    sql_path = os.path.join(DATA_DIR, "schema.sql")
    with open(sql_path, "w", encoding="utf-8") as f:
        f.write(build_postgis_schema_sql())
    print(f"Generated SQL schema at {sql_path}")
    print("All geospatial assets generated successfully.")


if __name__ == "__main__":
    generate_all_geospatial_assets()
