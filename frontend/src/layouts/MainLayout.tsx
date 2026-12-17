import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import Sidebar from '../components/layout/Sidebar'
import Header from '../components/layout/Header'

export default function MainLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(true)

  return (
    <div className="min-h-screen bg-neutral-50 flex">
      {/* Fixed sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-30 bg-white border-r border-neutral-200 transition-all duration-200 ${
          sidebarOpen ? 'w-60' : 'w-16'
        }`}
      >
        <Sidebar collapsed={!sidebarOpen} />
      </aside>

      {/* Main content area */}
      <div
        className={`flex-1 flex flex-col min-h-screen transition-all duration-200 ${
          sidebarOpen ? 'ml-60' : 'ml-16'
        }`}
      >
        <Header onToggleSidebar={() => setSidebarOpen((v) => !v)} />
        <main className="flex-1 p-6 overflow-auto scrollbar-thin">
          <Outlet />
        </main>
        <footer className="px-6 py-3 border-t border-neutral-100 text-xs text-neutral-400 text-center">
          LabTrack Diagnostic Laboratory Management System &copy; {new Date().getFullYear()}
        </footer>
      </div>
    </div>
  )
}
