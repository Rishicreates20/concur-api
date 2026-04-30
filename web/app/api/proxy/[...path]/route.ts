import { NextRequest, NextResponse } from "next/server";
import { backendFetch } from "@/lib/api";

async function forward(
  req: NextRequest,
  ctx: { params: Promise<{ path: string[] }> },
) {
  const { path } = await ctx.params;
  const target = "/" + path.join("/") + (req.nextUrl.search || "");
  const init: RequestInit = {
    method: req.method,
    headers: {
      "content-type": req.headers.get("content-type") || "application/json",
    },
  };
  if (req.method !== "GET" && req.method !== "HEAD") {
    init.body = await req.text();
  }
  // backendFetch automatically attaches the Supabase access token (or
  // legacy cs_access cookie) as a Bearer header.
  const res = await backendFetch(target, init);
  const body = await res.text();
  return new NextResponse(body, {
    status: res.status,
    headers: {
      "content-type": res.headers.get("content-type") || "application/json",
    },
  });
}

export const GET = forward;
export const POST = forward;
export const PUT = forward;
export const PATCH = forward;
export const DELETE = forward;
