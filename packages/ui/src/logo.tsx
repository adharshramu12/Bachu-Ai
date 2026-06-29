import type { SVGProps } from "react";
import { cn } from "./cn";

/**
 * BACHU mark — a minimal concentric "living organization" glyph.
 * Inherits `currentColor`, so color is controlled via Tailwind text utilities.
 */
export function Logo({ className, ...props }: SVGProps<SVGSVGElement>) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.6}
      aria-hidden="true"
      className={cn("h-6 w-6", className)}
      {...props}
    >
      <circle cx="12" cy="12" r="9" opacity={0.35} />
      <circle cx="12" cy="12" r="5" opacity={0.7} />
      <circle cx="12" cy="12" r="1.6" fill="currentColor" stroke="none" />
    </svg>
  );
}
