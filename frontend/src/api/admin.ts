import apiClient from './client'

export const auditApi = {
  listLogs: (params?: Record<string, unknown>) =>
    apiClient.get('/audit/logs/', { params }).then((r) => r.data),
  getLog: (id: string) => apiClient.get(`/audit/logs/${id}/`).then((r) => r.data),
}

export const adminApi = {
  listUsers: (params?: Record<string, unknown>) =>
    apiClient.get('/auth/users/', { params }).then((r) => r.data),
  createUser: (data: Record<string, unknown>) =>
    apiClient.post('/auth/register/', { ...data, confirm_password: data.password }).then((r) => r.data),
  updateUser: (id: string, data: unknown) =>
    apiClient.patch(`/auth/users/${id}/`, data).then((r) => r.data),
  deactivateUser: (id: string) =>
    apiClient.post(`/auth/users/${id}/deactivate/`, {}).then((r) => r.data),
  activateUser: (id: string) =>
    apiClient.post(`/auth/users/${id}/activate/`, {}).then((r) => r.data),
  listRoles: () => apiClient.get('/auth/roles/').then((r) => r.data),
  listPermissions: () => apiClient.get('/auth/permissions/').then((r) => r.data),
  assignRole: (userId: string, data: unknown) =>
    apiClient.post(`/auth/users/${userId}/assign_role/`, data).then((r) => r.data),
  listLaboratories: (params?: Record<string, unknown>) =>
    apiClient.get('/laboratory/', { params }).then((r) => r.data),
  createLaboratory: (data: unknown) =>
    apiClient.post('/laboratory/', data).then((r) => r.data),
  updateLaboratory: (id: string, data: unknown) =>
    apiClient.patch(`/laboratory/${id}/`, data).then((r) => r.data),
  getLabSettings: (labId: string) =>
    apiClient.get(`/laboratory/${labId}/settings/`).then((r) => r.data),
  updateLabSettings: (labId: string, data: unknown) =>
    apiClient.patch(`/laboratory/${labId}/settings/`, data).then((r) => r.data),
}
