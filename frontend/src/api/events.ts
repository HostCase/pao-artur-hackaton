import { apiClient } from './client'
import type { RecommendedEvents, Event, AttendRequest } from '../types/events'

export const eventsApi = {
  getRecommended: async (limit = 20): Promise<RecommendedEvents> => {
    const { data } = await apiClient.get('/api/v1/events/recommended', {
      params: { limit }
    })
    return data
  },

  getById: async (id: number): Promise<Event> => {
    const { data } = await apiClient.get(`/api/v1/events/${id}`)
    return data
  },

  attend: async (id: number, request: AttendRequest): Promise<void> => {
    await apiClient.post(`/api/v1/events/${id}/attend`, request)
  },

  downloadPortfolio: async (): Promise<void> => {
    const response = await apiClient.get('/api/v1/events/portfolio.pdf', {
      responseType: 'blob'
    })
    const url = URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = url
    link.download = 'portfolio.pdf'
    link.click()
    URL.revokeObjectURL(url)
  }
}
