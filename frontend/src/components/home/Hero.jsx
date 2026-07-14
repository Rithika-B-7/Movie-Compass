import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Search } from 'lucide-react'
import { mockGenres } from '../../lib/mockMovies'

/**
 * Signature element: a compass needle that continuously drifts and settles
 * on a genre label, echoing the brand mark and literalizing the tagline
 * ("guiding you to the right movies") as an interaction rather than a slogan.
 */
function CompassNeedle() {
  return (
    <div className="relative mx-auto h-64 w-64 sm:h-80 sm:w-80">
      <motion.div
        className="absolute inset-0 rounded-full border border-[var(--color-blue-sky)]/20"
        style={{ boxShadow: '0 0 80px -20px rgba(96,165,250,0.35)' }}
      />
      <motion.div
        className="absolute inset-6 rounded-full border border-dashed border-[var(--color-gold)]/25"
        animate={{ rotate: 360 }}
        transition={{ repeat: Infinity, duration: 40, ease: 'linear' }}
      />
      {mockGenres.slice(0, 6).map((genre, i) => {
        const angle = (360 / 6) * i
        return (
          <span
            key={genre}
            className="absolute left-1/2 top-1/2 origin-left text-[10px] font-semibold uppercase tracking-widest text-slate-400"
            style={{
              transform: `rotate(${angle}deg) translate(0, -50%) translateX(108px)`,
            }}
          >
            {genre}
          </span>
        )
      })}
      <motion.div
        className="absolute left-1/2 top-1/2 h-24 w-1.5 -translate-x-1/2 -translate-y-full origin-bottom rounded-full bg-gradient-to-t from-[var(--color-gold)] to-[var(--color-gold-soft)]"
        style={{ boxShadow: '0 0 24px 2px rgba(244,180,0,0.5)' }}
        animate={{ rotate: [0, 45, -30, 15, 0] }}
        transition={{ repeat: Infinity, duration: 9, ease: 'easeInOut' }}
      />
      <div className="absolute left-1/2 top-1/2 h-3.5 w-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-[var(--color-gold)] shadow-[var(--shadow-glow-gold)]" />
    </div>
  )
}

export default function Hero() {
  const [query, setQuery] = useState('')
  const navigate = useNavigate()

  function handleSearchSubmit(e) {
    e.preventDefault()
    const trimmed = query.trim()
    navigate(trimmed ? `/discover?q=${encodeURIComponent(trimmed)}` : '/discover')
  }

  return (
    <section className="relative overflow-hidden">
      <div
        className="absolute inset-0 -z-10"
        style={{
          background:
            'radial-gradient(60% 50% at 50% 0%, rgba(37,99,235,0.18), transparent), linear-gradient(180deg, var(--color-surface-0), var(--color-surface-1))',
        }}
      />

      <div className="mx-auto grid max-w-7xl gap-10 px-4 pb-16 pt-20 sm:px-6 md:grid-cols-2 md:items-center md:pt-28 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: 'easeOut' }}
        >
          <p className="mb-4 inline-flex items-center gap-2 rounded-full border border-[var(--color-gold)]/30 bg-[var(--color-gold)]/10 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-[var(--color-gold)]">
            AI-Powered Recommendations
          </p>
          <h1 className="font-display text-4xl font-bold leading-tight text-white sm:text-5xl lg:text-6xl">
            Guiding you to
            <br />
            <span className="text-gradient-gold">the right movies.</span>
          </h1>
          <p className="mt-5 max-w-md text-base leading-relaxed text-slate-400 sm:text-lg">
            Movie Compass learns your taste from what you rate and watch, then
            charts a path through millions of titles to the ones worth your
            time.
          </p>

          <form
            onSubmit={handleSearchSubmit}
            className="glass-panel mt-8 flex max-w-md items-center gap-2 rounded-full p-1.5"
          >
            <Search size={18} className="ml-3 shrink-0 text-slate-400" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              type="text"
              placeholder="Search movies, actors, directors..."
              className="w-full bg-transparent py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none"
            />
            <button
              type="submit"
              className="shrink-0 rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] px-5 py-2.5 text-sm font-semibold text-white transition hover:brightness-110"
            >
              Search
            </button>
          </form>

          <div className="mt-6 flex flex-wrap gap-2">
            {mockGenres.slice(0, 5).map((genre) => (
              <button
                key={genre}
                type="button"
                onClick={() => navigate(`/discover?genre=${encodeURIComponent(genre)}`)}
                className="rounded-full border border-white/10 px-3.5 py-1.5 text-xs font-medium text-slate-300 transition hover:border-[var(--color-gold)]/40 hover:text-[var(--color-gold)]"
              >
                {genre}
              </button>
            ))}
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.92 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.7, ease: 'easeOut', delay: 0.15 }}
        >
          <CompassNeedle />
        </motion.div>
      </div>
    </section>
  )
}
