import { redirect } from "next/navigation";
import { Sidebar } from "@/components/Sidebar";
import { createClient } from "@/lib/supabase/server";

export default async function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    redirect("/login?next=/dashboard");
  }

  const sidebarUser = {
    sub: user.id,
    tenant_id: "", // Filled in client-side from /auth/me if needed.
    email: user.email || "",
  };

  return (
    <div style={{ display: "grid", gridTemplateColumns: "260px 1fr", minHeight: "100vh" }}>
      <Sidebar user={sidebarUser} />
      <div style={{ overflowY: "auto" }}>{children}</div>
    </div>
  );
}
