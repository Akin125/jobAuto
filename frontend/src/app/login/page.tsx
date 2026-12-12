"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const router = useRouter();

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    const form = new FormData(event.currentTarget);
    try {
      const response = await fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: form.get("username"),
          password: form.get("password"),
        }),
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        setError(data.detail || "Invalid username or password");
        setSubmitting(false);
        return;
      }
      router.push("/dashboard");
    } catch {
      setError("Could not reach the backend. Check that Django is running.");
      setSubmitting(false);
    }
  }

  return (
    <main className="mx-auto max-w-md p-6 pt-24">
      <form onSubmit={submit} className="rounded-xl border border-slate-200 p-6 shadow-sm">
        <h1 className="mb-6 text-2xl font-bold">Sign in</h1>
        {error && <p className="mb-4 text-sm text-red-600">{error}</p>}
        <label className="mb-4 block text-sm font-medium">
          Username
          <input name="username" required className="mt-1 w-full rounded-lg border p-3" />
        </label>
        <label className="mb-6 block text-sm font-medium">
          Password
          <input name="password" type="password" required className="mt-1 w-full rounded-lg border p-3" />
        </label>
        <button disabled={submitting} className="w-full rounded-lg bg-slate-950 py-3 font-semibold text-white disabled:opacity-60">
          {submitting ? "Signing in..." : "Sign in"}
        </button>
      </form>
    </main>
  );
}
