"""
Multi-Objective Optimization Engine — NSGA-II via pymoo
Optimizes Ken-Betwa canal transfer schedules, reservoir rule curves, and canal sizing
balancing drought resilience, flood risk, pumping energy, and ecological flow.
"""

import os
import sys
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from pymoo.core.problem import ElementwiseProblem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.operators.sampling.rnd import FloatRandomSampling
from pymoo.termination import get_termination

from simulation.twin_graph import WaterTwinGraph
from simulation.hydrology import ClimateScenarioGenerator, HydrologicalSimulator, get_monthly_demands

DATA_DIR = os.path.join(BASE_DIR, "data")
GEOSPATIAL_DIR = os.path.join(DATA_DIR, "geospatial")


class InterBasinTransferProblem(ElementwiseProblem):
    """
    4-Objective Optimization Problem for Ken-Betwa Inter-Basin Transfer:
    f1: Minimize Agricultural & Municipal Drought Deficit (MCM^2)
    f2: Minimize Flood Risk & Reservoir Surcharge (MCM)
    f3: Minimize Pumping Energy & Construction Capital Cost ($k)
    f4: Minimize Panna Tiger Reserve E-Flow Deficit (MCM^2)
    
    Decision Variables (14 dimensions):
    - x[0:12]: Monthly canal diversion fraction (0.0 to 1.0 of max canal capacity)
    - x[12]: Daudhan target flood rule curve cushion (0.60 to 0.95 of gross capacity)
    - x[13]: Canal capacity sizing multiplier (0.5 to 1.5 of base 72 m3/s)
    """

    def __init__(self, climate_scenario: str = "NORMAL"):
        self.climate_scenario = climate_scenario
        
        # Pre-generate 1-year monthly hydrology inputs
        clim = ClimateScenarioGenerator.generate_annual_series(scenario=climate_scenario, years=1, seed=2026)
        sim = HydrologicalSimulator()
        self.inflow_records = sim.run_inflows(clim).to_dict(orient="records")
        
        # Monthly base demands
        self.demands = {
            "DEMAND_IRR_MP": 95.8,      # 1150 MCM / 12
            "DEMAND_IRR_UP": 79.2,      # 950 MCM / 12
            "DEMAND_DRINKING": 29.2,    # 350 MCM / 12
            "DEMAND_EFLOW_PANNA": 35.0  # 420 MCM / 12
        }

        # 14 decision variables
        # 12 monthly canal transfer fractions + 1 flood rule curve + 1 canal capacity multiplier
        xl = np.array([0.0] * 12 + [0.60, 0.50], dtype=float)
        xu = np.array([1.0] * 12 + [0.95, 1.50], dtype=float)

        super().__init__(
            n_var=14,
            n_obj=4,
            n_ieq_constr=1,  # 1 inequality constraint: Annual transfer <= 1074 MCM
            xl=xl,
            xu=xu
        )

    def _evaluate(self, x, out, *args, **kwargs):
        monthly_transfer_fractions = x[:12]
        daudhan_rule_cushion = x[12]
        canal_size_mult = x[13]

        # Initialize fresh digital twin
        twin = WaterTwinGraph.from_geospatial(GEOSPATIAL_DIR)
        base_canal_cap = twin.edges_data["CANAL_KB_LINK"].max_capacity_mcm
        twin.edges_data["CANAL_KB_LINK"].max_capacity_mcm = base_canal_cap * canal_size_mult

        tot_drought_deficit_sq = 0.0
        tot_flood_spill = 0.0
        tot_energy_kwh = 0.0
        tot_eflow_deficit_sq = 0.0
        tot_water_transferred = 0.0

        for m_idx, row in enumerate(self.inflow_records):
            m_num = row["month_of_year"]
            month_of_year = m_num - 1
            cmd_transfer = monthly_transfer_fractions[month_of_year] * twin.edges_data["CANAL_KB_LINK"].max_capacity_mcm
            monthly_demands = get_monthly_demands(m_num)

            inflows = {
                "KEN_HEADWATERS": row["KEN_HEADWATERS"],
                "RES_DAUDHAN": row["RES_DAUDHAN"],
                "BETWA_HEADWATERS": row["BETWA_HEADWATERS"],
                "RES_RAJGHAT": row["RES_RAJGHAT"],
                "RES_MATATILA": row["RES_MATATILA"],
                "RES_PARICHHA": row["RES_PARICHHA"]
            }

            res = twin.step(
                inflows=inflows,
                demands=monthly_demands,
                canal_transfer_mcm=cmd_transfer
            )

            # Accumulate metrics
            agri_deficit = res["mp_irr_deficit"] + res["up_irr_deficit"] + res["drinking_deficit"]
            tot_drought_deficit_sq += agri_deficit ** 2
            
            # Flood risk: spill + surcharge above rule target
            daudhan_cap = twin.nodes_data["RES_DAUDHAN"].gross_capacity_mcm
            surcharge = max(0.0, res["daudhan_storage"] - daudhan_rule_cushion * daudhan_cap)
            tot_flood_spill += res["total_flood_spill"] + 0.1 * surcharge
            
            tot_energy_kwh += res["canal_energy_kwh"]
            tot_eflow_deficit_sq += res["panna_eflow_deficit"] ** 2
            tot_water_transferred += res["canal_transfer"]

        # Objective 1: Drought Deficit (MCM^2)
        f1 = tot_drought_deficit_sq
        
        # Objective 2: Flood Surcharge & Spill (MCM)
        f2 = tot_flood_spill
        
        # Objective 3: Cost ($k) = Pumping electricity cost + Canal annualized construction cost
        # Electricity at $0.08 / kWh + Capital amortization of canal width scaling
        elec_cost_k = (tot_energy_kwh * 0.08) / 1000.0
        cap_cost_k = 250.0 * (canal_size_mult ** 1.3)  # Capital scaling power law
        f3 = elec_cost_k + cap_cost_k
        
        # Objective 4: Ecological Flow Deficit (MCM^2)
        f4 = tot_eflow_deficit_sq

        # Constraint 1: NWDA DPR limit on maximum annual transfer (<= 1074 MCM)
        # g <= 0 -> tot_water_transferred - 1074 <= 0
        g1 = tot_water_transferred - 1074.0

        out["F"] = [f1, f2, f3, f4]
        out["G"] = [g1]


