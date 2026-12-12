"use client";

import { useEffect, useState } from "react";
import AppNav from "@/components/AppNav";
import { apiRequest, Application } from "@/lib/api";

type Counts = Record<string, number>;

export default function DashboardPage() {
  const [counts, setCounts] = useState<Counts>({});
  const [applications, setApplications] = useState<Application[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      apiRequest<Counts>("applications/dashboard/"),
      apiRequest<Application[]>("applications/?status=pending_review"),
    ])
      .then(([dashboard, pending]) => {
        setCounts(dashboard);
        setApplications(pending);
      })
      .catch((cause: Error) => setError(cause.message));
  }, []);

  const cards = [
    ["Pending review", counts.pending_review],
    ["Approved", counts.approved],
    ["Applied", counts.applied],
    ["Interviews", counts.interview],
  ] as const;

  return (
    <main className="mx-auto max-w-6xl p-6">
      <AppNav />
      <h1 className="mb-6 text-2xl font-bold">Application dashboard</h1>
      {error && <p role="alert" className="mb-5 rounded-lg bg-red-50 p-4 text-red-700">{error}</p>}
      <div className="mb-8 grid grid-cols-2 gap-4 sm:grid-cols-4">
        {cards.map(([label, count]) => (
          <div key={label} className="rounded-xl border p-4">
            <p className="text-sm text-slate-500">{label}</p>
            <p className="text-2xl font-bold">{count ?? "—"}</p>
          </div>
        ))}
      </div>
      <h2 className="mb-4 text-xl font-bold">Pending applications</h2>
      {applications.length === 0 && !error && (
        <p className="rounded-xl border p-5 text-slate-600">No applications awaiting review.</p>
      )}
      <div className="space-y-3">
        {applications.map((application) => (
          <a
            key={application.id}
            href={`/applications/${application.id}`}
            className="flex items-center justify-between rounded-xl border p-5 hover:border-slate-400"
          >
            <div>
              <p className="font-semibold">{application.job_title}</p>
              <p className="text-sm text-slate-500">{application.company} · {application.job_location}</p>
            </div>
            <div className="text-right">
              <p className="text-lg font-bold text-emerald-600">{application.match_score}</p>
              <p className="text-xs text-slate-500">match score</p>
            </div>
          </a>
        ))}
      </div>
    </main>
  );
}
