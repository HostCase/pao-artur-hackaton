import { useState, FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { login } from '../api'
import LetiLogo from '../components/LetiLogo'
import LetiEmblem from '../components/LetiEmblem'
import { IconCalendar, IconClock, IconTicket, IconMapPin } from '../components/AppIcons'

const FEATURES = [
  {
    icon: <IconCalendar size={20} />,
    title: 'Расписание',
    desc: 'Свежие данные с серверов ЛЭТИ',
  },
  {
    icon: <IconClock size={20} />,
    title: 'Окна',
    desc: 'Куда сходить за 2+ часа',
  },
  {
    icon: <IconTicket size={20} />,
    title: 'Карьера',
    desc: 'IT-события и стажировки',
  },
  {
    icon: <IconMapPin size={20} />,
    title: 'Места',
    desc: 'Кафе и коворкинги рядом',
  },
]

export default function LoginPage() {
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(email, password)
      navigate('/schedule')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Ошибка входа')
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
          <h2>Учёба <em>без хаоса</em>.<br />Расписание под рукой.</h2>
          <p>
            Расписание, окна между парами, мероприятия и места рядом —
            всё, что нужно студенту СПбГЭТУ «ЛЭТИ», в одном уютном интерфейсе.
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
          <h1 className="auth-title">С возвращением!</h1>
          <p className="auth-subtitle">Войди, чтобы открыть своё расписание</p>

          <form onSubmit={handleSubmit} className="auth-form">
            <div className="field">
              <label htmlFor="email">Email</label>
              <input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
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
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••"
                required
              />
            </div>

            {error && <div className="alert alert-error">{error}</div>}

            <button type="submit" className="btn btn-primary btn-full" disabled={loading}>
              {loading ? 'Входим...' : 'Войти'}
            </button>
          </form>

          <p className="auth-footer">
            Нет аккаунта?{' '}
            <Link to="/register">Зарегистрироваться</Link>
          </p>
        </div>
      </section>
    </div>
  )
}
