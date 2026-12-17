import apiClient from './client'

export const appointmentsApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get('/appointments/', { params }).then((r) => r.data),
  get: (id: string) => apiClient.get(`/appointments/${id}/`).then((r) => r.data),
  create: (data: unknown) => apiClient.post('/appointments/', data).then((r) => r.data),
  update: (id: string, data: unknown) =>
    apiClient.patch(`/appointments/${id}/`, data).then((r) => r.data),
  confirm: (id: string) =>
    apiClient.post(`/appointments/${id}/confirm/`, {}).then((r) => r.data),
  checkIn: (id: string) =>
    apiClient.post(`/appointments/${id}/check_in/`, {}).then((r) => r.data),
  complete: (id: string) =>
    apiClient.post(`/appointments/${id}/complete/`, {}).then((r) => r.data),
  cancel: (id: string, reason: string) =>
    apiClient.post(`/appointments/${id}/cancel/`, { cancel_reason: reason }).then((r) => r.data),
}
