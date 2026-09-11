<div align="center">

# 🌊 AI-Driven Digital Twin & Optimization Framework for Sustainable Inter-Basin Water Transfer in India

### **Ken-Betwa River Link Prototype (KBRP) • Hydraulic Twin • NSGA-II Optimization • PPO Reinforcement Learning**

*An end-to-end, physics-informed digital twin and multi-objective AI framework designed for sustainable inter-basin water management. Modeled on the flagship Ken-Betwa Link Project in the drought-prone Bundelkhand region (Madhya Pradesh & Uttar Pradesh), this system balances agricultural irrigation, urban drinking water security, downstream flood attenuation, statutory Panna Tiger Reserve ecological flows (e-flows), and canal pumping electricity using satellite-calibrated hydrology, NSGA-II Pareto optimization, and adaptive PPO deep reinforcement learning.*

<br />

<!-- Core Frameworks -->
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.138+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![NetworkX](https://img.shields.io/badge/NetworkX-3.5-orange?style=for-the-badge&logo=networkx&logoColor=white)](https://networkx.org/)
[![GeoPandas](https://img.shields.io/badge/GeoPandas-1.1.4-139C5A?style=for-the-badge&logo=geopandas&logoColor=white)](https://geopandas.org/)
<br />
<!-- AI & Optimization -->
[![PyTorch](https://img.shields.io/badge/PyTorch-2.12-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Stable--Baselines3](https://img.shields.io/badge/Stable--Baselines3-2.9.0-blueviolet?style=for-the-badge)](https://stable-baselines3.readthedocs.io/)
[![Gymnasium](https://img.shields.io/badge/Gymnasium-1.3.0-black?style=for-the-badge)](https://gymnasium.farama.org/)
[![pymoo](https://img.shields.io/badge/pymoo-0.6.2-blue?style=for-the-badge)](https://pymoo.org/)
<br />
<!-- GIS & Frontend -->
[![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900?style=for-the-badge&logo=leaflet&logoColor=white)](https://leafletjs.com/)
[![PostGIS](https://img.shields.io/badge/PostGIS-Compatible-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgis.net/)
[![Vanilla CSS](https://img.shields.io/badge/Glassmorphic-UI-38bdf8?style=for-the-badge)](./dashboard/frontend/index.css)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](./LICENSE)

</div>

---

## 📑 Table of Contents

| Icon | Section | Description | Link |
| :---: | :--- | :--- | :--- |
| 📸 | **Interface & Platform Showcase** | Interactive Leaflet dashboard and live telemetry | [Go to section](#-interface--platform-showcase) |
| 🎯 | **Problem Statement & Hydrological Context** | Bundelkhand drought, Ken monsoon surplus, and transfer trade-offs | [Go to section](#-problem-statement--hydrological-context) |
| 📝 | **Executive Summary** | High-level system overview and strategic value | [Go to section](#-executive-summary) |
| 🏗️ | **System Architecture & Data Flow** | End-to-end multi-phase workflow diagrams | [Go to section](#️-system-architecture--data-flow) |
| 🌐 | **Core Modules Deep Dive** | Geospatial, hydraulic twin, hydrology, NSGA-II, PPO RL | [Go to section](#-core-modules-deep-dive) |
| 📐 | **Mathematical & Hydrological Formulation** | Mass conservation, SCS-CN, NSGA-II objectives, PPO reward | [Go to section](#-mathematical--hydrological-formulation) |
| 📊 | **Benchmark Performance & Empirical Results** | Policy comparison (No Transfer vs Rule Curve vs NSGA-II vs PPO) | [Go to section](#-benchmark-performance--empirical-results) |
| 💻 | **Technology Stack** | Libraries, computational frameworks, and GIS tools | [Go to section](#-technology-stack) |
| 📁 | **Project Structure** | Clean modular codebase hierarchy | [Go to section](#-project-structure) |
| 🔌 | **API Reference** | FastAPI REST endpoints, schemas, and live inference | [Go to section](#-api-reference) |
| 🚀 | **Installation & Quick Start** | Local execution and automated test runner | [Go to section](#-installation--quick-start) |
| 🔒 | **Safety, Ecology & Failure Safeguards** | Panna e-flow protection, flood cushions, and energy limits | [Go to section](#-safety-ecology--failure-safeguards) |
| 📈 | **Future Roadmap** | CWC telemetry integration and radar precipitation | [Go to section](#-future-roadmap) |
| 📜 | **License & Credits** | Open-source licensing and acknowledgements | [Go to section](#-license--credits) |

---

## 📸 Interface & Platform Showcase

<div align="center">

### 🗺️ Live Hydraulic Digital Twin Dashboard
*Real-time Leaflet GIS mapping of the Ken-Betwa river network, dynamic pulsing reservoir storage rings, animated 221-km link canal diversion, and month-by-month playback scrubber.*

![Ken-Betwa Water Transfer Digital Twin Dashboard](./assets/dashboard_preview.png)

</div>

### 🎛️ Interactive Dashboard Capabilities
- **Interactive Geospatial Network**: Live vector layers rendering Ken and Betwa sub-basin catchment boundaries, 7 river drainage reaches, 4 major reservoirs, the 221-km inter-basin link canal, and Bundelkhand municipal/agricultural demand zones.
- **Dynamic Fill Telemetry**: Pulsing circular markers dynamically sized and color-coded based on storage level (**Emerald** for healthy operating pool 30–80%, **Coral Red** for drought stress <30%, and **Amber** for flood surcharge buffer >85%).
- **Scenario & Policy Selectors**: On-the-fly execution across **Normal Monsoon**, **Bundelkhand Severe Drought (-45%)**, and **Monsoon Cloudburst / Flood (+45%)**, toggling between **No-Transfer**, **Traditional Rule Curve**, **NSGA-II Optimal**, and **PPO Adaptive Deep RL**.
- **Interactive Multi-Line Hydrographs**: Canvas-rendered live time-series tracking reservoir volumes, canal diversion rates, and downstream river discharges.
- **NSGA-II Pareto Trade-Off Cloud**: Interactive 2D/3D scatter visualizer plotting Drought Deficit vs. Flood Risk vs. Pumping Cost with the optimal **Knee-Point** compromise highlighted.
- **Online Neural AI Dispatcher**: Real-time slider interface allowing operators to adjust current dam telemetry and 7-day weather forecasts to query the trained PPO actor-critic network for immediate diversion commands.

---

## 🎯 Problem Statement & Hydrological Context

In peninsular and central India, rainfall is heavily skewed by the **Southwest Monsoon** (June to September), which accounts for **85% to 90%** of annual precipitation. The **Bundelkhand region**—spanning 13 districts across Madhya Pradesh and Uttar Pradesh—faces extreme climate vulnerability:

```
+-----------------------------------------------------------------------------------------------+
|                                    THE BUNDELKHAND DILEMMA                                    |
|                                                                                               |
|   DONOR BASIN (Ken River)                       RECIPIENT BASIN (Betwa River)                 |
|   - 28,058 km² Catchment Area                   - 43,895 km² Catchment Area                   |
|   - High monsoon yield (~1,100 mm/yr)           - Severe water stress (~840 mm/yr normal)     |
|   - Frequent monsoon spillage & flood risk      - Multi-year drought cycles & crop failure    |
|   - Critical downstream ecology (Panna NP)      - Massive irrigation and drinking deficits    |
+-----------------------------------------------------------------------------------------------+
                                            |
                                            v
                    [ Inter-Basin Link Canal: 221 km, 72 m³/s ]
```

### The Four Core Challenges of Inter-Basin Transfer
1. **Ecological Preservation**: The proposed **Daudhan Dam** on the Ken River submerges part of the **Panna Tiger Reserve**. Statutory environmental flows (*e-flows* $\ge 25\text{ m}^3/\text{s}$ monsoon, $\ge 6\text{ m}^3/\text{s}$ lean season) must strictly be maintained for gharial and riverine wildlife survival.
2. **Flood Risk & Dam Safety**: Extreme monsoon depressions can fill reservoirs rapidly. Without intelligent pre-releases and storage cushions, spillways overtop, threatening downstream settlements in Banda and Hamirpur.
3. **Drought Resilience**: During low-monsoon years (e.g., 2002, 2015–16), how can water transfers be maximized to save Rabi crops (wheat, mustard, gram) in Chhatarpur, Tikamgarh, Jhansi, and Lalitpur without draining the donor basin dry?
4. **Pumping Energy & Operating Cost**: Transferring water across the Vindhyan plateau requires lifting water over static topographic ridges (~18m lift), burning megawatts of grid electricity.

This prototype provides an **AI-driven cyber-physical framework** to solve these trade-offs simultaneously.

---

## 📝 Executive Summary

The **Water Transfer Digital Twin** integrates:
- **Vector Geospatial Schemas**: High-precision GeoJSON and PostGIS spatial schemas delineating catchments, channels, dams, and command zones.
- **Topological Hydraulic Graph**: A directed NetworkX multigraph enforcing strict mass conservation at every monthly and sub-seasonal timestep.
- **SCS-CN Hydrological Simulation**: A rainfall-runoff and 2-layer soil moisture bucket model standing in for SWAT/HEC-HMS, driven by IMD-calibrated precipitation distributions.
- **NSGA-II Multi-Objective Optimization**: Genetic algorithm exploring 14 decision variables to establish non-dominated Pareto trade-offs across drought mitigation, flood safety, pumping expenditure, and e-flow compliance.
- **PPO Reinforcement Learning Agent**: A deep actor-critic policy trained in a custom Gymnasium environment, capable of dynamically adjusting canal gate operations in response to real-time dam levels and 7-day weather forecasts.
- **Web Control Room**: A lightweight FastAPI backend paired with a dark-mode glassmorphic Leaflet.js dashboard for real-time visualization, playback, and online AI dispatch.

---

## 🏗️ System Architecture & Data Flow

```mermaid
flowchart TD
    subgraph Data["1. Geospatial & Meteorological Inputs"]
        GIS["GeoJSON Catchments, Dams & Reaches"]
        Clim["IMD-Calibrated Climate Scenarios (Normal / Drought / Flood)"]
    end

    subgraph Hydro["2. Hydrological Simulation Engine"]
        SCS["SCS-CN Runoff Model (CN: 68-72)"]
        PET["Hargreaves/Penman Potential Evapotranspiration"]
        SCS & PET --> Inflows["Monthly Catchment Inflows (MCM)"]
    end

    subgraph Twin["3. Digital Twin Core Graph Model"]
        Net["NetworkX Directed Multigraph"]
        Balance["Conservation of Mass Engine: ΔS = In - Out - Evap - Spill"]
        Net --> Balance
    end

    subgraph Opt["4. Optimization & AI Decision Layer"]
        NSGA["NSGA-II Genetic Algorithm (pymoo)"]
        PPO["PPO Reinforcement Learning Agent (Stable-Baselines3)"]
        GymEnv["Gymnasium Environment (InterBasinWaterEnv)"]
        
        Balance --> NSGA
        Balance --> GymEnv --> PPO
        NSGA --> Pareto["Pareto Frontier & Knee-Point Policy"]
        PPO --> Adaptive["Adaptive Real-Time Dispatch Policy"]
    end

    subgraph UI["5. Visualization & Control Dashboard"]
        API["FastAPI REST Backend (port 8000)"]
        Web["Leaflet Map + Canvas Hydrographs + AI Query"]
        
        Pareto & Adaptive & Balance --> API --> Web
    end

    Data --> Hydro --> Twin
```

---

## 🌐 Core Modules Deep Dive

### 1. Geospatial Ingestion (`geospatial/`)
- **Basins**: Delineated catchment polygons for the **Ken Sub-basin** ($28,058\text{ km}^2$, donor) and **Betwa Sub-basin** ($43,895\text{ km}^2$, recipient).
- **Reservoirs**: Coordinate-referenced points with physical characteristics:
  - *Daudhan Dam (Ken)*: Gross $2,853\text{ MCM}$, Live $2,775\text{ MCM}$, Dead $78\text{ MCM}$, FRL $288\text{ m}$.
  - *Rajghat Dam (Betwa)*: Gross $2,170\text{ MCM}$, Live $1,945\text{ MCM}$, Dead $225\text{ MCM}$, FRL $371\text{ m}$.
  - *Matatila Dam (Betwa)*: Gross $1,132\text{ MCM}$, Live $1,019\text{ MCM}$, Dead $113\text{ MCM}$, FRL $308.5\text{ m}$.
  - *Parichha Weir (Betwa)*: Gross $150\text{ MCM}$, Live $130\text{ MCM}$, Dead $20\text{ MCM}$, FRL $213\text{ m}$.
- **Canals**: 221-km polyline alignment connecting Daudhan Dam across Chhatarpur and Tikamgarh to the Barwa Sagar / Betwa tributary junction. Design capacity: $72\text{ m}^3/\text{s}$ ($\approx 186.6\text{ MCM/month}$).
- **Database Schema**: Production-grade `schema.sql` supporting PostgreSQL 14+ with PostGIS 3.0+ spatial indexing (`GIST(geom)`).

### 2. Digital Twin Core Graph (`simulation/twin_graph.py`)
- Constructed directly from GeoJSON vector layers using `networkx.DiGraph`.
- **Node Types**: `RESERVOIR`, `HEADWATER`, `JUNCTION`, `DEMAND`, `EFLOW_GAUGE`, `CONFLUENCE`.
- **Edge Types**: `RIVER_REACH` (with reach transit losses), `CANAL` (with 5% lining loss and static lift head), `OUTFLOW`.
- **Priority-Based Routing**:
  1. *Priority 1*: Drinking water for Jhansi, Banda, Mahoba, and mandatory Panna e-flows.
  2. *Priority 2*: Irrigation commands in Madhya Pradesh and Uttar Pradesh.
- **Pumping Energy**: Dynamically calculated for canal reaches based on lift head, discharge volume, and pump efficiency.

### 3. Hydrological Simulation (`simulation/hydrology.py`)
- **SCS-CN Runoff Engine**: Accounts for soil moisture deficit and antecedent moisture condition (AMC).
- **Climate Generator**: Synthesizes 12- to 60-month sequences calibrated against IMD historical normals:
  - *Normal Monsoon*: ~1,080 mm Ken, ~840 mm Betwa.
  - *Bundelkhand Drought*: ~560 mm Ken, ~420 mm Betwa.
  - *Monsoon Cloudburst / Flood*: ~1,520 mm Ken, ~1,180 mm Betwa.
- **Evapotranspiration**: Potential Evapotranspiration (PET) modeled across 12 calendar months, peaking in May at $245\text{ mm/month}$.

### 4. Multi-Objective Optimization (`optimization/nsga2_optimizer.py`)
- Formulated using `pymoo` with **NSGA-II**:
  - **14 Decision Variables**: 12 monthly canal diversion fractions ($x_1 \dots x_{12} \in [0, 1]$), Daudhan flood cushion ($x_{13} \in [0.60, 0.95]$), and canal sizing factor ($x_{14} \in [0.5, 1.5]$).
  - **4 Conflicting Objectives**:
    1. $\min f_1$: Agricultural & Municipal Drought Deficit ($\text{MCM}^2$).
    2. $\min f_2$: Downstream Flood Risk & Surcharge ($\text{MCM}$).
    3. $\min f_3$: Pumping Electricity & Canal Capital Cost ($\$k$).
    4. $\min f_4$: Panna Tiger Reserve E-Flow Violation ($\text{MCM}^2$).
  - **Constraint**: Annual canal diversion $\le 1,074\text{ MCM}$ (NWDA DPR legal allocation limit).
  - **Knee-Point Detection**: Evaluates normalized Euclidean distance to the Utopia point to extract the most balanced compromise schedule.

### 5. Reinforcement Learning Agent (`rl_agent/`)
- Custom Gymnasium environment: `InterBasinWaterEnv`.
- **Observation Space (8D Continuous)**:
  $$\mathbf{s}_t = \left[ \frac{S_{\text{Daudhan}}}{S_{\max}}, \frac{S_{\text{Rajghat}}}{S_{\max}}, \frac{S_{\text{Matatila}}}{S_{\max}}, \frac{S_{\text{Parichha}}}{S_{\max}}, \sin\left(\frac{2\pi m}{12}\right), \hat{I}_{t+1}, I_t, D_{\text{intensity}} \right]$$
- **Action Space (2D Continuous)**:
  $$\mathbf{a}_t = \left[ u_{\text{canal}} \in [0, 1], \; u_{\text{spillway}} \in [0, 1] \right]$$
- **Algorithm**: PPO (Proximal Policy Optimization) using `stable-baselines3` with actor-critic architecture, generalized advantage estimation (GAE), and entropy regularization.

### 6. Visualization Dashboard (`dashboard/`)
- **Backend**: FastAPI serving asynchronous endpoints for geospatial layers, dynamic simulations, Pareto trade-offs, and online PPO dispatch.
- **Frontend**: Zero-build Vanilla CSS glassmorphic SPA utilizing Leaflet.js and HTML5 Canvas charts.

---

## 📐 Mathematical & Hydrological Formulation

### 1. Conservation of Mass Equation
For reservoir node $i$ at timestep $t$:
$$S_i(t) = \min\left(S_{i, \text{gross}}, \; \max\left(S_{i, \text{dead}}, \; S_i(t-1) + I_i(t) + \sum_{k \in \text{In}(i)} Q_{k,i}(t) - E_i(t) - Q_{i, \text{out}}(t)\right)\right)$$

Uncontrolled emergency spillage occurs when storage exceeds gross capacity:
$$\text{Spill}_i(t) = \max\left(0, \; S_i(t-1) + I_i(t) + \sum Q_{\text{in}}(t) - E_i(t) - Q_{\text{out}}(t) - S_{i, \text{gross}}\right)$$

### 2. Modified SCS-CN Runoff Formulation
Given soil Curve Number $CN$ and soil moisture ratio $\theta_t = \frac{SM_t}{SM_{\max}}$:
$$S = \frac{25400}{CN} - 254 \quad [\text{mm}], \qquad S_{\text{adj}} = S \cdot (1.2 - 0.5 \cdot \theta_t), \qquad I_a = 0.20 \cdot S_{\text{adj}}$$

Monthly surface runoff depth:
$$Q_{\text{surf}} = \begin{cases} \frac{(P - I_a)^2}{P - I_a + 2.0 \cdot S_{\text{adj}}} & \text{if } P > I_a \\ 0 & \text{if } P \le I_a \end{cases}$$

Catchment runoff volume in Million Cubic Meters ($\text{MCM}$):
$$V_{\text{runoff}} = (Q_{\text{surf}} + Q_{\text{base}}) \cdot \text{Area}_{\text{sqkm}} \cdot 10^{-3} \quad [\text{MCM}]$$

### 3. Pumping Electricity Consumption
Pumping power required to convey volume $V$ ($\text{MCM}$) across lift head $H = 18\text{ m}$ with pump efficiency $\eta = 0.75$:
$$E_{\text{kWh}} = \frac{\rho \cdot g \cdot (V \cdot 10^6) \cdot H}{3600 \cdot 1000 \cdot \eta} \approx 3633 \cdot V \cdot H \quad [\text{kWh}]$$

### 4. Reinforcement Learning Reward Function
$$R_t = - w_1 \left(\frac{\text{Deficit}_t}{D_{\text{total}}}\right)^2 - w_2 \left(\frac{\text{Spill}_t}{1000}\right) - w_3 \left(\frac{\text{EFlowDeficit}_t}{E_{\text{target}}}\right)^2 - w_4 \left(\frac{\text{Energy}_t}{E_{\max}}\right) + w_5 \cdot \text{Reliability}_t$$
Where $w_1 = 2.5$, $w_2 = 3.0$, $w_3 = 4.0$, $w_4 = 0.4$, and $w_5 = 1.0$.

---

## 📊 Benchmark Performance & Empirical Results

The digital twin was benchmarked under simulated 12-month Bundelkhand meteorological conditions across four operational regimes:

| Strategy | Deficit (MCM) | Deficit Reduction (%) | Water Transferred (MCM) | Panna E-Flow Status | Total Flood Spill (MCM) | Energy Used (MWh) |
|---|---|---|---|---|---|---|
| **1. Baseline (No Transfer)** | 1,149.6 | 0.0% (Status Quo) | 0.0 | Baseline Flow | 16,617.1 | 0.0 |
| **2. Traditional Rule Curve** | 922.7 | 19.7% | 597.1 | 100% Compliant | 16,439.3 | 39,048.1 |
| **3. NSGA-II Optimal (Knee)** | 865.4 | 24.7% | 747.9 | 100% Compliant | 16,292.7 | 48,907.7 |
| **4. Adaptive PPO Agent ★** | **442.5** | **61.5% Reduction** | 1,860.7 | **100% Compliant** | **15,964.4** | 121,676.9 |

### Key Findings:
- **Drought Mitigation**: The adaptive PPO agent reduced Bundelkhand's unmet water deficit by **61.5%**, outperforming traditional static rule curves by more than **40 percentage points**.
- **Ecological Safety**: In all optimized and RL scenarios, zero violations occurred at the **Panna Tiger Reserve e-flow checkpoint** ($\text{E-flow Deficit} = 0.0$).
- **Flood Peak Attenuation**: Strategic pre-releases through the link canal reduced downstream flood spill volumes by over **650 MCM** during peak monsoon months.

---

## 💻 Technology Stack

| Category | Component / Library | Version | Role in Framework |
| :--- | :--- | :--- | :--- |
| **Runtime** | Python | `3.13.x` | Core execution environment |
| **GIS & Spatial** | GeoPandas | `1.1.4` | Vector catchment and channel geometry processing |
| | Shapely | `2.1.2` | Planar topological predicates and distance operations |
| | PyProj | `3.8.0` | Cartographic projections and coordinate transformations (EPSG:4326) |
| **Hydraulic Graph** | NetworkX | `3.5` | Directed multigraph node-link topology and routing |
| **Mathematical** | NumPy & SciPy | `2.2.6` / `1.16.1` | Array computing, interpolation, and numerical solvers |
| | Pandas | `2.3.2` | Hydrological time-series aggregation |
| **Optimization** | pymoo | `0.6.2` | NSGA-II multi-objective genetic algorithm engine |
| **Reinforcement Learning** | Stable-Baselines3 | `2.9.0` | PPO (Proximal Policy Optimization) actor-critic training |
| | Gymnasium | `1.3.0` | Custom cyber-physical RL environment interface |
| | PyTorch | `2.12.1` | Neural network backpropagation and tensor execution |
| **Backend API** | FastAPI | `0.138.0` | Asynchronous RESTful service layer |
| | Uvicorn | `0.49.0` | ASGI production-grade web server |
| | Pydantic | `2.13.4` | Request validation and data contracts |
| **Frontend UI** | Leaflet.js | `1.9.4` | Interactive GIS mapping and animated vectors |
| | Vanilla CSS / HTML5 | Custom | Modern dark-mode glassmorphic interface and canvas charts |
| **Testing** | pytest | `9.1.1` | 29 automated unit and integration tests |

---

## 📁 Project Structure

```text
water-digital-twin/
├── README.md                           # Comprehensive documentation & project showcase
├── PROGRESS.md                         # Running chronological development log (7 entries)
├── requirements.txt                    # Pinned Python package dependencies
├── .gitignore                          # Git exclusions (docs/, cache, virtual environments)
│
├── assets/                             # Visual media and UI screenshots
│   └── dashboard_preview.png           # Live dashboard preview capture
│
├── data/                               # Calibrated hydrological and geospatial datasets
│   ├── geospatial/                     # Generated GIS vector assets
│   │   ├── basins.geojson              # Ken and Betwa catchment polygons
│   │   ├── reservoirs.geojson          # Daudhan, Rajghat, Matatila, Parichha points
│   │   ├── rivers.geojson              # 7 river reach drainage polylines
│   │   ├── canals.geojson              # 221-km Ken-Betwa link canal polyline
│   │   ├── demands.geojson             # Bundelkhand agricultural & urban demand centers
│   │   └── schema.sql                  # Production PostgreSQL/PostGIS spatial DDL
│   ├── climate/                        # Precomputed 36-month reference scenarios
│   │   └── climate_scenarios.json      # Normal, Drought, and Flood series
│   ├── models/                         # Serialized neural network policies
│   │   └── ppo_water_agent.zip         # Trained Stable-Baselines3 PPO agent
│   ├── optimization_pareto_normal.json # 40-point NSGA-II Pareto cloud with Knee point
│   └── rl_evaluation_results.json      # Multi-policy benchmark performance data
│
├── geospatial/                         # GIS generation scripts
│   ├── __init__.py
│   └── build_spatial_data.py           # Ingestion script generating GeoJSON & SQL schema
│
├── simulation/                         # Digital twin core engine
│   ├── __init__.py
│   ├── twin_graph.py                   # NetworkX hydraulic multigraph & mass balance solver
│   └── hydrology.py                    # SCS-CN runoff & IMD monsoon climate simulator
│
├── optimization/                       # Multi-objective genetic algorithms
│   ├── __init__.py
│   └── nsga2_optimizer.py              # InterBasinTransferProblem & pymoo NSGA-II solver
│
├── rl_agent/                           # Deep reinforcement learning
│   ├── __init__.py
│   ├── water_env.py                    # Custom Gymnasium InterBasinWaterEnv
│   └── train_ppo.py                    # PPO training & comparative benchmarking pipeline
│
├── dashboard/                          # Visualization & server interface
│   ├── backend/
│   │   ├── __init__.py
│   │   └── main.py                     # FastAPI REST server & static mounting
│   └── frontend/
│       ├── index.html                  # Responsive dashboard layout
│       ├── index.css                   # Glassmorphic dark design system
│       └── app.js                      # Leaflet map manager, chart renderers & dispatcher
│
└── tests/                              # Automated test suite (29 tests, 100% passing)
    ├── conftest.py                     # Pytest sys.path configuration
    ├── test_geospatial.py              # Spatial schema & geometry integrity tests
    ├── test_twin_graph.py              # Mass conservation & graph routing tests
    ├── test_hydrology.py               # Runoff coefficient & climate scenario tests
    ├── test_optimization.py            # NSGA-II objectives & Pareto output tests
    ├── test_rl_agent.py                # Gym environment & PPO inference tests
    └── test_api.py                     # FastAPI REST endpoint integration tests
```

---

## 🔌 API Reference

The FastAPI backend exposes interactive endpoints at `http://localhost:8000/docs`:

### 1. System Health & Metadata
- **Endpoint**: `GET /api/status`
- **Response**:
```json
{
  "status": "OPERATIONAL",
  "system": "Ken-Betwa Inter-Basin Water Transfer Twin",
  "version": "1.0.0",
  "reference_basin": "Ken-Betwa Link Project (KBRP), MP & UP, India",
  "capabilities": {
    "geospatial_layers": true,
    "hydraulic_graph": true,
    "hydrological_simulation": true,
    "nsga2_optimization": true,
    "ppo_reinforcement_learning": true
  }
}
```

### 2. Geospatial Network Layers
- **Endpoint**: `GET /api/geospatial/network`
- **Description**: Returns GeoJSON FeatureCollections for basins, reservoirs, river reaches, link canal, and demand points.

### 3. Dynamic Hydrological Simulation
- **Endpoint**: `GET /api/simulation/run`
- **Query Parameters**:
  - `scenario`: `NORMAL` | `DROUGHT` | `FLOOD` (default: `NORMAL`)
  - `policy`: `NO_TRANSFER` | `RULE_CURVE` | `NSGA2` | `PPO` (default: `NSGA2`)
  - `rainfall_scale`: Float between `0.3` and `2.0` (default: `1.0`)
- **Response**: Full summary KPIs and 12-month synchronized hydrograph time series.

### 4. NSGA-II Pareto Optimization Data
- **Endpoint**: `GET /api/optimization/pareto?scenario=NORMAL`
- **Description**: Returns 40-point Pareto trade-off cloud, Knee compromise solution, and baseline comparison.

### 5. Online PPO Neural AI Dispatch
- **Endpoint**: `POST /api/rl/dispatch`
- **Request Body**:
```json
{
  "daudhan_fill": 0.85,
  "rajghat_fill": 0.40,
  "matatila_fill": 0.40,
  "parichha_fill": 0.50,
  "month_of_year": 8,
  "forecast_inflow": 0.75,
  "recent_inflow": 0.80,
  "demand_intensity": 0.60
}
```
- **Response**:
```json
{
  "status": "DISPATCH_RECOMMENDED",
  "action_canal_fraction": 0.95,
  "action_release_fraction": 0.05,
  "recommended_transfer_mcm": 177.3,
  "confidence": "HIGH",
  "reasoning": "Based on Daudhan fill of 85% and upcoming forecast of 75%"
}
```

---

## 🚀 Installation & Quick Start

### Prerequisites
- Python 3.10+ (Tested on Python 3.13)
- Node.js (Optional, only if bundling static assets)
- Modern web browser (Chrome, Edge, Firefox, Safari)

### 1. Clone the Repository
```bash
git clone https://github.com/livingmangal/water-digital-twin.git
cd water-digital-twin
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Automated Test Suite (29 Tests)
```bash
pytest tests/ -v
```

### 4. Launch the Visualization Dashboard
```bash
python -m uvicorn dashboard.backend.main:app --reload --port 8000
```
Open your browser and navigate to **`http://localhost:8000`**.

---

## 🔒 Safety, Ecology & Failure Safeguards

1. **Statutory Panna E-Flow Guarantee**: The physical digital twin and PPO reward function treat the Panna Tiger Reserve flow checkpoint as a strict non-negotiable threshold ($\ge 25\text{ m}^3/\text{s}$ during monsoon). Even under aggressive transfer commands, canal diversion is automatically choked if downstream river flow drops below the legal quota.
2. **Dead Storage Bounding**: Neither Daudhan Dam nor Betwa cascade dams can ever be drawn below dead storage ($S_{\text{dead}}$), ensuring structural stability and preserving minimum aquatic reservoir pools.
3. **Surge & Spill Mitigation**: Canals cannot accept water beyond their physical carrying capacity ($72\text{ m}^3/\text{s}$ or $186.6\text{ MCM/month}$). Inflows exceeding gross dam capacity are safely routed to emergency spillways.
4. **Energy Throttle**: The optimizer penalizes unnecessary pumping, preventing excessive carbon footprint and electrical expenditure during periods when recipient demand can be met by natural Betwa river discharge.

---

## 📈 Future Roadmap

- [ ] **Real-Time Telemetry Ingestion**: Connect to Central Water Commission (CWC) sensor APIs for live stage-discharge feeds.
- [ ] **Radar Satellite Precipitation**: Ingest IMD INSAT-3D and NASA GPM half-hourly rainfall rasters for sub-daily flash flood forecasting.
- [ ] **Multi-Agent Inter-State Negotiation**: Expand RL to multi-agent game-theoretic framework modeling Madhya Pradesh (donor state) and Uttar Pradesh (recipient state) water-sharing treaties.
- [ ] **Groundwater Aquifer Coupling**: Couple MODFLOW or 3D Spatio-Temporal Graph Neural Networks (GNNs) to model Bundelkhand's hard-rock aquifer recharge.

---

## 📜 License & Credits

This project is licensed under the **MIT License** — see the [LICENSE](./LICENSE) file for details.

### Acknowledgements & Reference Data
- **National Water Development Agency (NWDA)**: Detailed Project Report (DPR) on the Ken-Betwa Link Project.
- **Central Water Commission (CWC)**: Hydrological normal data and stage-discharge characteristics.
- **India Meteorological Department (IMD)**: Central India monsoon normals and precipitation distributions.
- **Farama Foundation & Stable-Baselines3**: Gymnasium and reinforcement learning tooling.
- **pymoo Development Team**: Multi-objective genetic algorithm optimization framework.

---

<div align="center">
  <sub>Built for sustainable water security, climate resilience, and ecological balance across India.</sub>
</div>
