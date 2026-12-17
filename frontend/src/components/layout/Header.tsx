import { Menu, Bell, LogOut, User, ChevronDown } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { useAuth } from '../../context/AuthContext'
import { notificationsApi } from '../../api/notifications'

interface HeaderProps {
  onToggleSidebar: () => void
}

export default function Header({ onToggleSidebar }: HeaderProps) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const [unreadCount, setUnreadCount] = useState(0)

  useEffect(() => {
    notificationsApi
      .unreadCount()
      .then((r) => setUnreadCount(r?.data?.unread_count || 0))
      .catch(() => {})

    const interval = setInterval(() => {
      notificationsApi
        .unreadCount()
        .then((r) => setUnreadCount(r?.data?.unread_count || 0))
        .catch(() => {})
    }, 30000)
    return () => clearInterval(interval)
  }, [])

  const handleLogout = async () => {
    setUserMenuOpen(false)
    await logout()
    navigate('/login')
  }

  return (
    <header className="sticky top-0 z-20 bg-white border-b border-neutral-200 h-14 flex items-center px-4 gap-4">
      <button
        onClick={onToggleSidebar}
        className="p-1.5 rounded-md text-neutral-500 hover:bg-neutral-100 hover:text-neutral-700"
        aria-label="Toggle sidebar"
      >
        <Menu size={20} />
      </button>

      <div className="flex-1" />

      {/* Notification bell */}
      <Link
        to="/notifications"
        className="relative p-1.5 rounded-md text-neutral-500 hover:bg-neutral-100 hover:text-neutral-700"
        aria-label="Notifications"
      >
        <Bell size={20} />
        {unreadCount > 0 && (
          <span className="absolute -top-0.5 -right-0.5 min-w-[18px] h-[18px] bg-danger-500 rounded-full text-white text-xs flex items-center justify-center px-1">
            {unreadCount > 99 ? '99+' : unreadCount}
          </span>
        )}
      </Link>

      {/* User menu */}
      <div className="relative">
        <button
          onClick={() => setUserMenuOpen((v) => !v)}
          className="flex items-center gap-2 px-2 py-1.5 rounded-md hover:bg-neutral-100 transition-colors"
        >
          <div className="w-7 h-7 bg-primary-100 rounded-full flex items-center justify-center">
            <span className="text-xs font-semibold text-primary-700">
              {user?.first_name?.[0]}{user?.last_name?.[0]}
            </span>
          </div>
          <span className="text-sm font-medium text-neutral-700 max-w-[120px] truncate hidden sm:block">
            {user?.full_name}
          </span>
          <ChevronDown size={14} className="text-neutral-400" />
        </button>

        {userMenuOpen && (
          <>
            <div className="fixed inset-0 z-10" onClick={() => setUserMenuOpen(false)} />
            <div className="absolute right-0 top-full mt-1 w-52 bg-white border border-neutral-200 rounded-lg shadow-lg z-20 py-1">
              <div className="px-4 py-2 border-b border-neutral-100">
                <p className="text-sm font-medium text-neutral-900">{user?.full_name}</p>
                <p className="text-xs text-neutral-500 truncate">{user?.email}</p>
              </div>
              <Link
                to="/settings"
                className="flex items-center gap-2 px-4 py-2 text-sm text-neutral-700 hover:bg-neutral-50"
                onClick={() => setUserMenuOpen(false)}
              >
                <User size={16} />
                Profile &amp; Settings
              </Link>
              <hr className="my-1 border-neutral-100" />
              <button
                onClick={handleLogout}
                className="w-full flex items-center gap-2 px-4 py-2 text-sm text-danger-600 hover:bg-danger-50"
              >
                <LogOut size={16} />
                Sign out
              </button>
            </div>
          </>
        )}
      </div>
    </header>
  )
}
