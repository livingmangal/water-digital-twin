import React from "react";
import * as Collapsible from "@radix-ui/react-collapsible";
import { ChevronDown, ChevronUp, Pause, Play, SlidersHorizontal } from "lucide-react";
import { useTwinStore } from "@/store/useTwinStore";
import { Button, Select, SelectGroup, SelectItem, Slider } from "@/components/ui/primitives";
import { StatusPill } from "@/components/StatusPill";

const MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

export function ControlBar() {
  const {
    controlBarOpen,
    setControlBarOpen,
    scenario,
    setScenario,
    strategy,
    setStrategy,
    rainfallMultiplier,
    setRainfallMultiplier,
    month,
    setMonth,
    isPlaying,
    togglePlay,
  } = useTwinStore();

  const season = month >= 6 && month <= 9 ? "Monsoon" : month >= 10 || month <= 2 ? "Rabi" : "Zaid/Dry";

  return (
    <Collapsible.Root
      open={controlBarOpen}
      onOpenChange={setControlBarOpen}
      className="border-b border-white/[0.08] bg-[#141414]"
    >
      <div className="mx-auto flex max-w-[1600px] items-center justify-between px-4 py-2 sm:px-6">
        <div className="flex items-center gap-2 text-xs text-zinc-400">
          <SlidersHorizontal className="h-3.5 w-3.5 text-[#38bdf8]" />
          <span className="font-medium text-zinc-200">Simulation Controls</span>
          <span className="hidden sm:inline text-zinc-500">•</span>
          <span className="hidden sm:inline text-zinc-400">
            {scenario} • {strategy} • {rainfallMultiplier.toFixed(2)}x Rain • Month {month}: {MONTH_NAMES[month - 1]} ({season})
          </span>
        </div>
        <Collapsible.Trigger asChild>
          <button
            type="button"
            aria-label={controlBarOpen ? "Collapse simulation controls" : "Expand simulation controls"}
            className="inline-flex items-center gap-1 rounded-lg border border-white/[0.08] bg-[#1a1a1a] px-2.5 py-1 text-[11px] font-medium text-zinc-300 hover:border-white/[0.16] hover:text-white focus:outline-none focus:ring-2 focus:ring-[#38bdf8]"
          >
            {controlBarOpen ? (
              <>
                Hide <ChevronUp className="h-3.5 w-3.5" />
              </>
            ) : (
              <>
                Controls <ChevronDown className="h-3.5 w-3.5" />
              </>
            )}
          </button>
        </Collapsible.Trigger>
      </div>

      <Collapsible.Content className="border-t border-white/[0.06] bg-[#121212]">
        <div className="mx-auto grid max-w-[1600px] grid-cols-1 gap-3 px-4 py-3 sm:px-6 md:grid-cols-2 lg:grid-cols-4 lg:items-center">
          {/* Climate / Historical Year */}
          <div className="space-y-1">
            <label className="block text-[10px] font-semibold uppercase tracking-wider text-[#8e8e93]">
              Climate / Historical Year
            </label>
            <Select value={scenario} onValueChange={setScenario} ariaLabel="Select climate scenario">
              <SelectGroup label="Calibrated Regimes">
                <SelectItem value="NORMAL">Normal Monsoon (1,022 mm Ken)</SelectItem>
                <SelectItem value="DROUGHT">Severe Bundelkhand Drought</SelectItem>
                <SelectItem value="FLOOD">Monsoon Cloudburst / Flood</SelectItem>
              </SelectGroup>
              <SelectGroup label="Observed ERA5 Historical">
                <SelectItem value="HIST_2002">2002 El Niño Drought (ERA5)</SelectItem>
                <SelectItem value="HIST_2007">2007 Extreme Drought (ERA5)</SelectItem>
                <SelectItem value="HIST_2015">2015 Multi-Year Drought (ERA5)</SelectItem>
                <SelectItem value="HIST_2019">2019 Monsoon Flood (ERA5)</SelectItem>
                <SelectItem value="HIST_2022">2022 Wet Monsoon (ERA5)</SelectItem>
                <SelectItem value="HIST_2023">2023 Reference Normal (ERA5)</SelectItem>
              </SelectGroup>
            </Select>
          </div>

          {/* Transfer Dispatch Strategy */}
          <div className="space-y-1">
            <label className="block text-[10px] font-semibold uppercase tracking-wider text-[#8e8e93]">
              Transfer Dispatch Strategy
            </label>
            <Select value={strategy} onValueChange={setStrategy} ariaLabel="Select transfer dispatch strategy">
              <SelectItem value="PPO">PPO Adaptive RL Agent</SelectItem>
              <SelectItem value="NSGA2">NSGA-II Pareto Knee</SelectItem>
              <SelectItem value="RULE_CURVE">Traditional Rule Curve (SOP)</SelectItem>
              <SelectItem value="NO_TRANSFER">Baseline: No Transfer</SelectItem>
            </Select>
          </div>

          {/* Rainfall Anomaly Multiplier */}
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <label className="text-[10px] font-semibold uppercase tracking-wider text-[#8e8e93]">
                Rainfall Anomaly Multiplier
              </label>
              <span className="text-xs font-semibold tabular-nums text-[#38bdf8]">
                {rainfallMultiplier.toFixed(2)}x
              </span>
            </div>
            <Slider
              ariaLabel="Rainfall Anomaly Multiplier"
              min={0.5}
              max={1.5}
              step={0.05}
              value={[rainfallMultiplier]}
              onValueChange={([v]) => setRainfallMultiplier(v, false)}
              onValueCommit={([v]) => setRainfallMultiplier(v, true)}
            />
          </div>

          {/* Monthly Timeline Playback */}
          <div className="space-y-1">
            <div className="flex items-center justify-between gap-2">
              <label className="text-[10px] font-semibold uppercase tracking-wider text-[#8e8e93]">
                Monthly Timeline Playback
              </label>
              <StatusPill status="cyan">
                Month {month}: {MONTH_NAMES[month - 1]} ({season})
              </StatusPill>
            </div>
            <div className="flex items-center gap-2.5">
              <Button
                type="button"
                variant={isPlaying ? "primary" : "secondary"}
                size="sm"
                onClick={togglePlay}
                aria-label={isPlaying ? "Pause monthly playback" : "Play monthly playback"}
                className="shrink-0"
              >
                {isPlaying ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
                {isPlaying ? "Pause" : "Play"}
              </Button>
              <Slider
                ariaLabel="Month Scrubber"
                min={1}
                max={12}
                step={1}
                value={[month]}
                onValueChange={([m]) => setMonth(m)}
              />
            </div>
          </div>
        </div>
      </Collapsible.Content>
    </Collapsible.Root>
  );
}
