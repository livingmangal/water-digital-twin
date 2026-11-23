import React, { useState } from "react";
import * as Collapsible from "@radix-ui/react-collapsible";
import { ChevronDown, ChevronUp } from "lucide-react";

export function LegendPanel() {
  const [open, setOpen] = useState(true);

  return (
    <Collapsible.Root
      open={open}
      onOpenChange={setOpen}
      className="w-[235px] rounded-2xl border border-white/[0.1] bg-[#1a1a1a]/95 p-3 text-zinc-100"
    >
      <Collapsible.Trigger asChild>
        <button
          type="button"
          className="flex w-full items-center justify-between text-[11px] font-semibold uppercase tracking-wider text-zinc-300 focus:outline-none"
        >
          <span>Hydraulic Network Legend</span>
          {open ? <ChevronDown className="h-3.5 w-3.5" /> : <ChevronUp className="h-3.5 w-3.5" />}
        </button>
      </Collapsible.Trigger>

      <Collapsible.Content className="mt-2.5 space-y-1.5 text-[11px] text-zinc-400">
        <div className="flex items-center gap-2">
          <span className="h-[3px] w-4 rounded bg-[#38bdf8]" />
          <span>Ken River (Donor Basin)</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="h-[3px] w-4 rounded bg-[#2dd4bf]" />
          <span>Betwa River (Recipient)</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="h-0 w-4 border-t-[3px] border-dashed border-[#f59e0b]" />
          <span>Link Canal (72 m³/s max)</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full border-2 border-[#38bdf8] bg-[#1a1a1a]" />
          <span>Major Dams (Fill-coded ring)</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full border border-white bg-[#a855f7]" />
          <span>Phase-II Assets</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full border border-white bg-[#ec4899]" />
          <span>CWC HO/FF Gauges</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full border border-white bg-[#10b981]" />
          <span>Panna E-Flow Checkpoint</span>
        </div>
      </Collapsible.Content>
    </Collapsible.Root>
  );
}
