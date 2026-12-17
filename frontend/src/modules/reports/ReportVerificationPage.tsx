import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { CheckSquare, Check, X } from 'lucide-react'
import toast from 'react-hot-toast'
import { resultsApi } from '../../api/results'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { formatDateTime } from '../../utils/formatters'
import type { TestResult, PaginatedResponse } from '../../types'

export default function ReportVerificationPage() {
  const queryClient = useQueryClient()
  const [rejectTarget, setRejectTarget] = useState<TestResult | null>(null)
  const [rejectionNotes, setRejectionNotes] = useState('')

  const { data, isLoading } = useQuery<PaginatedResponse<TestResult>>({
    queryKey: ['pending-verification'],
    queryFn: () => resultsApi.list({ status: 'submitted' }),
  })

  const approveMutation = useMutation({
    mutationFn: (id: string) => resultsApi.approve(id, 'Verified and approved.'),
    onSuccess: () => {
      toast.success('Result approved.')
      queryClient.invalidateQueries({ queryKey: ['pending-verification'] })
    },
    onError: () => toast.error('Approval failed.'),
  })

  const rejectMutation = useMutation({
    mutationFn: ({ id, notes }: { id: string; notes: string }) =>
      resultsApi.reject(id, notes),
    onSuccess: () => {
      toast.success('Result returned to technician for correction.')
      queryClient.invalidateQueries({ queryKey: ['pending-verification'] })
      setRejectTarget(null)
      setRejectionNotes('')
    },
    onError: () => toast.error('Rejection failed.'),
  })

  const results = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Report Verification"
        subtitle="Pathologist review and electronic approval of submitted test results."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Report Verification' }]}
      />

      {isLoading ? (
        <PageLoader />
      ) : results.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<CheckSquare size={40} className="text-neutral-300" />}
            title="No results awaiting verification"
            message="Submitted results from technicians will appear here."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Test</th>
                <th>Result</th>
                <th>Reference Range</th>
                <th>Flags</th>
                <th>Status</th>
                <th>Submitted</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {results.map((res) => (
                <tr key={res.id}>
                  <td className="font-medium text-neutral-900">{res.test_name}</td>
                  <td className="font-mono font-semibold">{res.result_value} {res.unit}</td>
                  <td className="text-xs text-neutral-500">{res.reference_range_display || '—'}</td>
                  <td>
                    {res.is_critical ? (
                      <StatusBadge status="critical_high" label="CRITICAL" />
                    ) : res.is_abnormal ? (
                      <StatusBadge status="abnormal" label="Abnormal" />
                    ) : (
                      <StatusBadge status="normal" label="Normal" />
                    )}
                  </td>
                  <td><StatusBadge status={res.status} /></td>
                  <td className="text-xs text-neutral-500">{formatDateTime(res.submitted_at)}</td>
                  <td>
                    <div className="flex gap-1.5">
                      <button
                        onClick={() => approveMutation.mutate(res.id)}
                        className="btn-primary btn-sm text-xs"
                        disabled={approveMutation.isPending}
                      >
                        <Check size={13} /> Approve
                      </button>
                      <button
                        onClick={() => setRejectTarget(res)}
                        className="btn-danger btn-sm text-xs"
                      >
                        <X size={13} /> Reject
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Modal
        isOpen={!!rejectTarget}
        onClose={() => setRejectTarget(null)}
        title="Reject Result"
        subtitle={rejectTarget?.test_name}
      >
        <div className="space-y-4">
          <div>
            <label className="form-label">Correction instructions</label>
            <textarea
              className="form-textarea w-full"
              rows={3}
              value={rejectionNotes}
              onChange={(e) => setRejectionNotes(e.target.value)}
              placeholder="Explain why the result requires re-testing or correction..."
            />
          </div>
          <div className="flex justify-end gap-2">
            <button className="btn-secondary btn-sm" onClick={() => setRejectTarget(null)}>Cancel</button>
            <button
              className="btn-danger btn-sm"
              disabled={!rejectionNotes.trim()}
              onClick={() =>
                rejectTarget && rejectMutation.mutate({ id: rejectTarget.id, notes: rejectionNotes })
              }
            >
              Return for Correction
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
