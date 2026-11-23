import React, { useEffect } from "react";
import * as Tabs from "@radix-ui/react-tabs";
import { CloudRain, Download, Droplets, RefreshCw } from "lucide-react";
import { useTwinStore } from "@/store/useTwinStore";
import { Button } from "@/components/ui/primitives";
import { StatusPill } from "@/components/StatusPill";
import { ControlBar } from "@/components/ControlBar";
import { LeftTelemetryColumn } from "@/components/LeftTelemetryColumn";
import { MapCanvas } from "@/components/MapCanvas";
import { AssetTable } from "@/components/AssetTable";
import { AnalyticsView, LinkCanalView, ReservoirsView, ScenariosView } from "@/components/AnalyticsViews";

const NAV_TABS = [
  { id: "overview", label: "Overview" },
  { id: "reservoirs", label: "Reservoirs" },
  { id: "canal", label: "Link Canal" },
  { id: "scenarios", label: "Scenarios" },
  { id: "analytics", label: "Analytics" },
];

export default function App() {
  const {
    activeTab,
    setActiveTab,
    isPlaying,
    month,
    setMonth,
    simulationData,
    weatherData,
    scenario,
    strategy,
    isLoadingSim,
    runSimulation,
    initializeApp,
  } = useTwinStore();

  useEffect(() => {
    initializeApp();
  }, [initializeApp]);

  useEffect(() => {
    if (!isPlaying) return undefined;
    const timer = setInterval(() => {
      setMonth((month % 12) + 1);
    }, 1100);
    return () => clearInterval(timer);
  }, [isPlaying, month, setMonth]);

  const exportCsv = () => {
    if (!simulationData?.time_series?.length) return;
    const rows = simulationData.time_series;
    const keys = Object.keys(rows[0]);
    const csv = [keys.join(","), ...rows.map((r) => keys.map((k) => r[k]).join(","))].join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `ken_betwa_${scenario}_${strategy}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const exportJson = () => {
    if (!simulationData) return;
    const blob = new Blob([JSON.stringify(simulationData, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `ken_betwa_${scenario}_${strategy}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="min-h-screen bg-[#0f0f0f] text-zinc-100 flex flex-col">
      {/* Zone 1: Top Navigation Bar */}
      <Tabs.Root value={activeTab} onValueChange={setActiveTab} className="flex flex-1 flex-col">
        <header className="sticky top-0 z-40 border-b border-white/[0.08] bg-[#141414]">
          <div className="mx-auto flex max-w-[1600px] flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
            {/* Brand + Nav Tabs */}
            <div className="flex flex-wrap items-center gap-5">
              <div className="flex items-center gap-2.5">
                <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-[#38bdf8]/30 bg-[#38bdf8]/15 text-[#38bdf8]">
                  <Droplets className="h-5 w-5" />
                </div>
                <span className="font-display text-base font-semibold tracking-tight text-white">
                  Ken-Betwa Digital Twin
                </span>
              </div>

              <Tabs.List
                aria-label="Dashboard sections"
                className="flex flex-wrap items-center gap-1 rounded-xl border border-white/[0.08] bg-[#0f0f0f] p-1"
              >
                {NAV_TABS.map((t) => (
                  <Tabs.Trigger
                    key={t.id}
                    value={t.id}
                    className="rounded-lg px-3 py-1.5 text-xs font-medium text-zinc-400 transition-all duration-150 hover:text-white data-[state=active]:bg-[#38bdf8] data-[state=active]:text-[#0f0f0f] data-[state=active]:font-semibold focus:outline-none focus:ring-2 focus:ring-[#38bdf8]"
                  >
                    {t.label}
                  </Tabs.Trigger>
                ))}
              </Tabs.List>
            </div>

            {/* Right Status + Exports + Re-Simulate */}
            <div className="flex flex-wrap items-center gap-2">
              <StatusPill status="green" dot>
                Twin Engine v2.0: LIVE
              </StatusPill>
              <Button size="sm" onClick={exportCsv} aria-label="Export CSV telemetry">
                <Download className="h-3.5 w-3.5" /> Export CSV
              </Button>
              <Button size="sm" onClick={exportJson} aria-label="Export JSON telemetry">
                <Download className="h-3.5 w-3.5" /> Export JSON
              </Button>
              <Button
                variant="primary"
                size="sm"
                onClick={runSimulation}
                disabled={isLoadingSim}
                aria-label="Re-run simulation"
              >
                <RefreshCw className={`h-3.5 w-3.5 ${isLoadingSim ? "animate-spin" : ""}`} />
                Re-Simulate
              </Button>
            </div>
          </div>
        </header>

        {/* Collapsible Simulation Control Bar */}
        <ControlBar />

        {/* Main Workspace */}
        <main className="mx-auto w-full max-w-[1600px] flex-1 px-4 py-5 sm:px-6">
          <Tabs.Content value="overview" className="focus:outline-none">
            {/* Desktop 3-Zone Layout (Left 340px cards + Right Center Map & Assets Table) */}
            <div className="flex flex-col gap-5 lg:flex-row lg:items-start">
              <LeftTelemetryColumn />

              <div className="min-w-0 flex-1 space-y-5">
                <MapCanvas />

                {/* Compact Live Weather Strip */}
                {weatherData?.stations && (
                  <section className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-4">
                    <div className="mb-2.5 flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2 text-xs font-semibold text-zinc-200">
                        <CloudRain className="h-4 w-4 text-[#38bdf8]" />
                        <span>Live Bundelkhand Weather & 7-Day Forecast</span>
                      </div>
                      <StatusPill status={weatherData.live ? "green" : "neutral"}>
                        {weatherData.live ? "Open-Meteo Live" : "ERA5 Climatology"}
                      </StatusPill>
                    </div>
                    <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 xl:grid-cols-4">
                      {weatherData.stations.map((s) => (
                        <div
                          key={s.id}
                          className="rounded-xl border border-white/[0.06] bg-[#141414] px-3 py-2 text-xs"
                        >
                          <div className="font-medium text-white truncate">{s.name}</div>
                          <div className="mt-1 flex items-center justify-between text-[11px] text-[#8e8e93]">
                            <span>
                              {s.temp_c ?? "--"}°C • {s.humidity_pct ?? "--"}% RH
                            </span>
                            <span className="text-[#38bdf8] font-medium">
                              7d: {s.forecast_7d_rain_mm} mm
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </section>
                )}

                <AssetTable />
              </div>
            </div>
          </Tabs.Content>

          <Tabs.Content value="reservoirs" className="focus:outline-none">
            <ReservoirsView />
          </Tabs.Content>

          <Tabs.Content value="canal" className="focus:outline-none">
            <LinkCanalView />
          </Tabs.Content>

          <Tabs.Content value="scenarios" className="focus:outline-none">
            <ScenariosView />
          </Tabs.Content>

          <Tabs.Content value="analytics" className="focus:outline-none">
            <AnalyticsView />
          </Tabs.Content>
        </main>
      </Tabs.Root>
    </div>
  );
}
