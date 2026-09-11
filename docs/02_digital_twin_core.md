# 02: Digital Twin Core — Hydraulic Network Graph & Mass-Balance Solver

This document describes the **Digital Twin Core** engine (`simulation/twin_graph.py`). It explains how river basins, reservoirs, and canals are converted into a mathematical graph and how conservation of mass is preserved at every timestep.

---

## 1. What This Module Does

A river basin is physically an interconnected network of water bodies. Rain falls in the mountains, drains into streams, collects into massive reservoir lakes, is pumped through link canals, and feeds farmer fields or taps in homes.

The **Digital Twin Core** acts as the physics simulation engine. It:
1. Translates the geographical assets from Phase 1 into a **Directed Graph** ($G = (V, E)$).
2. Enforces **Conservation of Mass**: Not a single drop of water vanishes without being accounted for.
   $$\text{Final Storage} = \text{Initial Storage} + \text{Inflows} - \text{Evaporation} - \text{Outflows} - \text{Spill}$$
3. Implements **Water Allocation Priorities**:
   - **Priority 1**: Human drinking water and statutory environmental river flows (E-flow for Panna Tiger Reserve).
   - **Priority 2**: Agricultural crop irrigation.
4. Accounts for **Canal Transmission Losses** (5% loss in transit) and **Pumping Electricity** required to lift water across the Vindhyan divide.

---

## 2. Graph Topology & Hydraulic Mapping

```mermaid
graph TD
    K_Inflow[Ken Catchment Inflow] --> Daudhan((Daudhan Reservoir))
    
    Daudhan -->|Canal Transfer u_canal| Canal[221 km Link Canal]
    Daudhan -->|E-Flow & Spill| KenRiver[Panna Sanctuary Reach]
    
    Canal -->|Conveyance Loss 5%| Barwa((Barwa Sagar Junction))
    Barwa -->|Direct Lift| MP_Irr[Bundelkhand MP Irrigation]
    Barwa -->|Tributary Outfall| Parichha
    
    B_Inflow[Betwa Catchment Inflow] --> Rajghat((Rajghat Reservoir))
    Rajghat -->|Regulated Flow| Matatila((Matatila Reservoir))
    Matatila -->|Left Bank Canal| UP_Irr[Bundelkhand UP Irrigation]
    Matatila -->|River Reach| Parichha((Parichha Weir))
    
    Parichha -->|Municipal Pipeline| Drink[Bundelkhand Drinking Water]
    Parichha -->|Downstream Discharge| BetwaRiver[Lower Betwa to Yamuna]
    
    style Daudhan fill:#2563eb,stroke:#1d4ed8,stroke-width:3px,color:#fff
    style Rajghat fill:#0284c7,stroke:#0369a1,stroke-width:2px,color:#fff
    style Matatila fill:#0284c7,stroke:#0369a1,stroke-width:2px,color:#fff
    style Parichha fill:#0891b2,stroke:#0e7490,stroke-width:2px,color:#fff
    style Canal fill:#16a34a,stroke:#15803d,stroke-width:3px,color:#fff
    style Drink fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#fff
```

### Graph Schema (Nodes & Edges)

| Element | Class / Type | Real-World Hydrological Equivalent | Key Attributes |
|---|---|---|---|
| **Daudhan Dam** | `RESERVOIR` | Upstream storage on Ken River | $S_{max} = 2,853$ MCM, $S_{dead} = 78$ MCM |
| **Rajghat Dam** | `RESERVOIR` | Primary storage on Betwa River | $S_{max} = 2,170$ MCM, $S_{dead} = 225$ MCM |
| **Matatila Dam** | `RESERVOIR` | Intermediate cascade dam on Betwa | $S_{max} = 1,132$ MCM, $S_{dead} = 113$ MCM |
| **Parichha Weir** | `RESERVOIR` | Terminal balancing reservoir on Betwa | $S_{max} = 150$ MCM, $S_{dead} = 20$ MCM |
| **Panna Gauge** | `EFLOW_GAUGE`| Ecological monitoring in National Park | Min flow $\ge 25$ m³/s monsoon, $\ge 6$ m³/s lean |
| **Link Canal** | `CANAL` | 221-km concrete lined diversion channel| Capacity = $186.6$ MCM/mo, Head = $18$ m |
| **River Reaches**| `RIVER_REACH` | Natural riverbeds | Channel loss factor = 2% to 4% per reach |

---

## 3. Mathematical Water Balance Equations

For every reservoir node $i$ at monthly time step $t$:

$$S_i(t) = \min\left(S_{i, max}, \; \max\left(S_{i, dead}, \; S_i(t-1) + I_i(t) - E_i(t) - Q_{i, out}(t)\right)\right)$$

### Emergency Spill Rule
When reservoir storage exceeds gross capacity:
$$\text{Spill}_i(t) = \max\left(0, \; S_i(t-1) + I_i(t) - E_i(t) - Q_{i, out}(t) - S_{i, max}\right)$$

### Pumping Power Equation
Pumping energy required to lift transfer volume $V$ (in MCM) across a static lift head of $H = 18$ meters:
$$E = \frac{\rho \cdot g \cdot (V \cdot 10^6) \cdot H}{3600 \cdot 1000 \cdot \eta} \approx 3633 \times V \times H \quad [\text{kWh}]$$
Where $\rho = 1000$ kg/m³, $g = 9.81$ m/s², and pump efficiency $\eta = 0.75$.

---

## 4. Inputs & Outputs

```
+------------------------------------+
|               INPUTS               |
| - Natural inflows (MCM/month)      |
| - Target demands (irrigation/city) |
| - Commanded canal transfer (MCM)   |
| - Reservoir initial storage levels |
+------------------------------------+
                  |
                  v
       [twin_graph.step() solver]
                  |
                  v
+------------------------------------+
|              OUTPUTS               |
| - Updated reservoir storage levels |
| - Actual water delivered to cities |
| - Agricultural drought deficits    |
| - Downstream flood spill volumes   |
| - Pumping electricity consumed     |
+------------------------------------+
```

---

## 5. How to Run and Test

Run the automated mass balance and routing tests:
```bash
pytest tests/test_twin_graph.py -v
```
