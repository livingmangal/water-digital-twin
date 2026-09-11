# 00: Overview — AI-Driven Digital Twin & Optimization Framework for Inter-Basin Water Transfer

Welcome to the **AI-Driven Digital Twin and Optimization Framework for Sustainable Inter-Basin Water Transfer in India**. This document explains the high-level purpose of the system, how the individual modules connect, the science and logic behind the design, and how to get started.

---

## 1. What Problem Does This System Solve?

In many parts of India, rainfall is heavily concentrated in just three to four months of the Southwest Monsoon (June to September). As a result:
- Some river basins experience **excessive flooding and overflow**, spilling millions of cubic meters of water unused into the sea.
- Neighboring river basins suffer from **severe drought, dry borewells, and crop failure** during the non-monsoon winter (*Rabi*) and summer (*Zaid*) seasons.

The Government of India's National Perspective Plan proposes **Inter-Basin Water Transfers (IBWT)**—linking surplus rivers to deficit rivers via link canals and reservoirs. A premier flagship project is the **Ken-Betwa River Link Project (KBRP)** in the drought-prone Bundelkhand region spanning Madhya Pradesh and Uttar Pradesh.

However, inter-basin transfers are complex to manage:
1. **Ecological Protection**: How do we ensure downstream river ecosystems (such as the Panna Tiger Reserve on the Ken River) receive sufficient environmental flows (*e-flows*)?
2. **Flood Protection**: How do we prevent upstream reservoirs from overfilling and causing catastrophic flash floods?
3. **Drought Relief**: How much water can safely be diverted through the canal to relieve water distress in the recipient basin without starving the donor basin?
4. **Energy and Operating Costs**: Canals require pumping over ridges and continuous maintenance. How do we minimize energy consumption?

This project provides a **Digital Twin and AI Framework** to simulate, optimize, and adaptively control inter-basin water transfers using modern computational tools.

---

## 2. System Architecture

The project is structured into six logical phases that feed directly into one another:

```mermaid
flowchart TD
    subgraph P1["Phase 1: Geospatial Setup"]
        G1[River Catchments & Reaches]
        G2[Reservoirs & Link Canals]
        G3[Agricultural & Urban Demand Zones]
        G1 & G2 & G3 --> Geo[Spatial Database / GeoJSON Layers]
    end

    subgraph P2["Phase 2: Digital Twin Core"]
        Geo --> Graph[NetworkX Hydraulic Graph Model]
        Graph --> Balance[Mass-Balance Conservation Solver]
    end

    subgraph P3["Phase 3: Hydrological Simulation"]
        Rain[Monsoon Rainfall & Climate Scenarios] --> Runoff[Soil Moisture / SCS-CN Runoff Model]
        Runoff --> Inflows[Catchment Inflows & Evaporation]
        Inflows --> Balance
    end

    subgraph P4["Phase 4: Multi-Objective Optimization"]
        Balance --> Opt[NSGA-II Genetic Algorithm]
        Opt --> Pareto[Pareto Trade-Off Front & Static Rule Curves]
    end

    subgraph P5["Phase 5: Adaptive Reinforcement Learning"]
        Balance --> GymEnv[Custom Gymnasium Environment]
        GymEnv --> PPO[PPO Reinforcement Learning Agent]
        PPO --> AdaptivePolicy[Dynamic Reservoir & Canal Dispatch]
    end

    subgraph P6["Phase 6: Visualization Dashboard"]
        Geo & Balance & Pareto & AdaptivePolicy --> API[FastAPI Backend REST API]
        API --> UI[Interactive Leaflet & Chart Dashboard]
    end
```

---

## 3. How the Phases Connect

| Phase | Module Name | Primary Role | What It Consumes (Inputs) | What It Produces (Outputs) |
|---|---|---|---|---|
| **01** | `geospatial` | Physical layout & GIS representation | Coordinates, catchment outlines, dam specs, canal path | GeoJSON layers, PostGIS database schema |
| **02** | `twin_graph` | Mathematical topology of the water network | GeoJSON assets, connectivity rules, storage curves | Directed graph model, mass balance solver |
| **03** | `simulation` | Weather and water generation | Rainfall series, temperature, soil parameters | Daily/monthly river inflows and evaporation losses |
| **04** | `optimization` | Long-term planning & policy balance | Simulation engine, operational constraints | Pareto front balancing drought, flood, cost, & ecology |
| **05** | `rl_agent` | Real-time adaptive decision making | Digital twin state, 7-day weather forecasts | Trained PPO agent for live canal & spillway operations |
| **06** | `dashboard` | Visual control room for operators | All previous modules' outputs via REST API | Interactive map, live animated flows, risk gauges |

---

## 4. Key Terminology (Plain English)

- **Donor Basin (Ken River)**: The river basin that has surplus water during normal monsoon months.
- **Recipient Basin (Betwa River)**: The water-stressed basin with high irrigation and drinking water deficits.
- **Link Canal**: The artificial 221-kilometer waterway connecting Daudhan Dam on the Ken River to the Betwa river network.
- **Digital Twin**: A computer simulation that mirrors the real-world water network in real time, calculating exactly where every drop of water flows.
- **Environmental Flow (E-Flow)**: The minimum water volume kept flowing down the original riverbed to sustain fish, wildlife, and riverside forests (crucial for Panna National Park).
- **Rule Curve**: A target water storage level for each month of the year that reservoir managers traditionally try to maintain.
- **Pareto Frontier**: A curve showing the best possible compromises between competing goals (e.g., maximum drought relief with minimum pumping cost).

---

## 5. Repository Layout

```text
water-digital-twin/
├── PROGRESS.md               # Continuous progress log and milestone tracker
├── docs/                     # Plain-language documentation for each phase
│   ├── 00_overview.md
│   ├── 01_geospatial_setup.md
│   ├── 02_digital_twin_core.md
│   ├── 03_hydrological_simulation.md
│   ├── 04_optimization_engine.md
│   ├── 05_rl_agent.md
│   └── 06_dashboard.md
├── data/                     # GIS files, synthetic rainfall, calibration datasets
│   ├── geospatial/
│   └── climate/
├── simulation/               # Digital twin graph and hydrological runoff models
├── optimization/             # NSGA-II multi-objective genetic algorithm
├── rl_agent/                 # Custom Gymnasium environment & PPO agent
├── dashboard/                # FastAPI backend & interactive frontend
└── tests/                    # Automated unit and integration test suite
```

---

## 6. How to Run and Verify

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run automated test suite
pytest tests/ -v

# 3. Launch interactive visualization dashboard
uvicorn dashboard.backend.main:app --reload --port 8000
```
