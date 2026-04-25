import { apiClient } from './client'
import type { TodaySchedule, WeekSchedule } from '../types/schedule'

export const scheduleApi = {
  getToday: async (): Promise<TodaySchedule> => {
    const { data } = await apiClient.get('/api/v1/schedule/today')
    return data
  },

  getWeek: async (weekNum: number): Promise<WeekSchedule> => {
    const { data } = await apiClient.get('/api/v1/schedule/week', {
      params: { n: weekNum }
    })
    return data
  },

  subscribe: async (params: {
    channels: string[]
    fcmToken?: string
    notifyDeparture?: boolean
    notifyChanges?: boolean
    departureBufferMin?: number
  }) => {
    const { data } = await apiClient.post('/api/v1/schedule/subscribe', params)
    return data
  }
}
