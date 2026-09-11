"""
Hydrological Simulation Engine — Simplified SWAT/HEC-HMS Surrogate Model
Generates daily/monthly rainfall-runoff, catchment inflows, and PET using
calibrated SCS-CN and two-layer soil moisture deficit models.
"""

import os
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIMATE_DIR = os.path.join(BASE_DIR, "data", "climate")
os.makedirs(CLIMATE_DIR, exist_ok=True)

# Monthly historical rainfall distribution fractions for Central India (IMD normals)
# Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec
MONSOON_MONTH_WEIGHTS = np.array([
    0.012, 0.014, 0.009, 0.006, 0.012,
    0.135, 0.330, 0.295, 0.145, 0.030,
    0.005, 0.007
])

# Monthly average Potential Evapotranspiration (PET) in mm for Bundelkhand
MONTHLY_PET_MM = np.array([
    72.0, 95.0, 155.0, 210.0, 245.0, 215.0,
    140.0, 125.0, 130.0, 125.0, 88.0, 68.0
])


class HydrologicalModel:
    """
    Conceptual Rainfall-Runoff Model (SCS-CN + Soil Reservoir Bucket).
    Simulates catchment runoff feeding into river network nodes.
    """

    def __init__(
        self,
        catchment_area_sqkm: float,
        curve_number: float = 70.0,
        baseflow_fraction: float = 0.08,
        soil_capacity_mm: float = 200.0
    ):
        self.area_sqkm = catchment_area_sqkm
        self.cn = curve_number
        self.baseflow_frac = baseflow_fraction
        self.soil_capacity_mm = soil_capacity_mm
        
        # State variables
        self.soil_moisture_mm = 0.30 * soil_capacity_mm  # Initial moisture
        self.groundwater_store_mm = 10.0

        # Calculate potential maximum retention S (mm)
        # S = (25400 / CN) - 254
        self.s_retention = (25400.0 / self.cn) - 254.0
        self.initial_abstraction = 0.20 * self.s_retention

    def step(self, rainfall_mm: float, pet_mm: float) -> Tuple[float, float, float]:
        """
        Calculates monthly runoff volume for given precipitation and PET.
        
        Returns:
            Tuple of (total_runoff_mcm, actual_et_mm, soil_moisture_mm)
        """
        # 1. Soil moisture adjustment on retention S
        moisture_ratio = self.soil_moisture_mm / self.soil_capacity_mm
        adjusted_s = self.s_retention * (1.2 - 0.5 * moisture_ratio)
        ia = 0.20 * adjusted_s

        # 2. Surface runoff via modified monthly SCS-CN equation
        if rainfall_mm > ia:
            q_surface_mm = ((rainfall_mm - ia) ** 2) / (rainfall_mm - ia + 2.0 * adjusted_s)
        else:
            q_surface_mm = 0.0

        # 3. Infiltration into soil
        infiltration_mm = max(0.0, rainfall_mm - q_surface_mm)
        
        # 4. Actual Evapotranspiration
        aet_mm = min(pet_mm, self.soil_moisture_mm + infiltration_mm)
        
        # 5. Soil moisture balance
        net_soil_water = self.soil_moisture_mm + infiltration_mm - aet_mm
        recharge_mm = 0.0
        if net_soil_water > self.soil_capacity_mm:
            recharge_mm = net_soil_water - self.soil_capacity_mm
            self.soil_moisture_mm = self.soil_capacity_mm
        else:
            self.soil_moisture_mm = max(0.0, net_soil_water)

        # 6. Baseflow from groundwater
        self.groundwater_store_mm += recharge_mm
        q_base_mm = self.baseflow_frac * self.groundwater_store_mm
        self.groundwater_store_mm -= q_base_mm

        # 7. Total Runoff Depth (mm) to Volume (MCM)
        # 1 mm depth over 1 sqkm = 1,000 m3 = 0.001 MCM
        total_runoff_mm = q_surface_mm + q_base_mm
        runoff_volume_mcm = total_runoff_mm * self.area_sqkm * 1e-3

        return runoff_volume_mcm, aet_mm, self.soil_moisture_mm


