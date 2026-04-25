import { NavLink, useNavigate } from 'react-router-dom'
import { clearToken } from '../api/client'

const NAV = [
  { to: '/schedule', icon: '📅', label: 'Расписание' },
  { to: '/window',   icon: '⏳', label: 'Окна' },
  { to: '/career',   icon: '🎯', label: 'Карьера' },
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
          <span className="logo-icon">🎓</span>
          <span className="logo-text">ЕТУ</span>
        </div>
        <nav className="sidebar-nav">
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
        <button className="nav-item logout-btn" onClick={handleLogout}>
          <span className="nav-icon">🚪</span>
          <span className="nav-label">Выйти</span>
        </button>
      </aside>
      <main className="main-content">{children}</main>
    </div>
  )
}
