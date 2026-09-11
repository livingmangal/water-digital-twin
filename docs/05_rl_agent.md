# 05: Reinforcement Learning Agent — Adaptive PPO Reservoir Dispatch

This document describes the **Reinforcement Learning Agent** module (`rl_agent/`). It uses **Proximal Policy Optimization (PPO)** via `stable-baselines3` to train an intelligent agent that makes real-time, adaptive water transfer and release decisions under weather forecast uncertainty.

---

## 1. Why Reinforcement Learning (RL)?

Static rule curves and NSGA-II schedules are calculated assuming average or planned seasonal rainfall. However, real weather is unpredictable:
- A sudden **cloudburst** in July can threaten dam safety if the gates are closed.
- A **three-week dry spell** during the monsoon can dry up crops unless the canal opens immediately.
- Standard operating procedures (SOPs) are often too slow or rigid to adapt to rapid weather shifts.

Reinforcement Learning acts like an **experienced dam operator** who looks at current reservoir levels, checks the 7-day weather forecast, and continuously decides how much water to transfer through the canal and how much to hold in reserve.

---

## 2. Environment Design (`InterBasinWaterEnv`)

The environment implements the standard Gymnasium interface:

```mermaid
graph LR
    subgraph Env["Digital Twin Environment"]
        Sensors[Reservoir Levels + Weather Forecast]
        Physics[Mass Balance & Hydraulic Routing]
        RewardCalc[Reward Shaping Engine]
    end

    subgraph Agent["PPO Actor-Critic Neural Network"]
        Policy[Policy Network: Action Probabilities]
        Value[Value Network: Expected Future Return]
    end

    Sensors -->|Observation (8D Vector)| Agent
    Agent -->|Action: [Canal_Transfer, Spill_Release]| Physics
    Physics -->|Hydraulic Outcomes| RewardCalc
    RewardCalc -->|Scalar Reward R_t| Agent
```

### Observation Space (What the Agent Sees — 8 Dimensions)

| Index | Feature | Description | Range |
|---|---|---|---|
| `0` | `daudhan_fill` | Current water storage ratio of Daudhan Dam | $[0.0, 1.0]$ |
| `1` | `rajghat_fill` | Current water storage ratio of Rajghat Dam | $[0.0, 1.0]$ |
| `2` | `matatila_fill`| Current water storage ratio of Matatila Dam | $[0.0, 1.0]$ |
| `3` | `parichha_fill`| Current water storage ratio of Parichha Weir | $[0.0, 1.0]$ |
| `4` | `month_sin` | Cyclic season encoding ($\sin$ of calendar month) | $[0.0, 1.0]$ |
| `5` | `forecast_inflow` | Upcoming 7-day predicted rainfall & runoff | $[0.0, 1.0]$ |
| `6` | `recent_inflow` | Ken River upstream inflow over recent days | $[0.0, 1.0]$ |
| `7` | `demand_intensity` | Current seasonal irrigation/drinking water need | $[0.0, 1.0]$ |

### Action Space (What the Agent Controls — 2 Dimensions)

1. **`action[0]` (Canal Diversion Rate)**: Continuous fraction ($0.0$ to $1.0$) of maximum canal capacity ($186.6$ MCM/month).
2. **`action[1]` (Spillway Gate Fraction)**: Continuous fraction ($0.0$ to $1.0$) for flood prevention or environmental releases.

---

## 3. Reward Function (How the AI Learns Good Decisions)

The reward function penalizes bad outcomes and rewards reliable water delivery:

$$R_t = - w_1 \cdot \left(\frac{\text{Deficit}}{D_{\text{total}}}\right)^2 - w_2 \cdot \left(\frac{\text{Spill}}{1000}\right) - w_3 \cdot \left(\frac{\text{E-Flow Deficit}}{E_{\text{target}}}\right)^2 - w_4 \cdot \left(\frac{\text{Energy}}{E_{\text{max}}}\right) + w_5 \cdot \text{Reliability}$$

- **$w_1 = 2.5$ (Drought Deficit Penalty)**: Quadratically penalizes any unmet drinking or agricultural water needs in Bundelkhand.
- **$w_2 = 3.0$ (Flood Spill Penalty)**: Penalizes uncontrolled dam overtopping and downstream flooding.
- **$w_3 = 4.0$ (Ecological Penalty)**: Heavily penalizes dropping below Panna Tiger Reserve e-flow thresholds.
- **$w_4 = 0.4$ (Energy Conservation)**: Discourages unnecessary canal pumping.
- **$w_5 = 1.0$ (Reliability Bonus)**: Positive reward awarded when demands are met without harming ecology.

---

## 4. Benchmark Performance Comparison

The trained PPO agent is benchmarked across 12-month test episodes against three standard strategies:
1. **No-Transfer Baseline**: Historical status quo without canal inter-basin connection.
2. **Static Rule-Curve**: Traditional standard operating procedure (fixed diversion during July-October).
3. **NSGA-II Static Schedule**: Precomputed multi-objective genetic algorithm schedule.
4. **Adaptive PPO Agent**: Neural network reacting dynamically to unexpected rainfall forecasts and reservoir depletion rates.

---

## 5. How to Train and Test

Train the agent and generate benchmark comparisons:
```bash
python rl_agent/train_ppo.py
```

Run automated RL agent tests:
```bash
pytest tests/test_rl_agent.py -v
```
