# Frontend App — Ken-Betwa Digital Twin UI

Standalone **React + Vite + Tailwind CSS + Radix UI + Mapbox (`react-map-gl`) + Recharts + Zustand** application.

## Run Locally
```powershell
cd frontend
npm install
npm run dev
```
Open **`http://localhost:5173`**. During development, `/api/*` and `/research-files/*` proxy automatically to `http://127.0.0.1:8000` (configured in `vite.config.js`).

## Separate Deployment
Set `VITE_API_BASE_URL` (see `.env.example`) to your backend origin before building:
```powershell
npm run build
```
