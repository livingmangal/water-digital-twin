# Implementation Plan: AI-Driven Digital Twin & Optimization Framework for Inter-Basin Water Transfer (Ken-Betwa Prototype)

An end-to-end prototype of an **AI-Driven Digital Twin and Optimization Framework for Sustainable Inter-Basin Water Transfer in India**, using the **Ken-Betwa River Link (KBRP)** in the drought-prone Bundelkhand region as the foundational reference basin.

The prototype models the dynamic hydrological interactions between the donor basin (Ken River), the recipient basin (Betwa River), intermediate reservoirs (Daudhan, Rajghat, Matatila), downstream ecological reserves (Panna Tiger Reserve), and a 221-km inter-basin link canal. It integrates geospatial processing, physical mass-balance digital twin graph modeling, rainfall-runoff simulation, multi-objective Pareto optimization (NSGA-II), adaptive reinforcement learning control (PPO), and an interactive FastAPI + React/Leaflet dashboard.

---

## User Review Required

> [!IMPORTANT]
> **Reference Basin Configuration**: We use the Ken-Betwa Link Project (KBRP) as the real-world reference, utilizing realistic hydrological dimensions (Daudhan Dam ~2,853 MCM, Rajghat Dam ~2,170 MCM, Matatila ~1,132 MCM, Link Canal capacity ~72 m³/s, monsoon seasonality June-October). Synthetic and IMD-calibrated meteorological distributions will drive the prototype to ensure reproducible end-to-end execution without requiring external credentials.
>
> **Python 3.13 Compatibility**: All core dependencies (`geopandas`, `shapely`, `pymoo`, `gymnasium`, `stable-baselines3`, `fastapi`, `uvicorn`, `networkx`, `torch`) have been validated for installation and execution in the host Python 3.13 environment.

---

## Proposed System Architecture & Workflow

```mermaid
graph TD
    subgraph Phase 1: Geospatial Setup
        G1[HydroSHEDS & Spatial Data] --> G2[Ken-Betwa Catchment Geometries]
        G2 --> G3[GeoJSON / GeoPackage & PostGIS Schema]
    end

    subgraph Phase 2: Digital Twin Core
        G3 --> T1[NetworkX Node-Link Graph Model]
        T1 --> T2[Nodes: Reservoirs, Junctions, Demands, E-flow Gauges]
        T1 --> T3[Edges: River Reaches & Transfer Canal with Seepage/Lag]
        T2 & T3 --> T4[Mass-Balance Conservation Engine]
    end

    subgraph Phase 3: Hydrological Simulation
        H1[Monsoon Climate Series: Normal, Drought, Flood] --> H2[Soil Moisture / SCS-CN Runoff Model]
        H2 --> H3[Catchment Inflow & PET Series]
        H3 --> T4
    end

    subgraph Phase 4: Multi-Objective Optimization
        T4 --> O1[pymoo NSGA-II Problem Formulation]
        O1 --> O2[Objectives: Min Drought Deficit, Min Flood Risk, Min Energy, Max E-flow]
        O2 --> O3[Pareto Front & Optimal Transfer Schedules]
    end

    subgraph Phase 5: Adaptive Reinforcement Learning
        T4 --> R1[Custom Gymnasium Environment: InterBasinWaterEnv]
        R1 --> R2[State: Storages, Forecast, Inflows, Demands]
        R2 --> R3[PPO Agent: Adaptive Reservoir & Canal Dispatch]
        R3 --> R4[Benchmark: Baseline vs Rule Curve vs NSGA-II vs PPO]
    end

    subgraph Phase 6: Visualization Dashboard
        T4 & O3 & R4 --> B1[FastAPI Backend REST API]
        B1 --> F1[React + Leaflet Interactive Dashboard]
        F1 --> F2[Animated Flow Network, Hydrographs, Sliders, Pareto Visualizer]
    end
```

---

## Proposed Changes & Deliverables

All files will be created in `water-digital-twin/` under the workspace directory `c:\Users\hiima\Desktop\EPICS`.

