# 03: Hydrological Simulation — Rainfall-Runoff & Climate Modeling

This document describes the **Hydrological Simulation** module (`simulation/hydrology.py`). It acts as a surrogate for complex hydrological software like SWAT (Soil & Water Assessment Tool) or HEC-HMS, generating the actual river inflows and weather patterns that drive our water digital twin.

---

## 1. What This Module Does

To test whether the Ken-Betwa canal works in both severe droughts and massive monsoon floods, we cannot rely on a single snapshot of water levels. We need realistic multi-year climate time series.

The Hydrological Simulation module:
1. Simulates **Southwest Indian Monsoon Seasonality** (June to October, which accounts for ~85% of annual rainfall in Central India).
2. Converts rainfall into **catchment runoff** using a physically-based **SCS-CN (Soil Conservation Service Curve Number)** combined with a two-layer soil moisture deficit model.
3. Calculates **Potential Evapotranspiration (PET)** across Bundelkhand to account for reservoir evaporation losses during hot summer heatwaves (peaking in May at ~245 mm/month).
4. Generates three standardized climate scenarios:
   - **Normal Monsoon**: Typical 10-year historical baseline (~1,080 mm/yr in Ken, ~840 mm/yr in Betwa).
   - **Severe Bundelkhand Drought**: Extreme rainfall deficit (-45%), representing historic droughts like 2002 or 2015-16.
   - **Extreme Flood Shock**: Excessive monsoon surge (+45%) with cloudburst events in July/August.

---

## 2. Water Balance & Runoff Mechanism

```mermaid
flowchart TD
    Rain[Rainfall P in mm] --> SoilCheck{Is P > Ia ?}
    SoilCheck -->|No| Retention[All Infiltrates Soil / Evaporates]
    SoilCheck -->|Yes| DirectRunoff[Direct Surface Runoff Q_surf]
    
    DirectRunoff --> RiverChannel[Catchment Runoff Volume in MCM]
    Retention --> SoilMoist[Soil Moisture Store]
    SoilMoist --> AET[Actual Evapotranspiration]
    SoilMoist --> GW[Groundwater Recharge]
    GW --> Baseflow[Baseflow Q_base]
    Baseflow --> RiverChannel
    
    RiverChannel --> Headwaters[Headwaters & Reservoirs Inflow]
```

### Governing Equations

#### 1. Potential Maximum Retention ($S$)
Given the soil and land-use Curve Number ($CN \approx 74 - 78$ for Bundelkhand clay-loam and scrub soils):
$$S = \frac{25400}{CN} - 254 \quad [\text{mm}]$$

#### 2. Initial Abstraction ($I_a$)
Accounting for canopy interception, depression storage, and initial infiltration before runoff begins:
$$I_a = 0.20 \times S \quad [\text{mm}]$$

#### 3. Surface Runoff Depth ($Q_{surf}$)
$$Q_{surf} = \begin{cases} \frac{(P - I_a)^2}{P - I_a + S} & \text{if } P > I_a \\ 0 & \text{if } P \le I_a \end{cases}$$

#### 4. Runoff Volume to MCM Conversion
Given catchment drainage area $A$ (in km²):
$$V_{\text{runoff}} = (Q_{surf} + Q_{base}) \times A \times 10^{-3} \quad [\text{MCM}]$$

---

## 3. Inputs & Outputs

```
+------------------------------------+
|               INPUTS               |
| - Climate Scenario (Normal/Drought)|
| - Catchment Areas (km²)            |
| - Soil Curve Numbers (CN)          |
| - Monthly PET distribution (mm)    |
+------------------------------------+
                  |
                  v
    [HydrologicalSimulator.run_inflows]
                  |
                  v
+------------------------------------+
|              OUTPUTS               |
| - Monthly rainfall series (mm)     |
| - Ken Headwaters inflow (MCM)      |
| - Daudhan Dam direct inflow (MCM)  |
| - Rajghat Dam inflow (MCM)         |
| - Matatila & Parichha inflow (MCM) |
| - data/climate/climate_scenarios.json
+------------------------------------+
```

---

## 4. Modeling Assumptions & Limitations

1. **Lumped Catchment Resolution**: Catchments are lumped per reservoir head rather than partitioned into hundreds of sub-basins.
2. **Monthly Timestep Aggregation**: Cloudbursts and flash flood peaks are aggregated into monthly discharge totals.
3. **Snowpack / Glacial Absence**: Both Ken and Betwa are rainfed peninsular rivers originating in the Vindhyan hills, so zero glacial melt is assumed.

---

## 5. How to Run and Test

Generate new climate scenarios:
```bash
python simulation/hydrology.py
```

Run automated hydrology unit tests:
```bash
pytest tests/test_hydrology.py -v
```
