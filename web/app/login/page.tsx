"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Zap, ArrowRight } from "lucide-react";

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("demo");
  const [password, setPassword] = useState("demo");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ grant_type: "password", username, password }),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.message || `Login failed (${res.status})`);
      }
      router.push("/dashboard");
      router.refresh();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 24, position: "relative", overflow: "hidden" }}>
      <div className="hero-blob" style={{ background: "var(--color-primary)", top: -120, right: -120 }} />
      <div className="hero-blob" style={{ background: "var(--color-accent-purple)", bottom: -120, left: -120 }} />

      <div style={{ width: "100%", maxWidth: 420, position: "relative", zIndex: 2 }}>
        <Link href="/" style={{ display: "inline-flex", alignItems: "center", gap: 10, color: "var(--color-text-primary)", marginBottom: 32 }}>
          <span
            style={{
              width: 32,
              height: 32,
              borderRadius: 8,
              background: "linear-gradient(135deg, var(--color-primary), var(--color-accent-purple))",
              display: "grid",
              placeItems: "center",
              boxShadow: "var(--shadow-glow)",
            }}
          >
            <Zap size={18} color="#fff" />
          </span>
          <span style={{ fontFamily: "var(--font-display)", fontWeight: 600 }}>ConcurServe</span>
        </Link>

        <div className="card card--glass">
          <h3 style={{ marginBottom: 6 }}>Sign in</h3>
          <p style={{ fontSize: 14, marginBottom: 24 }}>
            Use the seeded demo credentials to explore the dashboard.
          </p>
          <form onSubmit={submit} style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div>
              <label className="label" htmlFor="username">Username or email</label>
              <input
                id="username"
                className="input"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                autoComplete="username"
                required
              />
            </div>
            <div>
              <label className="label" htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                className="input"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="current-password"
                required
              />
            </div>
            {error && (
              <div
                style={{
                  background: "rgba(239,68,68,0.1)",
                  border: "1px solid rgba(239,68,68,0.3)",
                  color: "var(--color-error)",
                  padding: "10px 12px",
                  borderRadius: 8,
                  fontSize: 13,
                }}
              >
                {error}
              </div>
            )}
            <button type="submit" disabled={busy} className="btn btn-primary" style={{ width: "100%", height: 44 }}>
              {busy ? "Signing in…" : <>Sign in <ArrowRight size={16} /></>}
            </button>
          </form>

          <div
            style={{
              marginTop: 20,
              padding: 12,
              background: "var(--color-bg-base)",
              border: "1px dashed var(--color-border)",
              borderRadius: 10,
              fontFamily: "var(--font-mono)",
              fontSize: 12,
              color: "var(--color-text-secondary)",
            }}
          >
            Demo creds → <span style={{ color: "var(--color-accent-cyan)" }}>demo</span> /{" "}
            <span style={{ color: "var(--color-accent-cyan)" }}>demo</span>
          </div>
        </div>
      </div>
    </main>
  );
}