### Documentation & Progress Tracking
- [NEW] `water-digital-twin/PROGRESS.md`: Running milestone log tracking date, phase, implemented components, assumptions (synthetic vs real), validation status, and limitations.
- [NEW] `water-digital-twin/docs/00_overview.md`: Comprehensive system architecture, theoretical foundations, data flow, and cross-phase interactions written in clear, non-jargon language.
- [NEW] `water-digital-twin/docs/01_geospatial_setup.md`: Geospatial coordinate systems, basin delineation, asset attributes, schema definitions, and assumptions.
- [NEW] `water-digital-twin/docs/02_digital_twin_core.md`: Graph node-link structure, state vector equations, water balance formulation, routing mechanics.
- [NEW] `water-digital-twin/docs/03_hydrological_simulation.md`: Rainfall-runoff model formulation (SCS-CN + 2-layer soil moisture), climate scenarios, evapotranspiration.
- [NEW] `water-digital-twin/docs/04_optimization_engine.md`: NSGA-II mathematical formulation, decision variable vector, objectives, constraints, and Pareto interpretation.
- [NEW] `water-digital-twin/docs/05_rl_agent.md`: Gymnasium environment observation/action spaces, reward shaping mechanics, PPO training procedure, policy comparison.
- [NEW] `water-digital-twin/docs/06_dashboard.md`: FastAPI endpoint specifications, React/Leaflet UI architecture, interaction guide.

---

### Phase 1: Geospatial Setup
- [NEW] `water-digital-twin/data/geospatial/`: Directory holding generated GeoJSON files for:
  - `basins.geojson`: Ken and Betwa sub-basin catchment polygons (WGS84 EPSG:4326).
  - `rivers.geojson`: Upper/Middle/Lower reaches for Ken and Betwa rivers with channel attributes.
  - `reservoirs.geojson`: Daudhan Dam (Ken), Rajghat Dam, Matatila Dam, Parichha (Betwa) with capacity metadata.
  - `canals.geojson`: Ken-Betwa link canal polyline connecting Daudhan to the Betwa drainage network.
  - `demands.geojson`: Bundelkhand irrigation and municipal demand clusters (Jhansi, Banda, Mahoba, Tikamgarh).
  - `schema.sql`: Relational PostGIS/SpatiaLite DDL defining tables, spatial indexes, and foreign keys.
- [NEW] `water-digital-twin/geospatial/build_spatial_data.py`: Script using GeoPandas and Shapely to generate, validate, and export the calibrated geospatial layers.

---

### Phase 2: Digital Twin Core
- [NEW] `water-digital-twin/simulation/twin_graph.py`:
  - `WaterTwinGraph`: NetworkX-based directed multigraph representing the entire hydraulic network.
  - Node classes: `ReservoirNode`, `JunctionNode`, `DemandNode`, `EFlowGaugeNode`.
  - Edge classes: `RiverReachEdge`, `CanalEdge` (with conveyance efficiency $\eta_{canal}$, transit delay, seepage loss $\alpha$).
  - Water balance conservation solver:
    $$S_i(t) = S_i(t-1) + I_i(t) + \sum Q_{in}(t) - \sum Q_{out}(t) - E_i(t) - W_i(t) - Spill_i(t)$$
  - Stepper engine with state snapshotting, drought deficit accounting, and flood hazard detection.

---

### Phase 3: Hydrological Simulation
- [NEW] `water-digital-twin/simulation/hydrology.py`:
  - `HydrologicalSimulator`: Daily/monthly soil moisture water balance model standing in for SWAT/HEC-HMS.
  - Indian Monsoon climate generator: Calibrated rainfall distributions reflecting Southwest Monsoon (June to October, ~85% precipitation) vs dry rabi season (Nov to May), with stochastic wet-spells, dry-spells, and cyclonic rainfall shocks.
  - Runoff calculation via modified SCS-CN with antecedent moisture conditions (AMC I, II, III).
  - Temperature & Hargreaves/Penman PET model for Central Indian summer heatwaves.
  - Scenario generator:
    1. Baseline Normal Monsoon (~950 mm/yr)
    2. Bundelkhand Drought Scenario (~550 mm/yr, representing 2002/2015 historical drought)
    3. Extreme Flood Shock (~1,450 mm/yr with cloudburst events)

---

### Phase 4: Multi-Objective Optimization Engine
- [NEW] `water-digital-twin/optimization/nsga2_optimizer.py`:
  - `InterBasinTransferProblem` subclassing `pymoo.core.problem.ElementwiseProblem`.
  - Decision variables: Monthly transfer schedule vector $X = [x_1, \dots, x_{12}]$ ($x_m \in [0, 1]$ fraction of canal capacity) and reservoir release threshold policies.
  - Objectives:
    - Min $f_1$: Recipient Basin Drought Deficit $\sum (Demand - Supply)^2$
    - Min $f_2$: Donor Basin Flood Spill $\sum Spill_{Ken}^2 + \sum \max(0, S_{Daudhan} - S_{flood\_pool})^2$
    - Min $f_3$: Pumping Energy & Operating Cost $\sum \left( \frac{\rho g Q_{trans} H}{\eta_{pump}} C_{kwh} + c_{maint} Q_{trans} \right)$
    - Min $f_4$: Ecological Flow Deficit at Panna Sanctuary $\sum \max(0, Q_{eflow\_min} - Q_{ken\_downstream})^2$
  - Runs NSGA-II with simulated binary crossover (SBX) and polynomial mutation; extracts non-dominated Pareto set and Knee-point compromised solution.

