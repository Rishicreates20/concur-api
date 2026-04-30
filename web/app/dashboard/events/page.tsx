import { redirect } from "next/navigation";
import { backendJSON } from "@/lib/api";
import { createClient } from "@/lib/supabase/server";

type EventItem = {
  id: number;
  event_type: string;
  payload: Record<string, unknown>;
  created_at: string;
};

type EventsList = { items: EventItem[]; next_cursor: string | null };

export const dynamic = "force-dynamic";

export default async function EventsPage({
  searchParams,
}: {
  searchParams: Promise<{ cursor?: string; type?: string }>;
}) {
  const supabase = await createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login?next=/dashboard/events");

  const sp = await searchParams;
  const qs = new URLSearchParams();
  qs.set("limit", "50");
  if (sp.cursor) qs.set("cursor", sp.cursor);
  if (sp.type) qs.set("event_type", sp.type);

  const data = await backendJSON<EventsList>(`/v1/events?${qs.toString()}`);

  const nextHref = data.next_cursor
    ? `/dashboard/events?cursor=${encodeURIComponent(data.next_cursor)}${
        sp.type ? `&type=${encodeURIComponent(sp.type)}` : ""
      }`
    : null;

  return (
    <main style={{ padding: "32px 40px", display: "flex", flexDirection: "column", gap: 20 }}>
      <header>
        <span className="card__label">Stream</span>
        <h2 style={{ marginTop: 6 }}>Events</h2>
        <p style={{ fontSize: 14, marginTop: 6 }}>
          Cursor-paginated event log via <span className="code-inline">GET /v1/events</span>.
        </p>
      </header>

      <div className="card" style={{ padding: 0 }}>
        <table className="dtable">
          <thead>
            <tr>
              <th style={{ width: 140 }}>Type</th>
              <th>Payload</th>
              <th style={{ width: 200 }}>Created</th>
              <th style={{ width: 80 }}>ID</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((e) => (
              <tr key={e.id}>
                <td>
                  <span className={`badge ${e.event_type === "signup" ? "badge--purple" : "badge--info"}`}>
                    {e.event_type}
                  </span>
                </td>
                <td>
                  <code className="code-inline" style={{ fontSize: 11 }}>
                    {JSON.stringify(e.payload)}
                  </code>
                </td>
                <td style={{ color: "var(--color-text-secondary)", fontSize: 13 }}>
                  {new Date(e.created_at).toLocaleString()}
                </td>
                <td style={{ color: "var(--color-text-muted)", fontSize: 12, fontFamily: "var(--font-mono)" }}>
                  {e.id}
                </td>
              </tr>
            ))}
            {data.items.length === 0 && (
              <tr>
                <td colSpan={4} style={{ textAlign: "center", padding: 40, color: "var(--color-text-muted)" }}>
                  No events.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <span style={{ fontSize: 13, color: "var(--color-text-secondary)" }}>
          Showing {data.items.length} events
        </span>
        {nextHref && (
          <a className="btn btn-secondary" href={nextHref}>
            Next page →
          </a>
        )}
      </div>
    </main>
  );
}