def run_optimization(
    scenario: str = "NORMAL",
    pop_size: int = 40,
    n_gen: int = 25,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Executes NSGA-II multi-objective genetic algorithm and returns Pareto results.
    """
    print(f"Starting NSGA-II optimization for scenario '{scenario}' ({pop_size} pop, {n_gen} gen)...")
    problem = InterBasinTransferProblem(climate_scenario=scenario)

    algorithm = NSGA2(
        pop_size=pop_size,
        sampling=FloatRandomSampling(),
        crossover=SBX(prob=0.9, eta=15),
        mutation=PM(eta=20),
        eliminate_duplicates=True
    )

    termination = get_termination("n_gen", n_gen)

    res = minimize(
        problem,
        algorithm,
        termination,
        seed=seed,
        save_history=False,
        verbose=False
    )

    pareto_f = res.F
    pareto_x = res.X

    # Filter feasible solutions
    feasible_mask = (res.G[:, 0] <= 1e-3) if res.G is not None else np.ones(len(pareto_f), dtype=bool)
    if np.any(feasible_mask):
        valid_f = pareto_f[feasible_mask]
        valid_x = pareto_x[feasible_mask]
    else:
        valid_f = pareto_f
        valid_x = pareto_x

    # Identify Knee / Best-Compromise solution using normalized Euclidean distance to ideal point
    norm_f = (valid_f - valid_f.min(axis=0)) / (valid_f.max(axis=0) - valid_f.min(axis=0) + 1e-6)
    distances_to_ideal = np.linalg.norm(norm_f, axis=1)
    knee_idx = int(np.argmin(distances_to_ideal))

    knee_solution = {
        "solution_index": knee_idx,
        "objectives": {
            "drought_deficit_sq": round(float(valid_f[knee_idx, 0]), 2),
            "flood_risk_mcm": round(float(valid_f[knee_idx, 1]), 2),
            "total_cost_k_usd": round(float(valid_f[knee_idx, 2]), 2),
            "eflow_deficit_sq": round(float(valid_f[knee_idx, 3]), 2)
        },
        "transfer_schedule_fraction": [round(float(v), 3) for v in valid_x[knee_idx, :12]],
        "daudhan_rule_cushion": round(float(valid_x[knee_idx, 12]), 3),
        "canal_size_multiplier": round(float(valid_x[knee_idx, 13]), 3)
    }

    # Format Pareto Front items for frontend visualization
    pareto_points = []
    for i in range(len(valid_f)):
        pareto_points.append({
            "id": i,
            "f1_drought_deficit": round(float(valid_f[i, 0]), 1),
            "f2_flood_risk": round(float(valid_f[i, 1]), 1),
            "f3_cost_k_usd": round(float(valid_f[i, 2]), 1),
            "f4_eflow_deficit": round(float(valid_f[i, 3]), 1),
            "canal_mult": round(float(valid_x[i, 13]), 2),
            "is_knee": (i == knee_idx)
        })

    # Benchmark against No-Transfer baseline
    baseline_problem = InterBasinTransferProblem(climate_scenario=scenario)
    no_transfer_x = np.array([0.0] * 12 + [0.85, 1.0], dtype=float)
    no_transfer_out = {}
    baseline_problem._evaluate(no_transfer_x, no_transfer_out)
    baseline_f = no_transfer_out["F"]

    output_payload = {
        "scenario": scenario,
        "population_size": pop_size,
        "generations": n_gen,
        "pareto_solutions_count": len(valid_f),
        "knee_solution": knee_solution,
        "baseline_no_transfer": {
            "drought_deficit_sq": round(float(baseline_f[0]), 2),
            "flood_risk_mcm": round(float(baseline_f[1]), 2),
            "total_cost_k_usd": round(float(baseline_f[2]), 2),
            "eflow_deficit_sq": round(float(baseline_f[3]), 2)
        },
        "pareto_front": pareto_points
    }

    out_file = os.path.join(DATA_DIR, f"optimization_pareto_{scenario.lower()}.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(output_payload, f, indent=2)
    print(f"Pareto results successfully saved to {out_file}")

    return output_payload


if __name__ == "__main__":
    run_optimization(scenario="NORMAL", pop_size=40, n_gen=25)