---

### Phase 5: Reinforcement Learning Agent
- [NEW] `water-digital-twin/rl_agent/water_env.py`:
  - Custom `gymnasium.Env` (`InterBasinWaterEnv`).
  - Observation space (Box): Current storage levels (normalized), time of year ($\sin/\cos$ month), 7-day precipitation forecast, recent upstream inflow, recipient soil moisture deficit, municipal/irrigation demand.
  - Action space (Box): Continuous control of canal diversion rate $u_{canal} \in [0, 1]$ and reservoir release rate $u_{release} \in [0, 1]$.
  - Reward function: Penalizes deficit, penalizes flood spill, penalizes e-flow violations, penalizes excessive pumping, rewards steady supply.
- [NEW] `water-digital-twin/rl_agent/train_ppo.py`:
  - PPO training pipeline (using `stable-baselines3`).
  - Checkpoints trained policy and generates evaluation benchmarks comparing:
    - Status Quo (No Transfer)
    - Static Rule Curve (Standard Operating Policy)
    - NSGA-II Static Schedule
    - PPO Adaptive Agent (responding dynamically to simulated forecast shocks)

---

### Phase 6: Visualization Dashboard
- [NEW] `water-digital-twin/dashboard/backend/main.py`:
  - FastAPI server with CORS, async endpoints:
    - `GET /api/geospatial/layers`: Returns basin boundaries, river reaches, reservoirs, canal, and demand nodes as GeoJSON.
    - `GET /api/simulation/run`: Runs digital twin simulation with scenario parameters (`scenario`, `policy`, `rainfall_scale`) and returns hydrographs.
    - `GET /api/optimization/pareto`: Returns Pareto front points and objective trade-offs.
    - `POST /api/rl/dispatch`: Runs the trained PPO agent against incoming climate forecast.
    - `GET /api/system/metrics`: Key system KPIs (deficit reduction %, flood peak reduction %, total water transferred MCM).
- [NEW] `water-digital-twin/dashboard/frontend/`:
  - Responsive Web UI with Leaflet map visualization:
    - Animated flow vectors along Ken, Betwa, and Link Canal.
    - Dynamic reservoir status gauges (Daudhan, Rajghat, Matatila) with live fill levels and flood thresholds.
    - Interactive policy switcher (No Transfer vs Rule Curve vs NSGA-II vs RL).
    - Scenario sliders (Rainfall Anomaly -50% to +50%, Canal Capacity override).
    - Real-time Chart.js / SVG hydrographs showing storage time series, e-flow compliance, and drought mitigation.

---

### Automated Tests
- [NEW] `water-digital-twin/tests/test_geospatial.py`: Validate GeoJSON topological validity, CRS (EPSG:4326), schema columns, and boundary containment.
- [NEW] `water-digital-twin/tests/test_twin_graph.py`: Validate conservation of mass across all nodes ($\Delta S = In - Out$), canal connectivity, and capacity constraints.
- [NEW] `water-digital-twin/tests/test_hydrology.py`: Validate runoff response to precipitation, seasonal monsoon peak detection, and evapotranspiration calculations.
- [NEW] `water-digital-twin/tests/test_optimization.py`: Validate NSGA-II evaluation, Pareto dominance, objective calculations, and constraint compliance.
- [NEW] `water-digital-twin/tests/test_rl_agent.py`: Validate Gymnasium environment compliance, step dynamics, reward bounds, and PPO model prediction.
- [NEW] `water-digital-twin/tests/test_api.py`: FastAPI endpoint integration tests via `httpx`/`TestClient`.

---

## Verification Plan

### Automated Tests
Run the complete test suite with `pytest`:
```bash
pytest water-digital-twin/tests/ -v
```
All tests must pass with 100% success rate across geospatial, graph water balance, simulation, optimization, RL, and API endpoints.

### Manual Verification
1. **End-to-End Simulation Run**: Execute the pipeline script to verify that rainfall series flows through the digital twin graph, computes water balances, and logs performance metrics.
2. **Optimization Validation**: Run NSGA-II for 25+ generations and plot/verify that the Pareto front exhibits the expected trade-off between pumping cost and drought deficit reduction.
3. **RL Policy Evaluation**: Run 12-month simulation under drought conditions comparing the trained PPO agent against static rule curves to ensure lower peak deficits without violating Panna e-flows.
4. **Dashboard Verification**:
   - Launch FastAPI backend on `http://127.0.0.1:8000`.
   - Access the dashboard in the browser to confirm interactive Leaflet map layers, animated water transfer, dynamic hydrographs, and slider responsiveness.
