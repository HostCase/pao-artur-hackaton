// Типы совпадают с ScheduleDtos.kt на бэкенде

export interface Coords {
  lat: number
  lon: number
}

export interface Building {
  id: number
  name: string
  address: string
  coords: Coords
}

export interface Transition {
  durationMin: number
  mode: string
  warning: string | null
}

export interface RouteLeg {
  mode: 'walking' | 'bus' | 'metro' | 'tram'
  route: string | null
  from: string
  to: string
  durationMin: number
}

export interface Departure {
  leaveAt: string         // "08:12"
  arriveBy: string        // "08:50"
  durationMin: number
  legs: RouteLeg[]
}

export interface Lesson {
  id: number
  timeStart: string
  timeEnd: string
  subject: string
  type: string | null
  teacher: string | null
  room: string | null
  building: Building | null
  transitionFromPrev: Transition | null
}

export interface TodaySchedule {
  date: string
  lessons: Lesson[]
  departure: Departure | null
}

export interface WeekSchedule {
  weekNum: number
  days: Record<string, Lesson[]>
}
