import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Star, Bookmark, TrendingUp, Save } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { authService } from '../services/authService'
import { mockGenres } from '../lib/mockMovies'
import MovieCard from '../components/ui/MovieCard'
import { RowSkeleton } from '../components/ui/Skeleton'

function StatCard({ icon: Icon, label, value }) {
  return (
    <div className="glass-panel flex items-center gap-3 rounded-xl px-5 py-4">
      <div className="flex h-10 w-10 items-center justify-center rounded-full bg-[var(--color-gold)]/10 text-[var(--color-gold)]">
        <Icon size={18} />
      </div>
      <div>
        <p className="text-2xl font-semibold text-white">{value}</p>
        <p className="text-xs text-slate-400">{label}</p>
      </div>
    </div>
  )
}

export default function Profile() {
  const { user, updateProfile } = useAuth()
  const [dashboard, setDashboard] = useState(null)
  const [error, setError] = useState('')

  const [selectedGenres, setSelectedGenres] = useState(user?.favorite_genres || [])
  const [actorsInput, setActorsInput] = useState((user?.favorite_actors || []).join(', '))
  const [directorsInput, setDirectorsInput] = useState((user?.favorite_directors || []).join(', '))
  const [isSaving, setIsSaving] = useState(false)
  const [saveMessage, setSaveMessage] = useState('')

  useEffect(() => {
    let cancelled = false
    authService
      .getDashboard()
      .then((data) => {
        if (!cancelled) setDashboard(data)
      })
      .catch(() => {
        if (!cancelled) setError('Could not load your dashboard.')
      })
    return () => {
      cancelled = true
    }
  }, [])

  function toggleGenre(genre) {
    setSelectedGenres((prev) =>
      prev.includes(genre) ? prev.filter((g) => g !== genre) : [...prev, genre]
    )
  }

  async function handleSave() {
    setIsSaving(true)
    setSaveMessage('')
    try {
      await updateProfile({
        favorite_genres: selectedGenres,
        favorite_actors: actorsInput.split(',').map((s) => s.trim()).filter(Boolean),
        favorite_directors: directorsInput.split(',').map((s) => s.trim()).filter(Boolean),
      })
      setSaveMessage('Preferences saved — your recommendations will reflect this now.')
    } catch {
      setSaveMessage('Could not save preferences. Please try again.')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6 lg:px-8">
      <h1 className="font-display text-3xl font-semibold text-white">
        {user?.full_name ? `Hi, ${user.full_name.split(' ')[0]}` : 'Your Profile'}
      </h1>
      <p className="mt-1 text-sm text-slate-400">{user?.email}</p>

      {error && (
        <p className="mt-6 rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
          {error}
        </p>
      )}

      {!error && !dashboard && (
        <div className="mt-6">
          <RowSkeleton count={3} />
        </div>
      )}

      {dashboard && (
        <>
          <div className="mt-8 grid grid-cols-1 gap-3 sm:grid-cols-3">
            <StatCard icon={Star} label="Movies rated" value={dashboard.ratings_count} />
            <StatCard icon={Bookmark} label="On watchlist" value={dashboard.watchlist_count} />
            <StatCard
              icon={TrendingUp}
              label="Top genre"
              value={dashboard.top_rated_genres[0]?.genre || '—'}
            />
          </div>

          {dashboard.top_rated_genres.length > 0 && (
            <div className="mt-8">
              <h2 className="font-display text-lg font-semibold text-white">
                Your Rating Patterns
              </h2>
              <div className="mt-3 flex flex-wrap gap-2">
                {dashboard.top_rated_genres.map((g) => (
                  <span
                    key={g.genre}
                    className="rounded-full border border-white/10 px-3.5 py-1.5 text-xs font-medium text-slate-300"
                  >
                    {g.genre} · avg {g.average_rating.toFixed(1)} ({g.count})
                  </span>
                ))}
              </div>
            </div>
          )}
        </>
      )}

      <div className="glass-panel mt-10 rounded-2xl p-6">
        <h2 className="font-display text-lg font-semibold text-white">
          Taste Profile
        </h2>
        <p className="mt-1 text-sm text-slate-400">
          Set your favorite genres, actors, and directors — Movie Compass
          uses these directly in your recommendations.
        </p>

        <div className="mt-5">
          <label className="text-xs font-medium text-slate-400">Favorite genres</label>
          <div className="mt-2 flex flex-wrap gap-2">
            {mockGenres.map((genre) => {
              const isActive = selectedGenres.includes(genre)
              return (
                <button
                  key={genre}
                  type="button"
                  onClick={() => toggleGenre(genre)}
                  className={`rounded-full border px-3.5 py-1.5 text-xs font-medium transition ${
                    isActive
                      ? 'border-[var(--color-gold)]/50 bg-[var(--color-gold)]/10 text-[var(--color-gold)]'
                      : 'border-white/10 text-slate-300 hover:border-white/20'
                  }`}
                >
                  {genre}
                </button>
              )
            })}
          </div>
        </div>

        <div className="mt-5">
          <label htmlFor="actors" className="text-xs font-medium text-slate-400">
            Favorite actors (comma separated)
          </label>
          <input
            id="actors"
            value={actorsInput}
            onChange={(e) => setActorsInput(e.target.value)}
            placeholder="Elena Marsh, Devon Okafor"
            className="mt-1.5 w-full rounded-lg border border-white/10 bg-white/5 px-3.5 py-2.5 text-sm text-white placeholder:text-slate-500 focus:border-[var(--color-gold)]/50 focus:outline-none"
          />
        </div>

        <div className="mt-4">
          <label htmlFor="directors" className="text-xs font-medium text-slate-400">
            Favorite directors (comma separated)
          </label>
          <input
            id="directors"
            value={directorsInput}
            onChange={(e) => setDirectorsInput(e.target.value)}
            placeholder="Julian Voss"
            className="mt-1.5 w-full rounded-lg border border-white/10 bg-white/5 px-3.5 py-2.5 text-sm text-white placeholder:text-slate-500 focus:border-[var(--color-gold)]/50 focus:outline-none"
          />
        </div>

        {saveMessage && (
          <p className="mt-4 text-sm text-[var(--color-gold)]">{saveMessage}</p>
        )}

        <button
          type="button"
          onClick={handleSave}
          disabled={isSaving}
          className="mt-5 flex items-center gap-2 rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] px-6 py-2.5 text-sm font-semibold text-white shadow-[var(--shadow-glow-blue)] transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <Save size={16} /> {isSaving ? 'Saving…' : 'Save Preferences'}
        </button>
      </div>

      {dashboard && dashboard.watchlist_preview.length > 0 && (
        <div className="mt-10">
          <div className="mb-4 flex items-end justify-between">
            <h2 className="font-display text-lg font-semibold text-white">
              From Your Watchlist
            </h2>
            <Link to="/watchlist" className="text-sm font-medium text-[var(--color-gold)]">
              View all
            </Link>
          </div>
          <div className="flex gap-4 overflow-x-auto pb-2">
            {dashboard.watchlist_preview.map((movie) => (
              <MovieCard key={movie.id} movie={movie} initialInWatchlist />
            ))}
          </div>
        </div>
      )}

      {dashboard && dashboard.recent_ratings.length > 0 && (
        <div className="mt-10">
          <h2 className="mb-4 font-display text-lg font-semibold text-white">
            Recently Rated
          </h2>
          <div className="flex gap-4 overflow-x-auto pb-2">
            {dashboard.recent_ratings.map((r) => (
              <MovieCard key={r.movie.id} movie={r.movie} />
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
