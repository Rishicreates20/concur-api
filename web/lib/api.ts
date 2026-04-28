import { cookies } from "next/headers";

export const API_BASE = process.env.API_BASE_URL || "http://127.0.0.1:8000";

export const ACCESS_COOKIE = "cs_access";
export const REFRESH_COOKIE = "cs_refresh";

export type TokenPair = {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
};

export async function backendFetch(
  path: string,
  init: RequestInit = {},
): Promise<Response> {
  const cookieStore = await cookies();
  const access = cookieStore.get(ACCESS_COOKIE)?.value;
  const headers = new Headers(init.headers);
  if (access && !headers.has("authorization")) {
    headers.set("authorization", `Bearer ${access}`);
  }
  if (!headers.has("content-type") && init.body) {
    headers.set("content-type", "application/json");
  }
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers,
    cache: "no-store",
  });
  return res;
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
