"use client";

import { FormEvent, useEffect, useState } from "react";
import AppNav from "@/components/AppNav";
import { apiRequest, emptyProfile, Profile } from "@/lib/api";

const listFields = [
  ["job_titles", "Job titles"],
  ["must_have_keywords", "Must-have keywords"],
  ["avoid_words", "Words to avoid"],
  ["allowed_locations", "Allowed locations"],
  ["job_types", "Job types"],
  ["seniority", "Seniority"],
  ["companies_to_avoid", "Companies to avoid"],
] as const;
const sites = ["Himalayas", "Remotive", "Remote OK", "Arbeitnow", "Jobicy"];

export default function SettingsPage() {
  const [profile, setProfile] = useState<Profile>(emptyProfile);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<Partial<Profile>>("profile/")
      .then((data) => setProfile({ ...emptyProfile, ...data }))
      .catch((cause: Error) => setError(cause.message));
  }, []);

  async function save(event: FormEvent) {
    event.preventDefault();
    try {
      await apiRequest<Profile>("profile/", { method: "PATCH", body: JSON.stringify(profile) });
      setMessage("Filters saved.");
      setError("");
    } catch (cause) {
      setError((cause as Error).message);
      setMessage("");
    }
  }

  function setNumber(field: "minimum_salary" | "posted_within_days" | "minimum_score" | "daily_target", value: string) {
    setProfile((current) => ({ ...current, [field]: Number(value) }));
  }

  return (
    <main className="mx-auto max-w-3xl p-6">
      <AppNav />
      <h1 className="mb-2 text-2xl font-bold">Job filters</h1>
      <p className="mb-6 text-sm text-slate-600">Filters run before AI scoring. Leave optional lists empty to disable them.</p>
      {message && <p role="status" className="mb-4 text-emerald-700">{message}</p>}
      {error && <p role="alert" className="mb-4 text-red-700">{error}</p>}
      <form onSubmit={save} className="grid gap-4 rounded-xl border p-5 sm:grid-cols-2">
        {listFields.map(([field, label]) => (
          <label key={field} className="text-sm font-medium">{label}
            <input
              className="mt-1 w-full rounded-lg border p-3"
              value={profile[field].join(", ")}
              onChange={(event) => setProfile((current) => ({
                ...current,
                [field]: event.target.value.split(",").map((item) => item.trim()).filter(Boolean),
              }))}
            />
          </label>
        ))}
        <label className="text-sm font-medium">Work type
          <select className="mt-1 w-full rounded-lg border p-3" value={profile.work_type} onChange={(event) => setProfile((current) => ({ ...current, work_type: event.target.value }))}>
            <option value="remote">Remote only</option>
            <option value="remote_hybrid">Remote + hybrid</option>
          </select>
        </label>
        <label className="text-sm font-medium">Minimum salary (USD/month)
          <input type="number" min="0" className="mt-1 w-full rounded-lg border p-3" value={profile.minimum_salary} onChange={(event) => setNumber("minimum_salary", event.target.value)} />
        </label>
        <label className="text-sm font-medium">Posted within (days)
          <input type="number" min="0" className="mt-1 w-full rounded-lg border p-3" value={profile.posted_within_days} onChange={(event) => setNumber("posted_within_days", event.target.value)} />
        </label>
        <label className="text-sm font-medium">Minimum match score
          <input type="number" min="0" max="100" className="mt-1 w-full rounded-lg border p-3" value={profile.minimum_score} onChange={(event) => setNumber("minimum_score", event.target.value)} />
        </label>
        <label className="text-sm font-medium">Daily target
          <input type="number" min="0" className="mt-1 w-full rounded-lg border p-3" value={profile.daily_target} onChange={(event) => setNumber("daily_target", event.target.value)} />
        </label>
        <fieldset className="sm:col-span-2">
          <legend className="mb-2 text-sm font-medium">Enabled job sites</legend>
          <div className="flex flex-wrap gap-4">
            {sites.map((site) => (
              <label key={site} className="flex items-center gap-2 text-sm">
                <input
                  type="checkbox"
                  checked={profile.enabled_sites.includes(site)}
                  onChange={(event) => setProfile((current) => ({
                    ...current,
                    enabled_sites: event.target.checked
                      ? [...current.enabled_sites, site]
                      : current.enabled_sites.filter((value) => value !== site),
                  }))}
                />
                {site}
              </label>
            ))}
          </div>
        </fieldset>
        <div className="sm:col-span-2"><button className="rounded-lg bg-slate-950 px-4 py-2 font-semibold text-white">Save filters</button></div>
      </form>
    </main>
  );
}
