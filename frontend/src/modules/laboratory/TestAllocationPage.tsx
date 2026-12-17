import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { ClipboardList, Play, CheckCircle } from 'lucide-react'
import toast from 'react-hot-toast'
import { testAllocationApi } from '../../api/testAllocation'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { usePagination } from '../../hooks/usePagination'
import { formatDateTime } from '../../utils/formatters'

interface AllocationItem {
  id: string
  order_item_name?: string
  test_name?: string
  technician_name?: string
  status: string
  priority?: string
  assigned_at?: string
}

export default function TestAllocationPage() {
  const queryClient = useQueryClient()
  const [statusFilter, setStatusFilter] = useState('')
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery({
    queryKey: ['test-allocations', statusFilter, page, pageSize],
    queryFn: () =>
      testAllocationApi.list({ status: statusFilter || undefined, page, page_size: pageSize }),
  })

  const startMutation = useMutation({
    mutationFn: (id: string) => testAllocationApi.start(id),
    onSuccess: () => {
      toast.success('Test processing started.')
      queryClient.invalidateQueries({ queryKey: ['test-allocations'] })
    },
    onError: () => toast.error('Could not start allocation.'),
  })

  const completeMutation = useMutation({
    mutationFn: (id: string) => testAllocationApi.complete(id),
    onSuccess: () => {
      toast.success('Test allocation completed.')
      queryClient.invalidateQueries({ queryKey: ['test-allocations'] })
    },
    onError: () => toast.error('Could not complete allocation.'),
  })

  const allocations: AllocationItem[] = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Test Allocation"
        subtitle="Assign and track diagnostic tests across eligible technicians."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Test Allocation' }]}
      />

      <div className="card p-4 mb-4">
        <select
          value={statusFilter}
          onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }}
          className="form-select w-44"
        >
          <option value="">All statuses</option>
          <option value="assigned">Assigned</option>
          <option value="in_progress">In Progress</option>
          <option value="completed">Completed</option>
        </select>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : allocations.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<ClipboardList size={40} className="text-neutral-300" />}
            title="No test allocations"
            message="Test allocations appear here when samples are accepted."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Test</th>
                <th>Assigned Technician</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Assigned At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {allocations.map((alloc) => (
                <tr key={alloc.id}>
                  <td className="font-medium text-neutral-900">
                    {alloc.test_name || alloc.order_item_name || 'Diagnostic Test'}
                  </td>
                  <td>{alloc.technician_name || 'Unassigned'}</td>
                  <td className="capitalize">{alloc.priority || 'routine'}</td>
                  <td><StatusBadge status={alloc.status} /></td>
                  <td className="text-xs text-neutral-500">{formatDateTime(alloc.assigned_at)}</td>
                  <td>
                    <div className="flex gap-1.5">
                      {alloc.status === 'assigned' && (
                        <button
                          onClick={() => startMutation.mutate(alloc.id)}
                          className="btn-primary btn-sm text-xs"
                        >
                          <Play size={13} /> Start
                        </button>
                      )}
                      {alloc.status === 'in_progress' && (
                        <button
                          onClick={() => completeMutation.mutate(alloc.id)}
                          className="btn-secondary btn-sm text-xs"
                        >
                          <CheckCircle size={13} /> Complete
                        </button>
                      )}
                    </div>
                  </td>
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
