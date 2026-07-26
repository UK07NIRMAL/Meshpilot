import { forwardRef } from "react";
import { cn } from "@/lib/utils";

export const Input = forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => {
    return (
      <input
        ref={ref}
        className={cn(
          "h-10 w-full rounded-lg border border-ink-border bg-ink px-3 text-sm text-text placeholder:text-text-faint",
          "focus-visible:border-signal/50",
          className
        )}
        {...props}
      />
    );
  }
);
Input.displayName = "Input";
