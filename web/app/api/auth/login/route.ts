import { NextRequest, NextResponse } from "next/server";
import {
  ACCESS_COOKIE,
  API_BASE,
  REFRESH_COOKIE,
  type TokenPair,
} from "@/lib/api";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => ({}));
  const grant_type = body.grant_type ?? "password";
  const res = await fetch(`${API_BASE}/auth/token`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ grant_type, ...body }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    return NextResponse.json(data, { status: res.status });
  }
  const pair = data as TokenPair;
  const out = NextResponse.json({ ok: true, expires_in: pair.expires_in });
  out.cookies.set(ACCESS_COOKIE, pair.access_token, {
    httpOnly: true,
    sameSite: "lax",
    path: "/",
    maxAge: pair.expires_in,
  });
  out.cookies.set(REFRESH_COOKIE, pair.refresh_token, {
    httpOnly: true,
    sameSite: "lax",
    path: "/",
    maxAge: 60 * 60 * 24 * 7,
  });
  return out;
}
