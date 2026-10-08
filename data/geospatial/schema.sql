-- PostGIS Spatial Schema for Ken-Betwa Inter-Basin Water Transfer Twin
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
    dependable_yield_75pct_mcm DOUBLE PRECISION,
    data_source VARCHAR(100),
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
    mddl_m DOUBLE PRECISION,
    dead_storage_level_m DOUBLE PRECISION NOT NULL,
    dam_height_m DOUBLE PRECISION,
    catchment_area_sqkm DOUBLE PRECISION NOT NULL,
    hydropower_mw DOUBLE PRECISION DEFAULT 0.0,
    solar_mw DOUBLE PRECISION DEFAULT 0.0,
    purpose TEXT,
    data_source VARCHAR(100),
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
    lining_type VARCHAR(80),
    loss_rate_pct DOUBLE PRECISION DEFAULT 5.0,
    geom GEOMETRY(LineString, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_canals_geom ON canals USING GIST (geom);

-- 5. Demand Centers & Ecological Flow Table
CREATE TABLE IF NOT EXISTS demand_centers (
    demand_id VARCHAR(32) PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    sector VARCHAR(50) NOT NULL,
    annual_demand_mcm DOUBLE PRECISION NOT NULL,
    priority_tier INTEGER NOT NULL,
    served_by VARCHAR(50) NOT NULL,
    geom GEOMETRY(Point, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_demands_geom ON demand_centers USING GIST (geom);

-- 6. CWC Hydrological Gauge Stations
CREATE TABLE IF NOT EXISTS cwc_gauges (
    station_id VARCHAR(32) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    river VARCHAR(50) NOT NULL,
    station_type VARCHAR(32) NOT NULL,
    district VARCHAR(64) NOT NULL,
    geom GEOMETRY(Point, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_gauges_geom ON cwc_gauges USING GIST (geom);
