import { api, setToken } from './client'
import type {
  CareerFeed,
  DayScheduleOut,
  EventOut,
  GroupCheckResponse,
  HomeRouteOut,
  ParticipationIn,
  ParticipationOut,
  PlaceOut,
  ToUniRouteOut,
  TokenResponse,
  UserProfile,
  UserUpdate,
  WeekScheduleOut,
  WindowResponse,
} from './types'

// ── Auth ─────────────────────────────────────────────────────────────────────
export async function login(email: string, password: string): Promise<void> {
  const data = await api.postForm<TokenResponse>('/api/auth/token', {
    username: email,
    password,
  })
  setToken(data.access_token)
}

export async function register(
  email: string,
  password: string,
  full_name?: string,
  etu_group?: string
): Promise<void> {
  const data = await api.post<TokenResponse>('/api/auth/register', {
    email,
    password,
    full_name: full_name || undefined,
    etu_group: etu_group || undefined,
  })
  setToken(data.access_token)
}

export const getMe = (): Promise<UserProfile> => api.get('/api/auth/me')

export const updateMe = (payload: UserUpdate): Promise<UserProfile> =>
  api.patch('/api/auth/me', payload)

export const checkGroup = (group: string): Promise<GroupCheckResponse> =>
  api.get(`/api/auth/check-group?group=${encodeURIComponent(group)}`)

// ── Schedule ─────────────────────────────────────────────────────────────────
export const getScheduleToday = (): Promise<DayScheduleOut> =>
  api.get('/api/schedule/today')

export const getScheduleDay = (date: string): Promise<DayScheduleOut> =>
  api.get(`/api/schedule/day?date=${date}`)

export const getScheduleWeek = (weekStart?: string): Promise<WeekScheduleOut> =>
  api.get(`/api/schedule/week${weekStart ? `?week_start=${weekStart}` : ''}`)

export const getHomeRoute = (date?: string): Promise<HomeRouteOut> =>
  api.get(`/api/schedule/home-route${date ? `?date=${date}` : ''}`)

export const getToUniRoute = (date?: string): Promise<ToUniRouteOut> =>
  api.get(`/api/schedule/to-uni-route${date ? `?date=${date}` : ''}`)

export const refreshSchedule = (): Promise<void> =>
  api.post('/api/schedule/refresh')

// ── Window ───────────────────────────────────────────────────────────────────
export const getWindowToday = (): Promise<WindowResponse> =>
  api.get('/api/v1/window/today')

export const getWindowDay = (date: string): Promise<WindowResponse> =>
  api.get(`/api/v1/window/day?date=${date}`)

// ── Career ───────────────────────────────────────────────────────────────────
export const getCareerFeed = (
  onlyUpcoming = true,
  category?: 'it' | null
): Promise<CareerFeed> => {
  const params = new URLSearchParams({ only_upcoming: String(onlyUpcoming), limit: '50' })
  if (category) params.set('category', category)
  return api.get(`/api/career/feed?${params}`)
}

export const getEventDetail = (id: number): Promise<EventOut> =>
  api.get(`/api/career/events/${id}`)

export const getMyEvents = (): Promise<CareerFeed> =>
  api.get('/api/career/my')

export const setParticipation = (
  eventId: number,
  payload: ParticipationIn
): Promise<ParticipationOut> =>
  api.post(`/api/career/events/${eventId}/participation`, payload)

export const refreshCareer = (): Promise<void> => api.post('/api/career/refresh')

// ── Places ───────────────────────────────────────────────────────────────────
export const getNearbyPlaces = (
  lat: number,
  lon: number,
  radius_km = 1.5
): Promise<PlaceOut[]> =>
  api.get(`/api/places/nearby?lat=${lat}&lon=${lon}&radius_km=${radius_km}`)
