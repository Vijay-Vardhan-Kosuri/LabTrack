import apiClient from './client'

export const qcApi = {
  listControls: (params?: Record<string, unknown>) =>
    apiClient.get('/quality-control/control-materials/', { params }).then((r) => r.data),
  createControl: (data: unknown) =>
    apiClient.post('/quality-control/control-materials/', data).then((r) => r.data),
  listRecords: (params?: Record<string, unknown>) =>
    apiClient.get('/quality-control/records/', { params }).then((r) => r.data),
  createRecord: (data: unknown) =>
    apiClient.post('/quality-control/records/', data).then((r) => r.data),
  resolveFailure: (id: string, corrective_action: string) =>
    apiClient
      .post(`/quality-control/records/${id}/resolve/`, { corrective_action })
      .then((r) => r.data),
  listRules: (params?: Record<string, unknown>) =>
    apiClient.get('/quality-control/rules/', { params }).then((r) => r.data),
}
