import Link from "next/link";
import { ArrowLeft, ExternalLink } from "lucide-react";

const sections: { title: string; endpoints: { method: string; path: string; summary: string }[] }[] = [
  {
    title: "Auth",
    endpoints: [
      { method: "POST", path: "/auth/token", summary: "Issue an RS256 JWT pair (password or client_credentials grant)" },
      { method: "POST", path: "/auth/refresh", summary: "Rotate access + refresh tokens" },
      { method: "GET", path: "/auth/me", summary: "Inspect claims of the current bearer token" },
      { method: "GET", path: "/.well-known/jwks.json", summary: "Public JWKS for offline verification" },
    ],
  },
  {
    title: "Users",
    endpoints: [
      { method: "GET", path: "/v1/users", summary: "List users in caller's tenant (cursor paginated)" },
      { method: "POST", path: "/v1/users", summary: "Create a new user" },
      { method: "GET", path: "/v1/users/{id}", summary: "Fetch a single user" },
      { method: "DELETE", path: "/v1/users/{id}/pii", summary: "GDPR right-to-erasure (async, 202 + job_id)" },
    ],
  },
  {
    title: "Events",
    endpoints: [
      { method: "POST", path: "/v1/events", summary: "Async ingest. Returns 202 + job_id. Supports Idempotency-Key." },
      { method: "GET", path: "/v1/events", summary: "Cursor-paginated list (filter by event_type)" },
      { method: "GET", path: "/v1/jobs/{id}", summary: "Job status: queued | running | done | failed" },
    ],
  },
  {
    title: "Analytics",
    endpoints: [
      { method: "GET", path: "/v1/analytics/aggregate", summary: "Bucketed aggregation (hour/day) for a window" },
    ],
  },
  {
    title: "Health",
    endpoints: [
      { method: "GET", path: "/healthz", summary: "Liveness probe" },
      { method: "GET", path: "/readyz", summary: "Readiness probe" },
    ],
  },
];

const methodColor: Record<string, string> = {
  GET: "badge--info",
  POST: "badge--success",
  PUT: "badge--warning",
  PATCH: "badge--warning",
  DELETE: "badge--error",
};

export default function DocsPage() {
  return (
    <main style={{ minHeight: "100vh" }}>
      <header
        style={{
          borderBottom: "1px solid var(--color-border)",
          background: "var(--color-bg-surface)",
          position: "sticky",
          top: 0,
          zIndex: 5,
        }}
      >
        <div className="container-x" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "16px 24px" }}>
          <Link href="/" className="btn btn-ghost">
            <ArrowLeft size={16} /> Home
          </Link>
          <span style={{ fontFamily: "var(--font-display)", fontWeight: 600 }}>API Reference · v1</span>
          <Link href="/dashboard" className="btn btn-secondary">Open dashboard</Link>
        </div>
      </header>

      <section className="container-x" style={{ padding: "48px 24px", maxWidth: 960 }}>
        <span className="card__label">Reference</span>
        <h2 style={{ marginTop: 8 }}>ConcurServe API · v1</h2>
        <p style={{ fontSize: 16, marginTop: 12, maxWidth: 720 }}>
          REST API over HTTPS. All <span className="code-inline">/v1</span>{" "}
          endpoints require a Bearer JWT (RS256). Errors follow a uniform envelope.
        </p>

        <div className="card" style={{ marginTop: 24 }}>
          <span className="card__label">Quickstart</span>
          <pre className="code-block" style={{ marginTop: 12 }}>
{`# 1. Get a token
curl -X POST $API/auth/token \\
  -H 'content-type: application/json' \\
  -d '{"grant_type":"password","username":"demo","password":"demo"}'

# 2. Call an endpoint
curl $API/v1/analytics/aggregate?metric=events \\
  -H "authorization: Bearer $TOKEN"

# 3. Async ingest
curl -X POST $API/v1/events \\
  -H "authorization: Bearer $TOKEN" \\
  -H "Idempotency-Key: $(uuidgen)" \\
  -d '{"event_type":"signup","payload":{"plan":"pro"}}'`}
          </pre>
        </div>

        <div style={{ marginTop: 32 }}>
          <h4>Error envelope</h4>
          <p style={{ fontSize: 14, marginTop: 8 }}>
            All non-2xx responses use the same JSON shape, per PRD §7.
          </p>
          <pre className="code-block" style={{ marginTop: 12 }}>
{`{
  "code": "TOO_MANY_REQUESTS",
  "message": "client rate limit exceeded",
  "request_id": "9b1c…-c4f1"
}`}
          </pre>
        </div>

        <div style={{ marginTop: 40 }}>
          <h4>Common headers</h4>
          <ul style={{ paddingLeft: 20, marginTop: 12, color: "var(--color-text-secondary)", fontSize: 14, lineHeight: 1.8 }}>
            <li><span className="code-inline">Authorization: Bearer &lt;jwt&gt;</span> — required on all /v1 endpoints</li>
            <li><span className="code-inline">Idempotency-Key: &lt;uuid&gt;</span> — optional on POST /v1/events; result cached 24h</li>
            <li><span className="code-inline">X-RateLimit-Limit</span>, <span className="code-inline">X-RateLimit-Remaining</span>, <span className="code-inline">Retry-After</span> — set on every response</li>
            <li><span className="code-inline">X-Request-Id</span> — echoed; use to correlate with the audit log</li>
          </ul>
        </div>

        {sections.map((sec) => (
          <section key={sec.title} style={{ marginTop: 48 }}>
            <h3 style={{ marginBottom: 16 }}>{sec.title}</h3>
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {sec.endpoints.map((e) => (
                <div
                  key={`${e.method}-${e.path}`}
                  className="card"
                  style={{ padding: "16px 20px", display: "flex", gap: 16, alignItems: "center" }}
                >
                  <span
                    className={`badge ${methodColor[e.method] || "badge--info"}`}
                    style={{ fontFamily: "var(--font-mono)", minWidth: 64, justifyContent: "center" }}
                  >
                    {e.method}
                  </span>
                  <code style={{ fontFamily: "var(--font-mono)", color: "var(--color-text-primary)", fontSize: 14, minWidth: 240 }}>
                    {e.path}
                  </code>
                  <span style={{ color: "var(--color-text-secondary)", fontSize: 14 }}>{e.summary}</span>
                </div>
              ))}
            </div>
          </section>
        ))}

        <div className="card" style={{ marginTop: 48 }}>
          <h4>Interactive Swagger UI</h4>
          <p style={{ fontSize: 14, marginTop: 8 }}>
            For a fully interactive explorer (try requests, see schemas), the
            FastAPI backend exposes Swagger UI directly.
          </p>
          <a
            className="btn btn-secondary"
            style={{ marginTop: 16 }}
            href="/api/proxy/openapi.json"
            target="_blank"
            rel="noreferrer"
          >
            View OpenAPI JSON <ExternalLink size={14} />
          </a>
        </div>
      </section>
    </main>
  );
}
