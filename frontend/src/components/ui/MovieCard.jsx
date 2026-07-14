import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Star, Bookmark } from 'lucide-react'

/**
 * Placeholder poster treatment until the TMDb poster_path is populated by
 * the Phase 5+ import pipeline. Deterministic gradient per movie id keeps
 * the grid visually varied without random re-renders.
 */
const GRADIENTS = [
  'from-[#1e3a8a] to-[#0f2747]',
  'from-[#2563eb] to-[#071a2f]',
  'from-[#0f2747] to-[#050b17]',
  'from-[#3b82f6] to-[#09182b]',
]

export default function MovieCard({ movie }) {
  const gradient = GRADIENTS[movie.id % GRADIENTS.length]
  const genreLabel = movie.genres?.[0]?.name

  return (
    <Link to={`/movies/${movie.id}`} className="block">
      <motion.article
        whileHover={{ y: -6 }}
        transition={{ type: 'spring', stiffness: 300, damping: 22 }}
        className="group w-36 shrink-0 cursor-pointer sm:w-44"
      >
        <div
          className={`relative aspect-2/3 w-full overflow-hidden rounded-xl bg-gradient-to-br ${gradient} shadow-md shadow-black/30`}
        >
          <div className="absolute inset-0 flex items-center justify-center text-4xl font-display font-bold text-white/10">
            {movie.title.slice(0, 1)}
          </div>

          <div className="absolute inset-0 flex flex-col justify-between p-2.5 opacity-0 transition-opacity duration-200 group-hover:opacity-100 bg-black/40">
            <button
              type="button"
              aria-label="Add to watchlist"
              onClick={(e) => e.preventDefault()}
              className="ml-auto flex h-8 w-8 items-center justify-center rounded-full bg-white/10 text-white backdrop-blur-sm hover:bg-[var(--color-gold)] hover:text-[var(--color-navy-deep)]"
            >
              <Bookmark size={14} />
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
