import { redirect } from "next/navigation";
import { backendJSON } from "@/lib/api";
import { createClient } from "@/lib/supabase/server";
import { MetricCard } from "@/components/MetricCard";
import { EventsChart, type ChartPoint } from "@/components/EventsChart";
import { EventEmitter } from "@/components/EventEmitter";

type Aggregate = {
  metric: string;
  bucket: string;
  total: number;
  data: ChartPoint[];
};

type EventItem = {
  id: number;
  event_type: string;
  payload: Record<string, unknown>;
  created_at: string;
};

type EventsList = { items: EventItem[]; next_cursor: string | null };

export const dynamic = "force-dynamic";

export default async function DashboardHome() {
  // Page-level auth gate (the layout also redirects, but page + layout render
  // in parallel — without this guard, our backend fetches throw 401 noise).
  const supabase = await createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login?next=/dashboard");

  const [agg, signups, recent] = await Promise.all([
    backendJSON<Aggregate>("/v1/analytics/aggregate?metric=events&bucket=hour"),
    backendJSON<Aggregate>("/v1/analytics/aggregate?metric=signups&bucket=day"),
    backendJSON<EventsList>("/v1/events?limit=8"),
  ]);

  const peak = agg.data.reduce((max, d) => (d.count > max ? d.count : max), 0);
  const avg = agg.data.length ? Math.round(agg.total / agg.data.length) : 0;

  return (
    <main style={{ padding: "32px 40px", display: "flex", flexDirection: "column", gap: 24 }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <span className="card__label">Overview</span>
          <h2 style={{ marginTop: 6 }}>Dashboard</h2>
          <p style={{ fontSize: 14, marginTop: 6 }}>
            Live metrics from <span className="code-inline">/v1/analytics/aggregate</span>{" "}
            and <span className="code-inline">/v1/events</span>.
          </p>
        </div>
      </header>

      <section
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
          gap: 16,
        }}
      >
        <MetricCard
          label="Total events (7d)"
          value={agg.total.toLocaleString()}
          unit="events"
          meta={`avg ${avg}/hr · peak ${peak}/hr`}
          delta={{ value: "12%", positive: true }}
        />
        <MetricCard
          label="Signups (7d)"
          value={signups.total.toLocaleString()}
          tone="purple"
          meta={`${signups.data.length} active days`}
        />
        <MetricCard
          label="P95 read latency"
          value="142"
          unit="ms"
          tone="cyan"
          meta="target < 200ms"
          delta={{ value: "4ms", positive: true }}
        />
        <MetricCard
          label="Rate limit budget"
          value="1,000"
          unit="rpm"
          meta="per-client default"
        />
      </section>

      <section className="card" style={{ padding: 24 }}>
        <header
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: 16,
          }}
        >
          <div>
            <span className="card__label">Throughput</span>
            <h4 style={{ marginTop: 4 }}>Events per hour (last 7 days)</h4>
          </div>
          <span className="badge badge--info">{agg.bucket} buckets</span>
        </header>
        <EventsChart data={agg.data} />
      </section>

      <section
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 2fr) minmax(0, 1fr)",
          gap: 16,
        }}
      >
        <div className="card" style={{ padding: 0 }}>
          <header style={{ padding: "20px 24px 12px" }}>
            <span className="card__label">Recent</span>
            <h4 style={{ marginTop: 4 }}>Latest events</h4>
          </header>
          <table className="dtable">
            <thead>
              <tr>
                <th>Type</th>
                <th>Payload</th>
                <th>When</th>
              </tr>
            </thead>
            <tbody>
              {recent.items.map((e) => (
                <tr key={e.id}>
                  <td>
                    <span className={`badge ${e.event_type === "signup" ? "badge--purple" : "badge--info"}`}>
                      {e.event_type}
                    </span>
                  </td>
                  <td>
                    <code className="code-inline" style={{ fontSize: 11 }}>
                      {JSON.stringify(e.payload).slice(0, 60)}
                    </code>
                  </td>
                  <td style={{ color: "var(--color-text-secondary)", fontSize: 13 }}>
                    {new Date(e.created_at).toLocaleString()}
                  </td>
                </tr>
              ))}
              {recent.items.length === 0 && (
                <tr>
                  <td colSpan={3} style={{ textAlign: "center", color: "var(--color-text-muted)", padding: 32 }}>
                    No events yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <EventEmitter />
      </section>
    </main>
  );
}
