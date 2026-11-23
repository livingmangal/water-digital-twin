import React from "react";
import { cn } from "@/lib/utils";

export function StatusPill({ status = "neutral", dot = false, children, className }) {
  const tones = {
    green: "bg-[#10b981]/15 text-[#10b981] border-[#10b981]/30",
    amber: "bg-[#f59e0b]/15 text-[#f59e0b] border-[#f59e0b]/30",
    red: "bg-[#f43f5e]/15 text-[#f43f5e] border-[#f43f5e]/30",
    cyan: "bg-[#38bdf8]/15 text-[#38bdf8] border-[#38bdf8]/30",
    neutral: "bg-white/[0.06] text-zinc-300 border-white/[0.08]",
  };

  const dotTones = {
    green: "bg-[#10b981]",
    amber: "bg-[#f59e0b]",
    red: "bg-[#f43f5e]",
    cyan: "bg-[#38bdf8]",
    neutral: "bg-zinc-400",
  };

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium whitespace-nowrap transition-colors duration-150",
        tones[status] || tones.neutral,
        className
      )}
    >
      {dot && <span className={cn("h-1.5 w-1.5 rounded-full", dotTones[status] || dotTones.neutral)} />}
      {children}
    </span>
  );
}
