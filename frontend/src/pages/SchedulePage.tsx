import { useState, useEffect, useCallback } from 'react'
import { getScheduleDay, getScheduleWeek, getHomeRoute, getToUniRoute, refreshSchedule } from '../api'
import type { DayScheduleOut, HomeRouteOut, ToUniRouteOut, WeekScheduleOut } from '../api/types'
import Spinner from '../components/Spinner'
import {
  IconHome, IconGraduation, IconRefresh, IconMapRoute,
  IconWalking, IconTeacher, IconBuilding, IconClock,
} from '../components/AppIcons'

type View = 'day' | 'week'

function today(): string {
  return new Date().toISOString().slice(0, 10)
}
function fmt(iso: string): string {
  return new Date(iso).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
}
function fmtDate(iso: string): string {
  return new Date(iso).toLocaleDateString('ru-RU', { weekday: 'long', day: 'numeric', month: 'long' })
}
function kindLabel(kind: string | null): string {
  const map: Record<string, string> = {
    lecture: 'Лек', lab: 'Лаб', practice: 'Пр', seminar: 'Сем',
  }
  return kind ? (map[kind] ?? kind) : ''
}

function DayView({ schedule }: { schedule: DayScheduleOut }) {
  if (schedule.lessons.length === 0) {
    return <div className="empty-state">Пар нет — можно отдыхать</div>
  }
  return (
    <div className="day-view">
      {schedule.banner && (
        <div className="banner">
          <span className="banner-icon"><IconHome size={18} /></span>
          <div className="banner-lines">
            <span>{schedule.banner.text}</span>
            {schedule.banner.home_text && (
              <span className="banner-home">{schedule.banner.home_text}</span>
            )}
          </div>
        </div>
      )}
      <div className="lessons-list">
        {schedule.lessons.map((lesson, i) => {
          const nextActive = schedule.lessons.slice(i + 1).find((l) => !l.is_cancelled)
          const needsTransition =
            !lesson.is_cancelled &&
            nextActive &&
            lesson.building_code &&
            nextActive.building_code &&
            lesson.building_code !== nextActive.building_code
          const trans = needsTransition
            ? schedule.transitions.find(
                (t) => t.from_building === lesson.building_code && t.to_building === nextActive!.building_code
              )
            : null
          return (
            <div key={lesson.id ?? i}>
              <div className={`lesson-card ${lesson.is_cancelled ? 'cancelled' : ''}`}>
                <div className="lesson-time">
                  <span className="time-start">{fmt(lesson.starts_at)}</span>
                  <span className="time-sep">–</span>
                  <span className="time-end">{fmt(lesson.ends_at)}</span>
                </div>
                <div className="lesson-body">
                  <div className="lesson-subject">
                    {lesson.is_cancelled && <span className="badge badge-cancelled">Отменена</span>}
                    {lesson.subject}
                  </div>
                  <div className="lesson-meta">
                    {lesson.kind && (
                      <span className={`badge badge-kind kind-${lesson.kind}`}>
                        {kindLabel(lesson.kind)}
                      </span>
                    )}
                    {lesson.teacher && (
                      <span className="lesson-teacher">
                        <IconTeacher size={13} />
                        {lesson.teacher}
                      </span>
                    )}
                    {lesson.room && (
                      <span className="lesson-room">
                        <IconBuilding size={13} />
                        {lesson.building_code && `к.${lesson.building_code} `}{lesson.room}
                      </span>
                    )}
                  </div>
                </div>
              </div>
              {trans && (
                <div className="transition">
                  <span className="transition-walk">
                    <IconWalking size={14} />
                    {trans.minutes} мин до {trans.to_building} корпуса
                  </span>
                  <span className="transition-dist">{trans.distance_m} м</span>
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

function ToUniRouteCard({ date }: { date: string }) {
  const [route, setRoute] = useState<ToUniRouteOut | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    setRoute(null); setError(''); setLoading(true)
    getToUniRoute(date)
      .then(setRoute)
      .catch((e: unknown) => {
        const msg = e instanceof Error ? e.message : String(e)
        if (!msg.includes('400')) setError(msg)
      })
      .finally(() => setLoading(false))
  }, [date])

  if (loading) return <div className="home-route-card"><Spinner /></div>
  if (error || !route) return null
  const km = route.distance_m != null ? (route.distance_m / 1000).toFixed(1) : null

  return (
    <div className="home-route-card">
      <div className="home-route-header">
        <span className="home-route-icon"><IconGraduation size={22} /></span>
        <div>
          <div className="home-route-title">Дорога в вуз</div>
          <div className="home-route-meta">до {route.to_address}</div>
        </div>
        {route.travel_minutes != null && (
          <div className="home-route-time">
            <span className="home-route-min">~{route.travel_minutes} мин</span>
            {km && <span className="home-route-km">{km} км</span>}
          </div>
        )}
      </div>
      {route.leave_at && (
        <div className="home-route-meta" style={{ marginTop: 6 }}>
          Выходи в{' '}
          <strong>
            {new Date(route.leave_at).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })}
          </strong>
          {route.first_lesson_at && (
            <> — первая пара в{' '}
              <strong>
                {new Date(route.first_lesson_at).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })}
              </strong>
            </>
          )}
          {route.is_estimate && <span className="badge badge-kind" style={{ marginLeft: 6 }}>≈</span>}
        </div>
      )}
      <a href={route.maps_url} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm" style={{ marginTop: 10 }}>
        <IconMapRoute size={15} /> Открыть маршрут
      </a>
    </div>
  )
}

function HomeRouteCard({ date }: { date: string }) {
  const [route, setRoute] = useState<HomeRouteOut | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    setRoute(null); setError(''); setLoading(true)
    getHomeRoute(date)
      .then(setRoute)
      .catch((e: unknown) => {
        const msg = e instanceof Error ? e.message : String(e)
        if (!msg.includes('400')) setError(msg)
      })
      .finally(() => setLoading(false))
  }, [date])

  if (loading) return <div className="home-route-card"><Spinner /></div>
  if (error || !route) return null
  const km = route.distance_m != null ? (route.distance_m / 1000).toFixed(1) : null

  return (
    <div className="home-route-card">
      <div className="home-route-header">
        <span className="home-route-icon"><IconHome size={22} /></span>
        <div>
          <div className="home-route-title">Дорога домой</div>
          <div className="home-route-meta">от {route.from_address}</div>
        </div>
        {route.travel_minutes != null && (
          <div className="home-route-time">
            <span className="home-route-min">~{route.travel_minutes} мин</span>
            {km && <span className="home-route-km">{km} км</span>}
          </div>
        )}
      </div>
      <a href={route.maps_url} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm" style={{ marginTop: 10 }}>
        <IconMapRoute size={15} /> Открыть маршрут
      </a>
    </div>
  )
}

