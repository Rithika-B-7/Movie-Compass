import { apiClient } from './apiClient'

export const recommendationService = {
  async forYou(limit = 20) {
    const { data } = await apiClient.get('/recommendations/for-you', { params: { limit } })
    return data
  },
}
