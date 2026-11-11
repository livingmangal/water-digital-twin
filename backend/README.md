# Backend Service — Ken-Betwa Digital Twin API

Standalone **FastAPI** REST backend serving geospatial layers, SCS-CN hydrological simulations, NSGA-II Pareto results, online PPO RL dispatch, live Open-Meteo weather, Mapbox config, and `available_research/` files.

## Run Locally (from project root)
```powershell
python -m uvicorn backend.main:app --reload --port 8000
```
- API Root: `http://localhost:8000/`
- Interactive Swagger Docs: `http://localhost:8000/docs`
- Optional single-port UI mode (serves `../frontend/dist` at `/`): set `SERVE_FRONTEND=1` before running `uvicorn`.
