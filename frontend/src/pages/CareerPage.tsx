import { useState, useEffect, useCallback } from 'react'
import { getCareerFeed, getMyEvents, setParticipation, refreshCareer } from '../api'
import type { EventOut } from '../api/types'
import Spinner from '../components/Spinner'
import { IconMapPin, IconCalendar, IconTicket, IconTrophy, IconFire, IconLaptop, IconRefresh, IconInbox } from '../components/AppIcons'

const SOURCE_LABEL: Record<string, string> = {
  timepad:       'Timepad',
  kudago:        'KudaGo',
  researchinspb: 'РИС',
}

function fmt(iso: string | null): string {
  if (!iso) return '—'
  return new Date(iso).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short', year: 'numeric' })
}

const STATUS_META: Record<string, { label: string; color: string }> = {
  going:    { label: 'Пойду',     color: 'var(--brand-600)' },
  attended: { label: 'Был',       color: 'var(--success)' },
  planning: { label: 'В планах',  color: 'var(--warning)' },
  skipped:  { label: 'Пропустил', color: 'var(--text-muted)' },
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
          {event.is_it_event && (
            <span className="badge badge-it">
              <IconLaptop size={11} /> IT
            </span>
          )}
          {event.is_online && <span className="badge badge-online">Онлайн</span>}
          {event.has_prize && (
            <span className="badge badge-prize">
              <IconTrophy size={11} /> Призы
            </span>
          )}
          {event.deadline_burning && (
            <span className="badge badge-burning">
              <IconFire size={11} /> Срочно
            </span>
          )}
          {statusMeta && (
            <span className="badge" style={{ background: statusMeta.color + '22', color: statusMeta.color }}>
              {statusMeta.label}
            </span>
          )}
        </div>
        <h3 className="event-title">{event.title}</h3>
        <div className="event-meta">
          {event.location && (
            <span><IconMapPin size={13} /> {event.location}</span>
          )}
          {event.starts_at && (
            <span><IconCalendar size={13} /> {fmt(event.starts_at)}</span>
          )}
          {event.price && (
            <span className={`event-price ${event.price === 'Бесплатно' ? 'event-price-free' : ''}`}>
              <IconTicket size={13} /> {event.price}
            </span>
          )}
          {sourceLabel && <span className="event-source">{sourceLabel}</span>}
        </div>
      </div>

      {expanded && (
        <div className="event-body">
          {event.registration_deadline && (
            <p className="event-deadline">
              Регистрация до: <strong>{fmt(event.registration_deadline)}</strong>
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
              Открыть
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

const STATUS_ORDER: Array<keyof typeof STATUS_META> = ['going', 'planning', 'attended', 'skipped']

function MyEventsTab({ onStatusChange }: { onStatusChange: (id: number, status: string) => void }) {
  const [events, setEvents] = useState<EventOut[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true); setError('')
    getMyEvents()
      .then((feed) => setEvents(feed.items))
      .catch((e: unknown) => setError(e instanceof Error ? e.message : String(e)))
      .finally(() => setLoading(false))
  }, [])

  function handleChange(id: number, status: string) {
    setEvents((prev) => prev.map((e) => (e.id === id ? { ...e, user_status: status } : e)))
    onStatusChange(id, status)
  }

  if (loading) return <Spinner />
  if (error) return <div className="alert alert-error"><strong>Ошибка:</strong> {error}</div>

  if (events.length === 0) {
    return (
      <div className="empty-state">
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 12, opacity: 0.4 }}>
          <IconInbox size={48} />
        </div>
        <p>Нет отмеченных мероприятий</p>
        <p className="empty-hint">Отметьте статус в ленте — событие появится здесь</p>
      </div>
    )
  }

  const grouped = STATUS_ORDER.reduce<Record<string, EventOut[]>>((acc, s) => {
    acc[s] = events.filter((e) => e.user_status === s)
    return acc
  }, {} as Record<string, EventOut[]>)

  return (
    <div className="events-list">
      {STATUS_ORDER.map((s) =>
        grouped[s].length === 0 ? null : (
          <div key={s}>
            <div className="events-group-header" style={{ color: STATUS_META[s].color }}>
              {STATUS_META[s].label} · {grouped[s].length}
            </div>
            {grouped[s].map((event, i) => (
              <EventCard key={event.id ?? event.external_id ?? i} event={event} onStatusChange={handleChange} />
            ))}
          </div>
        )
      )}
    </div>
  )
}

export default function CareerPage() {
  const [tab, setTab] = useState<'feed' | 'my'>('feed')
  const [events, setEvents] = useState<EventOut[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [onlyUpcoming, setOnlyUpcoming] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [debugInfo, setDebugInfo] = useState('')

  const load = useCallback(async () => {
    setLoading(true); setError(''); setDebugInfo('')
    try {
      const feed = await getCareerFeed(onlyUpcoming)
      setEvents(feed.items)
      setDebugInfo(`Загружено: ${feed.items.length} из ${feed.total}`)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setLoading(false)
    }
  }, [onlyUpcoming])

  useEffect(() => { if (tab === 'feed') load() }, [load, tab])

  async function handleRefresh() {
    setRefreshing(true); setDebugInfo('')
    try {
      await refreshCareer()
      setDebugInfo('Синхронизация завершена')
      await load()
    } catch (e: unknown) {
      setError(`Ошибка синхронизации: ${e instanceof Error ? e.message : String(e)}`)
    } finally {
      setRefreshing(false)
    }
  }

  function handleStatusChange(id: number, status: string) {
    setEvents((prev) => prev.map((e) => (e.id === id ? { ...e, user_status: status } : e)))
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2 className="page-title">Мероприятия</h2>
          <p className="page-subtitle">{tab === 'feed' ? `${events.length} найдено` : 'Мои мероприятия'}</p>
        </div>
        <div className="page-actions">
          {tab === 'feed' && (
            <>
              <label className="toggle">
                <input type="checkbox" checked={onlyUpcoming} onChange={(e) => setOnlyUpcoming(e.target.checked)} />
                <span>Предстоящие</span>
              </label>
              <button className="btn btn-ghost" onClick={handleRefresh} disabled={refreshing}>
                <IconRefresh size={15} className={refreshing ? 'spinning' : ''} />
                {refreshing ? 'Загрузка...' : 'Обновить'}
              </button>
            </>
          )}
        </div>
      </div>

      <div className="tab-bar">
        <button className={`tab-btn ${tab === 'feed' ? 'active' : ''}`} onClick={() => setTab('feed')}>
          Лента
        </button>
        <button className={`tab-btn ${tab === 'my' ? 'active' : ''}`} onClick={() => setTab('my')}>
          Мои
        </button>
      </div>

      {tab === 'my' ? (
        <MyEventsTab onStatusChange={handleStatusChange} />
      ) : (
        <>
          {debugInfo && <div className="debug-info">{debugInfo}</div>}
          {loading && <Spinner />}
          {error && <div className="alert alert-error"><strong>Ошибка:</strong> {error}</div>}

          {!loading && !error && events.length === 0 && (
            <div className="empty-state">
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 12, opacity: 0.4 }}>
                <IconInbox size={48} />
              </div>
              <p>Событий не найдено</p>
              <p className="empty-hint">Нажмите «Обновить» для загрузки мероприятий</p>
              <button className="btn btn-primary" style={{ marginTop: 12 }} onClick={handleRefresh} disabled={refreshing}>
                Загрузить
              </button>
            </div>
          )}

          <div className="events-list">
            {events.map((event, i) => (
              <EventCard key={event.id ?? event.external_id ?? i} event={event} onStatusChange={handleStatusChange} />
            ))}
          </div>
        </>
      )}
    </div>
  )
}
