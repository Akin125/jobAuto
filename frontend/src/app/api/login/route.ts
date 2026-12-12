import { cookies } from "next/headers";
import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
  const backend = process.env.BACKEND_API_URL || "http://127.0.0.1:8000/api";
  const response = await fetch(`${backend}/auth/login/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: await request.text(),
    cache: "no-store",
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    return NextResponse.json(data, { status: response.status });
  }
  if (!data.access || !data.refresh) {
    return NextResponse.json(
      { detail: "Backend returned an incomplete login response." },
      { status: 502 },
    );
  }
  const cookieStore = await cookies();
  const options = {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax" as const,
    path: "/",
  };
  cookieStore.set("job_agent_access", data.access, { ...options, maxAge: 30 * 60 });
  cookieStore.set("job_agent_refresh", data.refresh, { ...options, maxAge: 7 * 24 * 60 * 60 });
  return NextResponse.json({ ok: true });
}
