import React from "react";
import { Layers } from "lucide-react";
import { Checkbox } from "@/components/ui/primitives";
import { useTwinStore } from "@/store/useTwinStore";

const LAYER_LABELS = [
  { key: "basins", label: "Catchments (Ken/Betwa)" },
  { key: "rivers", label: "River Reaches" },
  { key: "canal", label: "Link Canal (216.5 km)" },
  { key: "reservoirs", label: "Phase-I & Cascade Dams" },
  { key: "phase2", label: "Phase-II (Orr, Kotha, Bina)" },
  { key: "gauges", label: "CWC Gauge Stations" },
  { key: "demands", label: "Demand & E-Flow Nodes" },
];

export function LayerPanel() {
  const { layerVisibility, toggleLayer } = useTwinStore();

  return (
    <div className="w-[215px] rounded-2xl border border-white/[0.1] bg-[#1a1a1a]/95 p-3.5 text-zinc-100">
      <div className="mb-2.5 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-zinc-300">
        <Layers className="h-3.5 w-3.5 text-[#38bdf8]" />
        <span>Spatial Layers</span>
      </div>
      <div className="space-y-2">
        {LAYER_LABELS.map((item) => (
          <Checkbox
            key={item.key}
            id={`layer-${item.key}`}
            checked={layerVisibility[item.key]}
            onCheckedChange={() => toggleLayer(item.key)}
            label={item.label}
          />
        ))}
      </div>
    </div>
  );
}
