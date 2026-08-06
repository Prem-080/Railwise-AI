import { NavLink } from "react-router-dom";
import { Boxes, LayoutDashboard, Route } from "lucide-react";
import { cn } from "@/lib/utils";

const links = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/rakes", label: "Incoming Rakes", icon: Route },
];

export function Sidebar() {
  return (
    <aside className="flex w-60 flex-col border-r border-border bg-card/40">
      <div className="flex items-center gap-2 border-b border-border px-5 py-4">
        <Boxes className="h-6 w-6 text-primary" />
        <div>
          <p className="text-sm font-bold leading-tight">RailWise AI</p>
          <p className="text-[11px] text-muted-foreground">Yard Decision Support</p>
        </div>
      </div>
      <nav className="flex-1 space-y-1 p-3">
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-primary/15 text-primary"
                  : "text-muted-foreground hover:bg-accent hover:text-foreground",
              )
            }
          >
            <Icon className="h-4 w-4" />
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="border-t border-border p-4 text-[11px] text-muted-foreground">
        AI decision layer · simulation only
      </div>
    </aside>
  );
}