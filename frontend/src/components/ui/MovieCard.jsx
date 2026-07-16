import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Star, Bookmark, Check } from 'lucide-react'
import { useState } from 'react'
import { useAuth } from '../../context/AuthContext'
import { watchlistService } from '../../services/watchlistService'
import { getPosterUrl } from '../../lib/tmdb'

const GRADIENTS = [
  'from-[#1e3a8a] to-[#0f2747]',
  'from-[#2563eb] to-[#071a2f]',
  'from-[#0f2747] to-[#050b17]',
  'from-[#3b82f6] to-[#09182b]',
]

export default function MovieCard({ movie, initialInWatchlist = false, onWatchlistChange }) {
  const gradient = GRADIENTS[movie.id % GRADIENTS.length]
  const genreLabel = movie.genres?.[0]?.name
  const posterUrl = getPosterUrl(movie.poster_path)
  const { isAuthenticated } = useAuth()
  const [inWatchlist, setInWatchlist] = useState(initialInWatchlist)
  const [isSaving, setIsSaving] = useState(false)

  async function handleWatchlistToggle(e) {
    e.preventDefault()
    if (!isAuthenticated || isSaving) return
    setIsSaving(true)
    try {
      if (inWatchlist) {
        await watchlistService.remove(movie.id)
        setInWatchlist(false)
        onWatchlistChange?.(movie.id, false)
      } else {
        await watchlistService.add(movie.id)
        setInWatchlist(true)
        onWatchlistChange?.(movie.id, true)
      }
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <Link to={`/movies/${movie.id}`} className="block">
      <motion.article
        whileHover={{ y: -6 }}
        transition={{ type: 'spring', stiffness: 300, damping: 22 }}
        className="group w-36 shrink-0 cursor-pointer sm:w-44"
      >
        <div
          className={`relative aspect-2/3 w-full overflow-hidden rounded-xl shadow-md shadow-black/30 ${
            posterUrl ? 'bg-[var(--color-surface-2)]' : `bg-gradient-to-br ${gradient}`
          }`}
        >
          {posterUrl ? (
            <img
              src={posterUrl}
              alt={`${movie.title} poster`}
              loading="lazy"
              className="absolute inset-0 h-full w-full object-cover"
            />
          ) : (
            <div className="absolute inset-0 flex items-center justify-center text-4xl font-display font-bold text-white/10">
              {movie.title.slice(0, 1)}
            </div>
          )}

          <div
            className={`absolute inset-0 flex flex-col justify-between p-2.5 bg-black/40 transition-opacity duration-200 ${
              inWatchlist ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'
            }`}
          >
            <button
              type="button"
              aria-label={inWatchlist ? 'Remove from watchlist' : 'Add to watchlist'}
              onClick={handleWatchlistToggle}
              disabled={isSaving}
              className={`ml-auto flex h-8 w-8 items-center justify-center rounded-full backdrop-blur-sm transition disabled:opacity-60 ${
                inWatchlist
                  ? 'bg-[var(--color-gold)] text-[var(--color-navy-deep)]'
                  : 'bg-white/10 text-white hover:bg-[var(--color-gold)] hover:text-[var(--color-navy-deep)]'
              }`}
            >
              {inWatchlist ? <Check size={14} /> : <Bookmark size={14} />}
            </button>
          </div>

          <div className="absolute bottom-2 left-2 flex items-center gap-1 rounded-full bg-black/50 px-2 py-0.5 text-xs font-medium text-[var(--color-gold)] backdrop-blur-sm">
            <Star size={11} fill="currentColor" />
            {movie.vote_average.toFixed(1)}
          </div>
        </div>

        <h3 className="mt-3 truncate text-sm font-medium text-slate-100">
          {movie.title}
        </h3>
        <p className="truncate text-xs text-slate-400">
          {movie.release_year}{genreLabel ? ` · ${genreLabel}` : ''}
        </p>
      </motion.article>
    </Link>
  )
}
