import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

/**
 * Handles the redirect-back step for:
 *  - magic-link sign-in     (?token_hash=...&type=magiclink)
 *  - email confirmation     (?token_hash=...&type=signup)
 *  - OAuth (Google, etc.)   (?code=...)
 *
 * Exchanges the one-time code for a session cookie, then forwards to ?next=.
 */
export async function GET(request: NextRequest) {
  const url = new URL(request.url);
  const next = url.searchParams.get("next") || "/dashboard";
  const code = url.searchParams.get("code");
  const tokenHash = url.searchParams.get("token_hash");
  const type = url.searchParams.get("type");

  const supabase = await createClient();

  if (code) {
    const { error } = await supabase.auth.exchangeCodeForSession(code);
    if (error) {
      return NextResponse.redirect(
        new URL(`/auth/auth-error?msg=${encodeURIComponent(error.message)}`, request.url),
      );
    }
  } else if (tokenHash && type) {
    const { error } = await supabase.auth.verifyOtp({
      type: type as "magiclink" | "signup" | "recovery" | "invite" | "email_change",
      token_hash: tokenHash,
    });
    if (error) {
      return NextResponse.redirect(
        new URL(`/auth/auth-error?msg=${encodeURIComponent(error.message)}`, request.url),
      );
    }
  } else {
    return NextResponse.redirect(
      new URL("/auth/auth-error?msg=Missing+code+or+token", request.url),
    );
  }

  return NextResponse.redirect(new URL(next, request.url));
}
