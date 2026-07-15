import { apiClient } from './apiClient'

export const assistantService = {
  async ask(message) {
    const { data } = await apiClient.post('/assistant/ask', { message })
    return data
  },
}
