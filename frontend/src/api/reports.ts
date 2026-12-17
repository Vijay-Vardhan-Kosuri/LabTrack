import apiClient from './client'

export const reportsApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get('/reports/', { params }).then((r) => r.data),

  get: (id: string) =>
    apiClient.get(`/reports/${id}/`).then((r) => r.data),

  generate: (orderId: string) =>
    apiClient.post('/reports/generate/', { order_id: orderId }).then((r) => r.data),

  approve: (id: string, comments?: string) =>
    apiClient.post(`/reports/${id}/approve/`, { comments: comments || '' }).then((r) => r.data),

  release: (id: string) =>
    apiClient.post(`/reports/${id}/release/`, {}).then((r) => r.data),

  downloadUrl: (id: string) => `/api/v1/reports/${id}/download/`,

  downloadPdf: (id: string) =>
    apiClient.get(`/reports/${id}/download/`, { responseType: 'blob' }).then((r) => r.data),

  verify: (code: string) =>
    apiClient.get('/reports/verify/', { params: { code } }).then((r) => r.data),
}
