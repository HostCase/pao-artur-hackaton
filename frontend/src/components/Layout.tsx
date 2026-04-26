import { NavLink, useNavigate } from 'react-router-dom'
import { clearToken } from '../api/client'
import LetiEmblem from './LetiEmblem'
import {
  IconWindow,
  IconEvents,
  IconPlaces,
  IconProfile,
  IconLogout,
} from './NavIcons'
import { IconCalendar } from './AppIcons'

type NavEntry = {
  to: string
  label: string
  icon: React.ReactNode
}

const NAV: NavEntry[] = [
  { to: '/schedule', label: 'Расписание', icon: <IconCalendar size={22} /> },
  { to: '/window',   label: 'Окна',        icon: <IconWindow size={22} /> },
  { to: '/career',   label: 'Мероприятия', icon: <IconEvents size={22} /> },
  { to: '/places',   label: 'Места',       icon: <IconPlaces size={22} /> },
  { to: '/profile',  label: 'Профиль',     icon: <IconProfile size={22} /> },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate()

  function handleLogout() {
    clearToken()
    navigate('/login')
  }

  return (
    <div className="layout">
      {/* ── Desktop sidebar ─────────────────────────────────────────── */}
      <aside className="sidebar">
        <div className="sidebar-logo">
          <div className="logo-mark" aria-hidden>
            <LetiEmblem size={26} color="#1d2b6b" />
          </div>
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
            <span className="nav-icon"><IconLogout size={22} /></span>
            <span className="nav-label">Выйти</span>
          </button>
        </div>
      </aside>

      {/* ── Mobile top bar ──────────────────────────────────────────── */}
      <header className="mobile-header">
        <div className="mobile-header-logo">
          <div className="logo-mark" aria-hidden>
            <LetiEmblem size={20} color="#1d2b6b" />
          </div>
          <span className="logo-title">ЛЭТИ</span>
        </div>
        <button className="mobile-logout-btn" onClick={handleLogout} aria-label="Выйти">
          <IconLogout size={20} />
        </button>
      </header>

      <main className="main-content">{children}</main>

      {/* ── Mobile bottom nav ───────────────────────────────────────── */}
      <nav className="mobile-nav" aria-label="Навигация">
        {NAV.map(({ to, icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) => 'mobile-nav-item' + (isActive ? ' active' : '')}
          >
            <span className="mobile-nav-icon">{icon}</span>
            <span className="mobile-nav-label">{label}</span>
          </NavLink>
        ))}
      </nav>
    </div>
  )
}
