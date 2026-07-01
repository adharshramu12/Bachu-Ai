import type { Role } from "@bachu/types";

/**
 * One shared identity color per boardroom seat, reused across the department
 * cards and the boardroom debate so each role reads as the same "person"
 * everywhere in the UI.
 */
export interface RoleColor {
  border: string;
  text: string;
  bg: string;
  dot: string;
}

export const ROLE_COLORS: Record<Role, RoleColor> = {
  ceo: {
    border: "border-amber-500/40",
    text: "text-amber-400",
    bg: "bg-amber-500/10",
    dot: "bg-amber-400",
  },
  cto: {
    border: "border-sky-500/40",
    text: "text-sky-400",
    bg: "bg-sky-500/10",
    dot: "bg-sky-400",
  },
  finance: {
    border: "border-emerald-500/40",
    text: "text-emerald-400",
    bg: "bg-emerald-500/10",
    dot: "bg-emerald-400",
  },
  marketing: {
    border: "border-fuchsia-500/40",
    text: "text-fuchsia-400",
    bg: "bg-fuchsia-500/10",
    dot: "bg-fuchsia-400",
  },
  legal: {
    border: "border-violet-500/40",
    text: "text-violet-400",
    bg: "bg-violet-500/10",
    dot: "bg-violet-400",
  },
  research: {
    border: "border-cyan-500/40",
    text: "text-cyan-400",
    bg: "bg-cyan-500/10",
    dot: "bg-cyan-400",
  },
};

export function roleColor(role: string): RoleColor {
  return ROLE_COLORS[role as Role] ?? ROLE_COLORS.research;
}
