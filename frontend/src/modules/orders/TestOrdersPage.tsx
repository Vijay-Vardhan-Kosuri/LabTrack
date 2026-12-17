import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Plus, Search, Eye } from 'lucide-react'
import { testCatalogApi } from '../../api/testCatalog'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { useDebounce } from '../../hooks/useDebounce'
import { usePagination } from '../../hooks/usePagination'
import { formatDateTime, formatCurrency } from '../../utils/formatters'
import type { TestOrder, PaginatedResponse } from '../../types'

export default function TestOrdersPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [priorityFilter, setPriorityFilter] = useState('')
  const debouncedSearch = useDebounce(search)
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<TestOrder>>({
    queryKey: ['test-orders', debouncedSearch, statusFilter, priorityFilter, page, pageSize],
    queryFn: () =>
      testCatalogApi.listOrders({
        search: debouncedSearch,
        status: statusFilter || undefined,
        priority: priorityFilter || undefined,
        page,
        page_size: pageSize,
      }),
  })

  const orders = data?.results ?? []
  const totalPages = data?.total_pages ?? 1

  const priorityColors: Record<string, string> = {
    routine: 'badge-gray',
    urgent: 'badge-yellow',
    stat: 'badge-red',
  }

  return (
    <div>
      <PageHeader
        title="Test Orders"
        subtitle="Manage and track diagnostic test orders."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Test Orders' }]}
        actions={
          <Link to="/orders/create" className="btn-primary btn-sm">
            <Plus size={15} /> New Order
          </Link>
        }
      />

      <div className="card p-4 mb-4 flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[200px]">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search by order ID or patient..."
            className="form-input pl-9"
          />
        </div>
        <select value={statusFilter} onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }} className="form-select w-36">
          <option value="">All statuses</option>
          <option value="pending">Pending</option>
          <option value="confirmed">Confirmed</option>
          <option value="sample_collection">Sample Collection</option>
          <option value="processing">Processing</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>
        <select value={priorityFilter} onChange={(e) => { setPriorityFilter(e.target.value); setPage(1) }} className="form-select w-32">
          <option value="">All priorities</option>
          <option value="routine">Routine</option>
          <option value="urgent">Urgent</option>
          <option value="stat">STAT</option>
        </select>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : orders.length === 0 ? (
        <div className="card">
          <EmptyState
            title="No orders found"
            message="Create a new test order to get started."
            action={<Link to="/orders/create" className="btn-primary btn-sm"><Plus size={14} /> New Order</Link>}
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Order ID</th>
                <th>Patient</th>
                <th>Priority</th>
                <th>Total</th>
                <th>Status</th>
                <th>Created</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr key={order.id}>
                  <td className="font-mono text-xs text-neutral-500">{order.order_id}</td>
                  <td>
                    <div className="font-medium text-neutral-900">{order.patient_name}</div>
                    <div className="text-xs text-neutral-400">{order.patient_id_display}</div>
                  </td>
                  <td>
                    <span className={`badge ${priorityColors[order.priority] || 'badge-gray'} capitalize`}>
                      {order.priority}
                    </span>
                  </td>
                  <td className="font-medium">{formatCurrency(order.total_amount)}</td>
                  <td><StatusBadge status={order.status} /></td>
                  <td className="text-neutral-500 text-xs">{formatDateTime(order.created_at)}</td>
                  <td>
                    <Link to={`/orders/${order.id}`} className="btn-ghost btn-sm">
                      <Eye size={15} />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {totalPages > 1 && (
        <div className="mt-4 flex items-center justify-between text-sm text-neutral-600">
          <span>Page {page} of {totalPages} &middot; {data?.count} total</span>
          <div className="flex gap-2">
            <button onClick={prevPage} disabled={page <= 1} className="btn-secondary btn-sm disabled:opacity-40">Previous</button>
            <button onClick={nextPage} disabled={page >= totalPages} className="btn-secondary btn-sm disabled:opacity-40">Next</button>
          </div>
        </div>
      )}
    </div>
  )
}
