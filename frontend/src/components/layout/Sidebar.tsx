import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, Users, Calendar, FlaskConical, ShoppingCart,
  Receipt, TestTube, ClipboardList, Microscope, FileText,
  Wrench, Package, CheckSquare, Bell, UserCog, Shield,
  ScrollText, Settings, Activity, Beaker,
} from 'lucide-react'
import { useAuth } from '../../context/AuthContext'

interface NavItem {
  label: string
  to: string
  icon: React.ReactNode
  roles?: string[]
}

interface NavSection {
  title: string
  items: NavItem[]
}

const navSections: NavSection[] = [
  {
    title: 'Overview',
    items: [
      { label: 'Dashboard', to: '/dashboard', icon: <LayoutDashboard size={18} /> },
    ],
  },
  {
    title: 'Patient Care',
    items: [
      {
        label: 'Patients', to: '/patients', icon: <Users size={18} />,
        roles: ['super_admin', 'lab_admin', 'receptionist', 'phlebotomist', 'lab_technician', 'pathologist', 'accountant'],
      },
      { label: 'Appointments', to: '/appointments', icon: <Calendar size={18} /> },
      { label: 'Test Orders', to: '/orders', icon: <ShoppingCart size={18} /> },
      {
        label: 'Billing', to: '/billing', icon: <Receipt size={18} />,
        roles: ['super_admin', 'lab_admin', 'receptionist', 'accountant'],
      },
    ],
  },
  {
    title: 'Laboratory',
    items: [
      { label: 'Sample Collection', to: '/samples', icon: <TestTube size={18} /> },
      { label: 'Sample Tracking', to: '/sample-tracking', icon: <Activity size={18} /> },
      { label: 'Test Catalog', to: '/test-catalog', icon: <FlaskConical size={18} /> },
      {
        label: 'Test Allocation', to: '/test-allocation', icon: <ClipboardList size={18} />,
        roles: ['super_admin', 'lab_admin', 'lab_technician'],
      },
      {
        label: 'Technician Workspace', to: '/workspace', icon: <Microscope size={18} />,
        roles: ['super_admin', 'lab_admin', 'lab_technician'],
      },
      {
        label: 'Report Verification', to: '/report-verification', icon: <CheckSquare size={18} />,
        roles: ['super_admin', 'lab_admin', 'pathologist'],
      },
      { label: 'Reports', to: '/reports', icon: <FileText size={18} /> },
    ],
  },
  {
    title: 'Operations',
    items: [
      {
        label: 'Equipment', to: '/equipment', icon: <Wrench size={18} />,
        roles: ['super_admin', 'lab_admin', 'lab_technician', 'inventory_manager'],
      },
      {
        label: 'Inventory', to: '/inventory', icon: <Package size={18} />,
        roles: ['super_admin', 'lab_admin', 'inventory_manager'],
      },
      {
        label: 'Quality Control', to: '/quality-control', icon: <Beaker size={18} />,
        roles: ['super_admin', 'lab_admin', 'lab_technician', 'pathologist'],
      },
    ],
  },
  {
    title: 'System',
    items: [
      { label: 'Notifications', to: '/notifications', icon: <Bell size={18} /> },
      {
        label: 'User Management', to: '/users', icon: <UserCog size={18} />,
        roles: ['super_admin', 'lab_admin'],
      },
      {
        label: 'Roles & Permissions', to: '/roles', icon: <Shield size={18} />,
        roles: ['super_admin'],
      },
      {
        label: 'Audit Logs', to: '/audit-logs', icon: <ScrollText size={18} />,
        roles: ['super_admin', 'lab_admin'],
      },
      {
        label: 'Settings', to: '/settings', icon: <Settings size={18} />,
        roles: ['super_admin', 'lab_admin'],
      },
    ],
  },
]

interface SidebarProps {
  collapsed: boolean
}

export default function Sidebar({ collapsed }: SidebarProps) {
  const { user, hasAnyRole } = useAuth()

  return (
    <div className="h-full flex flex-col overflow-hidden">
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 py-5 border-b border-neutral-200">
        <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center flex-shrink-0">
          <FlaskConical size={18} className="text-white" />
        </div>
        {!collapsed && (
          <div>
            <p className="text-sm font-bold text-neutral-900">LabTrack</p>
            <p className="text-xs text-neutral-500">Lab Management</p>
          </div>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto scrollbar-thin py-3 px-2">
        {navSections.map((section) => {
          const visibleItems = section.items.filter(
            (item) => !item.roles || hasAnyRole(item.roles)
          )
          if (visibleItems.length === 0) return null
          return (
            <div key={section.title} className="mb-4">
              {!collapsed && (
                <p className="px-3 mb-1 text-xs font-semibold text-neutral-400 uppercase tracking-wider">
                  {section.title}
                </p>
              )}
              <ul className="space-y-0.5">
                {visibleItems.map((item) => (
                  <li key={item.to}>
                    <NavLink
                      to={item.to}
                      title={collapsed ? item.label : undefined}
                      className={({ isActive }) =>
                        `sidebar-link ${isActive ? 'sidebar-link-active' : 'sidebar-link-inactive'} ${
                          collapsed ? 'justify-center px-2' : ''
                        }`
                      }
                    >
                      {item.icon}
                      {!collapsed && <span className="truncate">{item.label}</span>}
                    </NavLink>
                  </li>
                ))}
              </ul>
            </div>
          )
        })}
      </nav>

      {/* User info at bottom */}
      {user && !collapsed && (
        <div className="border-t border-neutral-200 p-3">
          <div className="flex items-center gap-2 min-w-0">
            <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
              <span className="text-xs font-semibold text-primary-700">
                {user.first_name[0]}{user.last_name[0]}
              </span>
            </div>
            <div className="min-w-0">
              <p className="text-xs font-medium text-neutral-900 truncate">{user.full_name}</p>
              <p className="text-xs text-neutral-500 truncate capitalize">
                {user.roles[0]?.replace(/_/g, ' ')}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
