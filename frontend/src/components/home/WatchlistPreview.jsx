import { Link } from 'react-router-dom'
import { Bookmark } from 'lucide-react'
import { useAuth } from '../../context/AuthContext'
import MovieCard from '../ui/MovieCard'

export default function WatchlistPreview({ movies }) {
  const { isAuthenticated } = useAuth()

  if (!isAuthenticated) {
    return (
      <section className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <div className="glass-panel flex flex-col items-center gap-4 rounded-2xl px-6 py-10 text-center sm:flex-row sm:justify-between sm:text-left">
          <div>
            <h2 className="font-display text-xl font-semibold text-white">
              Build your watchlist
            </h2>
            <p className="mt-1 max-w-md text-sm text-slate-400">
              Create a free account to save movies, rate what you've watched,
              and get recommendations tailored to your taste.
            </p>
          </div>
          <Link
            to="/register"
            className="shrink-0 rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] px-6 py-2.5 text-sm font-semibold text-white shadow-[var(--shadow-glow-blue)] transition hover:brightness-110"
          >
            Create Account
          </Link>
        </div>
      </section>
    )
  }

  return (
    <section className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-4 flex items-end justify-between">
        <div>
          <h2 className="font-display text-xl font-semibold text-white sm:text-2xl">
            Your Watchlist
          </h2>
          <p className="mt-1 text-sm text-slate-400">Pick up where you left off</p>
        </div>
        <Link
          to="/watchlist"
          className="flex items-center gap-1.5 text-sm font-medium text-slate-400 transition hover:text-[var(--color-gold)]"
        >
          <Bookmark size={14} /> View all
        </Link>
      </div>

      {movies.length === 0 ? (
        <div className="glass-panel rounded-xl px-6 py-10 text-center text-sm text-slate-400">
          Nothing saved yet — tap the bookmark icon on any movie to add it here.
        </div>
      ) : (
        <div className="flex gap-4 overflow-x-auto pb-2">
          {movies.map((movie) => (
            <MovieCard key={movie.id} movie={movie} />
          ))}
        </div>
      )}
    </section>
  )
}
