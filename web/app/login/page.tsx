"use client";

import { useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import { Zap, ArrowRight, Mail, Lock } from "lucide-react";
import { createClient } from "@/lib/supabase/client";

type Mode = "signin" | "signup" | "magic";

export default function LoginPage() {
  const router = useRouter();
  const search = useSearchParams();
  const [mode, setMode] = useState<Mode>("signin");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);

  const next = search.get("next") || "/dashboard";

  const supabase = createClient();

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    setInfo(null);
    try {
      if (mode === "signin") {
        const { error } = await supabase.auth.signInWithPassword({
          email,
          password,
        });
        if (error) throw error;
        router.push(next);
        router.refresh();
      } else if (mode === "signup") {
        const { error } = await supabase.auth.signUp({
          email,
          password,
          options: { emailRedirectTo: `${window.location.origin}/auth/callback?next=${next}` },
        });
        if (error) throw error;
        setInfo("Check your inbox for a confirmation link.");
      } else {
        // magic link
        const { error } = await supabase.auth.signInWithOtp({
          email,
          options: { emailRedirectTo: `${window.location.origin}/auth/callback?next=${next}` },
        });
        if (error) throw error;
        setInfo("Magic link sent. Check your email.");
      }
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function googleSignIn() {
    setBusy(true);
    setError(null);
    try {
      const { error } = await supabase.auth.signInWithOAuth({
        provider: "google",
        options: {
          redirectTo: `${window.location.origin}/auth/callback?next=${next}`,
        },
      });
      if (error) throw error;
      // Redirect handled by Supabase.
    } catch (err) {
      setError((err as Error).message);
      setBusy(false);
    }
  }

  return (
    <main
      style={{
        minHeight: "100vh",
        display: "grid",
        placeItems: "center",
        padding: 24,
        position: "relative",
        overflow: "hidden",
      }}
    >
      <div className="hero-blob" style={{ background: "var(--color-primary)", top: -120, right: -120 }} />
      <div className="hero-blob" style={{ background: "var(--color-accent-purple)", bottom: -120, left: -120 }} />

      <div style={{ width: "100%", maxWidth: 440, position: "relative", zIndex: 2 }}>
        <Link
          href="/"
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 10,
            color: "var(--color-text-primary)",
            marginBottom: 32,
          }}
        >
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
          <h3 style={{ marginBottom: 6 }}>
            {mode === "signup" ? "Create an account" : mode === "magic" ? "Magic link sign-in" : "Sign in"}
          </h3>
          <p style={{ fontSize: 14, marginBottom: 24 }}>
            {mode === "signup"
              ? "We'll email you a confirmation link to verify your address."
              : mode === "magic"
              ? "We'll send a one-time link to your inbox — no password needed."
              : "Use email + password, a magic link, or your Google account."}
          </p>

          {/* Tab strip */}
          <div
            style={{
              display: "flex",
              gap: 4,
              padding: 4,
              background: "var(--color-bg-base)",
              border: "1px solid var(--color-border)",
              borderRadius: 10,
              marginBottom: 20,
            }}
          >
            {(["signin", "signup", "magic"] as Mode[]).map((m) => (
              <button
                key={m}
                onClick={() => {
                  setMode(m);
                  setError(null);
                  setInfo(null);
                }}
                type="button"
                style={{
                  flex: 1,
                  padding: "8px 10px",
                  border: "none",
                  background: mode === m ? "var(--color-primary-dim)" : "transparent",
                  color: mode === m ? "var(--color-text-primary)" : "var(--color-text-secondary)",
                  fontSize: 13,
                  fontWeight: 500,
                  borderRadius: 6,
                  cursor: "pointer",
                  transition: "all var(--transition-base)",
                }}
              >
                {m === "signin" ? "Sign in" : m === "signup" ? "Sign up" : "Magic link"}
              </button>
            ))}
          </div>

          <form onSubmit={submit} style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div>
              <label className="label" htmlFor="email">Email</label>
              <div style={{ position: "relative" }}>
                <Mail
                  size={16}
                  style={{
                    position: "absolute",
                    left: 12,
                    top: "50%",
                    transform: "translateY(-50%)",
                    color: "var(--color-text-muted)",
                    pointerEvents: "none",
                  }}
                />
                <input
                  id="email"
                  type="email"
                  className="input"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  autoComplete="email"
                  required
                  style={{ paddingLeft: 38 }}
                  placeholder="you@example.com"
                />
              </div>
            </div>

            {mode !== "magic" && (
              <div>
                <label className="label" htmlFor="password">Password</label>
                <div style={{ position: "relative" }}>
                  <Lock
                    size={16}
                    style={{
                      position: "absolute",
                      left: 12,
                      top: "50%",
                      transform: "translateY(-50%)",
                      color: "var(--color-text-muted)",
                      pointerEvents: "none",
                    }}
                  />
                  <input
                    id="password"
                    type="password"
                    className="input"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    autoComplete={mode === "signup" ? "new-password" : "current-password"}
                    required
                    minLength={mode === "signup" ? 6 : undefined}
                    style={{ paddingLeft: 38 }}
                    placeholder={mode === "signup" ? "min. 6 characters" : ""}
                  />
                </div>
              </div>
            )}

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
            {info && (
              <div
                style={{
                  background: "rgba(34,211,238,0.1)",
                  border: "1px solid rgba(34,211,238,0.3)",
                  color: "var(--color-accent-cyan)",
                  padding: "10px 12px",
                  borderRadius: 8,
                  fontSize: 13,
                }}
              >
                {info}
              </div>
            )}

            <button type="submit" disabled={busy} className="btn btn-primary" style={{ width: "100%", height: 44 }}>
              {busy ? "Working…" : (
                <>
                  {mode === "signin" ? "Sign in" : mode === "signup" ? "Create account" : "Send magic link"}{" "}
                  <ArrowRight size={16} />
                </>
              )}
            </button>
          </form>

          {/* Divider */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 12,
              margin: "20px 0",
              color: "var(--color-text-muted)",
              fontSize: 12,
            }}
          >
            <div style={{ flex: 1, height: 1, background: "var(--color-border)" }} />
            OR
            <div style={{ flex: 1, height: 1, background: "var(--color-border)" }} />
          </div>

          <button
            type="button"
            onClick={googleSignIn}
            disabled={busy}
            className="btn btn-secondary"
            style={{ width: "100%", height: 44 }}
          >
            <GoogleLogo /> Continue with Google
          </button>
        </div>
      </div>
    </main>
  );
}

function GoogleLogo() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden>
      <path
        fill="#EA4335"
        d="M12 10.2v3.9h5.5c-.2 1.3-1.6 3.8-5.5 3.8-3.3 0-6-2.7-6-6.1s2.7-6.1 6-6.1c1.9 0 3.1.8 3.8 1.5l2.6-2.5C16.7 3 14.6 2 12 2 6.5 2 2 6.5 2 12s4.5 10 10 10c5.7 0 9.6-4 9.6-9.7 0-.7-.1-1.2-.2-1.7H12z"
      />
    </svg>
  );
}
