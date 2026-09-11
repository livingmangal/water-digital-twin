# 06: Visualization Dashboard — FastAPI Backend & Leaflet Frontend

This document describes the **Visualization Dashboard and API Server** (`dashboard/`). It provides a visual, real-time control room for water resources engineers, policy makers, and operators to interact with the Ken-Betwa Digital Twin.

---

## 1. What This Module Does

Complex differential equations, Pareto sets, and neural networks are difficult to parse in raw terminal logs. 

The **Visualization Dashboard** bridges this gap:
1. **Interactive GIS Map (Leaflet)**: Renders the real-world geometry of the Ken River, Betwa River, reservoirs, and the 221-km link canal on a dark-mode geographical map.
2. **Dynamic Reservoir Fill Gauges**: Pulsing color-coded markers that dynamically expand, shrink, and change color (Emerald for healthy, Red for drought, Amber for flood surcharge) as the user scrubs through the 12-month calendar.
3. **Scenario & Policy Switchers**: Allows users to test "What if Bundelkhand suffers a 45% drought?" and compare how the traditional static rule curve compares against the AI PPO agent.
4. **Pareto Trade-Off Visualizer**: Renders the 4-objective NSGA-II non-dominated frontier with the optimal "Knee-Point" highlighted.
5. **Live AI Dispatcher**: Lets operators feed live dam water level readings and 7-day weather forecasts into the trained PPO neural network to receive instant diversion recommendations.

---

## 2. System Architecture

```mermaid
graph TD
    Client[Browser Frontend: HTML5 + Leaflet + Vanilla CSS]
    
    subgraph FastAPI_Backend["FastAPI Backend (port 8000)"]
        Router[REST API Router]
        TwinEngine[Digital Twin Simulation Runner]
        ParetoStore[NSGA-II Optimization Results Store]
        PPOEngine[PPO Neural Inference Engine]
    end

    Client -->|GET /api/geospatial/network| Router
    Client -->|GET /api/simulation/run?scenario=...| Router
    Client -->|GET /api/optimization/pareto| Router
    Client -->|POST /api/rl/dispatch| Router

    Router --> TwinEngine
    Router --> ParetoStore
    Router --> PPOEngine
```

---

## 3. API Contract Specification

### 1. `GET /api/status`
Returns system health, version, and loaded module capabilities.
```json
{
  "status": "OPERATIONAL",
  "system": "Ken-Betwa Inter-Basin Water Transfer Twin",
  "capabilities": {
    "geospatial_layers": true,
    "hydraulic_graph": true,
    "hydrological_simulation": true,
    "nsga2_optimization": true,
    "ppo_reinforcement_learning": true
  }
}
```

### 2. `GET /api/geospatial/network`
Returns complete GeoJSON FeatureCollections for `basins`, `reservoirs`, `rivers`, `canals`, and `demands`.

### 3. `GET /api/simulation/run`
**Query Parameters:**
- `scenario`: `"NORMAL"` | `"DROUGHT"` | `"FLOOD"`
- `policy`: `"NO_TRANSFER"` | `"RULE_CURVE"` | `"NSGA2"` | `"PPO"`
- `rainfall_scale`: `0.5` to `1.5` (default: `1.0`)

**Response:**
```json
{
  "scenario": "NORMAL",
  "policy": "PPO",
  "summary": {
    "total_water_transferred_mcm": 1860.7,
    "total_deficit_mcm": 442.5,
    "total_energy_mwh": 121676.8,
    "eflow_violations_count": 0
  },
  "time_series": [
    {
      "month": 7,
      "month_name": "Jul",
      "daudhan_storage": 2853.0,
      "canal_transfer_mcm": 186.6,
      "panna_eflow_mcm": 186.6,
      "water_deficit_mcm": 0.0
    }
  ]
}
```

### 4. `POST /api/rl/dispatch`
Online neural network dispatch inference.
**Request Body:**
```json
{
  "daudhan_fill": 0.85,
  "rajghat_fill": 0.45,
  "matatila_fill": 0.40,
  "parichha_fill": 0.60,
  "month_of_year": 8,
  "forecast_inflow": 0.75,
  "recent_inflow": 0.80,
  "demand_intensity": 0.60
}
```
**Response:**
```json
{
  "status": "DISPATCH_RECOMMENDED",
  "action_canal_fraction": 0.95,
  "recommended_transfer_mcm": 177.3,
  "confidence": "HIGH",
  "reasoning": "Based on Daudhan fill of 85% and upcoming forecast of 75%"
}
```

---

## 4. Frontend Design Principles

- **No Framework Clutter**: Clean Vanilla CSS and ES6 JavaScript avoiding unnecessary dependencies.
- **Glassmorphism Aesthetics**: Translucent frosted-glass cards (`backdrop-filter: blur(12px)`) over dark canvas backgrounds.
- **Micro-Animations**: Real-time pulsing green e-flow health indicator, animated dashed canal water diversion, and smooth SVG/Canvas line graphs.
- **Touch & Drag Scrubber**: Interactive timeline slider allowing users to scrub forward and backward through seasons.

---

## 5. How to Run the Dashboard

### 1. Launch the Server
From the `water-digital-twin` directory:
```bash
uvicorn dashboard.backend.main:app --reload --port 8000
```

### 2. View in Browser
Open `http://localhost:8000` to access the interactive dashboard.

### 3. Run Automated API Tests
```bash
pytest tests/test_api.py -v
```
