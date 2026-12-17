import apiClient from './client'

export const billingApi = {
  listInvoices: (params?: Record<string, unknown>) =>
    apiClient.get('/billing/invoices/', { params }).then((r) => r.data),

  getInvoice: (id: string) =>
    apiClient.get(`/billing/invoices/${id}/`).then((r) => r.data),

  recordPayment: (invoiceId: string, data: unknown) =>
    apiClient.post(`/billing/invoices/${invoiceId}/record_payment/`, data).then((r) => r.data),

  applyDiscount: (invoiceId: string, data: unknown) =>
    apiClient.post(`/billing/invoices/${invoiceId}/apply_discount/`, data).then((r) => r.data),

  listPayments: (params?: Record<string, unknown>) =>
    apiClient.get('/billing/payments/', { params }).then((r) => r.data),

  listRefunds: (params?: Record<string, unknown>) =>
    apiClient.get('/billing/refunds/', { params }).then((r) => r.data),

  requestRefund: (data: unknown) =>
    apiClient.post('/billing/refunds/', data).then((r) => r.data),

  approveRefund: (id: string) =>
    apiClient.post(`/billing/refunds/${id}/approve/`).then((r) => r.data),
}
