import { useState, useEffect, FormEvent } from 'react'
import { getMe, updateMe, getHomeRoute } from '../api'
import type { HomeRouteOut, UserProfile } from '../api/types'
import Spinner from '../components/Spinner'
import { IconHome, IconMapRoute, IconGraduation, IconGroup } from '../components/AppIcons'

const DORMS = [
  { label: 'Общ. №1/2/3 — 1-й Муринский пр., 1',   address: '1-й Муринский проспект, 1, Санкт-Петербург' },
  { label: 'Общ. №4 — Студенческая ул., 3',          address: 'Студенческая улица, 3, Санкт-Петербург' },
  { label: 'Общ. №6 — наб. Карповки, 34',            address: 'набережная реки Карповки, 34, Санкт-Петербург' },
  { label: 'Общ. №7 — пр. Испытателей, 10',          address: 'проспект Испытателей, 10, Санкт-Петербург' },
  { label: 'Общ. №8 — Торжковская ул., 15',          address: 'Торжковская улица, 15, Санкт-Петербург' },
  { label: 'МСГ — Новоизмайловский пр., 16',         address: 'Новоизмайловский проспект, 16, Санкт-Петербург' },
  { label: 'Общ. АТТ — Кузнецовская ул., 9к3',       address: 'Кузнецовская улица, 9 корпус 3, Санкт-Петербург' },
]

export default function ProfilePage() {
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [homeRoute, setHomeRoute] = useState<HomeRouteOut | null>(null)
  const [homeRouteError, setHomeRouteError] = useState('')

  const [form, setForm] = useState({
    full_name: '',
    etu_group: '',
    home_address: '',
    leave_buffer_minutes: 10,
  })

  function extractApiError(e: unknown): string {
    const msg = e instanceof Error ? e.message : 'Ошибка загрузки маршрута'
    return msg.replace(/^\[\d+\]\s*/, '')
  }

  useEffect(() => {
    getMe()
      .then((p) => {
        setProfile(p)
        setForm({
          full_name: p.full_name ?? '',
          etu_group: p.etu_group ?? '',
          home_address: p.home_address ?? '',
          leave_buffer_minutes: p.leave_buffer_minutes,
        })
        if (p.home_address) {
          getHomeRoute()
            .then((r) => { setHomeRoute(r); setHomeRouteError('') })
            .catch((e) => { setHomeRoute(null); setHomeRouteError(extractApiError(e)) })
        }
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setSaving(true); setError(''); setSuccess('')
    try {
      const updated = await updateMe({
        full_name: form.full_name || undefined,
        etu_group: form.etu_group || undefined,
        home_address: form.home_address || undefined,
        leave_buffer_minutes: form.leave_buffer_minutes,
      })
      setProfile(updated)
      setSuccess('Профиль обновлён')
      setHomeRoute(null); setHomeRouteError('')
      if (form.home_address) {
        getHomeRoute()
          .then((r) => { setHomeRoute(r); setHomeRouteError('') })
          .catch((e) => { setHomeRoute(null); setHomeRouteError(extractApiError(e)) })
      }
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Ошибка сохранения')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <div className="page"><Spinner /></div>

  return (
    <div className="page">
      <div className="page-header">
        <h2 className="page-title">Профиль</h2>
      </div>

      {profile && (
        <div className="profile-hero">
          <div className="profile-avatar" aria-hidden>
            {(profile.full_name?.trim()?.[0] ?? profile.email[0] ?? '?').toUpperCase()}
          </div>
          <div>
            <div className="profile-email">{profile.full_name || profile.email}</div>
            {profile.full_name && (
              <div className="profile-speciality">{profile.email}</div>
            )}
            {profile.speciality && (
              <div className="profile-speciality">
                <IconGraduation size={14} /> {profile.speciality}
              </div>
            )}
            {profile.etu_group && (
              <div className="profile-speciality">
                <IconGroup size={14} /> Группа {profile.etu_group}
              </div>
            )}
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit} className="profile-form card">
        <h3 className="form-section-title">Основные данные</h3>

        <div className="field">
          <label>Имя</label>
          <input
            type="text"
            value={form.full_name}
            onChange={(e) => setForm((f) => ({ ...f, full_name: e.target.value }))}
            placeholder="Иван Иванов"
          />
        </div>
        <div className="field">
          <label>
            Группа ЛЭТИ
            <span className="field-hint">от этого зависит расписание</span>
          </label>
          <input
            type="text"
            value={form.etu_group}
            onChange={(e) => setForm((f) => ({ ...f, etu_group: e.target.value }))}
            placeholder="3372"
          />
        </div>

        <h3 className="form-section-title">Дорога домой</h3>

        <div className="field">
          <label>Домашний адрес</label>
          <input
            type="text"
            value={form.home_address}
            onChange={(e) => setForm((f) => ({ ...f, home_address: e.target.value }))}
            placeholder="ул. Ленина, 1, Санкт-Петербург"
          />
          <div className="dorm-select-row">
            <span className="dorm-select-hint">Живёте в общежитии?</span>
            <select
              className="dorm-select"
              value={DORMS.find((d) => d.address === form.home_address)?.address ?? ''}
              onChange={(e) => setForm((f) => ({ ...f, home_address: e.target.value }))}
            >
              <option value="">— выбрать общежитие —</option>
              {DORMS.map((d) => (
                <option key={d.address} value={d.address}>{d.label}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="field">
          <label>
            Запас времени перед выходом
            <span className="field-hint">{form.leave_buffer_minutes} мин</span>
          </label>
          <input
            type="range" min={0} max={60} step={5}
            value={form.leave_buffer_minutes}
            onChange={(e) => setForm((f) => ({ ...f, leave_buffer_minutes: Number(e.target.value) }))}
          />
        </div>

        {error && <div className="alert alert-error">{error}</div>}
        {success && <div className="alert alert-success">{success}</div>}

        <button type="submit" className="btn btn-primary" disabled={saving}>
          {saving ? 'Сохраняем...' : 'Сохранить'}
        </button>
      </form>

      {homeRouteError && (
        <div className="alert alert-error" style={{ marginTop: 16 }}>{homeRouteError}</div>
      )}

      {homeRoute && (
        <div className="home-route-card" style={{ marginTop: 16 }}>
          <div className="home-route-header">
            <span className="home-route-icon"><IconHome size={22} /></span>
            <div>
              <div className="home-route-title">Дорога домой от ЛЭТИ</div>
              <div className="home-route-meta">{homeRoute.from_address}</div>
            </div>
            {homeRoute.travel_minutes != null && (
              <div className="home-route-time">
                <span className="home-route-min">~{homeRoute.travel_minutes} мин</span>
                {homeRoute.distance_m && (
                  <span className="home-route-km">{(homeRoute.distance_m / 1000).toFixed(1)} км</span>
                )}
              </div>
            )}
          </div>
          <a href={homeRoute.maps_url} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm" style={{ marginTop: 10 }}>
            <IconMapRoute size={15} /> Открыть маршрут
          </a>
        </div>
      )}
    </div>
  )
}
