import { useQuery } from '@tanstack/react-query'
import { Shield } from 'lucide-react'
import { adminApi } from '../../api/admin'
import PageHeader from '../../components/ui/PageHeader'
import EmptyState from '../../components/ui/EmptyState'
import { PageLoader } from '../../components/ui/LoadingSpinner'

interface RoleItem {
  id: string
  code: string
  name: string
  description?: string
  is_system_role?: boolean
}

interface PermissionItem {
  id: string
  code: string
  name: string
  module: string
}

export default function RolesPermissionsPage() {
  const { data: rolesData, isLoading: rolesLoading } = useQuery({
    queryKey: ['rbac-roles'],
    queryFn: () => adminApi.listRoles().then((r) => r.results ?? r.data ?? []),
  })

  const { data: permsData, isLoading: permsLoading } = useQuery({
    queryKey: ['rbac-permissions'],
    queryFn: () => adminApi.listPermissions().then((r) => r.results ?? r.data ?? []),
  })

  if (rolesLoading || permsLoading) return <PageLoader />

  const roles: RoleItem[] = rolesData || []
  const permissions: PermissionItem[] = permsData || []

  return (
    <div className="space-y-6">
      <PageHeader
        title="Roles & Permissions"
        subtitle="Inspect system RBAC roles and fine-grained API permissions."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Roles & Permissions' }]}
      />

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-neutral-800 mb-4">System Roles ({roles.length})</h3>
        {roles.length === 0 ? (
          <EmptyState icon={<Shield size={36} className="text-neutral-300" />} title="No roles configured" message="Run RBAC seed command to initialize roles." />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {roles.map((role) => (
              <div key={role.id} className="border border-neutral-200 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <p className="font-semibold text-sm text-neutral-900">{role.name}</p>
                  <span className="font-mono text-xs text-neutral-500">{role.code}</span>
                </div>
                {role.description && <p className="text-xs text-neutral-500 mt-1">{role.description}</p>}
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-neutral-800 mb-4">Permissions ({permissions.length})</h3>
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Code</th>
                <th>Module</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {permissions.map((perm) => (
                <tr key={perm.id}>
                  <td className="font-mono text-xs text-neutral-800">{perm.code}</td>
                  <td className="capitalize text-xs text-neutral-500">{perm.module}</td>
                  <td className="text-sm">{perm.name}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
