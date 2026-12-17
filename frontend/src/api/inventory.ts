import apiClient from './client'

export const inventoryApi = {
  listItems: (params?: Record<string, unknown>) =>
    apiClient.get('/inventory/items/', { params }).then((r) => r.data),
  createItem: (data: unknown) =>
    apiClient.post('/inventory/items/', data).then((r) => r.data),
  updateItem: (id: string, data: unknown) =>
    apiClient.patch(`/inventory/items/${id}/`, data).then((r) => r.data),
  lowStock: () => apiClient.get('/inventory/items/low-stock/').then((r) => r.data),
  listBatches: (params?: Record<string, unknown>) =>
    apiClient.get('/inventory/batches/', { params }).then((r) => r.data),
  createBatch: (data: unknown) =>
    apiClient.post('/inventory/batches/', data).then((r) => r.data),
  consumeStock: (data: unknown) =>
    apiClient.post('/inventory/consume/', data).then((r) => r.data),
  listSuppliers: (params?: Record<string, unknown>) =>
    apiClient.get('/inventory/suppliers/', { params }).then((r) => r.data),
  createSupplier: (data: unknown) =>
    apiClient.post('/inventory/suppliers/', data).then((r) => r.data),
  listPurchaseOrders: (params?: Record<string, unknown>) =>
    apiClient.get('/inventory/purchase-orders/', { params }).then((r) => r.data),
  createPurchaseOrder: (data: unknown) =>
    apiClient.post('/inventory/purchase-orders/', data).then((r) => r.data),
  listMovements: (params?: Record<string, unknown>) =>
    apiClient.get('/inventory/stock-movements/', { params }).then((r) => r.data),
}
