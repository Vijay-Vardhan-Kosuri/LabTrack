import { useQuery } from '@tanstack/react-query'
import { Settings } from 'lucide-react'
import { adminApi } from '../../api/admin'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import { PageLoader } from '../../components/ui/LoadingSpinner'

interface LabRecord {
  id: string
  code: string
  name: string
  email: string
  phone: string
  city: string
  state: string
  is_active: boolean
}

export default function SettingsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['laboratories-settings'],
    queryFn: () => adminApi.listLaboratories().then((r) => r.results ?? []),
  })

  if (isLoading) return <PageLoader />

  const labs: LabRecord[] = data || []

  return (
    <div className="space-y-6">
      <PageHeader
        title="Laboratory Settings"
        subtitle="Manage laboratory branches, operational configuration, and compliance policies."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Settings' }]}
      />

      {labs.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<Settings size={40} className="text-neutral-300" />}
            title="No laboratories configured"
            message="Create a laboratory branch to configure operational settings."
          />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {labs.map((lab) => (
            <div key={lab.id} className="card p-5">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="font-semibold text-neutral-900">{lab.name}</h3>
                  <p className="font-mono text-xs text-neutral-500">{lab.code}</p>
                </div>
                <StatusBadge status={lab.is_active ? 'active' : 'inactive'} label={lab.is_active ? 'Active' : 'Inactive'} />
              </div>
              <div className="text-sm text-neutral-600 space-y-1">
                <p>Email: {lab.email}</p>
                <p>Phone: {lab.phone}</p>
                <p>Location: {[lab.city, lab.state].filter(Boolean).join(', ') || '—'}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
