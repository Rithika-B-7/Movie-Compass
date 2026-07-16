/**
 * TMDb's image CDN base is a stable, publicly documented prefix — not a
 * secret, unlike the API key/token (which stay backend-only). Returns null
 * when there's no path so components can fall back to the placeholder
 * gradient treatment.
 */
const TMDB_IMAGE_BASE = 'https://image.tmdb.org/t/p'

export function getPosterUrl(posterPath, size = 'w342') {
  return posterPath ? `${TMDB_IMAGE_BASE}/${size}${posterPath}` : null
}

export function getBackdropUrl(backdropPath, size = 'w1280') {
  return backdropPath ? `${TMDB_IMAGE_BASE}/${size}${backdropPath}` : null
}
