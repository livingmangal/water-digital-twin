"""
Unit Tests for Phase 5 — Reinforcement Learning Agent
Validates Gymnasium environment spaces, reset/step dynamics, PPO policy inference, and benchmark metrics.
"""

import os
import json
import pytest
import numpy as np
from stable_baselines3 import PPO

from rl_agent.water_env import InterBasinWaterEnv
from rl_agent.train_ppo import train_agent, run_comprehensive_benchmark

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "data", "models")
DATA_DIR = os.path.join(BASE_DIR, "data")
EVAL_FILE = os.path.join(DATA_DIR, "rl_evaluation_results.json")
MODEL_FILE = os.path.join(MODELS_DIR, "ppo_water_agent.zip")

def test_water_env_spaces():
    env = InterBasinWaterEnv(scenario="NORMAL", episode_length=12)
    assert env.observation_space.shape == (8,)
    assert env.action_space.shape == (2,)
    assert np.all(env.observation_space.low == 0.0)
    assert np.all(env.observation_space.high == 1.0)
    assert np.all(env.action_space.low == 0.0)
    assert np.all(env.action_space.high == 1.0)

def test_water_env_reset():
    env = InterBasinWaterEnv(scenario="NORMAL", episode_length=12)
    obs, info = env.reset(seed=42)
    assert isinstance(obs, np.ndarray)
    assert obs.shape == (8,)
    assert np.all(obs >= 0.0)
    assert np.all(obs <= 1.0)
    assert info["step"] == 0

def test_water_env_step():
    env = InterBasinWaterEnv(scenario="NORMAL", episode_length=12)
    obs, _ = env.reset(seed=42)
    
    action = np.array([0.5, 0.1], dtype=np.float32)
    next_obs, reward, terminated, truncated, info = env.step(action)
    
    assert next_obs.shape == (8,)
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert not terminated  # Step 1 of 12
    assert "total_deficit_mcm" in info
    assert "canal_transfer_mcm" in info
    assert "reward" in info

def test_ppo_model_and_benchmarks():
    # If model is not yet saved, train lightweight version
    if not os.path.exists(MODEL_FILE):
        model = train_agent(total_timesteps=1000)
    else:
        model = PPO.load(MODEL_FILE)
        
    env = InterBasinWaterEnv(scenario="NORMAL", episode_length=12)
    obs, _ = env.reset(seed=123)
    action, _ = model.predict(obs, deterministic=True)
    
    assert action.shape == (2,)
    assert 0.0 <= action[0] <= 1.0
    
    if os.path.exists(EVAL_FILE):
        with open(EVAL_FILE, "r", encoding="utf-8") as f:
            benchmarks = json.load(f)
        assert "NORMAL" in benchmarks
        assert "DROUGHT" in benchmarks
        assert "FLOOD" in benchmarks
        assert "ppo_adaptive" in benchmarks["NORMAL"]
