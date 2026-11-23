import React from "react";
import { X } from "lucide-react";
import { StatusPill } from "@/components/StatusPill";

export function MapPopup({ asset, onClose }) {
  if (!asset) return null;

  const pillStatus =
    asset.status === "Deficit Risk"
      ? "red"
      : asset.status === "Flood Cushion"
        ? "amber"
        : asset.status === "Compliant" || asset.status === "Active Transfer"
          ? "green"
          : "cyan";

  return (
    <div className="w-[270px] rounded-2xl border border-white/[0.12] bg-[#1a1a1a] p-4 text-zinc-100">
      <div className="flex items-start justify-between gap-2">
        <div>
          <h4 className="font-display text-sm font-semibold text-white leading-snug">{asset.name}</h4>
          <p className="text-[11px] text-[#8e8e93] mt-0.5">{asset.riverBasin}</p>
        </div>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close popup"
          className="rounded-lg p-1 text-zinc-400 hover:bg-white/[0.08] hover:text-white"
        >
          <X className="h-3.5 w-3.5" />
        </button>
      </div>

      <div className="mt-2.5 flex items-center justify-between">
        <StatusPill status={pillStatus} dot>
          {asset.status}
        </StatusPill>
        <span className="text-xs font-semibold tabular-nums text-[#38bdf8]">
          {asset.fillPct}% Fill
        </span>
      </div>

      <div className="mt-3 grid grid-cols-2 gap-2 border-t border-white/[0.08] pt-2.5 text-[11px]">
        <div>
          <span className="block text-[10px] uppercase text-[#8e8e93]">Gross / Live</span>
          <span className="font-medium text-zinc-100 tabular-nums">
            {asset.grossCapacity} / {asset.liveCapacity} MCM
          </span>
        </div>
        <div>
          <span className="block text-[10px] uppercase text-[#8e8e93]">FRL / Dead</span>
          <span className="font-medium text-zinc-100 tabular-nums">
            {asset.frl} m / {asset.deadStorage} MCM
          </span>
        </div>
        <div>
          <span className="block text-[10px] uppercase text-[#8e8e93]">Hydropower</span>
          <span className="font-medium text-zinc-100 tabular-nums">{asset.hydroMw} MW</span>
        </div>
        <div>
          <span className="block text-[10px] uppercase text-[#8e8e93]">Owner</span>
          <span className="font-medium text-zinc-200 truncate block">{asset.owner}</span>
        </div>
      </div>
    </div>
  );
}
