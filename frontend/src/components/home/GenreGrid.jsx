import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'

const GENRE_STYLES = [
  'from-[#2563eb]/30 to-[#071a2f]',
  'from-[#f4b400]/25 to-[#071a2f]',
  'from-[#3b82f6]/30 to-[#0f2747]',
  'from-[#60a5fa]/25 to-[#050b17]',
]

export default function GenreGrid({ genres }) {
  const navigate = useNavigate()

  return (
    <section className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <h2 className="mb-4 font-display text-xl font-semibold text-white sm:text-2xl">
        Browse by Genre
      </h2>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {genres.map((genre, i) => (
          <motion.button
            key={genre}
            type="button"
            whileHover={{ scale: 1.03 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => navigate(`/discover?genre=${encodeURIComponent(genre)}`)}
            className={`flex h-20 items-center justify-center rounded-xl border border-white/10 bg-gradient-to-br text-sm font-semibold text-white ${GENRE_STYLES[i % GENRE_STYLES.length]}`}
          >
            {genre}
          </motion.button>
        ))}
      </div>
    </section>
  )
}
