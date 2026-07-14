/**
 * Placeholder data so the UI foundation (Phase 1) can be built and reviewed
 * before real IMDb/TMDb data is wired in (Phase 4: Search & Movie Details,
 * Phase 5+: Recommendation Engine). Shape mirrors the eventual Movie schema.
 */
export const mockMovies = [
  { id: 1, title: 'Nightfall Horizon', year: 2024, genre: 'Sci-Fi', rating: 8.4 },
  { id: 2, title: 'The Last Signal', year: 2023, genre: 'Thriller', rating: 7.9 },
  { id: 3, title: 'Paper Moons', year: 2022, genre: 'Drama', rating: 8.1 },
  { id: 4, title: 'Crimson Tide Rising', year: 2025, genre: 'Action', rating: 7.6 },
  { id: 5, title: 'Glass Orchard', year: 2021, genre: 'Romance', rating: 7.3 },
  { id: 6, title: 'Echoes of Andor', year: 2024, genre: 'Sci-Fi', rating: 8.7 },
  { id: 7, title: 'Midnight Cartography', year: 2020, genre: 'Mystery', rating: 8.0 },
  { id: 8, title: 'The Quiet Static', year: 2023, genre: 'Drama', rating: 7.8 },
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
