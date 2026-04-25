import { useState, useEffect, FormEvent } from 'react'
import { getMe, updateMe } from '../api'
import type { UserProfile } from '../api/types'
import Spinner from '../components/Spinner'

export default function ProfilePage() {
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const [form, setForm] = useState({
    full_name: '',
    etu_group: '',
    home_address: '',
    leave_buffer_minutes: 10,
  })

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
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setSaving(true)
    setError('')
    setSuccess('')
    try {
      const updated = await updateMe({
        full_name: form.full_name || undefined,
        etu_group: form.etu_group || undefined,
        home_address: form.home_address || undefined,
        leave_buffer_minutes: form.leave_buffer_minutes,
      })
      setProfile(updated)
      setSuccess('Профиль обновлён ✓')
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
        <div className="profile-email">{profile.email}</div>
      )}
      {profile?.speciality && (
        <div className="profile-speciality">🎓 {profile.speciality}</div>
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
        </div>
        <div className="field">
          <label>
            Запас времени перед выходом
            <span className="field-hint">{form.leave_buffer_minutes} мин</span>
          </label>
          <input
            type="range"
            min={0}
            max={60}
            step={5}
            value={form.leave_buffer_minutes}
            onChange={(e) =>
              setForm((f) => ({ ...f, leave_buffer_minutes: Number(e.target.value) }))
            }
          />
        </div>

        {error && <div className="alert alert-error">{error}</div>}
        {success && <div className="alert alert-success">{success}</div>}

        <button type="submit" className="btn btn-primary" disabled={saving}>
          {saving ? 'Сохраняем...' : 'Сохранить'}
        </button>
      </form>
    </div>
  )
}
