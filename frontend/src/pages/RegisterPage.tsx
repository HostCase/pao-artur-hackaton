import { useState, FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { register } from '../api'
import LetiLogo from '../components/LetiLogo'
import LetiEmblem from '../components/LetiEmblem'
import { IconBolt, IconShield, IconGift, IconRocket } from '../components/AppIcons'

const FEATURES = [
  {
    icon: <IconBolt size={20} />,
    title: 'Быстрый старт',
    desc: 'Только email и группа',
  },
  {
    icon: <IconShield size={20} />,
    title: 'Безопасно',
    desc: 'Пароли не уходят наружу',
  },
  {
    icon: <IconGift size={20} />,
    title: 'Бесплатно',
    desc: 'Для всех студентов ЛЭТИ',
  },
  {
    icon: <IconRocket size={20} />,
    title: 'Один клик',
    desc: 'Маршруты домой и в вуз',
  },
]

export default function RegisterPage() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    email: '',
    password: '',
    full_name: '',
    etu_group: '',
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  function set(key: keyof typeof form) {
    return (e: React.ChangeEvent<HTMLInputElement>) =>
      setForm((f) => ({ ...f, [key]: e.target.value }))
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')
    if (form.password.length < 6) {
      setError('Пароль должен быть не короче 6 символов')
      return
    }
    setLoading(true)
    try {
      await register(form.email, form.password, form.full_name, form.etu_group)
      navigate('/schedule')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Ошибка регистрации')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <aside className="auth-aside">
        <div className="auth-brand">
          <LetiLogo width={180} color="rgba(255,255,255,0.92)" />
        </div>

        <div className="auth-hero">
          <h2>Присоединяйся к <em>сообществу</em>.<br />Учись с комфортом.</h2>
          <p>
            Создай аккаунт за минуту: введи группу — и мы сами подтянем
            расписание, посчитаем окна и подскажем, где провести перерыв.
          </p>

          <div className="auth-features">
            {FEATURES.map(({ icon, title, desc }) => (
              <div className="auth-feature" key={title}>
                <div className="ico">{icon}</div>
                <b>{title}</b>
                <span>{desc}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="auth-foot">© СПбГЭТУ «ЛЭТИ» · студенческий проект</div>
      </aside>

      <section className="auth-main">
        <div className="auth-card">
          <div className="auth-logo">
            <LetiEmblem size={32} color="#ffffff" />
          </div>
          <h1 className="auth-title">Создай аккаунт</h1>
          <p className="auth-subtitle">Для студентов СПбГЭТУ «ЛЭТИ»</p>

          <form onSubmit={handleSubmit} className="auth-form">
            <div className="field">
              <label htmlFor="email">Email</label>
              <input
                id="email"
                type="email"
                value={form.email}
                onChange={set('email')}
                placeholder="you@etu.ru"
                required
                autoFocus
              />
            </div>
            <div className="field">
              <label htmlFor="password">Пароль</label>
              <input
                id="password"
                type="password"
                value={form.password}
                onChange={set('password')}
                placeholder="Минимум 6 символов"
                required
              />
            </div>
            <div className="field">
              <label htmlFor="full_name">
                Имя <span className="field-hint">необязательно</span>
              </label>
              <input
                id="full_name"
                type="text"
                value={form.full_name}
                onChange={set('full_name')}
                placeholder="Иван Иванов"
              />
            </div>
            <div className="field">
              <label htmlFor="etu_group">
                Группа ЛЭТИ <span className="field-hint">например: 3372</span>
              </label>
              <input
                id="etu_group"
                type="text"
                value={form.etu_group}
                onChange={set('etu_group')}
                placeholder="3372"
              />
            </div>

            {error && <div className="alert alert-error">{error}</div>}

            <button type="submit" className="btn btn-primary btn-full" disabled={loading}>
              {loading ? 'Создаём аккаунт...' : 'Зарегистрироваться'}
            </button>
          </form>

          <p className="auth-footer">
            Уже есть аккаунт?{' '}
            <Link to="/login">Войти</Link>
          </p>
        </div>
      </section>
    </div>
  )
}
