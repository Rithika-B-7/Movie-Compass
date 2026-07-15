import { apiClient } from './apiClient'

export const ratingService = {
  async rate(movieId, value) {
    const { data } = await apiClient.put(`/movies/${movieId}/rating`, { value })
    return data
  },

  async unrate(movieId) {
    await apiClient.delete(`/movies/${movieId}/rating`)
  },
}
