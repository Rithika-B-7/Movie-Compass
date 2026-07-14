import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Sparkles, Settings2 } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { recommendationService } from '../services/recommendationService'
import MovieCard from '../components/ui/MovieCard'
import { RowSkeleton } from '../components/ui/Skeleton'

export default function Recommendations() {
  const { isAuthenticated, isBootstrapping } = useAuth()
  const [data, setData] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (isBootstrapping || !isAuthenticated) {
      setIsLoading(false)
      return
    }

    let cancelled = false
    recommendationService
      .forYou(24)
      .then((res) => {
        if (!cancelled) setData(res)
      })
      .catch(() => {
        if (!cancelled) setError('Could not load recommendations.')
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [isAuthenticated, isBootstrapping])

  if (!isBootstrapping && !isAuthenticated) {
    return (
      <div className="mx-auto flex min-h-[60vh] max-w-lg flex-col items-center justify-center px-4 text-center">
        <Sparkles className="text-[var(--color-gold)]" size={32} />
        <h1 className="mt-4 font-display text-2xl font-semibold text-white">
          Personalized picks, just for you
        </h1>
        <p className="mt-2 text-sm text-slate-400">
          Create an account and set your favorite genres, actors, and
          directors — Movie Compass will chart recommendations from there.
        </p>
        <Link
          to="/register"
          className="mt-6 rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] px-6 py-2.5 text-sm font-semibold text-white shadow-[var(--shadow-glow-blue)] transition hover:brightness-110"
        >
          Create Account
        </Link>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-semibold text-white">
            Recommended For You
          </h1>
          {data && <p className="mt-1 text-sm text-slate-400">{data.message}</p>}
        </div>
        <Link
          to="/profile"
          className="flex items-center gap-1.5 rounded-full border border-white/10 px-4 py-2 text-sm text-slate-300 transition hover:border-[var(--color-gold)]/40 hover:text-[var(--color-gold)]"
        >
          <Settings2 size={15} /> Tune preferences
        </Link>
      </div>

      <div className="mt-8">
        {error && (
          <p className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
            {error}
          </p>
        )}

        {!error && (isLoading || isBootstrapping) && <RowSkeleton count={8} />}

        {!error && !isLoading && data && data.results.length === 0 && (
          <div className="glass-panel rounded-xl px-6 py-12 text-center text-sm text-slate-400">
            No recommendations yet — check back once there are more movies in the catalog.
          </div>
        )}

        {!error && !isLoading && data && data.results.length > 0 && (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6">
            {data.results.map((movie) => (
              <MovieCard key={movie.id} movie={movie} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
