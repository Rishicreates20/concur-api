import { redirect } from "next/navigation";
import { cookies } from "next/headers";
import { Sidebar } from "@/components/Sidebar";
import { ACCESS_COOKIE, decodeJwt } from "@/lib/api";

export default async function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const cookieStore = await cookies();
  const access = cookieStore.get(ACCESS_COOKIE)?.value;
  if (!access) {
    redirect("/login");
  }
  const claims = decodeJwt(access);
  const user =
    claims && typeof claims.sub === "string" && typeof claims.tenant_id === "string"
      ? { sub: claims.sub, tenant_id: claims.tenant_id }
      : null;

  return (
    <div style={{ display: "grid", gridTemplateColumns: "260px 1fr", minHeight: "100vh" }}>
      <Sidebar user={user} />
      <div style={{ overflowY: "auto" }}>{children}</div>
    </div>
  );
}
