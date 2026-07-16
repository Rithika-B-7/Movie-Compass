import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Search, SlidersHorizontal, X } from 'lucide-react'
import MovieCard from '../components/ui/MovieCard'
import { RowSkeleton } from '../components/ui/Skeleton'
import { movieService } from '../services/movieService'
import { mockGenres } from '../lib/mockMovies'

const LANGUAGES = [
  { code: '', label: 'Any language' },
  { code: 'en', label: 'English' },
]

export default function Discover() {
  const [searchParams, setSearchParams] = useSearchParams()

  const [inputValue, setInputValue] = useState(searchParams.get('q') || '')
  const [filters, setFilters] = useState({
    genre: searchParams.get('genre') || '',
    language: searchParams.get('language') || '',
    minRating: searchParams.get('min_rating') || '',
    year: searchParams.get('year') || '',
  })
  const [showFilters, setShowFilters] = useState(false)

  const [results, setResults] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [isLoading, setIsLoading] = useState(true)
  const [isLoadingMore, setIsLoadingMore] = useState(false)
  const [error, setError] = useState('')

  const PAGE_SIZE = 24

  useEffect(() => {
    setInputValue(searchParams.get('q') || '')
    setFilters({
      genre: searchParams.get('genre') || '',
      language: searchParams.get('language') || '',
      minRating: searchParams.get('min_rating') || '',
      year: searchParams.get('year') || '',
    })
  }, [searchParams])

  useEffect(() => {
    let cancelled = false
    setIsLoading(true)
    setError('')
    setPage(1)

    movieService
      .search({
        q: searchParams.get('q') || undefined,
        genre: searchParams.get('genre') || undefined,
        language: searchParams.get('language') || undefined,
        min_rating: searchParams.get('min_rating') || undefined,
        year: searchParams.get('year') || undefined,
        page: 1,
        page_size: PAGE_SIZE,
      })
      .then((data) => {
        if (cancelled) return
        setResults(data.results)
        setTotal(data.total)
      })
      .catch(() => {
        if (!cancelled) setError('Could not load results. Is the backend running?')
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [searchParams])

  async function handleLoadMore() {
    const nextPage = page + 1
    setIsLoadingMore(true)
    try {
      const data = await movieService.search({
        q: searchParams.get('q') || undefined,
        genre: searchParams.get('genre') || undefined,
        language: searchParams.get('language') || undefined,
        min_rating: searchParams.get('min_rating') || undefined,
        year: searchParams.get('year') || undefined,
        page: nextPage,
        page_size: PAGE_SIZE,
      })
      setResults((prev) => [...prev, ...data.results])
      setPage(nextPage)
    } catch {
      setError('Could not load more results.')
    } finally {
      setIsLoadingMore(false)
    }
  }

  function commitParams(next) {
    const params = new URLSearchParams()
    if (next.q) params.set('q', next.q)
    if (next.genre) params.set('genre', next.genre)
    if (next.language) params.set('language', next.language)
    if (next.minRating) params.set('min_rating', next.minRating)
    if (next.year) params.set('year', next.year)
    setSearchParams(params)
  }

  function handleSearchSubmit(e) {
    e.preventDefault()
    commitParams({ q: inputValue.trim(), ...filters })
  }

  function updateFilter(key, value) {
    const next = { ...filters, [key]: value }
    setFilters(next)
    commitParams({ q: inputValue.trim(), ...next })
  }

  function clearFilters() {
    setFilters({ genre: '', language: '', minRating: '', year: '' })
    commitParams({ q: inputValue.trim() })
  }

  const hasActiveFilters = Object.values(filters).some(Boolean)

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <h1 className="font-display text-3xl font-semibold text-white">Discover</h1>
      <p className="mt-1 text-sm text-slate-400">
        Search by title, browse by genre, or filter by rating and year.
      </p>

      <form onSubmit={handleSearchSubmit} className="glass-panel mt-6 flex items-center gap-2 rounded-full p-1.5">
        <Search size={18} className="ml-3 shrink-0 text-slate-400" />
        <input
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          type="text"
          placeholder="Search movies, actors, directors..."
          className="w-full bg-transparent py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none"
        />
        <button
          type="button"
          onClick={() => setShowFilters((v) => !v)}
          aria-label="Toggle filters"
          className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full border transition ${
            showFilters ? 'border-[var(--color-gold)]/50 text-[var(--color-gold)]' : 'border-white/10 text-slate-300'
          }`}
        >
          <SlidersHorizontal size={16} />
        </button>
        <button
          type="submit"
          className="shrink-0 rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] px-5 py-2.5 text-sm font-semibold text-white transition hover:brightness-110"
        >
          Search
        </button>
      </form>

      {showFilters && (
        <div className="glass-panel mt-4 flex flex-wrap items-center gap-3 rounded-xl p-4">
          <select
            value={filters.genre}
            onChange={(e) => updateFilter('genre', e.target.value)}
            className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-white focus:outline-none"
          >
            <option value="">All genres</option>
            {mockGenres.map((g) => (
              <option key={g} value={g}>{g}</option>
            ))}
          </select>

          <select
            value={filters.language}
            onChange={(e) => updateFilter('language', e.target.value)}
            className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-white focus:outline-none"
          >
            {LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>{l.label}</option>
            ))}
          </select>

          <input
            type="number"
            min="0"
            max="10"
            step="0.1"
            placeholder="Min rating"
            value={filters.minRating}
            onChange={(e) => updateFilter('minRating', e.target.value)}
            className="w-32 rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none"
          />

          <input
            type="number"
            placeholder="Year"
            value={filters.year}
            onChange={(e) => updateFilter('year', e.target.value)}
            className="w-28 rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none"
          />

          {hasActiveFilters && (
            <button
              type="button"
              onClick={clearFilters}
              className="flex items-center gap-1 text-sm text-slate-400 hover:text-white"
            >
              <X size={14} /> Clear filters
            </button>
          )}
        </div>
      )}

      <div className="mt-8">
        {error && (
          <p className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
            {error}
          </p>
        )}

        {!error && isLoading && <RowSkeleton count={8} />}

        {!error && !isLoading && results.length === 0 && (
          <div className="glass-panel rounded-xl px-6 py-12 text-center text-sm text-slate-400">
            No movies matched your search. Try a different title, genre, or filter.
          </div>
        )}

        {!error && !isLoading && results.length > 0 && (
          <>
            <p className="mb-4 text-sm text-slate-400">{total} result{total === 1 ? '' : 's'}</p>
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6">
              {results.map((movie) => (
                <MovieCard key={movie.id} movie={movie} />
              ))}
            </div>
            {results.length < total && (
              <div className="mt-8 flex justify-center">
                <button
                  type="button"
                  onClick={handleLoadMore}
                  disabled={isLoadingMore}
                  className="rounded-full border border-white/10 px-6 py-2.5 text-sm font-medium text-slate-300 transition hover:border-[var(--color-gold)]/40 hover:text-[var(--color-gold)] disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {isLoadingMore ? 'Loading…' : 'Load More'}
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
