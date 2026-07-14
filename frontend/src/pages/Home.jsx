import Hero from '../components/home/Hero'
import MovieRow from '../components/movie/MovieRow'
import GenreGrid from '../components/home/GenreGrid'
import PopularActors from '../components/home/PopularActors'
import WatchlistPreview from '../components/home/WatchlistPreview'
import { mockMovies, mockGenres, mockPopularActors } from '../lib/mockMovies'

export default function Home() {
  return (
    <div>
      <Hero />

      <MovieRow
        title="Trending Now"
        subtitle="What everyone's watching this week"
        movies={mockMovies}
      />

      <WatchlistPreview movies={[]} />

      <MovieRow
        title="Recommended For You"
        subtitle="Based on your ratings and watch history"
        movies={[...mockMovies].reverse()}
      />

      <MovieRow
        title="Top Rated"
        subtitle="Critically acclaimed, audience approved"
        movies={mockMovies.filter((m) => m.vote_average >= 8)}
      />

      <GenreGrid genres={mockGenres} />

      <PopularActors actors={mockPopularActors} />

      <MovieRow
        title="Upcoming Releases"
        subtitle="Mark your calendar"
        loading
        movies={[]}
      />
    </div>
  )
}
