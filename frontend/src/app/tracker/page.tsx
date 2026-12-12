"use client";

import { useEffect, useState } from "react";
import AppNav from "@/components/AppNav";
import { apiRequest, Application } from "@/lib/api";

const statusLabels: Record<string, string> = {
  pending_review: "Pending review",
  approved: "Approved",
  rejected: "Rejected",
  applied: "Applied",
  interview: "Interview",
  offer: "Offer",
  closed: "Closed",
};

export default function TrackerPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<Application[]>("applications/")
      .then(setApplications)
      .catch((cause: Error) => setError(cause.message));
  }, []);

  async function markApplied(application: Application) {
    try {
      const updated = await apiRequest<Application>(`applications/${application.id}/status/`, {
        method: "POST",
        body: JSON.stringify({ status: "applied" }),
      });
      setApplications((current) => current.map((item) => item.id === updated.id ? updated : item));
    } catch (cause) {
      setError((cause as Error).message);
    }
  }

  const tracked = applications.filter(
    (application) => !["pending_review", "rejected"].includes(application.status),
  );
  return (
    <main className="mx-auto max-w-6xl p-6">
      <AppNav />
      <h1 className="mb-6 text-2xl font-bold">Application tracker</h1>
      {error && <p role="alert" className="mb-4 text-red-700">{error}</p>}
      {tracked.length === 0 && !error && <p className="rounded-xl border p-5 text-slate-600">No approved or tracked applications yet.</p>}
      <div className="space-y-3">
        {tracked.map((application) => (
          <article key={application.id} className="flex flex-wrap items-center justify-between gap-4 rounded-xl border p-5">
            <div>
              <a className="font-semibold hover:underline" href={`/applications/${application.id}`}>{application.job_title}</a>
              <p className="mt-1 text-sm text-slate-500">{application.company} · {statusLabels[application.status] || application.status}</p>
            </div>
            {application.status === "approved" && (
              <button onClick={() => markApplied(application)} className="rounded-lg border px-4 py-2 text-sm font-semibold">Mark as applied</button>
            )}
          </article>
        ))}
      </div>
    </main>
  );
}
