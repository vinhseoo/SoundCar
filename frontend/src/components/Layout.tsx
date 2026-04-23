import { NavLink, Outlet } from 'react-router-dom'
import { LayoutDashboard, Database, Search, BarChart2, Info } from 'lucide-react'

const navItems = [
  { to: '/',          icon: LayoutDashboard, label: 'Dashboard'  },
  { to: '/browse',    icon: Database,         label: 'Browse'     },
  { to: '/search',    icon: Search,           label: 'Search'     },
  { to: '/visualize', icon: BarChart2,        label: 'Visualize'  },
  { to: '/about',     icon: Info,             label: 'About'      },
]

export default function Layout() {
  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="w-56 flex-shrink-0 bg-gray-900 border-r border-gray-800 flex flex-col">
        {/* Logo */}
        <div className="px-5 py-5 border-b border-gray-800">
          <div className="flex items-center gap-2">
            <span className="text-blue-400 text-xl">⚙</span>
            <div>
              <p className="text-white font-semibold text-sm leading-tight">Engine Sound</p>
              <p className="text-gray-500 text-xs">Database System</p>
            </div>
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-3 py-4 space-y-1">
          {navItems.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-gray-400 hover:text-white hover:bg-gray-800'
                }`
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Footer */}
        <div className="px-4 py-3 border-t border-gray-800">
          <p className="text-xs text-gray-600">CSDL Đa phương tiện</p>
          <p className="text-xs text-gray-700">PTIT · 2024</p>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto bg-gray-950">
        <Outlet />
      </main>
    </div>
  )
}
