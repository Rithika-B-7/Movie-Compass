import { apiClient } from './apiClient'

export const movieService = {
  async search(params) {
    const { data } = await apiClient.get('/movies', { params })
    return data
  },

  async getById(id) {
    const { data } = await apiClient.get(`/movies/${id}`)
    return data
  },

  async trending(limit = 20) {
    const { data } = await apiClient.get('/movies/trending', { params: { limit } })
    return data
  },

  async topRated(limit = 20) {
    const { data } = await apiClient.get('/movies/top-rated', { params: { limit } })
    return data
  },
}
