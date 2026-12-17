import apiClient from './client'

export const samplesApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get('/samples/', { params }).then((r) => r.data),

  get: (id: string) =>
    apiClient.get(`/samples/${id}/`).then((r) => r.data),

  collect: (id: string, data: unknown) =>
    apiClient.post(`/samples/${id}/collect/`, data).then((r) => r.data),

  receive: (id: string) =>
    apiClient.post(`/samples/${id}/receive/`, {}).then((r) => r.data),

  accept: (id: string) =>
    apiClient.post(`/samples/${id}/accept/`, {}).then((r) => r.data),

  reject: (id: string, data: unknown) =>
    apiClient.post(`/samples/${id}/reject/`, data).then((r) => r.data),

  generateLabel: (id: string) =>
    apiClient.post(`/samples/${id}/generate_label/`, {}).then((r) => r.data),

  requestRecollection: (id: string, reason: string) =>
    apiClient.post(`/samples/${id}/request_recollection/`, { reason }).then((r) => r.data),

  getTrackingEvents: (sampleId: string) =>
    apiClient.get('/sample-tracking/', { params: { sample: sampleId } }).then((r) => r.data),
}
