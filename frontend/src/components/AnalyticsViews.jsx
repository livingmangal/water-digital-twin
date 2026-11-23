import React, { useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";
import { BrainCircuit, Download, ExternalLink, RefreshCw } from "lucide-react";
import { apiUrl } from "@/lib/api";
import { useTwinStore } from "@/store/useTwinStore";
import { Button, Select, SelectItem, Slider } from "@/components/ui/primitives";
import { StatusPill } from "@/components/StatusPill";

const CHART_TOOLTIP_STYLE = {
  background: "#141414",
  border: "1px solid rgba(255,255,255,0.12)",
  borderRadius: "12px",
  fontSize: "12px",
  color: "#f4f4f5",
};

/* -------------------------------------------------------------------------- */
/*  Reservoirs Tab: Storage Hydrographs + Monthly Mass-Balance Audit Table    */
/* -------------------------------------------------------------------------- */
export function ReservoirsView() {
  const { simulationData } = useTwinStore();
  const ts = simulationData?.time_series || [];

  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="font-display text-base font-semibold text-white">
              12-Month Reservoir Storage Trajectories (MCM)
            </h2>
            <p className="text-xs text-[#8e8e93]">
              Daudhan (Ken), Rajghat, Matatila, and Parichha cascade dynamics under active policy
            </p>
          </div>
          <StatusPill status="cyan">
            Max Mass-Balance Error: {simulationData?.summary?.max_mass_balance_error_mcm ?? 0} MCM
          </StatusPill>
        </div>

        <div className="h-[320px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={ts} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
              <XAxis dataKey="month_name" stroke="#8e8e93" fontSize={11} />
              <YAxis stroke="#8e8e93" fontSize={11} />
              <Tooltip contentStyle={CHART_TOOLTIP_STYLE} />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Line type="monotone" dataKey="daudhan_storage" name="Daudhan (MCM)" stroke="#38bdf8" strokeWidth={2.5} dot={false} />
              <Line type="monotone" dataKey="rajghat_storage" name="Rajghat (MCM)" stroke="#2dd4bf" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="matatila_storage" name="Matatila (MCM)" stroke="#818cf8" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="parichha_storage" name="Parichha (MCM)" stroke="#f59e0b" strokeWidth={1.8} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Mass Balance Audit Table */}
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <h3 className="font-display text-sm font-semibold text-white mb-3">
          Monthly Telemetry & Mass-Balance Audit Ledger
        </h3>
        <div className="overflow-x-auto max-h-[360px]">
          <table className="w-full text-right text-xs">
            <thead className="sticky top-0 bg-[#1a1a1a]">
              <tr className="border-b border-white/[0.08] text-[10px] uppercase tracking-wider text-[#8e8e93]">
                <th className="py-2 pr-3 text-left">Month</th>
                <th className="py-2 px-2">Ken Rain</th>
                <th className="py-2 px-2">Betwa Rain</th>
                <th className="py-2 px-2">Daudhan</th>
                <th className="py-2 px-2">Rajghat</th>
                <th className="py-2 px-2">Matatila</th>
                <th className="py-2 px-2">Canal (MCM / m³s)</th>
                <th className="py-2 px-2">Panna E-Flow</th>
                <th className="py-2 px-2">Deficit</th>
                <th className="py-2 pl-2">MB Err</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.06] tabular-nums">
              {ts.map((d) => (
                <tr key={d.month} className="hover:bg-white/[0.03]">
                  <td className="py-2 pr-3 text-left font-semibold text-[#38bdf8]">{d.month_name}</td>
                  <td className="py-2 px-2 text-zinc-300">{d.rainfall_ken_mm} mm</td>
                  <td className="py-2 px-2 text-zinc-300">{d.rainfall_betwa_mm} mm</td>
                  <td className="py-2 px-2 text-zinc-200">{d.daudhan_storage} ({d.daudhan_fill_pct}%)</td>
                  <td className="py-2 px-2 text-zinc-200">{d.rajghat_storage} ({d.rajghat_fill_pct}%)</td>
                  <td className="py-2 px-2 text-zinc-200">{d.matatila_storage} ({d.matatila_fill_pct}%)</td>
                  <td className="py-2 px-2 text-[#f59e0b]">{d.canal_transfer_mcm} / {d.canal_discharge_m3s}</td>
                  <td className="py-2 px-2 text-[#10b981]">{d.panna_eflow_mcm} / {d.panna_eflow_target_mcm}</td>
                  <td className="py-2 px-2 text-[#f43f5e]">{d.water_deficit_mcm}</td>
                  <td className="py-2 pl-2 text-zinc-500">{d.mass_balance_error_mcm}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Link Canal Tab: Canal Flow + E-Flow + Live 8D PPO Neural Dispatcher       */
/* -------------------------------------------------------------------------- */
export function LinkCanalView() {
  const { simulationData, month, weatherData } = useTwinStore();
  const ts = simulationData?.time_series || [];

  const [disp, setDisp] = useState({
    daudhan: 0.7,
    rajghat: 0.5,
    matatila: 0.45,
    parichha: 0.6,
    forecast: 0.65,
    recent: 0.55,
    demand: 0.8,
  });
  const [aiResult, setAiResult] = useState(null);

  const askPPO = async (override) => {
    const p = override || disp;
    const res = await fetch(apiUrl("/api/rl/dispatch"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        daudhan_fill: p.daudhan,
        rajghat_fill: p.rajghat,
        matatila_fill: p.matatila,
        parichha_fill: p.parichha,
        month_of_year: month,
        forecast_inflow: p.forecast,
        recent_inflow: p.recent,
        demand_intensity: p.demand,
      }),
    });
    if (res.ok) setAiResult(await res.json());
  };

  const syncSimMonth = () => {
    const item = ts[month - 1];
    if (!item) return;
    const next = {
      ...disp,
      daudhan: Number((item.daudhan_fill_pct / 100).toFixed(2)),
      rajghat: Number((item.rajghat_fill_pct / 100).toFixed(2)),
      matatila: Number((item.matatila_fill_pct / 100).toFixed(2)),
      parichha: Number((item.parichha_fill_pct / 100).toFixed(2)),
    };
    setDisp(next);
    askPPO(next);
  };

  const syncLiveWeather = () => {
    if (!weatherData) return;
    const next = { ...disp, forecast: weatherData.ppo_forecast_hint };
    setDisp(next);
    askPPO(next);
  };

  return (
    <div className="space-y-4">
      {/* Canal Transfer vs Deficit & E-Flow Chart */}
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <h2 className="font-display text-base font-semibold text-white">
          216.5-km Link Canal Diversion vs. Deficits & Panna E-Flow (MCM/mo)
        </h2>
        <p className="mb-4 text-xs text-[#8e8e93]">
          Design capacity 72 m³/s (186.6 MCM/mo) across 18 m static lift
        </p>
        <div className="h-[280px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={ts}>
              <CartesianGrid stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
              <XAxis dataKey="month_name" stroke="#8e8e93" fontSize={11} />
              <YAxis stroke="#8e8e93" fontSize={11} />
              <Tooltip contentStyle={CHART_TOOLTIP_STYLE} />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Bar dataKey="canal_transfer_mcm" name="Canal Transfer (MCM)" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              <Bar dataKey="panna_eflow_mcm" name="Panna E-Flow (MCM)" fill="#10b981" radius={[4, 4, 0, 0]} />
              <Bar dataKey="water_deficit_mcm" name="Unmet Deficit (MCM)" fill="#f43f5e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Live 8D PPO Neural Dispatcher */}
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="font-display text-base font-semibold text-white">
              Online PPO Neural Network Dispatcher
            </h3>
            <p className="text-xs text-[#8e8e93]">
              Adjust 8-dimensional reservoir & weather telemetry to query the Stable-Baselines3 PPO agent
            </p>
          </div>
          <div className="flex gap-2">
            <Button size="sm" onClick={syncSimMonth}>
              <RefreshCw className="h-3.5 w-3.5" /> Sync Sim Month
            </Button>
            <Button size="sm" onClick={syncLiveWeather}>
              Sync Live Weather
            </Button>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="space-y-3">
            {[
              { key: "daudhan", label: "Daudhan Dam Fill (Ken)", min: 0.05 },
              { key: "rajghat", label: "Rajghat Dam Fill (Betwa)", min: 0.05 },
              { key: "matatila", label: "Matatila Dam Fill (Betwa)", min: 0.05 },
              { key: "parichha", label: "Parichha Weir Fill (Jhansi)", min: 0.05 },
              { key: "forecast", label: "7-Day Inflow Forecast", min: 0.0 },
              { key: "recent", label: "Recent Upstream Inflow", min: 0.0 },
              { key: "demand", label: "Bundelkhand Demand Pressure", min: 0.2 },
            ].map((s) => (
              <div key={s.key} className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="text-zinc-300">{s.label}</span>
                  <span className="font-semibold text-[#38bdf8] tabular-nums">
                    {Math.round(disp[s.key] * 100)}%
                  </span>
                </div>
                <Slider
                  ariaLabel={s.label}
                  min={s.min}
                  max={1.0}
                  step={0.05}
                  value={[disp[s.key]]}
                  onValueChange={([v]) => setDisp((prev) => ({ ...prev, [s.key]: v }))}
                />
              </div>
            ))}
            <Button variant="primary" className="w-full justify-center mt-2" onClick={() => askPPO()}>
              <BrainCircuit className="h-4 w-4" /> Ask PPO Agent For Optimal Dispatch
            </Button>
          </div>

          <div className="flex flex-col justify-center rounded-2xl border border-white/[0.08] bg-[#141414] p-5">
            <span className="text-[11px] font-semibold uppercase tracking-wider text-[#8e8e93]">
              PPO Actor-Critic Command
            </span>
            <div className="mt-4 space-y-3 text-sm">
              <div className="flex justify-between border-b border-white/[0.06] pb-2">
                <span className="text-zinc-400">Canal Diversion Commanded</span>
                <span className="font-display text-lg font-semibold text-[#10b981]">
                  {aiResult ? `${(aiResult.action_canal_fraction * 100).toFixed(1)}%` : "-- %"}
                </span>
              </div>
              <div className="flex justify-between border-b border-white/[0.06] pb-2">
                <span className="text-zinc-400">Recommended Transfer</span>
                <span className="font-semibold text-white">
                  {aiResult ? `${aiResult.recommended_transfer_mcm} MCM/mo` : "-- MCM/mo"}
                </span>
              </div>
              <div className="flex justify-between border-b border-white/[0.06] pb-2">
                <span className="text-zinc-400">Instantaneous Discharge</span>
                <span className="font-semibold text-[#38bdf8]">
                  {aiResult ? `${aiResult.recommended_discharge_m3s} m³/s` : "-- m³/s"}
                </span>
              </div>
              <div className="flex justify-between border-b border-white/[0.06] pb-2">
                <span className="text-zinc-400">Spillway / Pulse Gate</span>
                <span className="font-semibold text-zinc-200">
                  {aiResult ? `${(aiResult.action_release_fraction * 100).toFixed(1)}%` : "-- %"}
                </span>
              </div>
              <p className="rounded-xl border-l-2 border-[#38bdf8] bg-white/[0.03] p-3 text-xs text-zinc-400">
                {aiResult
                  ? `${aiResult.reasoning}. PPO balances recipient drought relief while protecting Panna Tiger Reserve e-flows.`
                  : "Adjust telemetry sliders or sync simulation/live weather and click Ask PPO Agent."}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Scenarios Tab: Policy Benchmarks + 24-Yr ERA5 History + Research Library  */
/* -------------------------------------------------------------------------- */
export function ScenariosView() {
  const { benchmarkData, historicalClimate, researchIndex, scenario } = useTwinStore();
  const [benchSc, setBenchSc] = useState(
    benchmarkData?.[scenario] ? scenario : "NORMAL"
  );

  const d = benchmarkData?.[benchSc] || benchmarkData?.NORMAL;
  const chartData = d
    ? [
        { policy: "No Transfer", deficit: d.no_transfer.total_deficit_mcm, transfer: 0 },
        { policy: "Rule Curve", deficit: d.rule_curve.total_deficit_mcm, transfer: d.rule_curve.total_transfer_mcm },
        { policy: "NSGA-II Knee", deficit: d.nsga2_optimal.total_deficit_mcm, transfer: d.nsga2_optimal.total_transfer_mcm },
        { policy: "PPO Agent ★", deficit: d.ppo_adaptive.total_deficit_mcm, transfer: d.ppo_adaptive.total_transfer_mcm },
      ]
    : [];

  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="font-display text-base font-semibold text-white">
              Policy Benchmarking Across Scenarios
            </h2>
            <p className="text-xs text-[#8e8e93]">
              Comparing Baseline No-Transfer, Rule Curve, NSGA-II Knee, and PPO Reinforcement Learning
            </p>
          </div>
          <div className="w-48">
            <Select value={benchSc} onValueChange={setBenchSc} ariaLabel="Benchmark scenario">
              <SelectItem value="NORMAL">Normal Monsoon</SelectItem>
              <SelectItem value="DROUGHT">Severe Drought</SelectItem>
              <SelectItem value="FLOOD">Extreme Flood</SelectItem>
              <SelectItem value="HIST_2007">2007 Drought (ERA5)</SelectItem>
              <SelectItem value="HIST_2015">2015 Drought (ERA5)</SelectItem>
              <SelectItem value="HIST_2019">2019 Flood (ERA5)</SelectItem>
            </Select>
          </div>
        </div>

        <div className="h-[260px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
              <XAxis dataKey="policy" stroke="#8e8e93" fontSize={11} />
              <YAxis stroke="#8e8e93" fontSize={11} />
              <Tooltip contentStyle={CHART_TOOLTIP_STYLE} />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Bar dataKey="deficit" name="Unmet Deficit (MCM)" fill="#f43f5e" radius={[4, 4, 0, 0]} />
              <Bar dataKey="transfer" name="Transferred (MCM)" fill="#38bdf8" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* 24-Year Real Bundelkhand ERA5 Rainfall */}
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <h3 className="font-display text-base font-semibold text-white">
          24-Year Observed Bundelkhand Rainfall (ERA5 Reanalysis, 2001–2024)
        </h3>
        <p className="mb-4 text-xs text-[#8e8e93]">
          Real annual precipitation (mm) at Ken (Daudhan), Upper Betwa (Rajghat), and Matatila
        </p>
        <div className="h-[240px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={historicalClimate?.years || []}>
              <CartesianGrid stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
              <XAxis dataKey="year" stroke="#8e8e93" fontSize={11} />
              <YAxis stroke="#8e8e93" fontSize={11} />
              <Tooltip contentStyle={CHART_TOOLTIP_STYLE} />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Bar dataKey="ken_daudhan_mm" name="Ken Daudhan (mm)" fill="#38bdf8" radius={[3, 3, 0, 0]} />
              <Bar dataKey="betwa_rajghat_mm" name="Betwa Rajghat (mm)" fill="#2dd4bf" radius={[3, 3, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* GoI & Academic Research Library */}
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <h3 className="font-display text-base font-semibold text-white mb-1">
          Government of India & Research Library (<code>available_research/</code>)
        </h3>
        <p className="mb-4 text-xs text-[#8e8e93]">
          Archived KBLPA, PIB, MoEF&CC clearances, peer-reviewed papers, and real ERA5/CWC datasets
        </p>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          {[
            { key: "govt_of_india", title: "Government of India Reports" },
            { key: "academic_papers", title: "Academic Papers & Reviews" },
            { key: "datasets", title: "Real Datasets (CSV)" },
          ].map((cat) => (
            <div key={cat.key} className="rounded-xl border border-white/[0.08] bg-[#141414] p-3.5">
              <h4 className="mb-2.5 text-xs font-semibold uppercase tracking-wider text-[#38bdf8]">
                {cat.title}
              </h4>
              <ul className="space-y-1.5">
                {(researchIndex?.categories?.[cat.key] || []).map((f) => (
                  <li key={f.filename}>
                    <a
                      href={apiUrl(f.url)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center justify-between gap-2 rounded-lg bg-white/[0.03] px-2.5 py-1.5 text-xs text-zinc-200 transition-colors hover:bg-[#38bdf8]/15 hover:text-[#38bdf8]"
                    >
                      <span className="truncate">{f.filename}</span>
                      <span className="flex shrink-0 items-center gap-1 text-[10px] text-[#8e8e93]">
                        {f.size_kb} KB <ExternalLink className="h-3 w-3" />
                      </span>
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Analytics Tab: NSGA-II Pareto Trade-Off Explorer & Catchment Inflows      */
/* -------------------------------------------------------------------------- */
export function AnalyticsView() {
  const { paretoData, simulationData } = useTwinStore();
  const [xAxis, setXAxis] = useState("f1_drought_deficit");
  const [yAxis, setYAxis] = useState("f3_cost_k_usd");
  const [selectedId, setSelectedId] = useState(null);

  const front = paretoData?.pareto_front || [];
  const activeId = selectedId ?? paretoData?.knee_solution?.solution_index;
  const activePt = front.find((p) => p.id === activeId) || front[0];
  const base = paretoData?.baseline_no_transfer;

  const normalPts = front.filter((p) => !p.is_knee);
  const kneePts = front.filter((p) => p.is_knee);

  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="font-display text-base font-semibold text-white">
              NSGA-II Multi-Objective Pareto Frontier
            </h2>
            <p className="text-xs text-[#8e8e93]">
              Click any solution point to inspect trade-offs vs. the gold Knee compromise
            </p>
          </div>
          <div className="flex gap-2">
            <div className="w-48">
              <Select value={xAxis} onValueChange={setXAxis} ariaLabel="Pareto X Axis">
                <SelectItem value="f1_drought_deficit">X: Drought Deficit (MCM²)</SelectItem>
                <SelectItem value="f2_flood_risk">X: Flood Risk (MCM)</SelectItem>
                <SelectItem value="f3_cost_k_usd">X: Total Cost ($k USD)</SelectItem>
              </Select>
            </div>
            <div className="w-48">
              <Select value={yAxis} onValueChange={setYAxis} ariaLabel="Pareto Y Axis">
                <SelectItem value="f3_cost_k_usd">Y: Total Cost ($k USD)</SelectItem>
                <SelectItem value="f2_flood_risk">Y: Flood Risk (MCM)</SelectItem>
                <SelectItem value="f4_eflow_deficit">Y: E-Flow Deficit (MCM²)</SelectItem>
              </Select>
            </div>
          </div>
        </div>

        <div className="h-[320px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 10, right: 20, bottom: 10, left: 10 }}>
              <CartesianGrid stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
              <XAxis type="number" dataKey={xAxis} name={xAxis} stroke="#8e8e93" fontSize={11} />
              <YAxis type="number" dataKey={yAxis} name={yAxis} stroke="#8e8e93" fontSize={11} />
              <ZAxis range={[60, 140]} />
              <Tooltip contentStyle={CHART_TOOLTIP_STYLE} cursor={{ strokeDasharray: "3 3" }} />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Scatter
                name="Pareto Solutions"
                data={normalPts}
                fill="#38bdf8"
                onClick={(pt) => setSelectedId(pt.id)}
              />
              <Scatter
                name="★ Knee Compromise"
                data={kneePts}
                fill="#f59e0b"
                onClick={(pt) => setSelectedId(pt.id)}
              />
            </ScatterChart>
          </ResponsiveContainer>
        </div>

        {activePt && (
          <div className="mt-4 grid grid-cols-2 gap-3 rounded-xl border border-white/[0.08] bg-[#141414] p-4 sm:grid-cols-3 lg:grid-cols-6">
            <div>
              <span className="block text-[10px] uppercase text-[#8e8e93]">Solution</span>
              <span className="font-semibold text-white">
                {activePt.is_knee ? "★ Knee Compromise" : `#${activePt.id}`}
              </span>
            </div>
            <div>
              <span className="block text-[10px] uppercase text-[#8e8e93]">Drought Deficit²</span>
              <span className="font-semibold text-[#38bdf8] tabular-nums">
                {activePt.f1_drought_deficit.toLocaleString()}
              </span>
            </div>
            <div>
              <span className="block text-[10px] uppercase text-[#8e8e93]">Flood Surcharge</span>
              <span className="font-semibold text-zinc-100 tabular-nums">
                {activePt.f2_flood_risk.toLocaleString()} MCM
              </span>
            </div>
            <div>
              <span className="block text-[10px] uppercase text-[#8e8e93]">Annualized Cost</span>
              <span className="font-semibold text-zinc-100 tabular-nums">
                ${activePt.f3_cost_k_usd.toLocaleString()}k
              </span>
            </div>
            <div>
              <span className="block text-[10px] uppercase text-[#8e8e93]">E-Flow Deficit</span>
              <span className="font-semibold text-[#10b981] tabular-nums">
                {activePt.f4_eflow_deficit} MCM²
              </span>
            </div>
            <div>
              <span className="block text-[10px] uppercase text-[#8e8e93]">Deficit² vs Baseline</span>
              <span className="font-semibold text-[#10b981] tabular-nums">
                {base?.drought_deficit_sq
                  ? `${(((base.drought_deficit_sq - activePt.f1_drought_deficit) / base.drought_deficit_sq) * 100).toFixed(1)}% ↓`
                  : "--"}
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Catchment Inflows */}
      <div className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-5">
        <h3 className="font-display text-base font-semibold text-white mb-1">
          Monthly Catchment Runoff Inflows (MCM)
        </h3>
        <p className="mb-4 text-xs text-[#8e8e93]">
          SCS-CN modeled inflows feeding Daudhan (Ken) and Rajghat (Betwa)
        </p>
        <div className="h-[240px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={simulationData?.time_series || []}>
              <CartesianGrid stroke="rgba(255,255,255,0.06)" strokeDasharray="3 3" />
              <XAxis dataKey="month_name" stroke="#8e8e93" fontSize={11} />
              <YAxis stroke="#8e8e93" fontSize={11} />
              <Tooltip contentStyle={CHART_TOOLTIP_STYLE} />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Line type="monotone" dataKey="ken_inflow_mcm" name="Ken Inflow (MCM)" stroke="#38bdf8" strokeWidth={2.5} />
              <Line type="monotone" dataKey="betwa_inflow_mcm" name="Betwa Inflow (MCM)" stroke="#2dd4bf" strokeWidth={2.5} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
