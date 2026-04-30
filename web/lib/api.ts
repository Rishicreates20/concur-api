import { cookies } from "next/headers";
import { createClient } from "@/lib/supabase/server";

export const API_BASE = process.env.API_BASE_URL || "http://127.0.0.1:8000";

// Legacy cookie names (kept so the demo /auth/token flow still works in dev).
export const ACCESS_COOKIE = "cs_access";
export const REFRESH_COOKIE = "cs_refresh";

export type TokenPair = {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
};

/** Resolve the bearer token for outbound backend calls.
 *  Prefers the Supabase session; falls back to the legacy `cs_access` cookie. */
async function getBearerToken(): Promise<string | null> {
  try {
    const supabase = await createClient();
    const {
      data: { session },
    } = await supabase.auth.getSession();
    if (session?.access_token) return session.access_token;
  } catch {
    // Supabase not configured — fall back below.
  }
  const cookieStore = await cookies();
  return cookieStore.get(ACCESS_COOKIE)?.value || null;
}

export async function backendFetch(
  path: string,
  init: RequestInit = {},
): Promise<Response> {
  const headers = new Headers(init.headers);
  if (!headers.has("authorization")) {
    const token = await getBearerToken();
    if (token) headers.set("authorization", `Bearer ${token}`);
  }
  if (!headers.has("content-type") && init.body) {
    headers.set("content-type", "application/json");
  }
  return fetch(`${API_BASE}${path}`, {
    ...init,
    headers,
    cache: "no-store",
  });
}

export async function backendJSON<T = unknown>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const res = await backendFetch(path, init);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Backend ${res.status} on ${path}: ${text}`);
  }
  return (await res.json()) as T;
}

export function decodeJwt(token: string): Record<string, unknown> | null {
  try {
    const [, payload] = token.split(".");
    const padded = payload + "=".repeat((4 - (payload.length % 4)) % 4);
    const json = Buffer.from(
      padded.replace(/-/g, "+").replace(/_/g, "/"),
      "base64",
    ).toString("utf-8");
    return JSON.parse(json);
  } catch {
    return null;
  }
}
