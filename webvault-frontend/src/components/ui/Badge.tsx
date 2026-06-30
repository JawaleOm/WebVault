import * as React from "react";
import { cn } from "@/lib/utils";

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "primary" | "secondary" | "success" | "warning" | "danger" | "neutral";
}

export function Badge({ className, variant = "neutral", ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
        {
          "bg-primary/10 text-primary border border-primary/20": variant === "primary",
          "bg-secondary/10 text-secondary border border-secondary/20": variant === "secondary",
          "bg-emerald-500/10 text-emerald-500 border border-emerald-500/20": variant === "success",
          "bg-amber-500/10 text-amber-500 border border-amber-500/20": variant === "warning",
          "bg-rose-500/10 text-rose-500 border border-rose-500/20": variant === "danger",
          "bg-muted/10 text-muted border border-muted/20": variant === "neutral",
        },
        className
      )}
      {...props}
    />
  );
}
// Badge component
