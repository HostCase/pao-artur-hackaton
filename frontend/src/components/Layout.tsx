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

type NavEntry = {
  to: string
  label: string
  icon: React.ReactNode
}

const NAV: NavEntry[] = [
  {
    to: '/schedule',
    label: 'Расписание',
    icon: (
      <svg width={22} height={22} viewBox="0 0 24 24" fill="none"
        stroke="currentColor" strokeWidth={1.75} strokeLinecap="round" strokeLinejoin="round"
        aria-hidden>
        <rect x="3" y="5" width="18" height="16" rx="3" />
        <path d="M16 3v4M8 3v4M3 10h18" />
        <rect x="7" y="14" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
        <rect x="11" y="14" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
        <rect x="15" y="14" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
        <rect x="7" y="17.5" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
        <rect x="11" y="17.5" width="2" height="2" rx="0.5" fill="currentColor" stroke="none" />
      </svg>
    ),
  },
  {
    to: '/window',
    label: 'Окна',
    icon: <IconWindow size={22} />,
  },
  {
    to: '/career',
    label: 'Мероприятия',
    icon: <IconEvents size={22} />,
  },
  {
    to: '/places',
    label: 'Места',
    icon: <IconPlaces size={22} />,
  },
  {
    to: '/profile',
    label: 'Профиль',
    icon: <IconProfile size={22} />,
  },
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

      <main className="main-content">{children}</main>
    </div>
  )
}
