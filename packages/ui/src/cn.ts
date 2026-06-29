import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

/**
 * Canonical class-name combiner for the whole monorepo.
 * `clsx` resolves conditionals; `tailwind-merge` dedupes conflicting Tailwind
 * utilities (e.g. `px-2 px-4` → `px-4`). Web's `@/lib/utils` re-exports this so
 * there is exactly one `cn` implementation.
 */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}
