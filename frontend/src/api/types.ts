// ── Auth ────────────────────────────────────────────────────────────────────
export interface TokenResponse {
  access_token: string
  token_type: string
}

export interface UserProfile {
  id: number
  email: string
  full_name: string | null
  etu_group: string | null
  speciality: string | null
  home_address: string | null
  home_lat: number | null
  home_lon: number | null
  leave_buffer_minutes: number
  created_at: string
}

export interface UserUpdate {
  full_name?: string
  etu_group?: string
  home_address?: string
  leave_buffer_minutes?: number
}

export interface GroupCheckResponse {
  group: string
  exists: boolean | null
}

// ── Schedule ─────────────────────────────────────────────────────────────────
export interface LessonOut {
  id: number
  subject: string
  kind: string | null
  teacher: string | null
  starts_at: string
  ends_at: string
  building_code: string | null
  room: string | null
  is_cancelled: boolean
}

export interface TransitionInfo {
  from_building: string
  to_building: string
  minutes: number
  distance_m: number
}

export interface DayBanner {
  leave_at: string | null
  travel_minutes: number | null
  text: string
  arrive_home_at: string | null
  home_travel_minutes: number | null
  home_text: string | null
}

export interface DayScheduleOut {
  date: string
  lessons: LessonOut[]
  transitions: TransitionInfo[]
  banner: DayBanner | null
}

export interface WeekScheduleOut {
  week_start: string
  days: DayScheduleOut[]
}

// ── Window ───────────────────────────────────────────────────────────────────
export interface Coords {
  lat: number
  lon: number
}

export interface BuildingRef {
  id: number
  name: string
  coords: Coords
}

export interface WindowCandidate {
  type: 'library' | 'wifi_spot' | 'kudago_event'
  id: number
  title: string
  address: string | null
  coords: Coords
  travel_min_to: number
  travel_min_back: number
  useful_min: number
  open_until: string | null
  starts_at: string | null
}

export interface ScheduleWindow {
  starts_at: string
  ends_at: string
  duration_min: number
  from_building: BuildingRef | null
  to_building: BuildingRef | null
  candidates: WindowCandidate[]
}

export interface WindowResponse {
  windows: ScheduleWindow[]
}

export interface HomeRouteOut {
  travel_minutes: number | null
  distance_m: number | null
  is_estimate: boolean
  from_address: string
  maps_url: string
}

export interface ToUniRouteOut {
  travel_minutes: number | null
  distance_m: number | null
  is_estimate: boolean
  to_address: string
  maps_url: string
  leave_at: string | null
  first_lesson_at: string | null
}

// ── Career ───────────────────────────────────────────────────────────────────
export interface EventOut {
  id: number | null
  external_id: string
  title: string
  description: string | null
  url: string | null
  starts_at: string | null
  ends_at: string | null
  registration_deadline: string | null
  is_online: boolean
  has_prize: boolean
  location: string | null
  direction: string | null
  tags: string | null
  source: string | null
  price: string | null
  deadline_burning: boolean
  is_it_event: boolean
  user_status: string | null
  user_role: string | null
}

export interface CareerFeed {
  items: EventOut[]
  total: number
}

export interface ParticipationIn {
  status: 'going' | 'attended' | 'skipped' | 'planning'
  role?: 'participant' | 'speaker' | 'winner'
  note?: string
}

export interface ParticipationOut {
  id: number
  event_id: number
  status: string
  role: string | null
  note: string | null
  completed_at: string | null
}

// ── Places ───────────────────────────────────────────────────────────────────
export interface PlaceOut {
  external_id: string
  title: string
  address: string | null
  lat: number | null
  lon: number | null
  distance_m: number | null
  schedule: string | null
  phone: string | null
  rubrics: string | null
  has_wifi: boolean
}
