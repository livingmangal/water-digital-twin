"""
PPO Reinforcement Learning Training & Benchmark Evaluation Pipeline
Trains a Proximal Policy Optimization (PPO) agent for adaptive reservoir & canal dispatch
and benchmarks against No-Transfer, Rule-Curve, and NSGA-II baselines.
"""

import os
import sys
import json
import numpy as np
from typing import Dict, List, Any, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from rl_agent.water_env import InterBasinWaterEnv

MODELS_DIR = os.path.join(BASE_DIR, "data", "models")
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(MODELS_DIR, exist_ok=True)


def train_agent(total_timesteps: int = 12000, seed: int = 42) -> PPO:
    """Trains the PPO agent on the InterBasinWaterEnv."""
    print(f"Training PPO agent for {total_timesteps} steps...")
    
    # Create training environment
    env = InterBasinWaterEnv(scenario="NORMAL", episode_length=12, seed=seed)
    
    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=3e-4,
        n_steps=128,
        batch_size=32,
        n_epochs=10,
        gamma=0.98,
        gae_lambda=0.95,
        clip_range=0.2,
        ent_coef=0.01,
        verbose=0,
        seed=seed
    )
    
    model.learn(total_timesteps=total_timesteps)
    
    model_path = os.path.join(MODELS_DIR, "ppo_water_agent.zip")
    model.save(model_path)
    print(f"Model successfully saved to {model_path}")
    return model


def evaluate_policy(env: InterBasinWaterEnv, policy_func) -> Dict[str, Any]:
    """Runs a 12-month test episode using the provided policy function."""
    obs, info = env.reset(seed=12345)
    done = False
    
    tot_deficit = 0.0
    tot_spill = 0.0
    tot_transfer = 0.0
    tot_energy = 0.0
    tot_reward = 0.0
    monthly_transfers = []
    
    while not done:
        action = policy_func(obs, env.current_step_idx)
        obs, reward, terminated, truncated, step_info = env.step(action)
        done = terminated or truncated
        
        tot_deficit += step_info["total_deficit_mcm"]
        tot_spill += step_info["flood_spill_mcm"]
        tot_transfer += step_info["canal_transfer_mcm"]
        tot_energy += step_info["canal_energy_kwh"]
        tot_reward += reward
        monthly_transfers.append(round(step_info["canal_transfer_mcm"], 1))

    return {
        "total_deficit_mcm": round(tot_deficit, 2),
        "total_spill_mcm": round(tot_spill, 2),
        "total_transfer_mcm": round(tot_transfer, 2),
        "total_energy_kwh": round(tot_energy, 1),
        "total_reward": round(tot_reward, 2),
        "monthly_transfers_mcm": monthly_transfers
    }


def run_comprehensive_benchmark(model: Optional[PPO] = None) -> Dict[str, Any]:
    """
    Benchmarks 4 operational strategies across Normal, Drought, and Flood scenarios:
    1. Baseline No-Transfer (Status Quo)
    2. Static Rule Curve (Traditional Standard Operating Policy)
    3. NSGA-II Pareto Knee Policy
    4. Adaptive PPO RL Agent
    """
    model_path = os.path.join(MODELS_DIR, "ppo_water_agent.zip")
    if model is None:
        if os.path.exists(model_path):
            model = PPO.load(model_path)
        else:
            model = train_agent(total_timesteps=10000)

    # Load NSGA-II knee schedule if available
    opt_file = os.path.join(DATA_DIR, "optimization_pareto_normal.json")
    if os.path.exists(opt_file):
        with open(opt_file, "r") as f:
            nsga_data = json.load(f)
        nsga_schedule = nsga_data["knee_solution"]["transfer_schedule_fraction"]
    else:
        nsga_schedule = [0.1, 0.2, 0.3, 0.4, 0.4, 0.7, 0.9, 0.9, 0.8, 0.3, 0.1, 0.1]

    # Policy 1: No Transfer
    def policy_no_transfer(obs, step):
        return np.array([0.0, 0.0], dtype=np.float32)

    # Policy 2: Traditional Rule Curve (Monsoon diversion only)
    def policy_rule_curve(obs, step):
        m = step % 12 + 1
        # Divert during monsoon July-Oct, 0 otherwise
        canal_frac = 0.70 if m in [7, 8, 9, 10] else 0.05
        return np.array([canal_frac, 0.0], dtype=np.float32)

    # Policy 3: NSGA-II static schedule
    def policy_nsga2(obs, step):
        m_idx = step % 12
        return np.array([nsga_schedule[m_idx], 0.0], dtype=np.float32)

    # Policy 4: PPO RL Agent
    def policy_ppo(obs, step):
        action, _ = model.predict(obs, deterministic=True)
        return action

    scenarios = ["NORMAL", "DROUGHT", "FLOOD", "HIST_2007", "HIST_2015", "HIST_2019"]
    results = {}

    for sc in scenarios:
        env = InterBasinWaterEnv(scenario=sc, episode_length=12, seed=999)
        results[sc] = {
            "no_transfer": evaluate_policy(env, policy_no_transfer),
            "rule_curve": evaluate_policy(env, policy_rule_curve),
            "nsga2_optimal": evaluate_policy(env, policy_nsga2),
            "ppo_adaptive": evaluate_policy(env, policy_ppo)
        }

    out_file = os.path.join(DATA_DIR, "rl_evaluation_results.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Benchmark evaluation results saved to {out_file}")

    return results


if __name__ == "__main__":
    trained_model = train_agent(total_timesteps=20000, seed=42)
    run_comprehensive_benchmark(trained_model)
