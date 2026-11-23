import React from "react";
import * as SelectPrimitive from "@radix-ui/react-select";
import * as SliderPrimitive from "@radix-ui/react-slider";
import * as CheckboxPrimitive from "@radix-ui/react-checkbox";
import * as DialogPrimitive from "@radix-ui/react-dialog";
import { Check, ChevronDown, X } from "lucide-react";
import { cn } from "@/lib/utils";

export function Button({ className, variant = "secondary", size = "md", ...props }) {
  const variants = {
    primary: "bg-[#38bdf8] text-[#0f0f0f] font-semibold hover:bg-[#56ccf9] focus-visible:ring-[#38bdf8]",
    secondary: "bg-[#222222] text-zinc-100 border border-white/[0.08] hover:bg-[#2a2a2a] hover:border-white/[0.14]",
    ghost: "bg-transparent text-zinc-300 hover:bg-white/[0.06] hover:text-white",
    cream: "bg-[#f5f4ef] text-[#0f0f0f] font-semibold hover:bg-white",
  };
  const sizes = {
    sm: "h-8 px-3 text-xs rounded-lg",
    md: "h-9 px-4 text-xs rounded-xl",
    icon: "h-8 w-8 rounded-lg justify-center",
  };
  return (
    <button
      className={cn(
        "inline-flex items-center gap-1.5 transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#38bdf8] disabled:opacity-50 disabled:pointer-events-none",
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    />
  );
}

export function Select({ value, onValueChange, children, placeholder, ariaLabel, className }) {
  return (
    <SelectPrimitive.Root value={value} onValueChange={onValueChange}>
      <SelectPrimitive.Trigger
        aria-label={ariaLabel}
        className={cn(
          "inline-flex h-8 w-full items-center justify-between gap-2 rounded-xl border border-white/[0.08] bg-[#222222] px-3 text-xs text-zinc-100 transition-colors duration-150 hover:border-white/[0.16] focus:outline-none focus:ring-2 focus:ring-[#38bdf8]",
          className
        )}
      >
        <SelectPrimitive.Value placeholder={placeholder} />
        <SelectPrimitive.Icon>
          <ChevronDown className="h-3.5 w-3.5 text-zinc-400" />
        </SelectPrimitive.Icon>
      </SelectPrimitive.Trigger>
      <SelectPrimitive.Portal>
        <SelectPrimitive.Content
          position="popper"
          sideOffset={6}
          className="z-50 max-h-72 min-w-[180px] overflow-hidden rounded-xl border border-white/[0.1] bg-[#1a1a1a] p-1 text-zinc-100"
        >
          <SelectPrimitive.Viewport className="p-0.5">{children}</SelectPrimitive.Viewport>
        </SelectPrimitive.Content>
      </SelectPrimitive.Portal>
    </SelectPrimitive.Root>
  );
}

export function SelectGroup({ label, children }) {
  return (
    <SelectPrimitive.Group>
      {label && (
        <SelectPrimitive.Label className="px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-zinc-500">
          {label}
        </SelectPrimitive.Label>
      )}
      {children}
    </SelectPrimitive.Group>
  );
}

export function SelectItem({ value, children }) {
  return (
    <SelectPrimitive.Item
      value={value}
      className="relative flex cursor-pointer select-none items-center rounded-lg py-1.5 pl-7 pr-2.5 text-xs text-zinc-200 outline-none data-[highlighted]:bg-[#38bdf8]/15 data-[highlighted]:text-[#38bdf8]"
    >
      <span className="absolute left-2 flex h-3.5 w-3.5 items-center justify-center">
        <SelectPrimitive.ItemIndicator>
          <Check className="h-3 w-3 text-[#38bdf8]" />
        </SelectPrimitive.ItemIndicator>
      </span>
      <SelectPrimitive.ItemText>{children}</SelectPrimitive.ItemText>
    </SelectPrimitive.Item>
  );
}

export function Slider({ value, onValueChange, onValueCommit, min = 0, max = 100, step = 1, ariaLabel, className }) {
  return (
    <SliderPrimitive.Root
      aria-label={ariaLabel}
      value={value}
      onValueChange={onValueChange}
      onValueCommit={onValueCommit}
      min={min}
      max={max}
      step={step}
      className={cn("relative flex w-full touch-none select-none items-center py-1", className)}
    >
      <SliderPrimitive.Track className="relative h-1.5 w-full grow overflow-hidden rounded-full bg-white/[0.1]">
        <SliderPrimitive.Range className="absolute h-full bg-[#38bdf8]" />
      </SliderPrimitive.Track>
      <SliderPrimitive.Thumb className="block h-3.5 w-3.5 rounded-full border-2 border-[#0f0f0f] bg-[#38bdf8] transition-transform duration-150 hover:scale-110 focus:outline-none focus:ring-2 focus:ring-[#38bdf8]" />
    </SliderPrimitive.Root>
  );
}

export function Checkbox({ checked, onCheckedChange, id, label }) {
  return (
    <label htmlFor={id} className="flex cursor-pointer items-center gap-2 text-xs text-zinc-300 hover:text-white select-none">
      <CheckboxPrimitive.Root
        id={id}
        checked={checked}
        onCheckedChange={onCheckedChange}
        className="flex h-4 w-4 shrink-0 items-center justify-center rounded border border-white/[0.18] bg-[#141414] transition-colors data-[state=checked]:border-[#38bdf8] data-[state=checked]:bg-[#38bdf8] focus:outline-none focus:ring-2 focus:ring-[#38bdf8]"
      >
        <CheckboxPrimitive.Indicator>
          <Check className="h-3 w-3 text-[#0f0f0f] stroke-[3]" />
        </CheckboxPrimitive.Indicator>
      </CheckboxPrimitive.Root>
      <span>{label}</span>
    </label>
  );
}

export function Dialog({ open, onOpenChange, title, description, children }) {
  return (
    <DialogPrimitive.Root open={open} onOpenChange={onOpenChange}>
      <DialogPrimitive.Portal>
        <DialogPrimitive.Overlay className="fixed inset-0 z-50 bg-black/70" />
        <DialogPrimitive.Content className="fixed left-1/2 top-1/2 z-50 w-[92vw] max-w-md -translate-x-1/2 -translate-y-1/2 rounded-2xl border border-white/[0.1] bg-[#1a1a1a] p-5 text-zinc-100 focus:outline-none">
          <div className="flex items-start justify-between gap-4 mb-3">
            <div>
              <DialogPrimitive.Title className="font-display text-base font-semibold">{title}</DialogPrimitive.Title>
              {description && (
                <DialogPrimitive.Description className="mt-1 text-xs text-zinc-400">
                  {description}
                </DialogPrimitive.Description>
              )}
            </div>
            <DialogPrimitive.Close
              aria-label="Close modal"
              className="rounded-lg p-1 text-zinc-400 hover:bg-white/[0.08] hover:text-white"
            >
              <X className="h-4 w-4" />
            </DialogPrimitive.Close>
          </div>
          {children}
        </DialogPrimitive.Content>
      </DialogPrimitive.Portal>
    </DialogPrimitive.Root>
  );
}
