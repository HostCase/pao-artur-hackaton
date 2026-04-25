import { useState, useEffect, useCallback } from 'react'
import { getCareerFeed, setParticipation, refreshCareer } from '../api'
import type { EventOut } from '../api/types'
import Spinner from '../components/Spinner'

const SOURCE_LABEL: Record<string, string> = {
  timepad:       'Timepad',
  kudago:        'KudaGo',
  researchinspb: 'РИС',
}

function fmt(iso: string | null): string {
  if (!iso) return '—'
  return new Date(iso).toLocaleDateString('ru-RU', {
    day: 'numeric', month: 'short', year: 'numeric',
  })
}

const STATUS_META: Record<string, { label: string; color: string }> = {
  going:    { label: 'Пойду',     color: 'var(--blue)' },
  attended: { label: 'Был',       color: 'var(--green)' },
  planning: { label: 'В планах',  color: 'var(--amber)' },
  skipped:  { label: 'Пропустил', color: 'var(--muted)' },
}

function EventCard({ event, onStatusChange }: {
  event: EventOut
  onStatusChange: (id: number, status: string) => void
}) {
  const [expanded, setExpanded] = useState(false)
  const [saving, setSaving] = useState(false)
  const statusMeta = event.user_status ? STATUS_META[event.user_status] : null
  const sourceLabel = event.source ? (SOURCE_LABEL[event.source] ?? event.source) : null

  async function handleStatus(status: string) {
    if (!event.id) return
    setSaving(true)
    try {
      await setParticipation(event.id, { status: status as 'going' | 'attended' | 'skipped' | 'planning' })
      onStatusChange(event.id, status)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className={`event-card ${event.deadline_burning ? 'burning' : ''}`}>
      <div className="event-header" onClick={() => setExpanded((v) => !v)}>
        <div className="event-badges">
          {event.is_it_event && <span className="badge badge-it">💻 IT</span>}
          {event.is_online && <span className="badge badge-online">Онлайн</span>}
          {event.has_prize && <span className="badge badge-prize">🏆 Призы</span>}
          {event.deadline_burning && <span className="badge badge-burning">🔥 Срочно</span>}
          {statusMeta && (
            <span className="badge" style={{ background: statusMeta.color + '22', color: statusMeta.color }}>
              {statusMeta.label}
            </span>
          )}
        </div>
        <h3 className="event-title">{event.title}</h3>
        <div className="event-meta">
          {event.location && <span>📍 {event.location}</span>}
          {event.starts_at && <span>📅 {fmt(event.starts_at)}</span>}
          {event.price && (
            <span className={`event-price ${event.price === 'Бесплатно' ? 'event-price-free' : ''}`}>
              🎟 {event.price}
            </span>
          )}
          {sourceLabel && <span className="event-source">{sourceLabel}</span>}
        </div>
      </div>

      {expanded && (
        <div className="event-body">
          {event.registration_deadline && (
            <p className="event-deadline">
              ⏰ Регистрация до: <strong>{fmt(event.registration_deadline)}</strong>
            </p>
          )}
          {event.description && (
            <p className="event-desc">
              {event.description.slice(0, 500)}
              {event.description.length > 500 ? '...' : ''}
            </p>
          )}
          {event.tags && (
            <div className="event-tags">
              {event.tags.split(',').map((t) => (
                <span key={t} className="tag">{t.trim()}</span>
              ))}
            </div>
          )}
          {event.url && (
            <a href={event.url} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm">
              Открыть →
            </a>
          )}
          {event.id && (
            <div className="event-actions">
              <span className="event-actions-label">Статус:</span>
              {(['going', 'planning', 'attended', 'skipped'] as const).map((s) => (
                <button
                  key={s}
                  className={`btn btn-sm ${event.user_status === s ? 'btn-primary' : 'btn-ghost'}`}
                  onClick={() => handleStatus(s)}
                  disabled={saving}
                >
                  {STATUS_META[s].label}
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function CareerPage() {
  const [events, setEvents] = useState<EventOut[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [onlyUpcoming, setOnlyUpcoming] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [debugInfo, setDebugInfo] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    setDebugInfo('')
    try {
      const feed = await getCareerFeed(onlyUpcoming)
      setEvents(feed.items)
      setDebugInfo(`Загружено: ${feed.items.length} из ${feed.total}`)
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e)
      setError(msg)
      console.error('[CareerPage] load error:', e)
    } finally {
      setLoading(false)
    }
  }, [onlyUpcoming])

  useEffect(() => { load() }, [load])

  async function handleRefresh() {
    setRefreshing(true)
    setDebugInfo('')
    try {
      await refreshCareer()
      setDebugInfo('Синхронизация завершена')
      await load()
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e)
      setError(`Ошибка синхронизации: ${msg}`)
      console.error('[CareerPage] refresh error:', e)
    } finally {
      setRefreshing(false)
    }
  }

  function handleStatusChange(id: number, status: string) {
    setEvents((prev) =>
      prev.map((e) => (e.id === id ? { ...e, user_status: status } : e))
    )
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2 className="page-title">Мероприятия</h2>
          <p className="page-subtitle">{events.length} найдено</p>
        </div>
        <div className="page-actions">
          <label className="toggle">
            <input
              type="checkbox"
              checked={onlyUpcoming}
              onChange={(e) => setOnlyUpcoming(e.target.checked)}
            />
            <span>Только предстоящие</span>
          </label>
          <button className="btn btn-ghost" onClick={handleRefresh} disabled={refreshing}>
            {refreshing ? '⏳ Загрузка...' : '🔄 Обновить'}
          </button>
        </div>
      </div>

      {debugInfo && <div className="debug-info">{debugInfo}</div>}
      {loading && <Spinner />}
      {error && (
        <div className="alert alert-error">
          <strong>Ошибка:</strong> {error}
        </div>
      )}

      {!loading && !error && events.length === 0 && (
        <div className="empty-state">
          <div style={{ fontSize: 48 }}>📭</div>
          <p>Событий не найдено</p>
          <p className="empty-hint">Нажмите «Обновить» для загрузки мероприятий</p>
          <button className="btn btn-primary" onClick={handleRefresh} disabled={refreshing}>
            {refreshing ? '⏳' : 'Загрузить'}
          </button>
        </div>
      )}

      <div className="events-list">
        {events.map((event, i) => (
          <EventCard key={event.id ?? event.external_id ?? i} event={event} onStatusChange={handleStatusChange} />
        ))}
      </div>
    </div>
  )
}
