import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { TestTube, CheckCircle, XCircle, Search } from 'lucide-react'
import toast from 'react-hot-toast'
import { samplesApi } from '../../api/samples'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { useDebounce } from '../../hooks/useDebounce'
import { usePagination } from '../../hooks/usePagination'
import { formatDateTime } from '../../utils/formatters'
import type { Sample, PaginatedResponse } from '../../types'

export default function SampleCollectionPage() {
  const queryClient = useQueryClient()
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [rejectModalSample, setRejectModalSample] = useState<Sample | null>(null)
  const [rejectReason, setRejectReason] = useState('')
  const debouncedSearch = useDebounce(search)
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<Sample>>({
    queryKey: ['samples', debouncedSearch, statusFilter, page, pageSize],
    queryFn: () =>
      samplesApi.list({
        search: debouncedSearch,
        status: statusFilter || undefined,
        page,
        page_size: pageSize,
      }),
  })

  const collectMutation = useMutation({
    mutationFn: (id: string) => samplesApi.collect(id, { collection_location: 'Main Collection Room' }),
    onSuccess: () => {
      toast.success('Sample marked as collected.')
      queryClient.invalidateQueries({ queryKey: ['samples'] })
    },
    onError: () => toast.error('Failed to collect sample.'),
  })

  const receiveMutation = useMutation({
    mutationFn: (id: string) => samplesApi.receive(id),
    onSuccess: () => {
      toast.success('Sample received at laboratory.')
      queryClient.invalidateQueries({ queryKey: ['samples'] })
    },
    onError: () => toast.error('Failed to receive sample.'),
  })

  const acceptMutation = useMutation({
    mutationFn: (id: string) => samplesApi.accept(id),
    onSuccess: () => {
      toast.success('Sample accepted for processing.')
      queryClient.invalidateQueries({ queryKey: ['samples'] })
    },
    onError: () => toast.error('Failed to accept sample.'),
  })

  const rejectMutation = useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) =>
      samplesApi.reject(id, { rejection_reason: 'other', rejection_notes: reason }),
    onSuccess: () => {
      toast.success('Sample rejected.')
      queryClient.invalidateQueries({ queryKey: ['samples'] })
      setRejectModalSample(null)
      setRejectReason('')
    },
    onError: () => toast.error('Failed to reject sample.'),
  })

  const samples = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Sample Collection"
        subtitle="Manage sample collection requests, barcodes, and laboratory reception."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Sample Collection' }]}
      />

      <div className="card p-4 mb-4 flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[200px]">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search by sample ID, barcode, or patient..."
            className="form-input pl-9"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }}
          className="form-select w-48"
        >
          <option value="">All statuses</option>
          <option value="collection_requested">Collection Requested</option>
          <option value="collection_assigned">Collection Assigned</option>
          <option value="collected">Collected</option>
          <option value="received">Received</option>
          <option value="accepted">Accepted</option>
          <option value="rejected">Rejected</option>
        </select>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : samples.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<TestTube size={40} className="text-neutral-300" />}
            title="No samples found"
            message="Samples are generated when diagnostic orders are confirmed."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Sample ID / Barcode</th>
                <th>Patient</th>
                <th>Type</th>
                <th>Status</th>
                <th>Collected At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {samples.map((sample) => (
                <tr key={sample.id}>
                  <td>
                    <p className="font-mono text-xs font-medium text-neutral-900">{sample.sample_id}</p>
                    <p className="font-mono text-xs text-neutral-400">{sample.barcode}</p>
                  </td>
                  <td className="font-medium text-neutral-900">{sample.patient_name}</td>
                  <td className="capitalize">{sample.sample_type}</td>
                  <td><StatusBadge status={sample.status} /></td>
                  <td className="text-xs text-neutral-500">{formatDateTime(sample.collected_at)}</td>
                  <td>
                    <div className="flex gap-1.5">
                      {['collection_requested', 'collection_assigned'].includes(sample.status) && (
                        <button
                          onClick={() => collectMutation.mutate(sample.id)}
                          className="btn-primary btn-sm text-xs"
                        >
                          Collect
                        </button>
                      )}
                      {sample.status === 'collected' && (
                        <button
                          onClick={() => receiveMutation.mutate(sample.id)}
                          className="btn-secondary btn-sm text-xs"
                        >
                          Receive
                        </button>
                      )}
                      {sample.status === 'received' && (
                        <>
                          <button
                            onClick={() => acceptMutation.mutate(sample.id)}
                            className="btn-ghost btn-sm text-lab-700"
                            title="Accept"
                          >
                            <CheckCircle size={15} />
                          </button>
                          <button
                            onClick={() => setRejectModalSample(sample)}
                            className="btn-ghost btn-sm text-danger-600"
                            title="Reject"
                          >
                            <XCircle size={15} />
                          </button>
                        </>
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

      <Modal
        isOpen={!!rejectModalSample}
        onClose={() => setRejectModalSample(null)}
        title="Reject Sample"
        subtitle={rejectModalSample?.sample_id}
      >
        <div className="space-y-4">
          <div>
            <label className="form-label">Rejection reason</label>
            <textarea
              className="form-textarea w-full"
              rows={3}
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              placeholder="e.g., Hemolyzed specimen, insufficient volume..."
            />
          </div>
          <div className="flex justify-end gap-2">
            <button className="btn-secondary btn-sm" onClick={() => setRejectModalSample(null)}>
              Cancel
            </button>
            <button
              className="btn-danger btn-sm"
              disabled={!rejectReason.trim() || rejectMutation.isPending}
              onClick={() =>
                rejectModalSample &&
                rejectMutation.mutate({ id: rejectModalSample.id, reason: rejectReason })
              }
            >
              Reject Sample
            </button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
