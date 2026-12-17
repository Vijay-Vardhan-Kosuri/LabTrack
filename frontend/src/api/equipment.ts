import apiClient from './client'

export const equipmentApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get('/equipment/', { params }).then((r) => r.data),
  get: (id: string) => apiClient.get(`/equipment/${id}/`).then((r) => r.data),
  create: (data: unknown) => apiClient.post('/equipment/', data).then((r) => r.data),
  update: (id: string, data: unknown) =>
    apiClient.patch(`/equipment/${id}/`, data).then((r) => r.data),
  updateStatus: (id: string, status: string) => {
    if (status === 'under_maintenance') {
      return apiClient.post(`/equipment/${id}/mark_maintenance/`, {}).then((r) => r.data)
    }
    if (status === 'active') {
      return apiClient.post(`/equipment/${id}/mark_active/`, {}).then((r) => r.data)
    }
    return apiClient.patch(`/equipment/${id}/`, { status }).then((r) => r.data)
  },
  listMaintenance: (params?: Record<string, unknown>) =>
    apiClient.get('/equipment/maintenance/', { params }).then((r) => r.data),
  recordMaintenance: (data: unknown) =>
    apiClient.post('/equipment/maintenance/', data).then((r) => r.data),
  listCalibrations: (params?: Record<string, unknown>) =>
    apiClient.get('/equipment/calibrations/', { params }).then((r) => r.data),
  recordCalibration: (data: unknown) =>
    apiClient.post('/equipment/calibrations/', data).then((r) => r.data),
}
