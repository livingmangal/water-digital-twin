# Academic Literature Review — Ken-Betwa Hydrology, Inter-Basin Optimization & Deep RL Reservoir Control

This document synthesizes the peer-reviewed scientific literature and technical studies underpinning our **Ken-Betwa Inter-Basin Water Transfer Digital Twin**.

---

## 1. Ken & Betwa Basin Hydrological Modeling & Climate Trends

### 1.1 Hydrological Simulation of the Betwa River Basin Using SWAT
- **Citation:** Suryavanshi, S., Pandey, A., & Chaube, U. C. (2017). *Hydrological simulation of the Betwa River basin (India) using the SWAT model.* **Hydrological Sciences Journal**, Taylor & Francis, 62(6), 960–978.
- **DOI:** [10.1080/02626667.2016.1271420](https://doi.org/10.1080/02626667.2016.1271420)
- **Key Contributions:**
  - Calibrates and validates the Soil and Water Assessment Tool (SWAT) across the ~43,500 km² Betwa River basin (matching our `43,895 km²` catchment delineation).
  - Quantifies seasonal water budgets, surface runoff, evapotranspiration, and baseflow, demonstrating extreme monsoon concentration and dry-season water deficits across Bundelkhand.

### 1.2 Long-Term Climatic Trends in the Betwa Basin
- **Citation:** Suryavanshi, S., Pandey, A., Chaube, U. C., & Joshi, N. (2014). *Long-term historic changes in climatic variables of Betwa Basin, India.* **Theoretical and Applied Climatology**, 117, 405–418.
- **DOI:** [10.1007/s00704-013-1013-y](https://doi.org/10.1007/s00704-013-1013-y)
- **Key Contributions:**
  - Analyzes multi-decade IMD rainfall and temperature trends across Bundelkhand, showing rising potential evapotranspiration (PET) and increasing monsoon variability/drought clustering (2002, 2007, 2015).

### 1.3 Regional-Scale Hydrologic Modeling of the Ganga Sub-Basins (Ken & Betwa)
- **Citation:** Anand, J., Gosain, A. K., & Khosa, R. (2018). *Regional scale hydrologic modeling for prediction of water balance, analysis of trends in streamflow... The case study of the Ganga river basin.* **Journal of Hydrology: Regional Studies** (and related CMIP6 LULC-SWAT updates).
- **Key Contributions:**
  - IIT Delhi / NIH Roorkee hydrological modeling framework assessing surplus-deficit water balances and CMIP6 climate change projections across Ganga tributaries including Ken and Betwa.

### 1.4 Construction, Governance & Independent Hydrological Critiques
- **Jain, R., Goyal, R., & Goldar, D. (2022):** *Ken-Betwa River Link A Boon to India in Construction Sector*, **Journal of Real Estate, Construction & Management** — evaluates civil works, concrete-lined canal conveyance, and infrastructure economics.
- **SANDRP (South Asia Network on Dams, Rivers and People):** Critical assessments of 75% dependable surplus assumptions at Daudhan, consecutive drought year risks, and Panna Tiger Reserve downstream flow preservation.

---

## 2. Multi-Objective Optimization (NSGA-II) for Inter-Basin Water Transfer

### 2.1 Improved NSGA-II for Hanjiang-to-Wei Inter-Basin Transfer
- **Citation:** *Multi-objective optimal operations using improved NSGA-II for inter-basin water transfer (Hanjiang to Wei River Diversion Project).* **Water** (MDPI), 2019, 11(6), 1159.
- **DOI:** [10.3390/w11061159](https://doi.org/10.3390/w11061159)
- **Relevance to This Twin:** Demonstrates how NSGA-II balances conflicting pumping energy/cost, recipient water supply reliability, and ecological water supply in tunnel-and-canal inter-basin networks.

### 2.2 Joint Dispatching Rules via NSGA-II (Datong-Huangshui IBWT)
- **Citation:** *Joint-dispatching rules optimized via NSGA-II for inter-basin water transfer-supply systems.* **Frontiers in Earth Science**, 2021.
- **DOI:** [10.3389/feart.2021.664201](https://doi.org/10.3389/feart.2021.664201)
- **Relevance to This Twin:** Formulates coupled transfer, diversion, and supply rule curves to resolve donor vs. recipient allocation conflicts.

### 2.3 Water Transfer Triggering Mechanisms
- **Citation:** *Water transfer triggering mechanisms and multi-reservoir operational coordination.* **Water Resources Management**, Springer, 2014.
- **DOI:** [10.1007/s11269-014-0541-2](https://doi.org/10.1007/s11269-014-0541-2)

---

## 3. Deep Reinforcement Learning (PPO / DRL) for Adaptive Reservoir Control
*(Full open-access PDFs archived in this folder)*

1. **Multiobjective Hydropower Reservoir Operation Optimization with Transformer-Based Deep Reinforcement Learning** (`arXiv:2307.05643` — [PDF](./arXiv_2307.05643_Transformer_DRL_Multiobjective_Reservoir.pdf))
   - Balances competing power, flood control, and ecological objectives using attention/actor-critic DRL policies.
2. **Fill-and-Spill: Deep Reinforcement Learning Policy Gradient Methods for Reservoir Operation Decision and Control** (`arXiv:2403.04195` — [PDF](./arXiv_2403.04195_Fill_and_Spill_DRL_Reservoir_Control.pdf))
   - Demonstrates continuous-action policy gradient methods overcoming the curse of dimensionality in stochastic reservoir control.
3. **Efficient Reservoir Management through Deep Reinforcement Learning** (`arXiv:2012.03822` — [PDF](./arXiv_2012.03822_Efficient_Reservoir_Management_DRL.pdf))
   - Integrates inflow simulators with model-free DRL to optimize upstream–downstream dam releases and flood attenuation.

---

## 4. Research Synthesis: How This Project Advances Prior Work
| Prior Literature Limitation | How This Digital Twin Solves It |
|---|---|
| Static 75%-dependable averages fail in consecutive droughts | Tests policies against real 2001–2024 ERA5 drought (`2002`, `2007`, `2015`) & flood (`2019`, `2022`) years |
| SWAT / WEAP models lack real-time adaptive gate control | Couples SCS-CN runoff + NetworkX mass-balance twin with NSGA-II (offline) and PPO RL (online reactive dispatch) |
| Environmental flows treated as static annual totals | Enforces seasonal Panna Tiger Reserve e-flow thresholds (`≥ 25 m³/s` monsoon, `≥ 6 m³/s` lean, `494 MCM/yr` DPR budget) |
| Disconnected spreadsheets & PDFs | Unifies geospatial layers, real-time weather/Maps APIs, Pareto clouds, and AI dispatch in an interactive FastAPI/Leaflet control room |
