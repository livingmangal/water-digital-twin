"""
Hydrological Simulation Engine — Calibrated SCS-CN + Soil Moisture Surrogate Model
Generates monthly rainfall-runoff, catchment inflows, and FAO-56 ET0 using
real 2001-2024 ERA5 Bundelkhand reanalysis & NWDA/CWC 75%-dependable yield calibration.
"""

import os
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIMATE_DIR = os.path.join(BASE_DIR, "data", "climate")
ERA5_FILE = os.path.join(CLIMATE_DIR, "real_bundelkhand_era5.json")
os.makedirs(CLIMATE_DIR, exist_ok=True)

# Real 2001-2024 ERA5 monthly normal rainfall (mm) for Ken (Daudhan) & Betwa (Rajghat)
KEN_MONTHLY_NORMAL_RAIN_MM = np.array([
    20.4, 16.4, 16.4, 7.0, 6.7, 130.2,
    326.8, 284.6, 166.1, 31.5, 7.0, 8.4
])
BETWA_MONTHLY_NORMAL_RAIN_MM = np.array([
    15.2, 13.4, 9.5, 5.7, 9.8, 121.1,
    310.7, 277.5, 158.9, 23.3, 7.2, 6.2
])

# Derived normalized monthly monsoon distribution weights (sums to 1.0)
MONSOON_MONTH_WEIGHTS = KEN_MONTHLY_NORMAL_RAIN_MM / KEN_MONTHLY_NORMAL_RAIN_MM.sum()
BETWA_MONTH_WEIGHTS = BETWA_MONTHLY_NORMAL_RAIN_MM / BETWA_MONTHLY_NORMAL_RAIN_MM.sum()

# Real 2001-2024 ERA5 monthly mean FAO-56 Reference Evapotranspiration (ET0 in mm) at Daudhan
MONTHLY_PET_MM = np.array([
    92.9, 118.1, 178.8, 223.0, 249.6, 190.2,
    114.3, 102.5, 113.3, 131.4, 107.5, 91.5
])

# Bundelkhand seasonal demand profiles (monthly weights summing to 1.0)
# Rabi irrigation peaks Nov-Mar; Kharif supplementary in Jul-Sep; Summer peak in Apr-May
IRR_SEASONAL_WEIGHTS = np.array([
    0.13, 0.13, 0.11, 0.05, 0.04, 0.04,
    0.05, 0.05, 0.06, 0.10, 0.12, 0.12
])
DRINKING_SEASONAL_WEIGHTS = np.array([
    0.075, 0.075, 0.085, 0.095, 0.105, 0.100,
    0.080, 0.075, 0.075, 0.080, 0.080, 0.075
])
# Statutory Panna Tiger Reserve E-Flow (494 MCM/yr: >= 25 m3/s [~65 MCM/mo] Jun-Sep; >= 6 m3/s [~16-30 MCM/mo] Oct-May)
PANNA_EFLOW_MONTHLY_MCM = np.array([
    24.0, 20.0, 18.0, 16.0, 16.0, 65.0,
    85.0, 85.0, 68.0, 42.0, 30.0, 25.0
])  # Sum = 494.0 MCM/yr


def get_monthly_demands(month_of_year: int) -> Dict[str, float]:
    """
    Returns realistic seasonal demands (MCM/month) for month 1..12:
    - MP Irrigation: 1,150 MCM/yr
    - UP Irrigation: 950 MCM/yr
    - Drinking Water (~62 lakh pop): 350 MCM/yr
    - Panna Tiger Reserve Statutory E-Flow: 494 MCM/yr (NWDA/CWC DPR)
    """
    idx = (month_of_year - 1) % 12
    return {
        "DEMAND_IRR_MP": round(float(1150.0 * IRR_SEASONAL_WEIGHTS[idx]), 2),
        "DEMAND_IRR_UP": round(float(950.0 * IRR_SEASONAL_WEIGHTS[idx]), 2),
        "DEMAND_DRINKING": round(float(350.0 * DRINKING_SEASONAL_WEIGHTS[idx]), 2),
        "DEMAND_EFLOW_PANNA": float(PANNA_EFLOW_MONTHLY_MCM[idx]),
    }


