export function CardSkeleton() {
  return (
    <div className="w-full animate-pulse">
      <div className="aspect-2/3 w-full rounded-xl bg-white/5" />
      <div className="mt-3 h-3.5 w-3/4 rounded bg-white/5" />
      <div className="mt-2 h-3 w-1/2 rounded bg-white/5" />
    </div>
  )
}

export function RowSkeleton({ count = 6 }) {
  return (
    <div className="flex gap-4 overflow-hidden">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="w-36 shrink-0 sm:w-44">
          <CardSkeleton />
        </div>
      ))}
    </div>
  )
}
