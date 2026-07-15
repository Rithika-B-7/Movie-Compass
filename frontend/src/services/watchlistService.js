import { apiClient } from './apiClient'

export const watchlistService = {
  async list() {
    const { data } = await apiClient.get('/watchlist')
    return data
  },

  async add(movieId) {
    await apiClient.put(`/watchlist/${movieId}`)
  },

  async remove(movieId) {
    await apiClient.delete(`/watchlist/${movieId}`)
  },
}
