import { useEffect, useState } from 'react'
import { Star } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { ratingService } from '../../services/ratingService'

export default function StarRating({ movieId, initialValue = 0 }) {
  const { isAuthenticated } = useAuth()
  const [value, setValue] = useState(initialValue)
  const [hovered, setHovered] = useState(0)
  const [isSaving, setIsSaving] = useState(false)

  useEffect(() => {
    setValue(initialValue)
  }, [initialValue])

  if (!isAuthenticated) {
    return (
      <Link
        to="/login"
        className="flex items-center gap-1.5 text-sm text-slate-400 transition hover:text-[var(--color-gold)]"
      >
        <Star size={16} /> Sign in to rate this movie
      </Link>
    )
  }

  async function handleRate(star) {
    setIsSaving(true)
    try {
      await ratingService.rate(movieId, star)
      setValue(star)
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4, 5].map((star) => (
        <button
          key={star}
          type="button"
          disabled={isSaving}
          onClick={() => handleRate(star)}
          onMouseEnter={() => setHovered(star)}
          onMouseLeave={() => setHovered(0)}
          aria-label={`Rate ${star} star${star > 1 ? 's' : ''}`}
          className="disabled:opacity-60"
        >
          <Star
            size={20}
            className="transition-colors"
            fill={(hovered || value) >= star ? 'var(--color-gold)' : 'transparent'}
            stroke={(hovered || value) >= star ? 'var(--color-gold)' : 'currentColor'}
          />
        </button>
      ))}
      {value > 0 && (
        <span className="ml-2 text-xs text-slate-400">You rated {value}/5</span>
      )}
    </div>
  )
}
