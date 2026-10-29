"""
Custom Gymnasium Environment for Adaptive Inter-Basin Water Transfer Control
States: Reservoir levels, rainfall forecast, river discharge, season, and demand.
Actions: Canal diversion fraction and reservoir release fraction.
"""

import os
import sys
import numpy as np
import gymnasium as gym
from gymnasium import spaces
from typing import Dict, Any, Tuple, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from simulation.twin_graph import WaterTwinGraph
from simulation.hydrology import ClimateScenarioGenerator, HydrologicalSimulator, get_monthly_demands

GEOSPATIAL_DIR = os.path.join(BASE_DIR, "data", "geospatial")


class InterBasinWaterEnv(gym.Env):
    """
    Gymnasium Environment for AI-Driven Reservoir & Canal Dispatch.
    """
    metadata = {"render_modes": ["human"]}

    def __init__(self, scenario: str = "NORMAL", episode_length: int = 12, seed: Optional[int] = None):
        super().__init__()
        self.scenario = scenario
        self.episode_length = episode_length
        self.current_step_idx = 0
        self.seed(seed)

        # 8-dimensional observation space (normalized [0, 1])
        # [Daudhan%, Rajghat%, Matatila%, Parichha%, month_sin, forecast_inflow, recent_inflow, demand_intensity]
        self.observation_space = spaces.Box(
            low=0.0,
            high=1.0,
            shape=(8,),
            dtype=np.float32
        )

        # 2-dimensional continuous action space [0, 1]
        # action[0]: Canal transfer fraction [0, 1]
        # action[1]: Additional flood/environmental release fraction [0, 1]
        self.action_space = spaces.Box(
            low=0.0,
            high=1.0,
            shape=(2,),
            dtype=np.float32
        )

        self.twin = WaterTwinGraph.from_geospatial(GEOSPATIAL_DIR)
        self.sim = HydrologicalSimulator()
        self._init_demands()
        self._generate_climate()

    def seed(self, seed: Optional[int] = None):
        self.rng = np.random.default_rng(seed)

    def _init_demands(self):
        # Annual totals: MP Irr 1150, UP Irr 950, Drinking 350, Panna E-Flow 494 MCM
        self.demands = get_monthly_demands(1)
        self.total_target_demand = (1150.0 + 950.0 + 350.0 + 494.0) / 12.0

    def _generate_climate(self):
        seed_val = int(self.rng.integers(1000, 999999))
        clim = ClimateScenarioGenerator.generate_annual_series(
            scenario=self.scenario,
            years=max(1, int(np.ceil(self.episode_length / 12))),
            seed=seed_val
        )
        inflow_df = self.sim.run_inflows(clim)
        self.inflow_records = inflow_df.to_dict(orient="records")

    def reset(self, *, seed: Optional[int] = None, options: Optional[Dict[str, Any]] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
        if seed is not None:
            self.seed(seed)
        
        self.current_step_idx = 0
        self._generate_climate()
        
        # Randomize initial reservoir fill between 40% and 75%
        init_fill = float(self.rng.uniform(0.40, 0.75))
        self.twin.reset(initial_fill_pct=init_fill)

        obs = self._get_observation()
        info = {"step": 0, "scenario": self.scenario, "initial_fill": init_fill}
        return obs, info

    def _get_observation(self) -> np.ndarray:
        # Reservoir fill fractions [0..1]
        res_fill = self.twin.get_state_vector()  # length 4

        # Month of year sin encoding
        m_of_year = (self.current_step_idx % 12) + 1
        month_sin = float(0.5 + 0.5 * np.sin(2.0 * np.pi * (m_of_year - 1) / 12.0))

        # Current & next-month forecast inflow
        curr_row = self.inflow_records[self.current_step_idx % len(self.inflow_records)]
        next_idx = (self.current_step_idx + 1) % len(self.inflow_records)
        next_row = self.inflow_records[next_idx]

        forecast_inflow = min(1.0, (next_row["KEN_HEADWATERS"] + next_row["BETWA_HEADWATERS"]) / 800.0)
        recent_inflow = min(1.0, (curr_row["KEN_HEADWATERS"] + curr_row["RES_DAUDHAN"]) / 600.0)
        
        # Seasonal demand intensity: higher in Rabi/Zaid winter-spring (Nov-May)
        demand_intensity = 0.90 if m_of_year not in [7, 8, 9] else 0.40

        obs = np.array([
            res_fill[0],
            res_fill[1],
            res_fill[2],
            res_fill[3],
            month_sin,
            forecast_inflow,
            recent_inflow,
            demand_intensity
        ], dtype=np.float32)
        return np.clip(obs, 0.0, 1.0)

    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        action = np.clip(action, 0.0, 1.0)
        canal_action = float(action[0])
        release_action = float(action[1])

        # Current inflow from record & seasonal demand
        row = self.inflow_records[self.current_step_idx % len(self.inflow_records)]
        m_of_year = row["month_of_year"]
        monthly_demands = get_monthly_demands(m_of_year)
        inflows = {
            "KEN_HEADWATERS": row["KEN_HEADWATERS"],
            "RES_DAUDHAN": row["RES_DAUDHAN"],
            "BETWA_HEADWATERS": row["BETWA_HEADWATERS"],
            "RES_RAJGHAT": row["RES_RAJGHAT"],
            "RES_MATATILA": row["RES_MATATILA"],
            "RES_PARICHHA": row["RES_PARICHHA"]
        }

        # Commanded canal transfer
        canal_cap = self.twin.edges_data["CANAL_KB_LINK"].max_capacity_mcm
        cmd_transfer = canal_action * canal_cap

        # Twin step
        res = self.twin.step(
            inflows=inflows,
            demands=monthly_demands,
            canal_transfer_mcm=cmd_transfer
        )

        self.current_step_idx += 1

        # Calculate reward terms
        # 1. Deficit penalty
        tot_deficit = res["mp_irr_deficit"] + res["up_irr_deficit"] + res["drinking_deficit"]
        step_target = monthly_demands["DEMAND_IRR_MP"] + monthly_demands["DEMAND_IRR_UP"] + monthly_demands["DEMAND_DRINKING"]
        norm_deficit = min(1.0, tot_deficit / max(1.0, step_target))
        r_deficit = -2.5 * (norm_deficit ** 2)

        # 2. Flood spill penalty
        norm_spill = min(1.0, res["total_flood_spill"] / 1000.0)
        r_flood = -3.0 * norm_spill

        # 3. E-flow violation penalty (Panna Tiger Reserve)
        panna_target = monthly_demands["DEMAND_EFLOW_PANNA"]
        norm_eflow_def = min(1.0, res["panna_eflow_deficit"] / max(1.0, panna_target))
        r_eflow = -4.0 * (norm_eflow_def ** 2)

        # 4. Energy cost penalty
        norm_energy = min(1.0, res["canal_energy_kwh"] / 1.5e7)
        r_energy = -0.4 * norm_energy

        # 5. Satisfaction bonus
        supply_rate = max(0.0, 1.0 - norm_deficit)
        r_bonus = 1.0 * supply_rate if norm_eflow_def < 0.05 else 0.0

        reward = float(r_deficit + r_flood + r_eflow + r_energy + r_bonus)

        terminated = self.current_step_idx >= self.episode_length
        truncated = False

        next_obs = self._get_observation()
        info = {
            "step": self.current_step_idx,
            "total_deficit_mcm": tot_deficit,
            "canal_transfer_mcm": res["canal_transfer"],
            "panna_eflow_deficit": res["panna_eflow_deficit"],
            "flood_spill_mcm": res["total_flood_spill"],
            "canal_energy_kwh": res["canal_energy_kwh"],
            "reward": reward
        }
        return next_obs, reward, terminated, truncated, info
