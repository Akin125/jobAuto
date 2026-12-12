"use client";

import { FormEvent, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Suspense } from "react";
import AppNav from "@/components/AppNav";
import { apiRequest, Application } from "@/lib/api";

export default function ApplicationPage() {
  return (
    <Suspense fallback={<main className="mx-auto max-w-6xl p-6">Loading application...</main>}>
      <ApplicationContent />
    </Suspense>
  );
}

function ApplicationContent() {
  const params = useParams<{ id: string }>();
  const [application, setApplication] = useState<Application | null>(null);
  const [document, setDocument] = useState<"cv_text" | "cover_letter">("cv_text");
  const [drafts, setDrafts] = useState({ cv_text: "", cover_letter: "" });
  const [notes, setNotes] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    apiRequest<Application>(`applications/${params.id}/`)
      .then((data) => {
        if (!active) return;
        setApplication(data);
        setDrafts({ cv_text: data.cv_text, cover_letter: data.cover_letter });
        setNotes(data.notes);
      })
      .catch((cause: Error) => {
        if (active) setError(cause.message);
      });
    return () => { active = false; };
  }, [params.id]);

  async function save(event: FormEvent) {
    event.preventDefault();
    if (!application) return;
    try {
      const updated = await apiRequest<Application>(`applications/${application.id}/`, {
        method: "PATCH",
        body: JSON.stringify({ [document]: drafts[document], notes }),
      });
      setApplication(updated);
      setDrafts({ cv_text: updated.cv_text, cover_letter: updated.cover_letter });
      setMessage("Changes saved.");
      setError("");
    } catch (cause) {
      setError((cause as Error).message);
    }
  }

  async function changeStatus(status: string) {
    if (!application) return;
    try {
      const updated = await apiRequest<Application>(`applications/${application.id}/status/`, {
        method: "POST",
        body: JSON.stringify({ status }),
      });
      setApplication(updated);
      setMessage(`Status updated to ${status.replaceAll("_", " ")}.`);
      setError("");
    } catch (cause) {
      setError((cause as Error).message);
    }
  }

  if (!application) {
    return <main className="mx-auto max-w-6xl p-6"><AppNav />{error || "Loading application..."}</main>;
  }

  return (
    <main className="mx-auto max-w-6xl p-6">
      <AppNav />
      {error && <p role="alert" className="mb-4 rounded-lg bg-red-50 p-3 text-red-700">{error}</p>}
      {message && <p role="status" className="mb-4 rounded-lg bg-emerald-50 p-3 text-emerald-800">{message}</p>}
      {!application.fact_check_ok && (
        <section className="mb-5 rounded-lg border border-red-300 bg-red-50 p-4 text-red-800">
          <h2 className="font-bold">Document warning: verify before use</h2>
          <ul className="mt-2 list-inside list-disc text-sm">
            {application.fact_check_problems.map((problem, index) => <li key={index}>{problem}</li>)}
          </ul>
        </section>
      )}
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-xl border p-5">
          <p className="text-sm text-slate-500">{application.job_source} · {application.job_location}</p>
          <h1 className="mt-2 text-2xl font-bold">{application.job_title}</h1>
          <p className="mt-1 text-slate-600">{application.company}</p>
          <p className="mt-4 rounded-lg bg-emerald-50 p-3 font-semibold text-emerald-800">
            Match score: {application.match_score}/100
          </p>
          <h2 className="mt-6 font-semibold">Why it matches</h2>
          <ul className="mt-2 list-inside list-disc text-sm text-slate-700">
            {application.strengths.map((item, index) => <li key={`strength-${index}`}>{item}</li>)}
          </ul>
          {application.gaps.length > 0 && (
            <>
              <h2 className="mt-4 font-semibold">Potential gaps</h2>
              <ul className="mt-2 list-inside list-disc text-sm text-slate-700">
                {application.gaps.map((item, index) => <li key={`gap-${index}`}>{item}</li>)}
              </ul>
            </>
          )}
          <h2 className="mt-6 font-semibold">Job description</h2>
          <div className="mt-2 max-h-72 overflow-auto whitespace-pre-wrap rounded-lg bg-slate-50 p-4 text-sm">
            {application.job_description}
          </div>
        </section>

        <section className="rounded-xl border p-5">
          <div className="mb-4 flex gap-4 border-b pb-3">
            <button type="button" className={document === "cv_text" ? "font-bold" : ""} onClick={() => setDocument("cv_text")}>CV</button>
            <button type="button" className={document === "cover_letter" ? "font-bold" : ""} onClick={() => setDocument("cover_letter")}>Cover letter</button>
          </div>
          <form onSubmit={save}>
            <textarea
              aria-label={document === "cv_text" ? "CV text" : "Cover letter"}
              className="h-72 w-full rounded-lg border p-4"
              value={drafts[document]}
              onChange={(event) => setDrafts((current) => ({ ...current, [document]: event.target.value }))}
            />
            <label className="mt-4 block text-sm font-medium">
              Notes
              <textarea className="mt-1 h-20 w-full rounded-lg border p-3" value={notes} onChange={(event) => setNotes(event.target.value)} />
            </label>
            <button className="mt-3 rounded-lg bg-slate-950 px-4 py-2 font-semibold text-white">Save edits</button>
          </form>
          <div className="mt-4 flex flex-wrap gap-2">
            {application.status === "pending_review" && <>
              <button onClick={() => changeStatus("approved")} className="rounded-lg bg-emerald-600 px-4 py-2 font-semibold text-white">Approve</button>
              <button onClick={() => changeStatus("rejected")} className="rounded-lg border px-4 py-2">Reject</button>
            </>}
            {application.status === "approved" && (
              <button onClick={() => changeStatus("applied")} className="rounded-lg bg-emerald-600 px-4 py-2 font-semibold text-white">Mark as applied</button>
            )}
            {application.status === "applied" && <>
              <button onClick={() => changeStatus("interview")} className="rounded-lg border px-4 py-2">Mark interview</button>
              <button onClick={() => changeStatus("closed")} className="rounded-lg border px-4 py-2">Close</button>
            </>}
            {application.status === "interview" && <>
              <button onClick={() => changeStatus("offer")} className="rounded-lg border px-4 py-2">Mark offer</button>
              <button onClick={() => changeStatus("closed")} className="rounded-lg border px-4 py-2">Close</button>
            </>}
            {application.status === "offer" && (
              <button onClick={() => changeStatus("closed")} className="rounded-lg border px-4 py-2">Close</button>
            )}
            <a className="rounded-lg border px-4 py-2" href={application.job_link} target="_blank" rel="noreferrer">Open job listing</a>
            <a className="rounded-lg border px-4 py-2" href={`/api/backend/applications/${application.id}/download/cv.pdf/`}>Download CV PDF</a>
            <a className="rounded-lg border px-4 py-2" href={`/api/backend/applications/${application.id}/download/cv.docx/`}>Download CV Word</a>
            <a className="rounded-lg border px-4 py-2" href={`/api/backend/applications/${application.id}/download/cover-letter.pdf/`}>Download letter PDF</a>
          </div>
        </section>
      </div>
    </main>
  );
}