class ClimateScenarioGenerator:
    """
    Generates realistic 12-month to 60-month climate series for Ken and Betwa basins.
    """

    @staticmethod
    def generate_annual_series(
        scenario: str = "NORMAL",
        years: int = 1,
        seed: int = 42
    ) -> Dict[str, Any]:
        """
        Generates synthetic monthly rainfall and PET time series.
        
        Scenarios:
            - NORMAL: Average monsoon (~1,080 mm Ken, ~840 mm Betwa)
            - DROUGHT: Severe deficit (~560 mm Ken, ~420 mm Betwa)
            - FLOOD: Surplus monsoon (+40%, ~1,520 mm Ken, ~1,180 mm Betwa)
        """
        rng = np.random.default_rng(seed)
        total_months = years * 12

        # Base annual rainfall by basin
        if scenario.upper() == "DROUGHT":
            base_ken_annual = 560.0
            base_betwa_annual = 420.0
            anomaly_mult = 0.60
        elif scenario.upper() == "FLOOD":
            base_ken_annual = 1520.0
            base_betwa_annual = 1180.0
            anomaly_mult = 1.45
        else:  # NORMAL
            base_ken_annual = 1080.0
            base_betwa_annual = 840.0
            anomaly_mult = 1.0

        ken_rainfall = []
        betwa_rainfall = []
        pet_series = []
        month_indices = []

        for y in range(years):
            # Stochastic yearly fluctuation (+/- 8%)
            y_noise_k = rng.normal(1.0, 0.06)
            y_noise_b = rng.normal(1.0, 0.07)
            
            for m in range(12):
                month_indices.append(y * 12 + m + 1)
                weight = MONSOON_MONTH_WEIGHTS[m]
                
                # Monthly noise
                m_noise_k = max(0.1, rng.normal(1.0, 0.12))
                m_noise_b = max(0.1, rng.normal(1.0, 0.14))

                rf_k = base_ken_annual * weight * y_noise_k * m_noise_k
                rf_b = base_betwa_annual * weight * y_noise_b * m_noise_b

                # In flood years, add peak cloudburst in July/August
                if scenario.upper() == "FLOOD" and m in [6, 7]:
                    rf_k += rng.uniform(80.0, 160.0)
                    rf_b += rng.uniform(60.0, 120.0)

                ken_rainfall.append(round(float(rf_k), 1))
                betwa_rainfall.append(round(float(rf_b), 1))
                pet_series.append(round(float(MONTHLY_PET_MM[m]), 1))

        return {
            "scenario": scenario.upper(),
            "years": years,
            "months": month_indices,
            "ken_rainfall_mm": ken_rainfall,
            "betwa_rainfall_mm": betwa_rainfall,
            "pet_mm": pet_series
        }


class HydrologicalSimulator:
    """
    Drives the complete digital twin through multi-year hydrological time series.
    """

    def __init__(self):
        # Catchment models for each hydraulic node
        # Daudhan Dam catchment: 19,500 km2
        self.ken_model = HydrologicalModel(catchment_area_sqkm=19500.0, curve_number=72.0)
        # Rajghat Dam catchment: 17,000 km2
        self.betwa_rajghat_model = HydrologicalModel(catchment_area_sqkm=17000.0, curve_number=68.0)
        # Matatila intermediate catchment: 3,720 km2
        self.matatila_inter_model = HydrologicalModel(catchment_area_sqkm=3720.0, curve_number=70.0)
        # Parichha intermediate catchment: 1,780 km2
        self.parichha_inter_model = HydrologicalModel(catchment_area_sqkm=1780.0, curve_number=70.0)

    def run_inflows(self, climate_data: Dict[str, Any]) -> pd.DataFrame:
        """
        Runs rainfall-runoff simulation across all sub-catchments.
        Returns DataFrame of monthly inflows (MCM) for each reservoir head.
        """
        months = climate_data["months"]
        k_rf = climate_data["ken_rainfall_mm"]
        b_rf = climate_data["betwa_rainfall_mm"]
        pet = climate_data["pet_mm"]

        records = []
        for i, m in enumerate(months):
            # Month of year 1..12
            m_of_year = (m - 1) % 12 + 1
            
            # Ken basin runoff (feeds Daudhan)
            ken_inflow_mcm, _, _ = self.ken_model.step(k_rf[i], pet[i])
            # Betwa Rajghat runoff
            rajghat_inflow_mcm, _, _ = self.betwa_rajghat_model.step(b_rf[i], pet[i])
            # Matatila intermediate runoff
            matatila_inflow_mcm, _, _ = self.matatila_inter_model.step(b_rf[i], pet[i])
            # Parichha intermediate runoff
            parichha_inflow_mcm, _, _ = self.parichha_inter_model.step(b_rf[i], pet[i])

            # Headwater split: 80% upstream headwaters, 20% direct lake catchment
            records.append({
                "month_index": m,
                "month_of_year": m_of_year,
                "ken_rainfall_mm": k_rf[i],
                "betwa_rainfall_mm": b_rf[i],
                "pet_mm": pet[i],
                "KEN_HEADWATERS": round(ken_inflow_mcm * 0.85, 2),
                "RES_DAUDHAN": round(ken_inflow_mcm * 0.15, 2),
                "BETWA_HEADWATERS": round(rajghat_inflow_mcm * 0.85, 2),
                "RES_RAJGHAT": round(rajghat_inflow_mcm * 0.15, 2),
                "RES_MATATILA": round(matatila_inflow_mcm, 2),
                "RES_PARICHHA": round(parichha_inflow_mcm, 2)
            })

        return pd.DataFrame(records)


def save_precomputed_scenarios():
    """Generates and saves standard 36-month reference scenarios."""
    scenarios = {}
    for sc in ["NORMAL", "DROUGHT", "FLOOD"]:
        clim = ClimateScenarioGenerator.generate_annual_series(scenario=sc, years=3, seed=101)
        sim = HydrologicalSimulator()
        inflows_df = sim.run_inflows(clim)
        scenarios[sc] = {
            "climate": clim,
            "inflows": inflows_df.to_dict(orient="records")
        }

    out_path = os.path.join(CLIMATE_DIR, "climate_scenarios.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(scenarios, f, indent=2)
    print(f"Precomputed climate scenarios saved to {out_path}")


if __name__ == "__main__":
    save_precomputed_scenarios()
