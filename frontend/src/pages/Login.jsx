import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import Logo from '../components/ui/Logo'

export default function Login() {
  const [form, setForm] = useState({ email: '', password: '' })

  return (
    <div className="flex min-h-[calc(100vh-4rem)] items-center justify-center px-4 py-16">
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="glass-panel w-full max-w-md rounded-2xl p-8"
      >
        <div className="flex justify-center">
          <Logo size={48} showWordmark={false} />
        </div>
        <h1 className="mt-5 text-center font-display text-2xl font-semibold text-white">
          Welcome back
        </h1>
        <p className="mt-1 text-center text-sm text-slate-400">
          Sign in to continue to Movie Compass
        </p>

        <form
          onSubmit={(e) => e.preventDefault()}
          className="mt-8 space-y-4"
        >
          <div>
            <label htmlFor="email" className="text-xs font-medium text-slate-400">
              Email
            </label>
            <input
              id="email"
              type="email"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="mt-1.5 w-full rounded-lg border border-white/10 bg-white/5 px-3.5 py-2.5 text-sm text-white placeholder:text-slate-500 focus:border-[var(--color-gold)]/50 focus:outline-none"
              placeholder="you@example.com"
            />
          </div>
          <div>
            <label htmlFor="password" className="text-xs font-medium text-slate-400">
              Password
            </label>
            <input
              id="password"
              type="password"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="mt-1.5 w-full rounded-lg border border-white/10 bg-white/5 px-3.5 py-2.5 text-sm text-white placeholder:text-slate-500 focus:border-[var(--color-gold)]/50 focus:outline-none"
              placeholder="••••••••"
            />
          </div>

          <button
            type="submit"
            className="w-full rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] py-2.5 text-sm font-semibold text-white shadow-[var(--shadow-glow-blue)] transition hover:brightness-110"
          >
            Sign In
          </button>
        </form>

        <p className="mt-6 text-center text-xs text-slate-500">
          Authentication wiring lands in Phase 2. This form is a UI
          placeholder for now.
        </p>

        <p className="mt-4 text-center text-sm text-slate-400">
          New here?{' '}
          <Link to="/register" className="font-medium text-[var(--color-gold)]">
            Create an account
          </Link>
        </p>
      </motion.div>
    </div>
  )
}
