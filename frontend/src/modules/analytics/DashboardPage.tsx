import { useQuery } from '@tanstack/react-query'
import { Users, FlaskConical, FileText, Receipt, AlertTriangle, Clock, CheckCircle, TrendingUp } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import apiClient from '../../api/client'
import { useAuth } from '../../context/AuthContext'
import PageHeader from '../../components/ui/PageHeader'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { formatCurrency } from '../../utils/formatters'

interface StatCardProps {
  label: string
  value: string | number
  icon: React.ReactNode
  color: string
  subtitle?: string
}

function StatCard({ label, value, icon, color, subtitle }: StatCardProps) {
  return (
    <div className="stat-card flex items-start justify-between">
      <div>
        <p className="text-xs font-medium text-neutral-500 uppercase tracking-wider">{label}</p>
        <p className="text-2xl font-bold text-neutral-900 mt-1">{value}</p>
        {subtitle && <p className="text-xs text-neutral-500 mt-1">{subtitle}</p>}
      </div>
      <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${color}`}>
        {icon}
      </div>
    </div>
  )
}

// Mock weekly chart data until analytics API is built out
const weeklyData = [
  { day: 'Mon', patients: 24, tests: 48, reports: 20 },
  { day: 'Tue', patients: 31, tests: 62, reports: 28 },
  { day: 'Wed', patients: 28, tests: 55, reports: 25 },
  { day: 'Thu', patients: 36, tests: 71, reports: 33 },
  { day: 'Fri', patients: 29, tests: 58, reports: 26 },
  { day: 'Sat', patients: 18, tests: 35, reports: 16 },
  { day: 'Sun', patients: 10, tests: 20, reports: 9 },
]

export default function DashboardPage() {
  const { user, hasRole, hasAnyRole } = useAuth()

  const { data: labDashboard, isLoading } = useQuery({
    queryKey: ['lab-dashboard'],
    queryFn: () =>
      apiClient
        .get('/analytics/lab/')
        .then((r) => r.data?.data)
        .catch(() => null),
    refetchInterval: 60000,
  })

  const { data: superDashboard, isLoading: superLoading } = useQuery({
    queryKey: ['super-dashboard'],
    queryFn: () =>
      apiClient
        .get('/analytics/super-admin/')
        .then((r) => r.data?.data)
        .catch(() => null),
    enabled: hasRole('super_admin'),
    refetchInterval: 120000,
  })

  if (isLoading || superLoading) return <PageLoader />

  return (
    <div>
      <PageHeader
        title={`Welcome back, ${user?.first_name}`}
        subtitle={`Here is what is happening in your laboratory today.`}
      />

      {/* Super Admin global stats */}
      {hasRole('super_admin') && superDashboard && (
        <div className="mb-8">
          <h2 className="text-sm font-semibold text-neutral-700 mb-3 uppercase tracking-wider">System Overview</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <StatCard
              label="Laboratories"
              value={superDashboard.total_laboratories ?? 0}
              icon={<FlaskConical size={20} className="text-primary-600" />}
              color="bg-primary-50"
            />
            <StatCard
              label="Total Users"
              value={superDashboard.total_users ?? 0}
              icon={<Users size={20} className="text-lab-600" />}
              color="bg-lab-50"
            />
            <StatCard
              label="Total Patients"
              value={superDashboard.total_patients ?? 0}
              icon={<Users size={20} className="text-purple-600" />}
              color="bg-purple-50"
            />
            <StatCard
              label="Revenue (Month)"
              value={formatCurrency(superDashboard.revenue_this_month)}
              icon={<TrendingUp size={20} className="text-warning-600" />}
              color="bg-warning-50"
            />
          </div>
        </div>
      )}

      {/* Lab operational stats */}
      {hasAnyRole(['super_admin', 'lab_admin', 'receptionist', 'lab_technician', 'pathologist']) && (
        <div className="mb-8">
          <h2 className="text-sm font-semibold text-neutral-700 mb-3 uppercase tracking-wider">Today's Activity</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <StatCard
              label="Patients Today"
              value={labDashboard?.today_patients ?? '—'}
              icon={<Users size={20} className="text-primary-600" />}
              color="bg-primary-50"
            />
            <StatCard
              label="Pending Samples"
              value={labDashboard?.pending_samples ?? '—'}
              icon={<Clock size={20} className="text-warning-600" />}
              color="bg-warning-50"
            />
            <StatCard
              label="In Progress Tests"
              value={labDashboard?.in_progress_tests ?? '—'}
              icon={<FlaskConical size={20} className="text-purple-600" />}
              color="bg-purple-50"
            />
            <StatCard
              label="Completed Reports"
              value={labDashboard?.completed_reports_today ?? '—'}
              icon={<CheckCircle size={20} className="text-lab-600" />}
              color="bg-lab-50"
            />
          </div>
        </div>
      )}

      {/* Technician stats */}
      {hasRole('lab_technician') && !hasRole('lab_admin') && (
        <div className="mb-8">
          <h2 className="text-sm font-semibold text-neutral-700 mb-3 uppercase tracking-wider">My Workload</h2>
          <div className="grid grid-cols-3 gap-4">
            <StatCard
              label="Pending"
              value={labDashboard?.pending_results ?? '—'}
              icon={<Clock size={20} className="text-warning-600" />}
              color="bg-warning-50"
            />
            <StatCard
              label="In Progress"
              value={labDashboard?.in_progress_tests ?? '—'}
              icon={<FlaskConical size={20} className="text-primary-600" />}
              color="bg-primary-50"
            />
            <StatCard
              label="Completed Today"
              value={labDashboard?.completed_reports_today ?? '—'}
              icon={<CheckCircle size={20} className="text-lab-600" />}
              color="bg-lab-50"
            />
          </div>
        </div>
      )}

      {/* Pathologist stats */}
      {hasRole('pathologist') && !hasRole('lab_admin') && (
        <div className="mb-8">
          <h2 className="text-sm font-semibold text-neutral-700 mb-3 uppercase tracking-wider">Pending Review</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <StatCard
              label="Pending Review"
              value={labDashboard?.pending_results ?? '—'}
              icon={<Clock size={20} className="text-warning-600" />}
              color="bg-warning-50"
            />
            <StatCard
              label="Critical Results"
              value="—"
              icon={<AlertTriangle size={20} className="text-danger-600" />}
              color="bg-danger-50"
            />
            <StatCard
              label="Approved Today"
              value={labDashboard?.completed_reports_today ?? '—'}
              icon={<CheckCircle size={20} className="text-lab-600" />}
              color="bg-lab-50"
            />
            <StatCard
              label="Reports Released"
              value="—"
              icon={<FileText size={20} className="text-primary-600" />}
              color="bg-primary-50"
            />
          </div>
        </div>
      )}

      {/* Revenue (Accountant) */}
      {hasAnyRole(['accountant', 'lab_admin', 'super_admin']) && (
        <div className="mb-8">
          <h2 className="text-sm font-semibold text-neutral-700 mb-3 uppercase tracking-wider">Financial</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <StatCard
              label="Revenue Today"
              value={formatCurrency(labDashboard?.revenue_today)}
              icon={<TrendingUp size={20} className="text-lab-600" />}
              color="bg-lab-50"
            />
            <StatCard
              label="Outstanding"
              value="—"
              icon={<Receipt size={20} className="text-warning-600" />}
              color="bg-warning-50"
              subtitle="invoices pending payment"
            />
            <StatCard
              label="Low Stock Items"
              value={labDashboard?.low_stock_count ?? '—'}
              icon={<AlertTriangle size={20} className="text-danger-600" />}
              color="bg-danger-50"
              subtitle="require attention"
            />
            <StatCard
              label="Today Orders"
              value={labDashboard?.today_orders ?? '—'}
              icon={<FlaskConical size={20} className="text-primary-600" />}
              color="bg-primary-50"
            />
          </div>
        </div>
      )}

      {/* Weekly activity chart */}
      <div className="card p-5">
        <h2 className="text-sm font-semibold text-neutral-700 mb-4">Weekly Activity</h2>
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={weeklyData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="day" tick={{ fontSize: 12, fill: '#64748b' }} />
            <YAxis tick={{ fontSize: 12, fill: '#64748b' }} />
            <Tooltip
              contentStyle={{ fontSize: 12, border: '1px solid #e2e8f0', borderRadius: 8 }}
            />
            <Bar dataKey="patients" name="Patients" fill="#3b82f6" radius={[3, 3, 0, 0]} />
            <Bar dataKey="tests" name="Tests" fill="#8b5cf6" radius={[3, 3, 0, 0]} />
            <Bar dataKey="reports" name="Reports" fill="#22c55e" radius={[3, 3, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
        <p className="text-xs text-neutral-400 mt-2 text-center">
          Data shown is a sample projection. Live data populates once the laboratory is active.
        </p>
      </div>
    </div>
  )
}
