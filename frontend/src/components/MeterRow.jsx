import React from "react";
import { cn } from "@/lib/utils";

export function MeterRow({ label, valueMcm, maxMcm, pct }) {
  const clamped = Math.max(0, Math.min(100, pct || 0));
  const segments = 20;
  const activeSegments = Math.round((clamped / 100) * segments);

  const barColor =
    clamped < 30 ? "bg-[#f43f5e]" : clamped > 85 ? "bg-[#f59e0b]" : "bg-[#38bdf8]";

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-xs">
        <span className="font-medium text-zinc-200">{label}</span>
        <span className="tabular-nums text-[#8e8e93]">
          <span className="text-zinc-100 font-medium">{valueMcm}</span> / {maxMcm} MCM{" "}
          <span className="ml-1 font-semibold text-zinc-300">({clamped.toFixed(0)}%)</span>
        </span>
      </div>
      <div
        className="grid grid-cols-20 gap-[2px]"
        style={{ gridTemplateColumns: `repeat(${segments}, minmax(0, 1fr))` }}
        role="progressbar"
        aria-valuenow={Math.round(clamped)}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label={`${label} fill ${clamped.toFixed(0)}%`}
      >
        {Array.from({ length: segments }).map((_, idx) => (
          <span
            key={idx}
            className={cn(
              "h-1.5 rounded-[2px] transition-colors duration-150",
              idx < activeSegments ? barColor : "bg-white/[0.08]"
            )}
          />
        ))}
      </div>
    </div>
  );
}
