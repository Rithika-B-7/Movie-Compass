import Hero from '../components/home/Hero'
import MovieRow from '../components/movie/MovieRow'
import { mockMovies } from '../lib/mockMovies'

export default function Home() {
  return (
    <div>
      <Hero />
      <MovieRow
        title="Trending Now"
        subtitle="What everyone's watching this week"
        movies={mockMovies}
      />
      <MovieRow
        title="Recommended For You"
        subtitle="Based on your ratings and watch history"
        movies={[...mockMovies].reverse()}
      />
      <MovieRow
        title="Top Rated"
        subtitle="Critically acclaimed, audience approved"
        movies={mockMovies.filter((m) => m.rating >= 8)}
      />
      <MovieRow
        title="Upcoming Releases"
        subtitle="Mark your calendar"
        loading
        movies={[]}
      />
    </div>
  )
}
