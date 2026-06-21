import * as React from "react";
import { cn } from "@/lib/utils";
import { SmartChip } from "@/store/consultation";

interface SmartChipsProps {
  chips: SmartChip[];
  onChipClick: (chip: SmartChip) => void;
  className?: string;
}

export function SmartChips({ chips, onChipClick, className }: SmartChipsProps) {
  if (!chips.length) return null;

  return (
    <div className={cn("flex flex-wrap gap-2", className)}>
      {chips.map((chip) => (
        <button
          key={chip.id}
          onClick={() => onChipClick(chip)}
          className="chip-accessible text-[var(--color-foreground)]"
        >
          {chip.label}
        </button>
      ))}
    </div>
  );
}
