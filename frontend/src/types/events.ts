// Типы совпадают с EventsDtos.kt на бэкенде

export interface EventCoords {
  lat: number
  lon: number
}

export interface EventLocation {
  address: string | null
  coords: EventCoords | null
}

export interface Registration {
  startsAt: string | null
  endsAt: string | null
  isOpen: boolean
  daysLeft: number | null
}

export interface Event {
  id: number
  title: string
  type: string | null
  format: 'offline' | 'online' | 'mixed' | null
  startsAt: string | null
  endsAt: string | null
  registration: Registration | null
  organizer: string | null
  location: EventLocation | null
  score: number
  matchReasons: string[]
  userStatus: 'none' | 'going' | 'attended' | 'skipped'
}

export interface RecommendedEvents {
  items: Event[]
  total: number
}

export interface AttendRequest {
  status: 'going' | 'attended' | 'skipped'
  role: 'participant' | 'speaker' | 'winner' | null
  comment: string | null
}
