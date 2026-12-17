import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Beaker, CheckCircle } from 'lucide-react'
import toast from 'react-hot-toast'
import { qcApi } from '../../api/qc'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { usePagination } from '../../hooks/usePagination'
import { formatDateTime } from '../../utils/formatters'
import type { QCRecord, PaginatedResponse } from '../../types'

export default function QualityControlPage() {
  const queryClient = useQueryClient()
  const [resolveTarget, setResolveTarget] = useState<QCRecord | null>(null)
  const [correctiveAction, setCorrectiveAction] = useState('')
  const { page, pageSize, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<QCRecord>>({
    queryKey: ['qc-records', page, pageSize],
    queryFn: () => qcApi.listRecords({ page, page_size: pageSize }),
  })

  const resolveMutation = useMutation({
    mutationFn: ({ id, action }: { id: string; action: string }) =>
      qcApi.resolveFailure(id, action),
    onSuccess: () => {
      toast.success('Corrective action recorded.')
      queryClient.invalidateQueries({ queryKey: ['qc-records'] })
      setResolveTarget(null)
      setCorrectiveAction('')
    },
    onError: () => toast.error('Could not record corrective action.'),
  })

  const records = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Quality Control"
        subtitle="Monitor control runs, acceptance limits, and corrective actions."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Quality Control' }]}
      />

      {isLoading ? (
        <PageLoader />
      ) : records.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<Beaker size={40} className="text-neutral-300" />}
            title="No quality control runs"
            message="QC observations for instruments and reagents will appear here."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Test</th>
                <th>Control Material</th>
                <th>Measured Value</th>
                <th>Status</th>
                <th>Performed At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {records.map((rec) => (
                <tr key={rec.id}>
                  <td className="font-medium text-neutral-900">{rec.test_name}</td>
                  <td>{rec.control_material_name}</td>
                  <td className="font-mono">{rec.measured_value}</td>
                  <td><StatusBadge status={rec.status} /></td>
                  <td className="text-xs text-neutral-500">{formatDateTime(rec.performed_at)}</td>
                  <td>
                    {rec.status === 'failed' && !rec.corrective_action && (
                      <button
                        onClick={() => setResolveTarget(rec)}
                        className="btn-secondary btn-sm text-xs"
                      >
                        <CheckCircle size={13} /> Log Corrective Action
                      </button>
                    )}
                    {rec.corrective_action && (
                      <span className="text-xs text-neutral-500">Resolved</span>
                    )}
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

      <Modal
        isOpen={!!resolveTarget}
        onClose={() => setResolveTarget(null)}
        title="Record Corrective Action"
        subtitle={resolveTarget?.test_name}
      >
        <div className="space-y-4">
          <div>
            <label className="form-label">Corrective Action Taken</label>
            <textarea
              className="form-textarea w-full"
              rows={3}
              value={correctiveAction}
              onChange={(e) => setCorrectiveAction(e.target.value)}
              placeholder="Describe recalibration, reagent lot replacement, or repeat QC..."
            />
          </div>
          <div className="flex justify-end gap-2">
            <button className="btn-secondary btn-sm" onClick={() => setResolveTarget(null)}>Cancel</button>
            <button
              className="btn-primary btn-sm"
              disabled={!correctiveAction.trim() || resolveMutation.isPending}
              onClick={() =>
                resolveTarget &&
                resolveMutation.mutate({ id: resolveTarget.id, action: correctiveAction })
              }
            >
              Save Action
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
