import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="flex min-h-[70vh] flex-col items-center justify-center px-4 text-center">
      <span className="font-display text-6xl font-bold text-gradient-gold">404</span>
      <h1 className="mt-4 text-xl font-semibold text-white">
        Lost your bearings?
      </h1>
      <p className="mt-2 max-w-sm text-sm text-slate-400">
        The page you're looking for doesn't exist. Let's get you back on course.
      </p>
      <Link
        to="/"
        className="mt-6 rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] px-6 py-2.5 text-sm font-semibold text-white shadow-[var(--shadow-glow-blue)] transition hover:brightness-110"
      >
        Back to Home
      </Link>
    </div>
  )
}
