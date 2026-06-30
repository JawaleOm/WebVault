import * as React from "react";
import { cn } from "@/lib/utils";

export interface SpinnerProps extends React.HTMLAttributes<HTMLDivElement> {
  size?: "sm" | "md" | "lg";
}

export function Spinner({ className, size = "md", ...props }: SpinnerProps) {
  return (
    <div
      className={cn(
        "animate-spin rounded-full border-t-2 border-r-2 border-primary border-t-transparent",
        {
          "h-4 w-4 border-2": size === "sm",
          "h-8 w-8 border-t-2 border-r-2": size === "md",
          "h-12 w-12 border-t-3 border-r-3": size === "lg",
        },
        className
      )}
      {...props}
    />
  );
}
// Spinner component
