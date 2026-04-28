import Link from "next/link";
import { ArrowRight, Shield, Zap, Database, BookOpen, Activity, Lock } from "lucide-react";

export default function LandingPage() {
  return (
    <main style={{ position: "relative", overflow: "hidden" }}>
      {/* Ambient blobs */}
      <div className="hero-blob" style={{ background: "var(--color-primary)", top: -100, right: -100 }} />
      <div className="hero-blob" style={{ background: "var(--color-accent-purple)", top: 200, left: -150 }} />

      {/* Top nav */}
      <header style={{ position: "relative", zIndex: 2 }}>
        <div
          className="container-x"
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "20px 24px",
          }}
        >
          <Link href="/" style={{ display: "flex", alignItems: "center", gap: 10, color: "var(--color-text-primary)" }}>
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
            <span style={{ fontFamily: "var(--font-display)", fontWeight: 600, fontSize: 18 }}>
              ConcurServe
            </span>
          </Link>
          <nav style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <Link href="/docs" className="btn btn-ghost">
              <BookOpen size={16} /> Docs
            </Link>
            <Link href="/login" className="btn btn-primary">
              Sign in <ArrowRight size={16} />
            </Link>
          </nav>
        </div>
      </header>

      {/* Hero */}
      <section
        className="container-x"
        style={{ position: "relative", zIndex: 2, padding: "96px 24px 64px", textAlign: "center" }}
      >
        <span
          className="badge badge--info"
          style={{ marginBottom: 24, padding: "6px 14px", fontSize: 13 }}
        >
          <Shield size={12} /> v1.0 · MVP · April 2026
        </span>
        <h1
          style={{
            fontSize: "clamp(2.5rem, 5vw, 4rem)",
            maxWidth: 880,
            margin: "0 auto",
            background: "linear-gradient(180deg, var(--color-text-primary), #97ABDA)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
          }}
        >
          High-performance JWT-secured API platform
        </h1>
        <p
          style={{
            maxWidth: 640,
            margin: "20px auto 0",
            fontSize: 17,
            lineHeight: 1.6,
          }}
        >
          ConcurServe API serves mobile apps, third-party integrators, internal
          analytics pipelines, and enterprise SSO consumers concurrently —
          sub-200ms P95, 1,000 RPS, RS256 JWTs, GDPR-compliant.
        </p>
        <div style={{ display: "flex", gap: 12, justifyContent: "center", marginTop: 36 }}>
          <Link href="/login" className="btn btn-primary">
            Try the dashboard <ArrowRight size={16} />
          </Link>
          <Link href="/docs" className="btn btn-secondary">
            Read the API docs
          </Link>
        </div>

        <div
          style={{
            marginTop: 48,
            display: "inline-flex",
            gap: 24,
            flexWrap: "wrap",
            justifyContent: "center",
            color: "var(--color-text-secondary)",
            fontSize: 13,
          }}
        >
          <span>✓ Sub-200ms P95 reads</span>
          <span>✓ 1,000 RPS throughput</span>
          <span>✓ 99.9% SLA target</span>
          <span>✓ GDPR right-to-erasure</span>
        </div>
      </section>

      {/* Feature grid */}
      <section className="container-x" style={{ padding: "32px 24px 96px", position: "relative", zIndex: 2 }}>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
            gap: 24,
          }}
        >
          {[
            {
              icon: Lock,
              title: "RS256 JWT + JWKS",
              body: "Per-request RS256 verification with rotating JWKS. Compatible with Keycloak, Auth0, or any OIDC IdP.",
            },
            {
              icon: Zap,
              title: "Async ingestion",
              body: "POST events return 202 + job_id in <50ms. Poll /v1/jobs/{id} for terminal state.",
            },
            {
              icon: Database,
              title: "Cursor pagination",
              body: "Stable, opaque cursors over PostgreSQL — consistent under concurrent writes.",
            },
            {
              icon: Activity,
              title: "Sliding-window rate limit",
              body: "Per-client and per-tenant limits with X-RateLimit-* and Retry-After headers.",
            },
            {
              icon: Shield,
              title: "GDPR purge + audit",
              body: "Right-to-erasure as an async job with a tamper-evident audit log per tenant.",
            },
            {
              icon: BookOpen,
              title: "OpenAPI by default",
              body: "Self-documenting via FastAPI. Live Swagger UI at /docs on the backend.",
            },
          ].map(({ icon: Icon, title, body }) => (
            <div key={title} className="card">
              <div
                style={{
                  width: 40,
                  height: 40,
                  borderRadius: 10,
                  background: "var(--color-primary-dim)",
                  border: "1px solid var(--color-border-glow)",
                  display: "grid",
                  placeItems: "center",
                  marginBottom: 16,
                }}
              >
                <Icon size={18} color="var(--color-primary)" />
              </div>
              <h4 style={{ marginBottom: 8 }}>{title}</h4>
              <p style={{ fontSize: 14 }}>{body}</p>
            </div>
          ))}
        </div>
      </section>

      <footer
        style={{
          borderTop: "1px solid var(--color-border)",
          padding: "24px 0",
          color: "var(--color-text-muted)",
          fontSize: 13,
          textAlign: "center",
        }}
      >
        ConcurServe API · v1.0 MVP · Built per PRD specification
      </footer>
    </main>
  );
}
