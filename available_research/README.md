# Available Research & Official Government of India Repository

This directory archives official **Government of India (GoI)** technical documents, statutory assessments, **peer-reviewed academic papers**, and **real meteorological/engineering datasets** used to calibrate and validate the **Ken-Betwa Inter-Basin Water Transfer Digital Twin**.

---

## 📁 Directory Contents

### 1. `govt_of_india/` — Official Government of India Documents & Briefs
- **[KBLPA_Work_Plan_2026_27_Final.pdf](./govt_of_india/KBLPA_Work_Plan_2026_27_Final.pdf)** — Official Ken-Betwa Link Project Authority (KBLPA) Work Plan presentation (PDF, `kblpa.gov.in`).
- **[KBLPA_PIB_Official_Press_Release.pdf](./govt_of_india/KBLPA_PIB_Official_Press_Release.pdf)** — Press Information Bureau (PIB) official Cabinet approval & milestone release (`kblpa.gov.in` / `pib.gov.in`).
- **[KBLPA_Official_FAQs.pdf](./govt_of_india/KBLPA_Official_FAQs.pdf)** — Official KBLPA Frequently Asked Questions on Ken-Betwa hydrology, R&R, and clearances (`kblpa.gov.in`).
- **[NWDA_KBLP_DPR_Summary.md](./govt_of_india/NWDA_KBLP_DPR_Summary.md)** — Verified hydrological yield (`6,590 MCM`), statutory e-flow (`494 MCM`), canal transfer (`1,074 MCM`), Daudhan Dam (`2,853 MCM` gross / `2,683.74 MCM` live), Phase-I & Phase-II specifications.
- **[CWC_Hydrology_and_Reservoirs_Data.md](./govt_of_india/CWC_Hydrology_and_Reservoirs_Data.md)** — Central Water Commission (CWC) Betwa cascade reservoir parameters (Rajghat, post-sedimentation Matatila, Parichha) & CWC HO/FF gauge stations (Banda, Shahjina, Hamirpur, Chillaghat, Madla).
- **[WII_NBWL_CEC_Panna_Ecological_Assessment.md](./govt_of_india/WII_NBWL_CEC_Panna_Ecological_Assessment.md)** — Wildlife Institute of India (WII) Integrated Landscape Management Plan (ILMP), NBWL clearance, Supreme Court CEC & NGT e-flow scrutiny for Panna Tiger Reserve.

### 2. `academic_papers/` — Peer-Reviewed Literature & Open-Access PDFs
- **[Academic_Literature_Review.md](./academic_papers/Academic_Literature_Review.md)** — Annotated bibliography with DOIs covering SWAT Betwa/Ken modeling (Suryavanshi et al., Chaube, Gosain/NIH), NSGA-II IBWT optimization (`10.3390/w11061159`, `10.3389/feart.2021.664201`, `10.1007/s11269-014-0541-2`), and SANDRP critiques.
- **[arXiv_2307.05643_Transformer_DRL_Multiobjective_Reservoir.pdf](./academic_papers/arXiv_2307.05643_Transformer_DRL_Multiobjective_Reservoir.pdf)** — Multiobjective reservoir optimization via Deep Reinforcement Learning.
- **[arXiv_2403.04195_Fill_and_Spill_DRL_Reservoir_Control.pdf](./academic_papers/arXiv_2403.04195_Fill_and_Spill_DRL_Reservoir_Control.pdf)** — Continuous-action policy gradient DRL for reservoir operation & flood control.
- **[arXiv_2012.03822_Efficient_Reservoir_Management_DRL.pdf](./academic_papers/arXiv_2012.03822_Efficient_Reservoir_Management_DRL.pdf)** — Model-free DRL coupled with hydrological inflow simulation.

### 3. `datasets/` — Calibrated Real-World Engineering & Climate Datasets
- **[bundelkhand_era5_2001_2024.csv](./datasets/bundelkhand_era5_2001_2024.csv)** — 24-year (2001–2024, 288 months × 3 stations) monthly precipitation (mm), FAO-56 reference evapotranspiration `ET0` (mm), and mean temperature (°C) from Open-Meteo ERA5 Reanalysis for `KEN_DAUDHAN`, `BETWA_RAJGHAT`, and `BETWA_MATATILA`.
- **[kblp_reservoirs_specs.csv](./datasets/kblp_reservoirs_specs.csv)** — Structured engineering specification table for Phase-I & Phase-II dams and barrages (`Daudhan`, `Rajghat`, `Matatila`, `Parichha`, `Lower Orr`, `Kotha Barrage`).
