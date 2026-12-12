export default function Home() {
  return (
    <main className="mx-auto max-w-6xl p-6">
      <section className="rounded-2xl bg-slate-950 px-8 py-16 text-white">
        <p className="mb-3 text-sm font-semibold uppercase tracking-widest text-emerald-400">
          Job Application Agent
        </p>
        <h1 className="max-w-2xl text-4xl font-bold">
          Prepare better applications. You stay in control.
        </h1>
        <div className="mt-8 flex gap-3">
          <a className="rounded-lg bg-emerald-400 px-5 py-3 font-semibold text-slate-950" href="/login">
            Sign in
          </a>
          <a className="rounded-lg border border-slate-600 px-5 py-3" href="/dashboard">
            Dashboard
          </a>
        </div>
      </section>
    </main>
  );
}
