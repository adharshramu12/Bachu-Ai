import type { LucideIcon } from "lucide-react";
import { Brain, LayoutDashboard, Rocket, Settings } from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
  /** Disabled items are visible but marked as upcoming (honest placeholders). */
  enabled: boolean;
  hint?: string;
}

export const navItems: NavItem[] = [
  { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard, enabled: true },
  { label: "Missions", href: "/dashboard", icon: Rocket, enabled: false, hint: "In org" },
  { label: "Knowledge", href: "/dashboard", icon: Brain, enabled: false, hint: "Soon" },
  { label: "Settings", href: "/dashboard", icon: Settings, enabled: false, hint: "Soon" },
];
