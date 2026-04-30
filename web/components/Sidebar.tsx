"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  LayoutDashboard,
  BookOpen,
  Activity,
  LogOut,
  Zap,
} from "lucide-react";
import { createClient } from "@/lib/supabase/client";

const items = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/dashboard/events", label: "Events", icon: Activity },
  { href: "/docs", label: "API Docs", icon: BookOpen },
];

type SidebarUser = {
  sub: string;
  tenant_id: string;
  email?: string;
};

export function Sidebar({ user }: { user: SidebarUser | null }) {
  const pathname = usePathname();
  const router = useRouter();

  async function logout() {
    const supabase = createClient();
    await supabase.auth.signOut();
    // Clear any legacy demo cookie too.
    await fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
    router.push("/login");
    router.refresh();
  }

  return (
    <aside
      style={{
        width: 260,
        minHeight: "100vh",
        borderRight: "1px solid var(--color-border)",
        background: "var(--color-bg-surface)",
        padding: "24px 16px",
        display: "flex",
        flexDirection: "column",
        gap: 24,
      }}
    >
      <Link
        href="/"
        style={{
          display: "flex",
          alignItems: "center",
          gap: 10,
          padding: "0 14px 16px",
          borderBottom: "1px solid var(--color-border)",
          color: "var(--color-text-primary)",
        }}
      >
        <span
          style={{
            width: 32,
            height: 32,
            borderRadius: 8,
            background:
              "linear-gradient(135deg, var(--color-primary), var(--color-accent-purple))",
            display: "grid",
            placeItems: "center",
            boxShadow: "var(--shadow-glow)",
          }}
        >
          <Zap size={18} color="#fff" />
        </span>
        <span style={{ fontFamily: "var(--font-display)", fontWeight: 600, fontSize: 16 }}>
          ConcurServe
        </span>
      </Link>

      <nav style={{ display: "flex", flexDirection: "column", gap: 4 }}>
        {items.map(({ href, label, icon: Icon }) => {
          const active =
            href === "/dashboard"
              ? pathname === href
              : pathname.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={`nav-item ${active ? "nav-item--active" : ""}`}
            >
              <Icon size={16} />
              <span>{label}</span>
            </Link>
          );
        })}
      </nav>

      <div style={{ marginTop: "auto", borderTop: "1px solid var(--color-border)", paddingTop: 16 }}>
        {user && (
          <div style={{ padding: "0 14px 12px" }}>
            <div className="card__label">Signed in</div>
            <div
              style={{
                fontSize: 13,
                color: "var(--color-text-primary)",
                marginTop: 4,
                overflow: "hidden",
                textOverflow: "ellipsis",
                whiteSpace: "nowrap",
              }}
            >
              {user.email || `${String(user.sub).slice(0, 16)}…`}
            </div>
            {user.tenant_id && (
              <div style={{ fontSize: 12, color: "var(--color-text-secondary)", marginTop: 2 }}>
                tenant: {String(user.tenant_id).slice(0, 8)}…
              </div>
            )}
          </div>
        )}
        <button onClick={logout} className="btn btn-ghost" style={{ width: "100%" }}>
          <LogOut size={16} /> Sign out
        </button>
      </div>
    </aside>
  );
}
