import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Receipt } from 'lucide-react'
import toast from 'react-hot-toast'
import { testCatalogApi } from '../../api/testCatalog'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { formatDateTime, formatCurrency } from '../../utils/formatters'
import type { TestOrder } from '../../types'

export default function TestOrderDetailPage() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery<{ data: TestOrder }>({
    queryKey: ['test-order', id],
    queryFn: () => testCatalogApi.getOrder(id!),
    enabled: !!id,
  })

  const confirmMutation = useMutation({
    mutationFn: () => testCatalogApi.confirmOrder(id!),
    onSuccess: () => {
      toast.success('Order confirmed.')
      queryClient.invalidateQueries({ queryKey: ['test-order', id] })
    },
    onError: () => toast.error('Could not confirm the order.'),
  })

  const order = data?.data

  if (isLoading) return <PageLoader />
  if (!order) return <div className="text-sm text-neutral-500 py-16 text-center">Order not found.</div>

  return (
    <div>
      <PageHeader
        title={`Order ${order.order_id}`}
        subtitle={`Patient: ${order.patient_name}`}
        breadcrumbs={[
          { label: 'Dashboard', to: '/dashboard' },
          { label: 'Test Orders', to: '/orders' },
          { label: order.order_id },
        ]}
        actions={
          order.status === 'pending' ? (
            <button
              className="btn-primary btn-sm"
              onClick={() => confirmMutation.mutate()}
              disabled={confirmMutation.isPending}
            >
              Confirm Order
            </button>
          ) : null
        }
      />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {/* Order summary */}
        <div className="card p-5 col-span-2">
          <div className="flex items-start justify-between mb-5">
            <div>
              <p className="text-xs text-neutral-500 mb-1">Order Status</p>
              <StatusBadge status={order.status} />
            </div>
            <div className="text-right">
              <p className="text-xs text-neutral-500 mb-1">Priority</p>
              <span className={`badge capitalize ${order.priority === 'stat' ? 'badge-red' : order.priority === 'urgent' ? 'badge-yellow' : 'badge-gray'}`}>
                {order.priority}
              </span>
            </div>
          </div>

          <table className="data-table mb-5">
            <thead>
              <tr>
                <th>Test / Package</th>
                <th>Qty</th>
                <th className="text-right">Unit Price</th>
                <th className="text-right">Total</th>
              </tr>
            </thead>
            <tbody>
              {(order.items || []).map((item) => (
                <tr key={item.id}>
                  <td className="font-medium">{item.item_name}</td>
                  <td>{item.quantity}</td>
                  <td className="text-right">{formatCurrency(item.unit_price)}</td>
                  <td className="text-right font-medium">{formatCurrency(item.line_total)}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <div className="border-t border-neutral-100 pt-4 space-y-1 text-sm">
            <div className="flex justify-between">
              <span className="text-neutral-500">Subtotal</span>
              <span>{formatCurrency(order.subtotal)}</span>
            </div>
            {parseFloat(order.discount_amount) > 0 && (
              <div className="flex justify-between text-lab-700">
                <span>Discount</span>
                <span>- {formatCurrency(order.discount_amount)}</span>
              </div>
            )}
            <div className="flex justify-between font-semibold text-base pt-1 border-t border-neutral-100">
              <span>Total</span>
              <span>{formatCurrency(order.total_amount)}</span>
            </div>
          </div>
        </div>

        {/* Meta */}
        <div className="space-y-4">
          <div className="card p-5 text-sm">
            <h3 className="font-semibold text-neutral-700 mb-3">Order Details</h3>
            <div className="space-y-2">
              <div>
                <p className="text-neutral-500">Order ID</p>
                <p className="font-mono font-medium">{order.order_id}</p>
              </div>
              <div>
                <p className="text-neutral-500">Patient</p>
                <Link to={`/patients/${order.patient}`} className="text-primary-600 hover:underline font-medium">
                  {order.patient_name}
                </Link>
              </div>
              {order.doctor_name && (
                <div>
                  <p className="text-neutral-500">Referring doctor</p>
                  <p className="font-medium">{order.doctor_name}</p>
                </div>
              )}
              <div>
                <p className="text-neutral-500">Created</p>
                <p>{formatDateTime(order.created_at)}</p>
              </div>
              {order.created_by_name && (
                <div>
                  <p className="text-neutral-500">Created by</p>
                  <p>{order.created_by_name}</p>
                </div>
              )}
            </div>
          </div>

          <Link to={`/billing?order=${order.id}`} className="btn-secondary w-full btn-sm">
            <Receipt size={14} /> View Invoice
          </Link>
        </div>
      </div>
    </div>
  )
}
