import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Star, Clock, Calendar, Bookmark, Check, Share2, ArrowLeft } from 'lucide-react'
import { movieService } from '../services/movieService'
import { watchlistService } from '../services/watchlistService'
import { getBackdropUrl } from '../lib/tmdb'
import { useAuth } from '../context/AuthContext'
import MovieRow from '../components/movie/MovieRow'
import StarRating from '../components/ui/StarRating'

function DetailSkeleton() {
  return (
    <div className="mx-auto max-w-5xl animate-pulse px-4 py-10 sm:px-6 lg:px-8">
      <div className="h-72 w-full rounded-2xl bg-white/5 sm:h-96" />
      <div className="mt-6 h-8 w-2/3 rounded bg-white/5" />
      <div className="mt-3 h-4 w-1/3 rounded bg-white/5" />
      <div className="mt-6 h-24 w-full rounded bg-white/5" />
    </div>
  )
}

export default function MovieDetail() {
  const { id } = useParams()
  const { isAuthenticated } = useAuth()
  const [movie, setMovie] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const [inWatchlist, setInWatchlist] = useState(false)
  const [isSavingWatchlist, setIsSavingWatchlist] = useState(false)

  useEffect(() => {
    let cancelled = false
    setIsLoading(true)
    setError('')

    movieService
      .getById(id)
      .then((data) => {
        if (cancelled) return
        setMovie(data)
        setInWatchlist(Boolean(data.in_watchlist))
      })
      .catch((err) => {
        if (cancelled) return
        setError(err?.response?.status === 404 ? 'Movie not found.' : 'Could not load this movie.')
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [id])

  async function handleWatchlistToggle() {
    if (!isAuthenticated || isSavingWatchlist) return
    setIsSavingWatchlist(true)
    try {
      if (inWatchlist) {
        await watchlistService.remove(movie.id)
        setInWatchlist(false)
      } else {
        await watchlistService.add(movie.id)
        setInWatchlist(true)
      }
    } finally {
      setIsSavingWatchlist(false)
    }
  }

  if (isLoading) return <DetailSkeleton />

  if (error || !movie) {
    return (
      <div className="mx-auto flex min-h-[50vh] max-w-2xl flex-col items-center justify-center px-4 text-center">
        <h1 className="font-display text-2xl font-semibold text-white">{error}</h1>
        <Link to="/discover" className="mt-4 text-sm font-medium text-[var(--color-gold)]">
          Back to Discover
        </Link>
      </div>
    )
  }

  const director = movie.crew.find((c) => c.job === 'director')
  const backdropUrl = getBackdropUrl(movie.backdrop_path)

  return (
    <div>
      <div
        className="relative h-72 w-full overflow-hidden sm:h-96"
        style={
          backdropUrl
            ? { backgroundImage: `url(${backdropUrl})`, backgroundSize: 'cover', backgroundPosition: 'center' }
            : {
                background:
                  'linear-gradient(135deg, rgba(37,99,235,0.35), rgba(15,39,71,0.9)), linear-gradient(180deg, transparent, var(--color-surface-0))',
              }
        }
      >
        {backdropUrl && (
          <div
            className="absolute inset-0"
            style={{
              background:
                'linear-gradient(180deg, rgba(5,11,23,0.3), var(--color-surface-0))',
            }}
          />
        )}
        <Link
          to="/discover"
          className="absolute left-4 top-6 flex items-center gap-1.5 rounded-full bg-black/40 px-3.5 py-1.5 text-sm text-white backdrop-blur-sm sm:left-6 lg:left-8"
        >
          <ArrowLeft size={15} /> Back
        </Link>
      </div>

      <div className="mx-auto max-w-5xl px-4 pb-16 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="-mt-16 rounded-2xl sm:-mt-20"
        >
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              {movie.tagline && (
                <p className="text-sm italic text-slate-400">{movie.tagline}</p>
              )}
              <h1 className="mt-1 font-display text-3xl font-bold text-white sm:text-4xl">
                {movie.title}
              </h1>
              <div className="mt-3 flex flex-wrap items-center gap-4 text-sm text-slate-400">
                <span className="flex items-center gap-1.5 text-[var(--color-gold)]">
                  <Star size={15} fill="currentColor" /> {movie.vote_average.toFixed(1)}
                  <span className="text-slate-500">({movie.vote_count})</span>
                </span>
                {movie.release_year && (
                  <span className="flex items-center gap-1.5">
                    <Calendar size={14} /> {movie.release_year}
                  </span>
                )}
                {movie.runtime_minutes && (
                  <span className="flex items-center gap-1.5">
                    <Clock size={14} /> {movie.runtime_minutes} min
                  </span>
                )}
              </div>
              <div className="mt-3 flex flex-wrap gap-2">
                {movie.genres.map((g) => (
                  <span
                    key={g.id}
                    className="rounded-full border border-white/10 px-3 py-1 text-xs font-medium text-slate-300"
                  >
                    {g.name}
                  </span>
                ))}
              </div>
            </div>

            <div className="flex gap-2">
              <button
                type="button"
                onClick={handleWatchlistToggle}
                disabled={isSavingWatchlist || !isAuthenticated}
                className={`flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-60 ${
                  inWatchlist
                    ? 'bg-[var(--color-gold)] text-[var(--color-navy-deep)]'
                    : 'bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] text-white shadow-[var(--shadow-glow-blue)] hover:brightness-110'
                }`}
              >
                {inWatchlist ? <Check size={16} /> : <Bookmark size={16} />}
                {inWatchlist ? 'In Watchlist' : 'Watchlist'}
              </button>
              <button
                type="button"
                aria-label="Share"
                className="flex h-10 w-10 items-center justify-center rounded-full border border-white/10 text-slate-300 transition hover:border-[var(--color-gold)]/40 hover:text-[var(--color-gold)]"
              >
                <Share2 size={16} />
              </button>
            </div>
          </div>

          {movie.overview && (
            <p className="mt-6 max-w-3xl leading-relaxed text-slate-300">{movie.overview}</p>
          )}

          <div className="mt-6">
            <h2 className="mb-2 font-display text-sm font-semibold uppercase tracking-wider text-slate-400">
              Your Rating
            </h2>
            <StarRating movieId={movie.id} initialValue={movie.user_rating || 0} />
          </div>

          {(director || movie.cast.length > 0) && (
            <div className="mt-8 grid gap-8 sm:grid-cols-2">
              {director && (
                <div>
                  <h2 className="font-display text-sm font-semibold uppercase tracking-wider text-slate-400">
                    Director
                  </h2>
                  <p className="mt-2 text-base text-white">{director.person.name}</p>
                </div>
              )}
              {movie.cast.length > 0 && (
                <div>
                  <h2 className="font-display text-sm font-semibold uppercase tracking-wider text-slate-400">
                    Cast
                  </h2>
                  <p className="mt-2 text-base text-white">
                    {movie.cast.map((c) => c.person.name).join(', ')}
                  </p>
                </div>
              )}
            </div>
          )}
        </motion.div>
      </div>

      {movie.similar.length > 0 && <MovieRow title="Similar Movies" movies={movie.similar} />}
    </div>
  )
}
