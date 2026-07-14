import { ChevronRight } from 'lucide-react'
import MovieCard from '../ui/MovieCard'
import { RowSkeleton } from '../ui/Skeleton'

export default function MovieRow({ title, subtitle, movies, loading = false }) {
  return (
    <section className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-4 flex items-end justify-between">
        <div>
          <h2 className="font-display text-xl font-semibold text-white sm:text-2xl">
            {title}
          </h2>
          {subtitle && (
            <p className="mt-1 text-sm text-slate-400">{subtitle}</p>
          )}
        </div>
        <button
          type="button"
          className="flex items-center gap-1 text-sm font-medium text-slate-400 transition hover:text-[var(--color-gold)]"
        >
          View all <ChevronRight size={16} />
        </button>
      </div>

      {loading ? (
        <RowSkeleton />
      ) : (
        <div className="flex gap-4 overflow-x-auto pb-2 [scrollbar-width:thin]">
          {movies.map((movie) => (
            <MovieCard key={movie.id} movie={movie} />
          ))}
        </div>
      )}
    </section>
  )
}
