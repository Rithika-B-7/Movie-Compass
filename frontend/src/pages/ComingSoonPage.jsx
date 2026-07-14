export default function ComingSoonPage({ title, phase }) {
  return (
    <div className="mx-auto flex min-h-[60vh] max-w-2xl flex-col items-center justify-center px-4 text-center">
      <span className="mb-3 rounded-full border border-[var(--color-gold)]/30 bg-[var(--color-gold)]/10 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-[var(--color-gold)]">
        {phase}
      </span>
      <h1 className="font-display text-3xl font-semibold text-white">{title}</h1>
      <p className="mt-3 max-w-md text-sm text-slate-400">
        This section is scaffolded in the routing layer now and will be
        built out fully in its dedicated phase.
      </p>
    </div>
  )
}
