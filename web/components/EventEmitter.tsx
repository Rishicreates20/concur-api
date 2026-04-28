"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Send } from "lucide-react";

export function EventEmitter() {
  const [eventType, setEventType] = useState("page_view");
  const [busy, setBusy] = useState(false);
  const [last, setLast] = useState<string | null>(null);
  const router = useRouter();

  async function emit() {
    setBusy(true);
    try {
      const res = await fetch("/api/proxy/v1/events", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          event_type: eventType,
          payload: { source: "dashboard", at: new Date().toISOString() },
        }),
      });
      const data = await res.json();
      setLast(data.job_id ? `queued · job ${data.job_id.slice(0, 8)}…` : JSON.stringify(data));
      // Give the worker a moment, then refresh server data.
      setTimeout(() => router.refresh(), 600);
    } catch (e) {
      setLast(`error: ${(e as Error).message}`);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card" style={{ display: "flex", flexDirection: "column", gap: 14 }}>
      <div>
        <div className="card__label">Try it: emit an event</div>
        <p style={{ fontSize: 13, marginTop: 6 }}>
          Calls <span className="code-inline">POST /v1/events</span> through the
          authenticated proxy. Returns 202 + job_id.
        </p>
      </div>
      <div style={{ display: "flex", gap: 8 }}>
        <select
          className="input"
          value={eventType}
          onChange={(e) => setEventType(e.target.value)}
          style={{ flex: 1 }}
        >
          <option value="page_view">page_view</option>
          <option value="signup">signup</option>
          <option value="custom_action">custom_action</option>
        </select>
        <button onClick={emit} disabled={busy} className="btn btn-primary">
          <Send size={14} />
          {busy ? "Sending…" : "Emit"}
        </button>
      </div>
      {last && (
        <div
          style={{
            fontFamily: "var(--font-mono)",
            fontSize: 12,
            color: "var(--color-accent-cyan)",
          }}
        >
          {last}
        </div>
      )}
    </div>
  );
}
