import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { FileText, Download, Send, Search } from 'lucide-react'
import toast from 'react-hot-toast'
import { reportsApi } from '../../api/reports'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { useDebounce } from '../../hooks/useDebounce'
import { usePagination } from '../../hooks/usePagination'
import { useAuth } from '../../context/AuthContext'
import { formatDateTime } from '../../utils/formatters'
import type { DiagnosticReport, PaginatedResponse } from '../../types'

export default function ReportsPage() {
  const { hasAnyRole } = useAuth()
  const queryClient = useQueryClient()
  const [search, setSearch] = useState('')
  const debouncedSearch = useDebounce(search)
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<DiagnosticReport>>({
    queryKey: ['reports', debouncedSearch, page, pageSize],
    queryFn: () => reportsApi.list({ search: debouncedSearch, page, page_size: pageSize }),
  })

  const releaseMutation = useMutation({
    mutationFn: (id: string) => reportsApi.release(id),
    onSuccess: () => {
      toast.success('Report released to patient.')
      queryClient.invalidateQueries({ queryKey: ['reports'] })
    },
    onError: () => toast.error('Could not release report.'),
  })

  const handleDownload = async (report: DiagnosticReport) => {
    try {
      const blob = await reportsApi.downloadPdf(report.id)
      const url = window.URL.createObjectURL(new Blob([blob]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `${report.report_number}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch {
      toast.error('PDF is not ready or download failed.')
    }
  }

  const reports = data?.results ?? []
  const canRelease = hasAnyRole(['super_admin', 'lab_admin', 'pathologist'])

  return (
    <div>
      <PageHeader
        title="Diagnostic Reports"
        subtitle="View, release, and download signed diagnostic PDF reports."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Reports' }]}
      />

      <div className="card p-4 mb-4">
        <div className="relative max-w-md">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search by report number or patient..."
            className="form-input pl-9"
          />
        </div>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : reports.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<FileText size={40} className="text-neutral-300" />}
            title="No reports found"
            message="Diagnostic reports appear here once generated from approved results."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Report #</th>
                <th>Patient</th>
                <th>Status</th>
                <th>Verification Code</th>
                <th>Released At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {reports.map((rpt) => (
                <tr key={rpt.id}>
                  <td className="font-mono text-xs font-medium text-neutral-900">{rpt.report_number}</td>
                  <td className="font-medium">{rpt.patient_name}</td>
                  <td><StatusBadge status={rpt.status} /></td>
                  <td className="font-mono text-xs text-neutral-500">{rpt.verification_code}</td>
                  <td className="text-xs text-neutral-500">{formatDateTime(rpt.released_at)}</td>
                  <td>
                    <div className="flex gap-1.5">
                      {rpt.status === 'approved' && canRelease && (
                        <button
                          onClick={() => releaseMutation.mutate(rpt.id)}
                          className="btn-primary btn-sm text-xs"
                        >
                          <Send size={13} /> Release
                        </button>
                      )}
                      {['approved', 'released'].includes(rpt.status) && (
                        <button
                          onClick={() => handleDownload(rpt)}
                          className="btn-secondary btn-sm text-xs"
                        >
                          <Download size={13} /> PDF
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
