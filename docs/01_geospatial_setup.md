# 01: Geospatial Setup — Ken-Betwa River Basin Architecture

This document explains the physical and spatial foundation of the **Ken-Betwa River Link Digital Twin**. It covers the geography of the basin, the spatial database schema, the GeoJSON layers, and the assumptions made in modeling the system.

---

## 1. What This Module Does

Before we can calculate water flow or run optimization algorithms, the computer needs an accurate "map" of the river network. 

The geospatial setup defines:
1. **Basin Boundaries**: The catchment areas that catch rain and funnel it into the rivers (Ken Sub-basin and Betwa Sub-basin).
2. **River Channels (Reaches)**: The natural pathways water follows from the hills to the Yamuna River.
3. **Reservoirs (Dams)**: Storage facilities where water is impounded, controlled, and released (Daudhan Dam on the Ken; Rajghat, Matatila, and Parichha Dams on the Betwa).
4. **Inter-Basin Link Canal**: The planned 221-kilometer artificial canal connecting Daudhan Dam across the divide to the Betwa river basin.
5. **Demand Centers**: Agricultural irrigation command areas and municipal drinking water zones in Bundelkhand that consume water.
6. **Ecological Checkpoints**: Downstream river gauge points (particularly through the Panna Tiger Reserve) that require minimum environmental flows to keep aquatic life alive.

---

## 2. Geography & System Layout

```mermaid
graph LR
    subgraph Ken_Basin["Donor Basin: Ken River (Monsoon Surplus)"]
        K_Upper["Upper Ken Catchment"] --> Daudhan["Daudhan Dam (2,853 MCM)"]
        Daudhan -->|E-Flow & Spill| Panna["Panna Sanctuary Reach"]
        Panna --> Ken_Lower["Lower Ken Reach"]
        Ken_Lower --> Yamuna_Ken["Yamuna Confluence (Banda)"]
    end

    subgraph Link["Inter-Basin Link Canal"]
        Daudhan -.->|Canal: 221 km, 72 m³/s| Barwa["Barwa Sagar Outfall / Junction"]
    end

    subgraph Betwa_Basin["Recipient Basin: Betwa River (Drought Stressed)"]
        B_Upper["Upper Betwa Catchment"] --> Rajghat["Rajghat Dam (2,170 MCM)"]
        Rajghat --> Matatila["Matatila Dam (1,132 MCM)"]
        Barwa --> Matatila
        Matatila --> Parichha["Parichha Weir (150 MCM)"]
        Parichha --> Demands["Bundelkhand Irrigation & Cities"]
        Parichha --> Betwa_Lower["Lower Betwa Reach"]
        Betwa_Lower --> Yamuna_Betwa["Yamuna Confluence (Hamirpur)"]
    end

    style Daudhan fill:#3b82f6,stroke:#1d4ed8,stroke-width:2px,color:#fff
    style Rajghat fill:#0284c7,stroke:#0369a1,stroke-width:2px,color:#fff
    style Matatila fill:#0284c7,stroke:#0369a1,stroke-width:2px,color:#fff
    style Barwa fill:#10b981,stroke:#047857,stroke-width:2px,color:#fff
    style Demands fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#fff
    style Panna fill:#22c55e,stroke:#15803d,stroke-width:2px,color:#fff
```

### Key Geographic Coordinates (WGS84 EPSG:4326)

| Asset Name | Type | Latitude | Longitude | Key Specifications |
|---|---|---|---|---|
| **Daudhan Dam** | Reservoir | 24.600° N | 79.865° E | Gross Storage: 2,853 MCM; Live Storage: 2,775 MCM; FRL: 288 m |
| **Rajghat Dam** | Reservoir | 24.433° N | 78.233° E | Gross Storage: 2,170 MCM; Live Storage: 1,945 MCM; FRL: 371 m |
| **Matatila Dam** | Reservoir | 25.100° N | 78.383° E | Gross Storage: 1,132 MCM; Live Storage: 1,019 MCM; FRL: 308 m |
| **Parichha Weir** | Reservoir / Weir | 25.510° N | 78.750° E | Gross Storage: 150 MCM; FRL: 213 m |
| **Barwa Sagar Junction** | Canal Outfall | 25.350° N | 78.700° E | Canal outfall point joining Betwa tributary network |
| **Panna Gauge** | E-Flow Checkpoint | 24.720° N | 80.050° E | E-Flow threshold: ≥ 15 m³/s during monsoon; ≥ 5 m³/s dry season |
| **Bundelkhand Central Demand**| Demand Cluster | 25.200° N | 79.200° E | Combined irrigation & drinking water demand (~1,800 MCM/yr) |

---

## 3. Spatial Schema & Data Formats

The geospatial information is stored in standard **GeoJSON (RFC 7946)** files under `data/geospatial/` and can be imported into PostgreSQL/PostGIS using the relational DDL in `schema.sql`.

### Relational PostGIS Schema (`schema.sql`)
1. `basins`: Catchment polygon boundaries, drainage area (km²), mean annual precipitation (mm).
2. `reservoirs`: Point/polygon geometries, gross storage capacity, dead storage level, full reservoir level (FRL), flood cushion.
3. `river_reaches`: LineString geometries, upstream/downstream node IDs, channel roughness ($n$), slope, max safe discharge ($m^3/s$).
4. `canals`: LineString geometries, headwork reservoir ID, tail-end junction ID, design carrying capacity ($m^3/s$), lined status.
5. `demand_centers`: Point/polygon geometries, sector type (irrigation vs. municipal), annual demand volume (MCM), priority tier.

---

## 4. Inputs & Outputs

```
+------------------------------------+
|               INPUTS               |
| - Basin boundary coordinates       |
| - Dam physical dimensions & FRL    |
| - Canal alignment waypoints        |
| - Downstream environmental quotas  |
+------------------------------------+
                  |
                  v
       [geospatial setup script]
                  |
                  v
+------------------------------------+
|              OUTPUTS               |
| - data/geospatial/basins.geojson   |
| - data/geospatial/reservoirs.geojson
| - data/geospatial/rivers.geojson   |
| - data/geospatial/canals.geojson   |
| - data/geospatial/demands.geojson  |
| - data/geospatial/schema.sql       |
+------------------------------------+
```

---

## 5. Modeling Assumptions & Limitations

1. **Vector Approximation**: The river reaches and canal alignments are represented as clean vector polylines based on surveyed project reports from the National Water Development Agency (NWDA). High-resolution 30-meter DEM rasters are abstracted to these vectors to ensure rapid execution in web browsers and lightweight server environments.
2. **Lumped Catchments**: Runoff within sub-catchments is lumped into nodal inflows at the reservoir heads rather than modeled on an infinite continuous surface grid.
3. **Canal Loss Factor**: The link canal is assumed to have a concrete lining with a base conveyance loss rate of 5% over its 221 km length due to evaporation and minor seepage.

---

## 6. How to Generate and Verify

Run the spatial data builder:
```bash
python geospatial/build_spatial_data.py
```

Run the automated geospatial test:
```bash
pytest tests/test_geospatial.py -v
```
