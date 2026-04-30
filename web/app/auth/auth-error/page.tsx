import Link from "next/link";
import { AlertTriangle } from "lucide-react";

export default async function AuthErrorPage({
  searchParams,
}: {
  searchParams: Promise<{ msg?: string }>;
}) {
  const sp = await searchParams;
  const msg = sp.msg || "Something went wrong while signing you in.";
  return (
    <main style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 24 }}>
      <div className="card card--glass" style={{ maxWidth: 420, textAlign: "center" }}>
        <div
          style={{
            width: 48,
            height: 48,
            borderRadius: 12,
            background: "rgba(239,68,68,0.1)",
            border: "1px solid rgba(239,68,68,0.3)",
            display: "grid",
            placeItems: "center",
            margin: "0 auto 16px",
          }}
        >
          <AlertTriangle size={22} color="var(--color-error)" />
        </div>
        <h4 style={{ marginBottom: 8 }}>Sign-in failed</h4>
        <p style={{ fontSize: 14, marginBottom: 20 }}>{msg}</p>
        <Link href="/login" className="btn btn-primary" style={{ width: "100%" }}>
          Back to sign in
        </Link>
      </div>
    </main>
  );
}
