import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Bookmark } from 'lucide-react'
import { watchlistService } from '../services/watchlistService'
import MovieCard from '../components/ui/MovieCard'
import { RowSkeleton } from '../components/ui/Skeleton'

export default function Watchlist() {
  const [movies, setMovies] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false
    watchlistService
      .list()
      .then((data) => {
        if (!cancelled) setMovies(data)
      })
      .catch(() => {
        if (!cancelled) setError('Could not load your watchlist.')
      })
    return () => {
      cancelled = true
    }
  }, [])

  function handleWatchlistChange(movieId, isNowSaved) {
    if (!isNowSaved) {
      setMovies((prev) => prev.filter((m) => m.id !== movieId))
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <h1 className="font-display text-3xl font-semibold text-white">Your Watchlist</h1>
      <p className="mt-1 text-sm text-slate-400">
        Movies you've saved to watch later.
      </p>

      <div className="mt-8">
        {error && (
          <p className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
            {error}
          </p>
        )}

        {!error && movies === null && <RowSkeleton count={8} />}

        {!error && movies && movies.length === 0 && (
          <div className="glass-panel flex flex-col items-center gap-3 rounded-xl px-6 py-16 text-center">
            <Bookmark className="text-slate-500" size={28} />
            <p className="text-sm text-slate-400">
              Nothing saved yet — tap the bookmark icon on any movie to add it here.
            </p>
            <Link
              to="/discover"
              className="mt-2 rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] px-5 py-2 text-sm font-semibold text-white"
            >
              Discover Movies
            </Link>
          </div>
        )}

        {!error && movies && movies.length > 0 && (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6">
            {movies.map((movie) => (
              <MovieCard
                key={movie.id}
                movie={movie}
                initialInWatchlist
                onWatchlistChange={handleWatchlistChange}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
