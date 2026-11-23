import React from "react";
import { ArrowUpRight } from "lucide-react";
import { useTwinStore } from "@/store/useTwinStore";
import { StatusPill } from "@/components/StatusPill";
import { cn } from "@/lib/utils";

const FILTERS = ["All", "Donor", "Recipient", "Phase-II", "Pumping"];

export function AssetTable() {
  const { assetFilter, setAssetFilter, searchQuery, getAssetRows, flyToAsset, selectedAsset } =
    useTwinStore();

  const rows = getAssetRows().filter((r) => {
    const matchFilter = assetFilter === "All" || r.category === assetFilter;
    const q = searchQuery.trim().toLowerCase();
    const matchQuery =
      !q ||
      r.name.toLowerCase().includes(q) ||
      r.riverBasin.toLowerCase().includes(q) ||
      r.owner.toLowerCase().includes(q);
    return matchFilter && matchQuery;
  });

  const getStatusTone = (status) => {
    if (status === "Deficit Risk") return "red";
    if (status === "Flood Cushion" || status === "Under Construction") return "amber";
    if (status === "Compliant" || status === "Active Transfer") return "green";
    return "neutral";
  };

  return (
    <section className="rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-4 sm:p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h3 className="font-display text-base font-semibold text-white">Assets</h3>
          <p className="text-xs text-[#8e8e93]">
            Click any reservoir, canal, or Phase-II structure to fly the map and inspect live telemetry
          </p>
        </div>

        <div className="flex flex-wrap gap-1.5" role="group" aria-label="Filter assets by basin role">
          {FILTERS.map((f) => {
            const active = assetFilter === f;
            return (
              <button
                key={f}
                type="button"
                onClick={() => setAssetFilter(f)}
                className={cn(
                  "rounded-full px-3.5 py-1 text-xs font-medium transition-all duration-150 focus:outline-none focus:ring-2 focus:ring-[#38bdf8]",
                  active
                    ? "bg-[#f5f4ef] text-[#0f0f0f] font-semibold"
                    : "border border-white/[0.08] bg-[#222222] text-zinc-300 hover:border-white/[0.16] hover:text-white"
                )}
              >
                {f}
              </button>
            );
          })}
        </div>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-white/[0.08] text-[11px] font-semibold uppercase tracking-wider text-[#8e8e93]">
              <th className="py-2.5 pr-4">Asset</th>
              <th className="py-2.5 pr-4">River / Basin</th>
              <th className="py-2.5 pr-4 text-right">Live Storage</th>
              <th className="py-2.5 pr-4 text-right">Fill %</th>
              <th className="py-2.5 pr-4">Status</th>
              <th className="py-2.5 text-right">Owner</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/[0.06]">
            {rows.map((row) => {
              const isSelected = selectedAsset?.id === row.id;
              return (
                <tr
                  key={row.id}
                  onClick={() => flyToAsset(row)}
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      flyToAsset(row);
                    }
                  }}
                  className={cn(
                    "cursor-pointer transition-colors duration-150 hover:bg-white/[0.04] focus:bg-white/[0.06] focus:outline-none",
                    isSelected && "bg-[#38bdf8]/[0.08]"
                  )}
                >
                  <td className="py-3 pr-4 font-medium text-white">
                    <div className="flex items-center gap-1.5">
                      <span>{row.name}</span>
                      <ArrowUpRight className="h-3.5 w-3.5 text-zinc-500" />
                    </div>
                  </td>
                  <td className="py-3 pr-4 text-zinc-400">{row.riverBasin}</td>
                  <td className="py-3 pr-4 text-right tabular-nums text-zinc-200">
                    {row.currentStorage} <span className="text-[#8e8e93]">/ {row.liveCapacity} MCM</span>
                  </td>
                  <td className="py-3 pr-4 text-right tabular-nums font-semibold text-[#38bdf8]">
                    {row.fillPct}%
                  </td>
                  <td className="py-3 pr-4">
                    <StatusPill status={getStatusTone(row.status)} dot>
                      {row.status}
                    </StatusPill>
                  </td>
                  <td className="py-3 text-right text-zinc-400">{row.owner}</td>
                </tr>
              );
            })}
            {rows.length === 0 && (
              <tr>
                <td colSpan={6} className="py-6 text-center text-zinc-500">
                  No assets match the current filter.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
