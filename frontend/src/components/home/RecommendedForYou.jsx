import { useEffect, useState } from 'react'
import MovieRow from '../movie/MovieRow'
import { useAuth } from '../../context/AuthContext'
import { recommendationService } from '../../services/recommendationService'
import { mockMovies } from '../../lib/mockMovies'

export default function RecommendedForYou() {
  const { isAuthenticated, isBootstrapping } = useAuth()
  const [movies, setMovies] = useState(null)
  const [subtitle, setSubtitle] = useState('Based on your ratings and watch history')
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    if (isBootstrapping) return

    if (!isAuthenticated) {
      setMovies([...mockMovies].reverse())
      setSubtitle('Sign in for picks tailored to your taste')
      setIsLoading(false)
      return
    }

    let cancelled = false
    recommendationService
      .forYou(8)
      .then((data) => {
        if (cancelled) return
        setMovies(data.results)
        setSubtitle(data.message)
      })
      .catch(() => {
        if (!cancelled) setMovies([...mockMovies].reverse())
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [isAuthenticated, isBootstrapping])

  return (
    <MovieRow
      title="Recommended For You"
      subtitle={subtitle}
      movies={movies || []}
      loading={isLoading || movies === null}
    />
  )
}
