import React from "react";
import { ArrowUpRight } from "lucide-react";
import { cn } from "@/lib/utils";

export function KpiCard({
  title,
  value,
  unit,
  badge,
  subtitle,
  onHeaderClick,
  children,
  className,
}) {
  return (
    <section
      className={cn(
        "rounded-2xl border border-white/[0.08] bg-[#1a1a1a] p-4 sm:p-5 transition-colors duration-150 hover:border-white/[0.14]",
        className
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-semibold uppercase tracking-wider text-[#8e8e93]">
          {title}
        </span>
        <div className="flex items-center gap-1.5">
          {badge}
          <button
            type="button"
            onClick={onHeaderClick}
            aria-label={`Inspect ${title}`}
            className="flex h-6 w-6 items-center justify-center rounded-full border border-white/[0.08] bg-[#222222] text-zinc-400 transition-colors duration-150 hover:border-[#38bdf8]/40 hover:text-[#38bdf8] focus:outline-none focus:ring-2 focus:ring-[#38bdf8]"
          >
            <ArrowUpRight className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>

      {value !== undefined && (
        <div className="mt-2.5 flex items-baseline gap-1.5">
          <span className="font-display text-[30px] leading-none font-semibold tracking-tight text-white">
            {value}
          </span>
          {unit && <span className="text-xs font-medium text-[#8e8e93]">{unit}</span>}
        </div>
      )}

      {subtitle && <p className="mt-1.5 text-xs text-[#8e8e93]">{subtitle}</p>}

      {children && <div className="mt-3">{children}</div>}
    </section>
  );
}
