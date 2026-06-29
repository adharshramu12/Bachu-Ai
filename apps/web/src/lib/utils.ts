// Single source of `cn` for the whole monorepo lives in @bachu/ui.
// shadcn components import from "@/lib/utils"; this keeps that convention while
// avoiding a duplicate implementation.
export { cn } from "@bachu/ui";
