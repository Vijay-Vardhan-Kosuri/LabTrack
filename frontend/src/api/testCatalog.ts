import apiClient from './client'

export const testCatalogApi = {
  listCategories: (params?: Record<string, unknown>) =>
    apiClient.get('/test-catalog/categories/', { params }).then((r) => r.data),

  createCategory: (data: unknown) =>
    apiClient.post('/test-catalog/categories/', data).then((r) => r.data),

  listTests: (params?: Record<string, unknown>) =>
    apiClient.get('/test-catalog/tests/', { params }).then((r) => r.data),

  getTest: (id: string) =>
    apiClient.get(`/test-catalog/tests/${id}/`).then((r) => r.data),

  createTest: (data: unknown) =>
    apiClient.post('/test-catalog/tests/', data).then((r) => r.data),

  updateTest: (id: string, data: unknown) =>
    apiClient.patch(`/test-catalog/tests/${id}/`, data).then((r) => r.data),

  getReferenceRanges: (testId: string) =>
    apiClient.get(`/test-catalog/tests/${testId}/reference_ranges/`).then((r) => r.data),

  addReferenceRange: (testId: string, data: unknown) =>
    apiClient.post(`/test-catalog/tests/${testId}/reference_ranges/`, data).then((r) => r.data),

  listPackages: (params?: Record<string, unknown>) =>
    apiClient.get('/test-catalog/packages/', { params }).then((r) => r.data),

  createPackage: (data: unknown) =>
    apiClient.post('/test-catalog/packages/', data).then((r) => r.data),

  listOrders: (params?: Record<string, unknown>) =>
    apiClient.get('/test-catalog/orders/', { params }).then((r) => r.data),

  getOrder: (id: string) =>
    apiClient.get(`/test-catalog/orders/${id}/`).then((r) => r.data),

  createOrder: (data: unknown) =>
    apiClient.post('/test-catalog/orders/', data).then((r) => r.data),

  cancelOrder: (id: string, reason: string) =>
    apiClient.post(`/test-catalog/orders/${id}/cancel/`, { reason }).then((r) => r.data),

  confirmOrder: (id: string) =>
    apiClient.post(`/test-catalog/orders/${id}/confirm/`).then((r) => r.data),
}
