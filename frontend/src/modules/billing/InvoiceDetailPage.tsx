import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import toast from 'react-hot-toast'
import { billingApi } from '../../api/billing'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { formatDateTime, formatCurrency } from '../../utils/formatters'
import type { Invoice } from '../../types'

interface PaymentFormData {
  amount: string
  payment_method: string
  transaction_id: string
  notes: string
}

export default function InvoiceDetailPage() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()
  const [showPaymentModal, setShowPaymentModal] = useState(false)

  const { data, isLoading } = useQuery<{ data: Invoice }>({
    queryKey: ['invoice', id],
    queryFn: () => billingApi.getInvoice(id!),
    enabled: !!id,
  })

  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm<PaymentFormData>()

  const paymentMutation = useMutation({
    mutationFn: (formData: PaymentFormData) => billingApi.recordPayment(id!, formData),
    onSuccess: () => {
      toast.success('Payment recorded.')
      queryClient.invalidateQueries({ queryKey: ['invoice', id] })
      setShowPaymentModal(false)
      reset()
    },
    onError: (err: unknown) => {
      const e = err as { response?: { data?: { detail?: { amount?: string[] } } } }
      toast.error(e?.response?.data?.detail?.amount?.[0] || 'Payment failed.')
    },
  })

  const invoice = data?.data

  if (isLoading) return <PageLoader />
  if (!invoice) return <div className="text-sm text-neutral-500 py-16 text-center">Invoice not found.</div>

  const canRecordPayment = !['paid', 'cancelled', 'refunded'].includes(invoice.status)

  return (
    <div>
      <PageHeader
        title={`Invoice ${invoice.invoice_number}`}
        subtitle={`Patient: ${invoice.patient_name}`}
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Billing', to: '/billing' }, { label: invoice.invoice_number }]}
        actions={
          canRecordPayment ? (
            <button className="btn-primary btn-sm" onClick={() => setShowPaymentModal(true)}>
              Record Payment
            </button>
          ) : null
        }
      />

      <div className="grid grid-cols-3 gap-5">
        <div className="col-span-2 space-y-5">
          {/* Line items */}
          <div className="card p-5">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-semibold text-neutral-700">Invoice Items</h3>
              <StatusBadge status={invoice.status} />
            </div>
            <table className="data-table mb-4">
              <thead>
                <tr><th>Description</th><th>Qty</th><th className="text-right">Unit Price</th><th className="text-right">Total</th></tr>
              </thead>
              <tbody>
                {(invoice.invoice_items || []).map((item) => (
                  <tr key={item.id}>
                    <td>{item.description}</td>
                    <td>{item.quantity}</td>
                    <td className="text-right">{formatCurrency(item.unit_price)}</td>
                    <td className="text-right font-medium">{formatCurrency(item.line_total)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div className="border-t border-neutral-100 pt-3 space-y-1.5 text-sm">
              <div className="flex justify-between"><span className="text-neutral-500">Subtotal</span><span>{formatCurrency(invoice.subtotal)}</span></div>
              {parseFloat(invoice.discount_amount) > 0 && (
                <div className="flex justify-between text-lab-700"><span>Discount</span><span>- {formatCurrency(invoice.discount_amount)}</span></div>
              )}
              {parseFloat(invoice.tax_amount) > 0 && (
                <div className="flex justify-between"><span className="text-neutral-500">Tax</span><span>{formatCurrency(invoice.tax_amount)}</span></div>
              )}
              <div className="flex justify-between font-semibold text-base pt-1 border-t border-neutral-100">
                <span>Total</span><span>{formatCurrency(invoice.total_amount)}</span>
              </div>
              <div className="flex justify-between text-lab-700 font-medium">
                <span>Paid</span><span>{formatCurrency(invoice.amount_paid)}</span>
              </div>
              <div className="flex justify-between font-semibold text-warning-700">
                <span>Balance due</span><span>{formatCurrency(invoice.amount_due)}</span>
              </div>
            </div>
          </div>

          {/* Payments */}
          <div className="card p-5">
            <h3 className="text-sm font-semibold text-neutral-700 mb-4">Payment History</h3>
            {(invoice.payments || []).length === 0 ? (
              <p className="text-xs text-neutral-400">No payments recorded.</p>
            ) : (
              <table className="data-table">
                <thead><tr><th>Reference</th><th>Method</th><th>Amount</th><th>Date</th></tr></thead>
                <tbody>
                  {invoice.payments?.map((p) => (
                    <tr key={p.id}>
                      <td className="font-mono text-xs">{p.payment_reference}</td>
                      <td className="capitalize">{p.payment_method}</td>
                      <td className="font-medium text-lab-700">{formatCurrency(p.amount)}</td>
                      <td className="text-xs text-neutral-500">{formatDateTime(p.paid_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>

        <div className="card p-5 h-fit text-sm">
          <h3 className="font-semibold text-neutral-700 mb-3">Invoice Details</h3>
          <div className="space-y-2">
            <div><p className="text-neutral-500">Invoice #</p><p className="font-mono font-medium">{invoice.invoice_number}</p></div>
            <div><p className="text-neutral-500">Patient</p><p className="font-medium">{invoice.patient_name}</p></div>
            <div><p className="text-neutral-500">Created</p><p>{formatDateTime(invoice.created_at)}</p></div>
            {invoice.due_date && <div><p className="text-neutral-500">Due date</p><p>{invoice.due_date}</p></div>}
          </div>
        </div>
      </div>

      {/* Payment modal */}
      {showPaymentModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
          <div className="bg-white rounded-xl shadow-2xl w-full max-w-md p-6">
            <h2 className="text-base font-semibold text-neutral-900 mb-4">Record Payment</h2>
            <form onSubmit={handleSubmit((d) => paymentMutation.mutate(d))} className="space-y-4">
              <div>
                <label className="form-label">Amount (Balance due: {formatCurrency(invoice.amount_due)})</label>
                <input type="number" step="0.01" className="form-input" {...register('amount', { required: true })} />
              </div>
              <div>
                <label className="form-label">Payment method</label>
                <select className="form-select" {...register('payment_method', { required: true })}>
                  <option value="cash">Cash</option>
                  <option value="card">Card</option>
                  <option value="upi">UPI</option>
                  <option value="neft">NEFT/RTGS</option>
                  <option value="cheque">Cheque</option>
                  <option value="insurance">Insurance</option>
                </select>
              </div>
              <div>
                <label className="form-label">Transaction ID (optional)</label>
                <input className="form-input" {...register('transaction_id')} />
              </div>
              <div>
                <label className="form-label">Notes</label>
                <input className="form-input" {...register('notes')} />
              </div>
              <div className="flex gap-2 pt-2">
                <button type="submit" className="btn-primary flex-1" disabled={isSubmitting}>Record Payment</button>
                <button type="button" className="btn-secondary" onClick={() => setShowPaymentModal(false)}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
