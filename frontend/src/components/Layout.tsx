import { Outlet, NavLink } from 'react-router-dom'

const navItems = [
  { to: '/today',   label: '📅 Сегодня' },
  { to: '/career',  label: '💼 Карьера' },
  { to: '/program', label: '📖 План' },
  { to: '/window',  label: '☕ Окно' },
  { to: '/evening', label: '🌃 Вечер' },
]

export default function Layout() {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Шапка */}
      <header className="bg-primary text-white px-4 py-3 shadow">
        <h1 className="text-lg font-bold">Студент СПб</h1>
      </header>

      {/* Контент */}
      <main className="max-w-2xl mx-auto p-4 pb-24">
        <Outlet />
      </main>

      {/* Нижняя навигация */}
      <nav className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 flex">
        {navItems.map(item => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex-1 py-2 text-center text-xs ${
                isActive ? 'text-primary font-bold' : 'text-gray-500'
              }`
            }
          >
            {item.label}
          </NavLink>
        ))}
      </nav>
    </div>
  )
}