export default function SchedulePage() {
  const [view, setView] = useState<View>('day')
  const [date, setDate] = useState(today())
  const [dayData, setDayData] = useState<DayScheduleOut | null>(null)
  const [weekData, setWeekData] = useState<WeekScheduleOut | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [refreshing, setRefreshing] = useState(false)

  const loadDay = useCallback(async (d: string) => {
    setLoading(true); setError('')
    try { setDayData(await getScheduleDay(d)) }
    catch (e: unknown) { setError(e instanceof Error ? e.message : 'Ошибка загрузки') }
    finally { setLoading(false) }
  }, [])

  const loadWeek = useCallback(async (d: string) => {
    setLoading(true); setError('')
    try {
      const dt = new Date(d)
      dt.setDate(dt.getDate() - dt.getDay() + 1)
      setWeekData(await getScheduleWeek(dt.toISOString().slice(0, 10)))
    }
    catch (e: unknown) { setError(e instanceof Error ? e.message : 'Ошибка загрузки') }
    finally { setLoading(false) }
  }, [])

  useEffect(() => {
    if (view === 'day') loadDay(date)
    else loadWeek(date)
  }, [view, date, loadDay, loadWeek])

  async function handleRefresh() {
    setRefreshing(true)
    try {
      await refreshSchedule()
      if (view === 'day') loadDay(date)
      else loadWeek(date)
    } finally { setRefreshing(false) }
  }

  return (
    <div className="page">
      <div className="page-header">
        <h2 className="page-title">Расписание</h2>
        <div className="page-actions">
          <div className="segmented">
            <button className={view === 'day' ? 'active' : ''} onClick={() => setView('day')}>День</button>
            <button className={view === 'week' ? 'active' : ''} onClick={() => setView('week')}>Неделя</button>
          </div>
          <input type="date" className="date-input" value={date} onChange={(e) => setDate(e.target.value)} />
          <button className="btn btn-ghost" onClick={() => setDate(today())}>Сегодня</button>
          <button className="btn btn-ghost btn-icon" onClick={handleRefresh} disabled={refreshing} aria-label="Обновить">
            <IconRefresh size={16} className={refreshing ? 'spinning' : ''} />
          </button>
        </div>
      </div>

      {loading && <Spinner />}
      {error && <div className="alert alert-error">{error}</div>}

      {!loading && !error && view === 'day' && dayData && (
        <>
          <p className="date-label">
            <IconClock size={13} />
            {fmtDate(date)}
          </p>
          <ToUniRouteCard date={date} />
          <DayView schedule={dayData} />
          <HomeRouteCard date={date} />
        </>
      )}

      {!loading && !error && view === 'week' && weekData && (
        <div className="week-view">
          {weekData.days.filter((day) => day.lessons.length > 0).map((day) => (
            <div key={day.date} className="week-day">
              <h3 className="week-day-title">{fmtDate(day.date)}</h3>
              <DayView schedule={day} />
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
