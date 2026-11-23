import { create } from "zustand";
import { apiUrl } from "@/lib/api";

const ASSET_OWNERS = {
  RES_DAUDHAN: "KBLPA / NWDA",
  RES_RAJGHAT: "Betwa River Board (MP-UP)",
  RES_MATATILA: "UP Irrigation Dept",
  RES_PARICHHA: "UP Irrigation (ICID Heritage)",
  RES_LOWER_ORR: "KBLPA / GoMP (Phase-II)",
  BARRAGE_KOTHA: "KBLPA / GoMP (Phase-II)",
  COMPLEX_BINA: "KBLPA / GoMP (Phase-II)",
  CANAL_KB_LINK: "KBLPA (EPC Phase-I)",
};

export const useTwinStore = create((set, get) => ({
  // Navigation & UI
  activeTab: "overview",
  controlBarOpen: true,
  apiKeyModalOpen: false,

  // Core simulation parameters
  scenario: "NORMAL",
  strategy: "PPO", // NO_TRANSFER | RULE_CURVE | NSGA2 | PPO
  rainfallMultiplier: 1.0,
  month: 7,
  isPlaying: false,
  isLoadingSim: false,

  // Map state
  mapStyle: "mapbox://styles/mapbox/dark-v11", // Switchable: light-v11, streets-v12, dark-v11, satellite-streets-v12
  mapboxToken: localStorage.getItem("kblp_mapbox_token") || "",
  searchQuery: "",
  assetFilter: "All", // All | Donor | Recipient | Phase-II | Pumping
  selectedAsset: null,
  flyToRequest: null, // { lat, lon, zoom, ts }
  layerVisibility: {
    basins: true,
    rivers: true,
    canal: true,
    reservoirs: true,
    phase2: true,
    gauges: true,
    demands: true,
  },

  // Data payloads from backend
  systemStatus: null,
  mapsConfig: null,
  geospatialLayers: null,
  simulationData: null,
  paretoData: null,
  benchmarkData: null,
  historicalClimate: null,
  weatherData: null,
  researchIndex: null,

  // Actions
  setActiveTab: (activeTab) => set({ activeTab }),
  setControlBarOpen: (controlBarOpen) => set({ controlBarOpen }),
  setApiKeyModalOpen: (apiKeyModalOpen) => set({ apiKeyModalOpen }),
  setMapStyle: (mapStyle) => set({ mapStyle }),
  setMapboxToken: (token) => {
    localStorage.setItem("kblp_mapbox_token", token);
    set({ mapboxToken: token });
  },
  setSearchQuery: (searchQuery) => set({ searchQuery }),
  setAssetFilter: (assetFilter) => set({ assetFilter }),
  setSelectedAsset: (selectedAsset) => set({ selectedAsset }),
  flyToAsset: (asset) => {
    if (!asset) return;
    set({
      selectedAsset: asset,
      flyToRequest: {
        lat: asset.lat,
        lon: asset.lon,
        zoom: asset.zoom || 10.5,
        ts: Date.now(),
      },
    });
  },
  toggleLayer: (key) =>
    set((s) => ({
      layerVisibility: { ...s.layerVisibility, [key]: !s.layerVisibility[key] },
    })),

  setScenario: (scenario) => {
    set({ scenario });
    get().runSimulation();
  },
  setStrategy: (strategy) => {
    set({ strategy });
    get().runSimulation();
  },
  setRainfallMultiplier: (rainfallMultiplier, commit = false) => {
    set({ rainfallMultiplier });
    if (commit) get().runSimulation();
  },
  setMonth: (month) => set({ month }),
  togglePlay: () => set((s) => ({ isPlaying: !s.isPlaying })),
  stopPlay: () => set({ isPlaying: false }),

  // Fetch initial payloads
  initializeApp: async () => {
    await Promise.all([
      get().fetchStatus(),
      get().fetchMapsConfig(),
      get().fetchGeospatial(),
      get().fetchWeather(),
      get().fetchPareto(),
      get().fetchBenchmarks(),
      get().fetchHistoricalClimate(),
      get().fetchResearchIndex(),
    ]);
    await get().runSimulation();
  },

  fetchStatus: async () => {
    try {
      const r = await fetch(apiUrl("/api/status"));
      if (r.ok) set({ systemStatus: await r.json() });
    } catch (e) {
      console.error(e);
    }
  },

  fetchMapsConfig: async () => {
    try {
      const r = await fetch(apiUrl("/api/maps/config"));
      if (!r.ok) return;
      const cfg = await r.json();
      const backendToken = cfg.mapbox_token || "";
      const savedToken = localStorage.getItem("kblp_mapbox_token") || "";
      const token = savedToken || backendToken;
      set({
        mapsConfig: cfg,
        mapboxToken: token,
        mapStyle: token
          ? "mapbox://styles/mapbox/streets-v12"
          : "mapbox://styles/mapbox/dark-v11",
      });
    } catch (e) {
      console.error(e);
    }
  },

  fetchGeospatial: async () => {
    try {
      const r = await fetch(apiUrl("/api/geospatial/network"));
      if (r.ok) set({ geospatialLayers: await r.json() });
    } catch (e) {
      console.error(e);
    }
  },

  runSimulation: async () => {
    const { scenario, strategy, rainfallMultiplier } = get();
    set({ isLoadingSim: true });
    try {
      const r = await fetch(
        apiUrl(
          `/api/simulation/run?scenario=${encodeURIComponent(scenario)}&policy=${encodeURIComponent(strategy)}&rainfall_scale=${rainfallMultiplier}`
        )
      );
      if (r.ok) {
        set({ simulationData: await r.json(), isLoadingSim: false });
      } else {
        set({ isLoadingSim: false });
      }
    } catch (e) {
      console.error(e);
      set({ isLoadingSim: false });
    }
  },

  fetchPareto: async () => {
    try {
      const r = await fetch(apiUrl("/api/optimization/pareto?scenario=NORMAL"));
      if (r.ok) set({ paretoData: await r.json() });
    } catch (e) {
      console.error(e);
    }
  },

  fetchBenchmarks: async () => {
    try {
      const r = await fetch(apiUrl("/api/rl/benchmarks"));
      if (r.ok) set({ benchmarkData: await r.json() });
    } catch (e) {
      console.error(e);
    }
  },

  fetchHistoricalClimate: async () => {
    try {
      const r = await fetch(apiUrl("/api/climate/historical"));
      if (r.ok) set({ historicalClimate: await r.json() });
    } catch (e) {
      console.error(e);
    }
  },

  fetchWeather: async () => {
    try {
      const r = await fetch(apiUrl("/api/weather/live"));
      if (r.ok) set({ weatherData: await r.json() });
    } catch (e) {
      console.error(e);
    }
  },

  fetchResearchIndex: async () => {
    try {
      const r = await fetch(apiUrl("/api/research/index"));
      if (r.ok) set({ researchIndex: await r.json() });
    } catch (e) {
      console.error(e);
    }
  },

  // Derived normalized asset list combining GeoJSON + live monthly simulation state
  getAssetRows: () => {
    const { geospatialLayers, simulationData, month } = get();
    if (!geospatialLayers) return [];
    const tsItem = simulationData?.time_series?.[month - 1];
    const rows = [];

    // 1. Phase-I & Cascade Reservoirs
    (geospatialLayers.reservoirs?.features || []).forEach((f) => {
      const p = f.properties;
      const [lon, lat] = f.geometry.coordinates;
      let currentStorage = p.dead_storage_mcm + 0.55 * p.live_capacity_mcm;
      let fillPct = 55.0;
      if (tsItem) {
        if (p.res_id === "RES_DAUDHAN") {
          currentStorage = tsItem.daudhan_storage;
          fillPct = tsItem.daudhan_fill_pct;
        } else if (p.res_id === "RES_RAJGHAT") {
          currentStorage = tsItem.rajghat_storage;
          fillPct = tsItem.rajghat_fill_pct;
        } else if (p.res_id === "RES_MATATILA") {
          currentStorage = tsItem.matatila_storage;
          fillPct = tsItem.matatila_fill_pct;
        } else if (p.res_id === "RES_PARICHHA") {
          currentStorage = tsItem.parichha_storage;
          fillPct = tsItem.parichha_fill_pct;
        }
      }
      const status =
        fillPct < 30 ? "Deficit Risk" : fillPct > 85 ? "Flood Cushion" : "Compliant";
      rows.push({
        id: p.res_id,
        name: p.name,
        category: p.basin_id === "KEN_BASIN" ? "Donor" : "Recipient",
        riverBasin: `${p.river} / ${p.basin_id === "KEN_BASIN" ? "Ken Donor" : "Betwa Recipient"}`,
        grossCapacity: p.gross_capacity_mcm,
        liveCapacity: p.live_capacity_mcm,
        deadStorage: p.dead_storage_mcm,
        currentStorage: Number(currentStorage.toFixed(1)),
        frl: p.full_reservoir_level_m,
        hydroMw: p.hydropower_mw || 0,
        fillPct: Number(fillPct.toFixed(1)),
        status,
        owner: ASSET_OWNERS[p.res_id] || p.data_source || "NWDA / CWC",
        lat,
        lon,
        zoom: 10.5,
      });
    });

    // 2. Link Canal Pumping System
    const canalFeat = geospatialLayers.canals?.features?.[0];
    if (canalFeat) {
      const cp = canalFeat.properties;
      const mid = canalFeat.geometry.coordinates[2] || [79.3, 24.92];
      const flowMcm = tsItem ? tsItem.canal_transfer_mcm : 0;
      const fillPct = Number(((flowMcm / cp.monthly_capacity_mcm) * 100).toFixed(1));
      rows.push({
        id: cp.canal_id,
        name: `${cp.name} (18m Lift)`,
        category: "Pumping",
        riverBasin: "Ken → Betwa Inter-Basin",
        grossCapacity: cp.monthly_capacity_mcm,
        liveCapacity: cp.monthly_capacity_mcm,
        deadStorage: 0,
        currentStorage: Number(flowMcm.toFixed(1)),
        frl: 288.0,
        hydroMw: 0,
        fillPct,
        status: flowMcm > 0 ? "Active Transfer" : "Standby",
        owner: ASSET_OWNERS.CANAL_KB_LINK,
        lat: mid[1],
        lon: mid[0],
        zoom: 9.2,
      });
    }

    // 3. Phase-II Assets
    (geospatialLayers.phase2_assets?.features || []).forEach((f) => {
      const p = f.properties;
      const [lon, lat] = f.geometry.coordinates;
      rows.push({
        id: p.asset_id,
        name: p.name,
        category: "Phase-II",
        riverBasin: `${p.river} / Betwa`,
        grossCapacity: p.gross_capacity_mcm,
        liveCapacity: p.live_capacity_mcm,
        deadStorage: Number((p.gross_capacity_mcm - p.live_capacity_mcm).toFixed(1)),
        currentStorage: Number((p.live_capacity_mcm * 0.5).toFixed(1)), // Placeholder until Phase-II commissioning
        frl: p.asset_id === "RES_LOWER_ORR" ? 380 : p.asset_id === "BARRAGE_KOTHA" ? 393 : 410,
        hydroMw: 0,
        fillPct: 50.0,
        status: p.status || "Under Construction",
        owner: ASSET_OWNERS[p.asset_id] || "KBLPA / GoMP",
        lat,
        lon,
        zoom: 10.5,
      });
    });

    return rows;
  },
}));
