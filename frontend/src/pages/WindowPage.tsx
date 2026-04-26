import { useState, useEffect, useCallback } from 'react'
import { getWindowDay } from '../api'
import type { ScheduleWindow, WindowCandidate } from '../api/types'
import Spinner from '../components/Spinner'
import { mapsUrl } from '../utils/maps'
import {
  IconBook, IconCoffee, IconStar,
  IconMapPin, IconOpenHours, IconMapRoute,
  IconChevronUp, IconChevronDown, IconSleepy,
} from '../components/AppIcons'

function today(): string {
  return new Date().toISOString().slice(0, 10)
}
function fmt(iso: string): string {
  return new Date(iso).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
}
function fmtDate(iso: string): string {
  return new Date(iso).toLocaleDateString('ru-RU', { weekday: 'long', day: 'numeric', month: 'long' })
}

type TypeMeta = { Icon: React.FC<{ size?: number }>; label: string; color: string }

const TYPE_META: Record<WindowCandidate['type'], TypeMeta> = {
  library:      { Icon: IconBook,   label: 'Библиотека', color: 'var(--brand-600)' },
  wifi_spot:    { Icon: IconCoffee, label: 'Wi-Fi кафе',  color: 'var(--gold-600)' },
  kudago_event: { Icon: IconStar,   label: 'Событие',     color: 'var(--purple)' },
}

function CandidateCard({ c }: { c: WindowCandidate }) {
  const meta = TYPE_META[c.type]
  const url = mapsUrl(c.coords.lat, c.coords.lon, c.address, c.title)

  return (
    <div className="candidate-card">
      <div className="candidate-icon" style={{ background: meta.color + '18', color: meta.color }}>
        <meta.Icon size={22} />
      </div>
      <div className="candidate-body">
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 3 }}>
          <span className="candidate-title" style={{ margin: 0 }}>{c.title}</span>
          {url && (
            <a href={url} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm" style={{ padding: '2px 8px', fontSize: 12 }}>
              <IconMapRoute size={13} />
            </a>
          )}
        </div>
        {c.address && (
          <div className="candidate-address">
            <IconMapPin size={12} /> {c.address}
          </div>
        )}
        {c.starts_at && (
          <div className="candidate-address">
            <IconOpenHours size={12} /> Начало в {fmt(c.starts_at)}
          </div>
        )}
        {c.open_until && (
          <div className="candidate-address">
            <IconOpenHours size={12} /> Работает до {c.open_until}
          </div>
        )}
      </div>
      <div className="candidate-stats">
        <div className="stat-box">
          <span className="stat-val">{c.useful_min}</span>
          <span className="stat-key">мин там</span>
        </div>
        <div className="stat-sep" />
        <div className="stat-box">
          <span className="stat-val">{c.travel_min_to}</span>
          <span className="stat-key">туда</span>
        </div>
        <div className="stat-box">
          <span className="stat-val">{c.travel_min_back}</span>
          <span className="stat-key">обратно</span>
        </div>
      </div>
    </div>
  )
}

function WindowCard({ w }: { w: ScheduleWindow }) {
  const [open, setOpen] = useState(true)
  const hours = Math.floor(w.duration_min / 60)
  const mins = w.duration_min % 60

  return (
    <div className="window-card">
      <div className="window-header" onClick={() => setOpen((v) => !v)}>
        <div className="window-time">
          <span className="window-badge">
            <svg width={18} height={18} viewBox="0 0 24 24" fill="none"
              stroke="currentColor" strokeWidth={1.75} strokeLinecap="round" strokeLinejoin="round">
              <circle cx="12" cy="12" r="9" />
              <path d="M12 7v5l3 3" />
            </svg>
          </span>
          <strong>{fmt(w.starts_at)} — {fmt(w.ends_at)}</strong>
          <span className="window-dur">
            {hours > 0 ? `${hours} ч ` : ''}{mins > 0 ? `${mins} мин` : ''}
          </span>
        </div>
        <div className="window-buildings">
          {w.from_building && <span className="building-chip">{w.from_building.name}</span>}
          {w.from_building && w.to_building && <span>→</span>}
          {w.to_building && <span className="building-chip">{w.to_building.name}</span>}
        </div>
        <button className="collapse-btn" aria-label={open ? 'Свернуть' : 'Развернуть'}>
          {open ? <IconChevronUp size={14} /> : <IconChevronDown size={14} />}
        </button>
      </div>

      {open && (
        <div className="window-candidates">
          {w.candidates.length === 0 ? (
            <div className="empty-state small">Подходящих мест не найдено</div>
          ) : (
            w.candidates.map((c, i) => <CandidateCard key={i} c={c} />)
          )}
        </div>
      )}
    </div>
  )
}

export default function WindowPage() {
  const [date, setDate] = useState(today())
  const [windows, setWindows] = useState<ScheduleWindow[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const load = useCallback(async (d: string) => {
    setLoading(true); setError('')
    try { setWindows((await getWindowDay(d)).windows) }
    catch (e: unknown) { setError(e instanceof Error ? e.message : 'Ошибка загрузки') }
    finally { setLoading(false) }
  }, [])

  useEffect(() => { load(date) }, [date, load])

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2 className="page-title">Окна в расписании</h2>
          <p className="page-subtitle">Куда сходить в перерыв &gt; 2 часов</p>
        </div>
        <div className="page-actions">
          <input type="date" className="date-input" value={date} onChange={(e) => setDate(e.target.value)} />
          <button className="btn btn-ghost" onClick={() => setDate(today())}>Сегодня</button>
        </div>
      </div>

      <p className="date-label">{fmtDate(date)}</p>

      {loading && <Spinner text="Ищем окна и считаем маршруты..." />}
      {error && <div className="alert alert-error">{error}</div>}

      {!loading && !error && windows.length === 0 && (
        <div className="empty-state">
          <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 12, opacity: 0.4 }}>
            <IconSleepy size={48} />
          </div>
          <p>Окон больше 2 часов нет</p>
          <p className="empty-hint">Пары идут плотно — или занятий нет совсем</p>
        </div>
      )}

      {!loading && !error && windows.map((w, i) => <WindowCard key={i} w={w} />)}
    </div>
  )
}
