import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Microscope, Send } from 'lucide-react'
import toast from 'react-hot-toast'
import { resultsApi } from '../../api/results'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { formatDateTime } from '../../utils/formatters'
import type { TestResult, PaginatedResponse } from '../../types'

export default function TechnicianWorkspacePage() {
  const queryClient = useQueryClient()
  const [selectedResult, setSelectedResult] = useState<TestResult | null>(null)
  const [resultValue, setResultValue] = useState('')
  const [remarks, setRemarks] = useState('')

  const { data, isLoading } = useQuery<PaginatedResponse<TestResult>>({
    queryKey: ['technician-results'],
    queryFn: () => resultsApi.list({ page_size: 50 }),
  })

  const enterMutation = useMutation({
    mutationFn: ({ id, value, techRemarks }: { id: string; value: string; techRemarks: string }) =>
      resultsApi.enterResult(id, { result_value: value, technician_remarks: techRemarks }),
    onSuccess: () => {
      toast.success('Result value saved.')
      queryClient.invalidateQueries({ queryKey: ['technician-results'] })
      setSelectedResult(null)
    },
    onError: () => toast.error('Failed to save result.'),
  })

  const submitMutation = useMutation({
    mutationFn: (id: string) => resultsApi.submitForReview(id),
    onSuccess: () => {
      toast.success('Result submitted for pathologist review.')
      queryClient.invalidateQueries({ queryKey: ['technician-results'] })
    },
    onError: () => toast.error('Could not submit result.'),
  })

  const results = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Technician Workspace"
        subtitle="Enter test results, flag abnormal values, and submit for pathologist review."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Technician Workspace' }]}
      />

      {isLoading ? (
        <PageLoader />
      ) : results.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<Microscope size={40} className="text-neutral-300" />}
            title="No assigned results"
            message="Assigned laboratory tests will appear here for result entry."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Test</th>
                <th>Value</th>
                <th>Reference Range</th>
                <th>Flags</th>
                <th>Status</th>
                <th>Updated</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {results.map((res) => (
                <tr key={res.id}>
                  <td className="font-medium text-neutral-900">{res.test_name}</td>
                  <td className="font-mono text-sm">
                    {res.result_value || '—'} {res.unit}
                  </td>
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
                  <td className="text-xs text-neutral-500">{formatDateTime(res.entered_at || res.created_at)}</td>
                  <td>
                    <div className="flex gap-1.5">
                      {['pending', 'entered', 'rejected'].includes(res.status) && (
                        <button
                          onClick={() => {
                            setSelectedResult(res)
                            setResultValue(res.result_value || '')
                            setRemarks(res.technician_remarks || '')
                          }}
                          className="btn-secondary btn-sm text-xs"
                        >
                          Enter Result
                        </button>
                      )}
                      {res.status === 'entered' && (
                        <button
                          onClick={() => submitMutation.mutate(res.id)}
                          className="btn-primary btn-sm text-xs"
                        >
                          <Send size={12} /> Submit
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

      <Modal
        isOpen={!!selectedResult}
        onClose={() => setSelectedResult(null)}
        title="Enter Test Result"
        subtitle={selectedResult?.test_name}
      >
        <div className="space-y-4">
          <div>
            <label className="form-label">Result Value ({selectedResult?.unit || 'unit'})</label>
            <input
              className="form-input"
              value={resultValue}
              onChange={(e) => setResultValue(e.target.value)}
              placeholder="Enter numeric or qualitative value"
            />
          </div>
          <div>
            <label className="form-label">Technician Remarks</label>
            <textarea
              className="form-textarea w-full"
              rows={3}
              value={remarks}
              onChange={(e) => setRemarks(e.target.value)}
            />
          </div>
          <div className="flex justify-end gap-2">
            <button className="btn-secondary btn-sm" onClick={() => setSelectedResult(null)}>
              Cancel
            </button>
            <button
              className="btn-primary btn-sm"
              disabled={!resultValue.trim() || enterMutation.isPending}
              onClick={() =>
                selectedResult &&
                enterMutation.mutate({
                  id: selectedResult.id,
                  value: resultValue,
                  techRemarks: remarks,
                })
              }
            >
              Save Result
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