class HydrologicalModel:
    """
    Conceptual Rainfall-Runoff Model (SCS-CN + Two-Layer Soil Moisture & Deep Percolation).
    Calibrated to Central Indian Bundelkhand hard-rock catchments (~6,590 MCM 75%-dep yield at Daudhan).
    """

    def __init__(
        self,
        catchment_area_sqkm: float,
        curve_number: float = 65.0,
        baseflow_fraction: float = 0.10,
        soil_capacity_mm: float = 220.0,
        deep_loss_fraction: float = 0.32,
    ):
        self.area_sqkm = catchment_area_sqkm
        self.cn = curve_number
        self.baseflow_frac = baseflow_fraction
        self.soil_capacity_mm = soil_capacity_mm
        self.deep_loss_fraction = deep_loss_fraction

        self.soil_moisture_mm = 0.25 * soil_capacity_mm
        self.groundwater_store_mm = 12.0

        self.s_retention = (25400.0 / self.cn) - 254.0
        self.initial_abstraction = 0.20 * self.s_retention

    def step(self, rainfall_mm: float, pet_mm: float) -> Tuple[float, float, float]:
        """
        Calculates monthly runoff volume (MCM) for given precipitation and PET (mm).
        Returns: (total_runoff_mcm, actual_et_mm, soil_moisture_mm)
        """
        moisture_ratio = self.soil_moisture_mm / self.soil_capacity_mm
        adjusted_s = self.s_retention * (1.2 - 0.5 * moisture_ratio)
        ia = 0.20 * adjusted_s

        if rainfall_mm > ia:
            q_surface_mm = ((rainfall_mm - ia) ** 2) / (rainfall_mm - ia + 2.0 * adjusted_s)
        else:
            q_surface_mm = 0.0

        infiltration_mm = max(0.0, rainfall_mm - q_surface_mm)
        aet_mm = min(pet_mm, self.soil_moisture_mm + infiltration_mm)

        net_soil_water = self.soil_moisture_mm + infiltration_mm - aet_mm
        recharge_mm = 0.0
        if net_soil_water > self.soil_capacity_mm:
            excess = net_soil_water - self.soil_capacity_mm
            recharge_mm = excess * (1.0 - self.deep_loss_fraction)
            self.soil_moisture_mm = self.soil_capacity_mm
        else:
            self.soil_moisture_mm = max(0.0, net_soil_water)

        self.groundwater_store_mm += recharge_mm
        q_base_mm = self.baseflow_frac * self.groundwater_store_mm
        self.groundwater_store_mm -= q_base_mm

        total_runoff_mm = q_surface_mm + q_base_mm
        runoff_volume_mcm = total_runoff_mm * self.area_sqkm * 1e-3

        return runoff_volume_mcm, aet_mm, self.soil_moisture_mm


class ClimateScenarioGenerator:
    """
    Generates or retrieves 12- to 60-month climate series for Ken and Betwa basins
    backed by real 2001-2024 ERA5 Bundelkhand reanalysis observations.
    """

    _era5_cache: Optional[Dict[str, Any]] = None

    @classmethod
    def _load_era5(cls) -> Optional[Dict[str, Any]]:
        if cls._era5_cache is None and os.path.exists(ERA5_FILE):
            with open(ERA5_FILE, "r", encoding="utf-8") as f:
                cls._era5_cache = json.load(f)
        return cls._era5_cache

    @classmethod
    def get_historical_year(cls, year: int) -> Optional[Dict[str, Any]]:
        """Returns observed ERA5 12-month series for a specific historical year (2001-2024)."""
        era5 = cls._load_era5()
        if not era5:
            return None
        ken_rows = [r for r in era5["stations"]["KEN_DAUDHAN"]["monthly"] if r["year"] == year]
        betwa_rows = [r for r in era5["stations"]["BETWA_RAJGHAT"]["monthly"] if r["year"] == year]
        if len(ken_rows) != 12 or len(betwa_rows) != 12:
            return None
        return {
            "scenario": f"HIST_{year}",
            "years": 1,
            "months": list(range(1, 13)),
            "ken_rainfall_mm": [r["rain_mm"] for r in ken_rows],
            "betwa_rainfall_mm": [r["rain_mm"] for r in betwa_rows],
            "pet_mm": [r["et0_mm"] for r in ken_rows],
            "source": f"Open-Meteo ERA5 Observed ({year})",
        }

    @classmethod
    def generate_annual_series(
        cls,
        scenario: str = "NORMAL",
        years: int = 1,
        seed: int = 42,
    ) -> Dict[str, Any]:
        """
        Generates calibrated monthly rainfall and PET time series.
        Supports synthetic scenarios (NORMAL, DROUGHT, FLOOD) calibrated to ERA5 normals
        as well as direct historical years (HIST_2002, HIST_2007, HIST_2015, HIST_2019, HIST_2022, HIST_2023).
        """
        sc_upper = scenario.upper()

        # Check for exact historical year request (e.g. HIST_2015)
        if sc_upper.startswith("HIST_") and years == 1:
            try:
                yr = int(sc_upper.split("_")[1])
                hist = cls.get_historical_year(yr)
                if hist is not None:
                    return hist
            except (IndexError, ValueError):
                pass

        rng = np.random.default_rng(seed)

        if sc_upper == "DROUGHT":
            # Real Bundelkhand severe drought (~2007 / 2015 regime: ~640 mm Ken, ~535 mm Betwa)
            base_ken_annual = 640.0
            base_betwa_annual = 535.0
        elif sc_upper == "FLOOD":
            # Real Bundelkhand extreme flood (~2019 / 2013 regime: ~1,380 mm Ken, ~1,280 mm Betwa)
            base_ken_annual = 1380.0
            base_betwa_annual = 1280.0
        else:  # NORMAL (2001-2024 ERA5 mean)
            base_ken_annual = 1021.5
            base_betwa_annual = 958.4

        ken_rainfall = []
        betwa_rainfall = []
        pet_series = []
        month_indices = []

        for y in range(years):
            y_noise_k = rng.normal(1.0, 0.05)
            y_noise_b = rng.normal(1.0, 0.06)

            for m in range(12):
                month_indices.append(y * 12 + m + 1)
                w_k = MONSOON_MONTH_WEIGHTS[m]
                w_b = BETWA_MONTH_WEIGHTS[m]

                m_noise_k = max(0.15, rng.normal(1.0, 0.10))
                m_noise_b = max(0.15, rng.normal(1.0, 0.12))

                rf_k = base_ken_annual * w_k * y_noise_k * m_noise_k
                rf_b = base_betwa_annual * w_b * y_noise_b * m_noise_b

                if sc_upper == "FLOOD" and m in [6, 7]:
                    rf_k += rng.uniform(70.0, 140.0)
                    rf_b += rng.uniform(55.0, 110.0)

                ken_rainfall.append(round(float(rf_k), 1))
                betwa_rainfall.append(round(float(rf_b), 1))
                pet_series.append(round(float(MONTHLY_PET_MM[m]), 1))

        return {
            "scenario": sc_upper,
            "years": years,
            "months": month_indices,
            "ken_rainfall_mm": ken_rainfall,
            "betwa_rainfall_mm": betwa_rainfall,
            "pet_mm": pet_series,
            "source": "Calibrated to ERA5 2001-2024 & IMD Bundelkhand Normals",
        }


