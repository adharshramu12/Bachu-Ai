import { ApiBanner } from "@/components/shell/api-banner";
import { AppSidebar } from "@/components/shell/app-sidebar";

export default function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh">
      <AppSidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <ApiBanner />
        {children}
      </div>
    </div>
  );
}
