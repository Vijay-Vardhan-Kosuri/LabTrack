import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { ScrollText, Search } from 'lucide-react'
import { auditApi } from '../../api/admin'
import PageHeader from '../../components/ui/PageHeader'
import EmptyState from '../../components/ui/EmptyState'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { useDebounce } from '../../hooks/useDebounce'
import { usePagination } from '../../hooks/usePagination'
import { formatDateTime } from '../../utils/formatters'

interface AuditLogEntry {
  id: string
  actor_email?: string
  action: string
  resource_type: string
  resource_id?: string
  ip_address?: string
  created_at: string
}

export default function AuditLogsPage() {
  const [search, setSearch] = useState('')
  const debouncedSearch = useDebounce(search)
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery({
    queryKey: ['audit-logs', debouncedSearch, page, pageSize],
    queryFn: () =>
      auditApi.listLogs({ search: debouncedSearch, page, page_size: pageSize }),
  })

  const logs: AuditLogEntry[] = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Audit Logs"
        subtitle="Immutable compliance trail of sensitive laboratory and security events."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Audit Logs' }]}
      />

      <div className="card p-4 mb-4">
        <div className="relative max-w-md">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search by actor, action, or resource..."
            className="form-input pl-9"
          />
        </div>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : logs.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<ScrollText size={40} className="text-neutral-300" />}
            title="No audit records"
            message="Security and operational audit events will appear here."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Actor</th>
                <th>Action</th>
                <th>Resource</th>
                <th>IP Address</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.id}>
                  <td className="text-xs text-neutral-500">{formatDateTime(log.created_at)}</td>
                  <td className="text-sm font-medium text-neutral-900">{log.actor_email || 'System'}</td>
                  <td><span className="badge badge-gray font-mono text-xs">{log.action}</span></td>
                  <td className="text-xs text-neutral-600">{log.resource_type} {log.resource_id ? `(${log.resource_id})` : ''}</td>
                  <td className="font-mono text-xs text-neutral-400">{log.ip_address || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Pagination
        page={page}
        totalPages={data?.total_pages ?? 1}
        totalCount={data?.count}
        onPrev={prevPage}
        onNext={nextPage}
      />
    </div>
  )
}
