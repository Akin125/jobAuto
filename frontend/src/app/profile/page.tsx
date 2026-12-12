"use client";

import { FormEvent, useEffect, useState } from "react";
import AppNav from "@/components/AppNav";
import { apiRequest, emptyProfile, Profile } from "@/lib/api";

const jsonFields = ["experience", "projects", "education"] as const;

export default function ProfilePage() {
  const [profile, setProfile] = useState<Profile>(emptyProfile);
  const [structured, setStructured] = useState<Record<(typeof jsonFields)[number], string>>({
    experience: "[]",
    projects: "[]",
    education: "[]",
  });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<Partial<Profile>>("profile/")
      .then((data) => {
        const next = { ...emptyProfile, ...data };
        setProfile(next);
        setStructured({
          experience: JSON.stringify(next.experience, null, 2),
          projects: JSON.stringify(next.projects, null, 2),
          education: JSON.stringify(next.education, null, 2),
        });
      })
      .catch((cause: Error) => setError(cause.message));
  }, []);

  function update(field: keyof Profile, value: string) {
    setProfile((current) => ({ ...current, [field]: value }));
  }

  async function save(event: FormEvent) {
    event.preventDefault();
    try {
      const payload = {
        ...profile,
        ...Object.fromEntries(jsonFields.map((field) => [field, JSON.parse(structured[field])])),
      };
      if (!Array.isArray(payload.experience) || !Array.isArray(payload.projects) || !Array.isArray(payload.education)) {
        throw new Error("Experience, projects, and education must each be JSON arrays.");
      }
      const saved = await apiRequest<Profile>("profile/", {
        method: "PATCH",
        body: JSON.stringify(payload),
      });
      setProfile({ ...emptyProfile, ...saved });
      setMessage("Profile saved.");
      setError("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not save profile.");
      setMessage("");
    }
  }

  return (
    <main className="mx-auto max-w-3xl p-6">
      <AppNav />
      <h1 className="mb-6 text-2xl font-bold">Candidate profile</h1>
      {message && <p role="status" className="mb-4 text-emerald-700">{message}</p>}
      {error && <p role="alert" className="mb-4 text-red-700">{error}</p>}
      <form onSubmit={save} className="space-y-4 rounded-xl border p-5">
        <label className="block text-sm font-medium">Name<input required className="mt-1 w-full rounded-lg border p-3" value={profile.name} onChange={(event) => update("name", event.target.value)} /></label>
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block text-sm font-medium">Email<input type="email" className="mt-1 w-full rounded-lg border p-3" value={profile.email} onChange={(event) => update("email", event.target.value)} /></label>
          <label className="block text-sm font-medium">Phone<input className="mt-1 w-full rounded-lg border p-3" value={profile.phone} onChange={(event) => update("phone", event.target.value)} /></label>
        </div>
        <label className="block text-sm font-medium">Location<input className="mt-1 w-full rounded-lg border p-3" value={profile.location} onChange={(event) => update("location", event.target.value)} /></label>
        <label className="block text-sm font-medium">Professional summary<textarea className="mt-1 h-28 w-full rounded-lg border p-3" value={profile.summary} onChange={(event) => update("summary", event.target.value)} /></label>
        <label className="block text-sm font-medium">Skills (comma-separated)<input className="mt-1 w-full rounded-lg border p-3" value={profile.skills.join(", ")} onChange={(event) => setProfile((current) => ({ ...current, skills: event.target.value.split(",").map((item) => item.trim()).filter(Boolean) }))} /></label>
        {jsonFields.map((field) => (
          <label key={field} className="block text-sm font-medium capitalize">{field} (JSON array)
            <textarea className="mt-1 h-36 w-full rounded-lg border p-3 font-mono text-sm" value={structured[field]} onChange={(event) => setStructured((current) => ({ ...current, [field]: event.target.value }))} />
          </label>
        ))}
        <button className="rounded-lg bg-slate-950 px-4 py-2 font-semibold text-white">Save profile</button>
      </form>
    </main>
  );
}
