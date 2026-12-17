import apiClient from './client'

export const patientsApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get('/patients/', { params }).then((r) => r.data),

  get: (id: string) =>
    apiClient.get(`/patients/${id}/`).then((r) => r.data),

  create: (data: unknown) =>
    apiClient.post('/patients/', data).then((r) => r.data),

  update: (id: string, data: unknown) =>
    apiClient.patch(`/patients/${id}/`, data).then((r) => r.data),

  getMedicalInfo: (id: string) =>
    apiClient.get(`/patients/${id}/medical_info/`).then((r) => r.data),

  updateMedicalInfo: (id: string, data: unknown) =>
    apiClient.put(`/patients/${id}/medical_info/`, data).then((r) => r.data),

  checkDuplicate: (data: unknown) =>
    apiClient.post('/patients/check_duplicate/', data).then((r) => r.data),

  getTestHistory: (id: string) =>
    apiClient.get(`/patients/${id}/test_history/`).then((r) => r.data),

  listDoctors: (params?: Record<string, unknown>) =>
    apiClient.get('/patients/doctors/', { params }).then((r) => r.data),

  createDoctor: (data: unknown) =>
    apiClient.post('/patients/doctors/', data).then((r) => r.data),

  updateDoctor: (id: string, data: unknown) =>
    apiClient.patch(`/patients/doctors/${id}/`, data).then((r) => r.data),
}
