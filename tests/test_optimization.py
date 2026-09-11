"""
Unit Tests for Phase 4 — Multi-Objective Optimization Engine
Validates NSGA-II problem formulation, objective bounds, constraint calculations, and Pareto outputs.
"""

import os
import json
import pytest
import numpy as np
from optimization.nsga2_optimizer import InterBasinTransferProblem, run_optimization

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_FILE = os.path.join(DATA_DIR, "optimization_pareto_normal.json")

def test_problem_definition():
    problem = InterBasinTransferProblem(climate_scenario="NORMAL")
    assert problem.n_var == 14
    assert problem.n_obj == 4
    assert problem.n_ieq_constr == 1
    assert len(problem.xl) == 14
    assert len(problem.xu) == 14

def test_evaluation_produces_finite_objectives():
    problem = InterBasinTransferProblem(climate_scenario="NORMAL")
    x = np.array([0.5] * 12 + [0.80, 1.0], dtype=float)
    out = {}
    problem._evaluate(x, out)
    
    assert "F" in out
    assert "G" in out
    f = out["F"]
    g = out["G"]
    assert len(f) == 4
    for val in f:
        assert np.isfinite(val)
        assert val >= 0.0, "All objectives must be non-negative"

def test_transfer_reduces_drought_deficit():
    problem = InterBasinTransferProblem(climate_scenario="NORMAL")
    
    # Policy A: Zero transfer
    out_zero = {}
    problem._evaluate(np.array([0.0] * 12 + [0.85, 1.0]), out_zero)
    
    # Policy B: Monsoon transfer (months 6, 7, 8, 9)
    x_monsoon = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.8, 0.8, 0.8, 0.8, 0.0, 0.0, 0.0, 0.85, 1.0])
    out_monsoon = {}
    problem._evaluate(x_monsoon, out_monsoon)
    
    f1_zero = out_zero["F"][0]
    f1_monsoon = out_monsoon["F"][0]
    assert f1_monsoon < f1_zero, "Canal transfer during monsoon must reduce drought deficit in recipient basin"

def test_pareto_file_output():
    # If file doesn't exist yet, run a micro optimization (10 pop, 5 gen)
    if not os.path.exists(OUTPUT_FILE):
        run_optimization(scenario="NORMAL", pop_size=10, n_gen=5)
        
    assert os.path.exists(OUTPUT_FILE)
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert "pareto_front" in data
    assert "knee_solution" in data
    assert "baseline_no_transfer" in data
    assert len(data["pareto_front"]) > 0
    assert data["knee_solution"]["objectives"]["drought_deficit_sq"] < data["baseline_no_transfer"]["drought_deficit_sq"]