class HydrologicalSimulator:
    """
    Drives the digital twin through multi-year hydrological time series.
    Sub-catchment curve numbers calibrated to NWDA 6,590 MCM 75%-dependable yield at Daudhan.
    """

    def __init__(self):
        # Daudhan Dam catchment: 19,535 km2 (NWDA DPR)
        self.ken_model = HydrologicalModel(catchment_area_sqkm=19535.0, curve_number=64.0)
        # Rajghat Dam catchment: 17,000 km2
        self.betwa_rajghat_model = HydrologicalModel(catchment_area_sqkm=17000.0, curve_number=62.0)
        # Matatila intermediate catchment: 3,720 km2
        self.matatila_inter_model = HydrologicalModel(catchment_area_sqkm=3720.0, curve_number=64.0)
        # Parichha intermediate catchment: 1,780 km2
        self.parichha_inter_model = HydrologicalModel(catchment_area_sqkm=1780.0, curve_number=64.0)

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
            m_of_year = (m - 1) % 12 + 1

            ken_inflow_mcm, _, _ = self.ken_model.step(k_rf[i], pet[i])
            rajghat_inflow_mcm, _, _ = self.betwa_rajghat_model.step(b_rf[i], pet[i])
            matatila_inflow_mcm, _, _ = self.matatila_inter_model.step(b_rf[i], pet[i])
            parichha_inflow_mcm, _, _ = self.parichha_inter_model.step(b_rf[i], pet[i])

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
                "RES_PARICHHA": round(parichha_inflow_mcm, 2),
            })

        return pd.DataFrame(records)


def save_precomputed_scenarios():
    """Generates and saves standard 36-month reference scenarios plus observed historical years."""
    scenarios = {}
    for sc in ["NORMAL", "DROUGHT", "FLOOD"]:
        clim = ClimateScenarioGenerator.generate_annual_series(scenario=sc, years=3, seed=101)
        sim = HydrologicalSimulator()
        inflows_df = sim.run_inflows(clim)
        scenarios[sc] = {
            "climate": clim,
            "inflows": inflows_df.to_dict(orient="records"),
        }

    # Add representative real observed historical Bundelkhand years
    for yr, label in [(2002, "HIST_2002"), (2007, "HIST_2007"), (2015, "HIST_2015"), (2019, "HIST_2019"), (2022, "HIST_2022"), (2023, "HIST_2023")]:
        clim = ClimateScenarioGenerator.get_historical_year(yr)
        if clim:
            sim = HydrologicalSimulator()
            inflows_df = sim.run_inflows(clim)
            scenarios[label] = {
                "climate": clim,
                "inflows": inflows_df.to_dict(orient="records"),
            }

    out_path = os.path.join(CLIMATE_DIR, "climate_scenarios.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(scenarios, f, indent=2)
    print(f"Precomputed calibrated climate scenarios saved to {out_path}")


if __name__ == "__main__":
    save_precomputed_scenarios()
