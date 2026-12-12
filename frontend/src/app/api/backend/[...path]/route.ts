import { cookies } from "next/headers";
import { NextRequest, NextResponse } from "next/server";

type RouteContext = { params: Promise<{ path: string[] }> };

async function backendRequest(
  request: NextRequest,
  accessToken: string | undefined,
  path: string,
  body: ArrayBuffer | undefined,
) {
  const base = (process.env.BACKEND_API_URL || "http://127.0.0.1:8000/api").replace(/\/+$/, "");
  const url = new URL(`${base}/${path}/`);
  url.search = request.nextUrl.search;
  const headers = new Headers();
  const contentType = request.headers.get("content-type");
  if (contentType) headers.set("content-type", contentType);
  if (accessToken) headers.set("authorization", `Bearer ${accessToken}`);
  return fetch(url, { method: request.method, headers, body, cache: "no-store" });
}

async function toNextResponse(response: Response) {
  const headers = new Headers();
  for (const name of ["content-type", "content-disposition", "cache-control"]) {
    const value = response.headers.get(name);
    if (value) headers.set(name, value);
  }
  const body = response.status === 204 ? null : await response.arrayBuffer();
  return new NextResponse(body, { status: response.status, headers });
}

async function proxy(request: NextRequest, context: RouteContext) {
  const { path: segments } = await context.params;
  const path = segments.map((segment) => encodeURIComponent(segment)).join("/");
  const body = ["GET", "HEAD"].includes(request.method) ? undefined : await request.arrayBuffer();
  const cookieStore = await cookies();
  const base = (process.env.BACKEND_API_URL || "http://127.0.0.1:8000/api").replace(/\/+$/, "");
  let response = await backendRequest(request, cookieStore.get("job_agent_access")?.value, path, body);

  if (response.status === 401) {
    const refresh = cookieStore.get("job_agent_refresh")?.value;
    if (refresh) {
      const refreshed = await fetch(`${base}/auth/refresh/`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ refresh }),
        cache: "no-store",
      });
      if (refreshed.ok) {
        const tokens = await refreshed.json();
        response = await backendRequest(request, tokens.access, path, body);
        const result = await toNextResponse(response);
        const options = {
          httpOnly: true,
          secure: process.env.NODE_ENV === "production",
          sameSite: "lax" as const,
          path: "/",
        };
        result.cookies.set("job_agent_access", tokens.access, { ...options, maxAge: 30 * 60 });
        if (tokens.refresh) {
          result.cookies.set("job_agent_refresh", tokens.refresh, { ...options, maxAge: 7 * 24 * 60 * 60 });
        }
        return result;
      }
    }
    const unauthorized = await toNextResponse(response);
    unauthorized.cookies.delete("job_agent_access");
    unauthorized.cookies.delete("job_agent_refresh");
    return unauthorized;
  }
  return toNextResponse(response);
}

export const GET = proxy;
export const POST = proxy;
export const PATCH = proxy;
export const PUT = proxy;
export const DELETE = proxy;
