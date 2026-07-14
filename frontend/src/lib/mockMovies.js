/**
 * Placeholder data for homepage rows not yet backed by a real endpoint
 * (trending/recommended sections wait on Phase 5's recommendation engine).
 * Shape matches the real MovieSummary API response so MovieCard works
 * unmodified once these rows are swapped for live data.
 */
export const mockMovies = [
  { id: 1, title: 'Nightfall Horizon', release_year: 2024, genres: [{ id: 1, name: 'Sci-Fi' }], vote_average: 8.4 },
  { id: 2, title: 'The Last Signal', release_year: 2023, genres: [{ id: 2, name: 'Thriller' }], vote_average: 7.9 },
  { id: 3, title: 'Paper Moons', release_year: 2022, genres: [{ id: 3, name: 'Drama' }], vote_average: 8.1 },
  { id: 4, title: 'Crimson Tide Rising', release_year: 2025, genres: [{ id: 4, name: 'Action' }], vote_average: 7.6 },
  { id: 5, title: 'Glass Orchard', release_year: 2021, genres: [{ id: 5, name: 'Romance' }], vote_average: 7.3 },
  { id: 6, title: 'Echoes of Andor', release_year: 2024, genres: [{ id: 1, name: 'Sci-Fi' }], vote_average: 8.7 },
  { id: 7, title: 'Midnight Cartography', release_year: 2020, genres: [{ id: 6, name: 'Mystery' }], vote_average: 8.0 },
  { id: 10, title: 'Static Bloom', release_year: 2025, genres: [{ id: 1, name: 'Sci-Fi' }], vote_average: 8.2 },
]

export const mockGenres = [
  'Action', 'Sci-Fi', 'Comedy', 'Drama', 'Horror', 'Romance', 'Thriller', 'Animation',
]

export const mockPopularActors = [
  { id: 1, name: 'Elena Marsh', knownFor: 'Nightfall Horizon' },
  { id: 2, name: 'Devon Okafor', knownFor: 'The Last Signal' },
  { id: 3, name: 'Priya Nandakumar', knownFor: 'Paper Moons' },
  { id: 4, name: 'Marcus Webb', knownFor: 'Crimson Tide Rising' },
  { id: 5, name: 'Sofia Lindqvist', knownFor: 'Echoes of Andor' },
  { id: 6, name: 'Tomas Reyes', knownFor: 'Midnight Cartography' },
]
