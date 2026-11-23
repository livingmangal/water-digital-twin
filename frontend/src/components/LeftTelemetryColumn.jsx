import React from "react";
import { Bar, BarChart, ResponsiveContainer, Tooltip as RechartsTooltip } from "recharts";
import { useTwinStore } from "@/store/useTwinStore";
import { KpiCard } from "@/components/KpiCard";
import { MeterRow } from "@/components/MeterRow";
import { StatusPill } from "@/components/StatusPill";

export function LeftTelemetryColumn() {
  const { simulationData, month, setActiveTab } = useTwinStore();
  const summary = simulationData?.summary;
  const ts = simulationData?.time_series || [];
  const current = ts[month - 1];

  const totalTransferred = summary?.total_water_transferred_mcm ?? 0;
  const annualDprCap = 1074.0;
  const transferPctOfCap = Math.min(100, Math.round((totalTransferred / (186.6 * 12)) * 100));
  const monthCanalMcm = current?.canal_transfer_mcm ?? 0;
  const monthCanalM3s = current?.canal_discharge_m3s ?? 0;

  const totalDeficit = summary?.total_deficit_mcm ?? 0;
  const baselineDeficit = summary?.baseline_deficit_mcm ?? 0;
  const deficitReducedPct = summary?.deficit_reduction_pct ?? 0;

  const totalEnergyMwh = summary?.total_energy_mwh ?? 0;
  const eflowViolations = summary?.eflow_violations_count ?? 0;
  const currentEflow = current?.panna_eflow_mcm ?? 0;
  const currentEflowTarget = current?.panna_eflow_target_mcm ?? 0;

  const energySeries = ts.map((d) => ({
    name: d.month_name,
    mwh: Math.round((d.canal_energy_kwh || 0) / 1000),
  }));

  const dams = [
    {
      label: "Daudhan (Ken)",
      val: current?.daudhan_storage ?? 1644,
      max: 2853,
      pct: current?.daudhan_fill_pct ?? 57.6,
    },
    {
      label: "Rajghat (Betwa)",
      val: current?.rajghat_storage ?? 1294,
      max: 2170,
      pct: current?.rajghat_fill_pct ?? 59.6,
    },
    {
      label: "Matatila (Betwa)",
      val: current?.matatila_storage ?? 564,
      max: 882,
      pct: current?.matatila_fill_pct ?? 63.9,
    },
    {
      label: "Parichha (Jhansi)",
      val: current?.parichha_storage ?? 42,
      max: 68,
      pct: current?.parichha_fill_pct ?? 61.8,
    },
  ];

  return (
    <aside
      aria-label="Key telemetry cards"
      className="flex flex-row gap-3.5 overflow-x-auto pb-2 lg:w-[340px] lg:shrink-0 lg:flex-col lg:overflow-visible lg:pb-0"
    >
      {/* 1. Water Transferred */}
      <KpiCard
        className="min-w-[280px] lg:min-w-0"
        title="Water Transferred"
        value={totalTransferred.toLocaleString()}
        unit="MCM"
        onHeaderClick={() => setActiveTab("canal")}
        badge={<StatusPill status="cyan">Annual</StatusPill>}
      >
        <div className="space-y-2">
          <div className="flex justify-between text-[11px] text-[#8e8e93]">
            <span>vs Annual Canal Cap (2,239 MCM)</span>
            <span className="font-semibold text-zinc-200">{transferPctOfCap}%</span>
          </div>
          <div className="h-2 w-full overflow-hidden rounded-full bg-white/[0.08]">
            <div
              className="h-full rounded-full bg-[#38bdf8] transition-all duration-200"
              style={{ width: `${transferPctOfCap}%` }}
            />
          </div>
          <div className="flex flex-wrap gap-1.5 pt-1">
            <StatusPill status="neutral">
              {current?.month_name || "Jul"}: {monthCanalMcm} MCM
            </StatusPill>
            <StatusPill status="cyan">{monthCanalM3s} / 72 m³/s</StatusPill>
            <StatusPill status="neutral">DPR Limit: {annualDprCap} MCM</StatusPill>
          </div>
        </div>
      </KpiCard>

      {/* 2. Unmet Deficit */}
      <KpiCard
        className="min-w-[280px] lg:min-w-0"
        title="Unmet Deficit"
        value={totalDeficit.toLocaleString()}
        unit="MCM"
        subtitle={`No-Transfer Baseline: ${baselineDeficit.toLocaleString()} MCM`}
        onHeaderClick={() => setActiveTab("analytics")}
        badge={
          <StatusPill status={deficitReducedPct >= 50 ? "green" : deficitReducedPct > 0 ? "amber" : "red"}>
            {deficitReducedPct}% reduced
          </StatusPill>
        }
      />

      {/* 3. Reservoir Fill */}
      <KpiCard
        className="min-w-[300px] lg:min-w-0"
        title={`Reservoir Fill (${current?.month_name || "Jul"})`}
        onHeaderClick={() => setActiveTab("reservoirs")}
        badge={<StatusPill status="neutral">4 Dams</StatusPill>}
      >
        <div className="space-y-3">
          {dams.map((d) => (
            <MeterRow
              key={d.label}
              label={d.label}
              valueMcm={d.val}
              maxMcm={d.max}
              pct={d.pct}
            />
          ))}
        </div>
      </KpiCard>

      {/* 4. Pumping Energy */}
      <KpiCard
        className="min-w-[280px] lg:min-w-0"
        title="Pumping Energy"
        value={Math.round(totalEnergyMwh).toLocaleString()}
        unit="MWh"
        onHeaderClick={() => setActiveTab("canal")}
        badge={<StatusPill status="amber">18 m lift</StatusPill>}
      >
        <div className="h-[68px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={energySeries} margin={{ top: 4, right: 0, left: 0, bottom: 0 }}>
              <RechartsTooltip
                cursor={{ fill: "rgba(255,255,255,0.05)" }}
                contentStyle={{
                  background: "#141414",
                  border: "1px solid rgba(255,255,255,0.12)",
                  borderRadius: "10px",
                  fontSize: "11px",
                  color: "#f4f4f5",
                }}
                formatter={(v) => [`${v} MWh`, "Energy"]}
              />
              <Bar dataKey="mwh" fill="#38bdf8" radius={[3, 3, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </KpiCard>

      {/* 5. Panna E-Flow */}
      <KpiCard
        className="min-w-[280px] lg:min-w-0"
        title="Panna E-Flow"
        value={currentEflow}
        unit="MCM/mo"
        subtitle={`Statutory: 494 MCM/yr (Target ${currentEflowTarget} MCM in ${current?.month_name || "Jul"})`}
        onHeaderClick={() => setActiveTab("canal")}
        badge={
          <StatusPill status={eflowViolations === 0 ? "green" : "red"} dot>
            {eflowViolations === 0 ? "100% Compliant" : `${eflowViolations} Mo Shortfall`}
          </StatusPill>
        }
      />
    </aside>
  );
}
