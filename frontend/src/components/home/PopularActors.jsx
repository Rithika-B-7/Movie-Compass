const AVATAR_GRADIENTS = [
  'from-[#2563eb] to-[#0f2747]',
  'from-[#f4b400] to-[#0f2747]',
  'from-[#3b82f6] to-[#050b17]',
]

export default function PopularActors({ actors }) {
  return (
    <section className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <h2 className="mb-4 font-display text-xl font-semibold text-white sm:text-2xl">
        Popular Actors
      </h2>
      <div className="flex gap-5 overflow-x-auto pb-2">
        {actors.map((actor) => (
          <div key={actor.id} className="flex w-24 shrink-0 flex-col items-center text-center">
            <div
              className={`flex h-20 w-20 items-center justify-center rounded-full bg-gradient-to-br text-lg font-display font-bold text-white ${AVATAR_GRADIENTS[actor.id % AVATAR_GRADIENTS.length]}`}
            >
              {actor.name
                .split(' ')
                .map((n) => n[0])
                .join('')}
            </div>
            <p className="mt-2 truncate text-xs font-medium text-slate-200">{actor.name}</p>
            <p className="truncate text-[11px] text-slate-500">{actor.knownFor}</p>
          </div>
        ))}
      </div>
    </section>
  )
}
