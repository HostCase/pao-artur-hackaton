import { NavLink, useNavigate } from 'react-router-dom'
import { clearToken } from '../api/client'

const NAV = [
  { to: '/schedule', icon: '📅', label: 'Расписание' },
  { to: '/window',   icon: '⏳', label: 'Окна' },
  { to: '/career',   icon: '🎯', label: 'Мероприятия' },
  { to: '/places',   icon: '📍', label: 'Места' },
  { to: '/profile',  icon: '👤', label: 'Профиль' },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate()

  function handleLogout() {
    clearToken()
    navigate('/login')
  }

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <div className="logo-mark" aria-hidden>Э</div>
          <div className="logo-text">
            <span className="logo-title">ЛЭТИ</span>
            <span className="logo-sub">Помощник</span>
          </div>
        </div>

        <nav className="sidebar-nav">
          <div className="sidebar-section-title">Навигация</div>
          {NAV.map(({ to, icon, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) => 'nav-item' + (isActive ? ' active' : '')}
            >
              <span className="nav-icon">{icon}</span>
              <span className="nav-label">{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="brand-tag">
          <b>СПбГЭТУ «ЛЭТИ»</b><br />
          твоё расписание, окна и места — в одном месте.
        </div>

        <div className="sidebar-foot">
          <button className="nav-item logout-btn" onClick={handleLogout}>
            <span className="nav-icon">🚪</span>
            <span className="nav-label">Выйти</span>
          </button>
        </div>
      </aside>

      <main className="main-content">{children}</main>
    </div>
  )
}
