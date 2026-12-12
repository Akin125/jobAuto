"use client";

import { useRouter } from "next/navigation";

export default function AppNav() {
  const router = useRouter();

  async function logout() {
    await fetch("/api/logout", { method: "POST" });
    router.push("/login");
  }

  return (
    <nav className="mb-8 flex flex-wrap items-center gap-5 border-b pb-4 text-sm font-semibold">
      <a href="/dashboard">Dashboard</a>
      <a href="/tracker">Tracker</a>
      <a href="/profile">Profile</a>
      <a href="/settings">Settings</a>
      <button className="ml-auto text-slate-500" onClick={logout}>Sign out</button>
    </nav>
  );
}
