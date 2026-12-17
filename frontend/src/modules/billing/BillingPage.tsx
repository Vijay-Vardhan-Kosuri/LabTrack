import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Search, Eye } from 'lucide-react'
import { billingApi } from '../../api/billing'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { useDebounce } from '../../hooks/useDebounce'
import { usePagination } from '../../hooks/usePagination'
import { formatDateTime, formatCurrency } from '../../utils/formatters'
import type { Invoice, PaginatedResponse } from '../../types'

export default function BillingPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const debouncedSearch = useDebounce(search)
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<Invoice>>({
    queryKey: ['invoices', debouncedSearch, statusFilter, page],
    queryFn: () =>
      billingApi.listInvoices({ search: debouncedSearch, status: statusFilter || undefined, page, page_size: pageSize }),
  })

  const invoices = data?.results ?? []

  // Summary stats
  const paid = invoices.filter((i) => i.status === 'paid').reduce((s, i) => s + parseFloat(i.total_amount), 0)
  const outstanding = invoices.filter((i) => ['issued', 'partially_paid', 'overdue'].includes(i.status)).reduce((s, i) => s + parseFloat(i.amount_due), 0)

  return (
    <div>
      <PageHeader
        title="Billing"
        subtitle="Manage invoices and record payments."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Billing' }]}
      />

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="stat-card">
          <p className="text-xs text-neutral-500 uppercase tracking-wider">Total on Page</p>
          <p className="text-2xl font-bold text-neutral-900 mt-1">{invoices.length}</p>
        </div>
        <div className="stat-card">
          <p className="text-xs text-neutral-500 uppercase tracking-wider">Paid (This Page)</p>
          <p className="text-2xl font-bold text-lab-700 mt-1">{formatCurrency(paid)}</p>
        </div>
        <div className="stat-card">
          <p className="text-xs text-neutral-500 uppercase tracking-wider">Outstanding</p>
          <p className="text-2xl font-bold text-warning-700 mt-1">{formatCurrency(outstanding)}</p>
        </div>
      </div>

      <div className="card p-4 mb-4 flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[200px]">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search by invoice number or patient..."
            className="form-input pl-9"
          />
        </div>
        <select value={statusFilter} onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }} className="form-select w-36">
          <option value="">All statuses</option>
          <option value="draft">Draft</option>
          <option value="issued">Issued</option>
          <option value="paid">Paid</option>
          <option value="partially_paid">Partially Paid</option>
          <option value="overdue">Overdue</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : invoices.length === 0 ? (
        <div className="card"><EmptyState title="No invoices found" message="Invoices are created automatically when a test order is placed." /></div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Invoice #</th>
                <th>Patient</th>
                <th>Total</th>
                <th>Paid</th>
                <th>Due</th>
                <th>Status</th>
                <th>Date</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {invoices.map((inv) => (
                <tr key={inv.id}>
                  <td className="font-mono text-xs text-neutral-500">{inv.invoice_number}</td>
                  <td className="font-medium text-neutral-900">{inv.patient_name}</td>
                  <td>{formatCurrency(inv.total_amount)}</td>
                  <td className="text-lab-700">{formatCurrency(inv.amount_paid)}</td>
                  <td className={parseFloat(inv.amount_due) > 0 ? 'text-warning-700 font-medium' : 'text-neutral-500'}>
                    {formatCurrency(inv.amount_due)}
                  </td>
                  <td><StatusBadge status={inv.status} /></td>
                  <td className="text-xs text-neutral-500">{formatDateTime(inv.created_at)}</td>
                  <td>
                    <Link to={`/billing/${inv.id}`} className="btn-ghost btn-sm"><Eye size={15} /></Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {(data?.total_pages ?? 1) > 1 && (
        <div className="mt-4 flex items-center justify-between text-sm text-neutral-600">
          <span>Page {page} of {data?.total_pages}</span>
          <div className="flex gap-2">
            <button onClick={prevPage} disabled={page <= 1} className="btn-secondary btn-sm disabled:opacity-40">Previous</button>
            <button onClick={nextPage} disabled={page >= (data?.total_pages ?? 1)} className="btn-secondary btn-sm disabled:opacity-40">Next</button>
          </div>
        </div>
      )}
    </div>
  )
}
