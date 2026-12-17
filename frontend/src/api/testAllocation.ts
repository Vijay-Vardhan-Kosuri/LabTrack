import apiClient from './client'

export const testAllocationApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get('/test-allocation/', { params }).then((r) => r.data),
  get: (id: string) => apiClient.get(`/test-allocation/${id}/`).then((r) => r.data),
  assign: (data: unknown) => apiClient.post('/test-allocation/assign/', data).then((r) => r.data),
  autoAllocate: (data: unknown) =>
    apiClient.post('/test-allocation/auto-allocate/', data).then((r) => r.data),
  reassign: (id: string, data: { technician_id: string; reason?: string }) =>
    apiClient.post(`/test-allocation/${id}/reassign/`, data).then((r) => r.data),
  start: (id: string) =>
    apiClient.post(`/test-allocation/${id}/start/`).then((r) => r.data),
  complete: (id: string) =>
    apiClient.post(`/test-allocation/${id}/complete/`).then((r) => r.data),
  technicianWorkload: (params?: Record<string, unknown>) =>
    apiClient.get('/test-allocation/workload/', { params }).then((r) => r.data),
}
