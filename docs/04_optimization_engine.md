# 04: Multi-Objective Optimization Engine — NSGA-II Genetic Algorithm

This document explains the **Multi-Objective Optimization Engine** (`optimization/nsga2_optimizer.py`). It uses the industry-standard **NSGA-II (Non-dominated Sorting Genetic Algorithm II)** via the `pymoo` library to find the most balanced water transfer schedules and reservoir operating rules.

---

## 1. Why Do We Need Multi-Objective Optimization?

Operating an inter-basin transfer canal is fundamentally a conflict between competing interests:
- **Farmers in Betwa** want as much water transferred as possible to irrigate mustard, wheat, and pulses.
- **Wildlife Conservationists in Panna** need water kept in the Ken River to protect the aquatic ecology and tiger sanctuary.
- **Flood Control Engineers** want reservoirs kept lower before the monsoon so heavy storms don't cause dam failures.
- **Finance & Energy Planners** want to avoid burning megawatts of electricity pumping water up steep hills unless necessary.

There is no single "perfect" answer. If you transfer maximum water, your pumping bill skyrockets and Panna dries up. If you transfer zero water, Bundelkhand suffers disastrous crop failure.

**NSGA-II** resolves this dilemma by finding the **Pareto Frontier**—a set of mathematically optimal compromise solutions where improving one objective is impossible without worsening another.

---

## 2. Decision Variables (What the AI Decides)

The optimizer controls **14 decision variables**:
1. **$x_1, \dots, x_{12}$ (Monthly Transfer Schedule)**: The fraction ($0.0$ to $1.0$) of canal capacity utilized in each month (January to December).
2. **$x_{13}$ (Flood Rule Curve Cushion)**: Target reservoir fill percentage ($60\%$ to $95\%$) during the peak monsoon.
3. **$x_{14}$ (Canal Sizing Multiplier)**: Scaled canal cross-section ($0.5\times$ to $1.5\times$ of the baseline 72 m³/s capacity) to analyze capital infrastructure cost vs. throughput.

---

## 3. The Four Competing Objectives

```mermaid
graph TD
    subgraph Decisions["Optimizer Controls (14 Variables)"]
        D1[Monthly Transfer Fractions x1..x12]
        D2[Daudhan Flood Cushion x13]
        D3[Canal Sizing Factor x14]
    end

    Decisions --> TwinSim[Digital Twin 1-Year Simulation]

    subgraph Objectives["Four Conflicting Objectives (All Minimized)"]
        TwinSim -->|Deficit in Betwa| F1["f1: Drought Deficit (MCM²)"]
        TwinSim -->|Spill & Surcharge| F2["f2: Flood Risk (MCM)"]
        TwinSim -->|Pumping + Construction| F3["f3: Energy & Capital Cost ($k)"]
        TwinSim -->|Ken Low Flow| F4["f4: Panna E-Flow Deficit (MCM²)"]
    end

    Objectives --> Pareto[Pareto Optimal Solutions & Knee Point]
```

### Objective Mathematical Formulations

1. **Minimize Agricultural & Municipal Drought Deficit ($f_1$)**:
   $$f_1 = \sum_{t=1}^{12} \left(\text{Deficit}_{\text{Irrigation, MP}}(t) + \text{Deficit}_{\text{Irrigation, UP}}(t) + \text{Deficit}_{\text{Drinking}}(t)\right)^2$$
   Squaring the deficit penalizes severe water shortages much more heavily than small, manageable deficits.

2. **Minimize Flood Risk ($f_2$)**:
   $$f_2 = \sum_{t=1}^{12} \text{Spill}_{\text{Total}}(t) + 0.1 \times \max(0, \; S_{\text{Daudhan}}(t) - x_{13} \cdot S_{\text{Daudhan, Gross}})$$
   Prevents dangerous reservoir overtopping and flash flooding in the lower Ken and Betwa floodplains.

3. **Minimize Total Cost ($f_3$)**:
   $$f_3 = \sum_{t=1}^{12} \left(E_{\text{pumping}}(t) \times C_{\text{electricity}}\right) + C_{\text{capital}}(x_{14})$$
   Where electricity is priced at \$0.08 per kWh, and canal construction cost scales nonlinearly with carrying capacity.

4. **Minimize Ecological Deficit ($f_4$)**:
   $$f_4 = \sum_{t=1}^{12} \max\left(0, \; Q_{\text{E-Flow Target}}(t) - Q_{\text{Ken Downstream}}(t)\right)^2$$
   Guarantees that downstream wildlife preserves are never deprived of their statutory survival flows.

### Physical Constraints
- **Maximum Annual Transfer**: $V_{\text{Annual}} \le 1,074$ MCM (complying with the NWDA Detailed Project Report ceiling to preserve water rights in Madhya Pradesh).

---

## 4. Inputs & Outputs

```
+------------------------------------+
|               INPUTS               |
| - Climate Hydrology Series         |
| - Population Size (e.g., 40)       |
| - Number of Generations (e.g., 25) |
| - Operational Cost Constants       |
+------------------------------------+
                  |
                  v
         [NSGA-II Optimizer]
                  |
                  v
+------------------------------------+
|              OUTPUTS               |
| - Pareto Front coordinate cloud    |
| - "Knee-Point" Compromise Schedule |
| - Baseline No-Transfer Comparison  |
| - data/optimization_pareto_normal.json
+------------------------------------+
```

---

## 5. How to Run and Test

Run the optimizer:
```bash
python optimization/nsga2_optimizer.py
```

Run automated optimization unit tests:
```bash
pytest tests/test_optimization.py -v
```
