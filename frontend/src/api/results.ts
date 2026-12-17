import apiClient from './client'

export const resultsApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get('/results/', { params }).then((r) => r.data),

  get: (id: string) =>
    apiClient.get(`/results/${id}/`).then((r) => r.data),

  enterResult: (id: string, data: unknown) =>
    apiClient.post(`/results/${id}/enter_result/`, data).then((r) => r.data),

  submitForReview: (id: string) =>
    apiClient.post(`/results/${id}/submit_for_review/`, {}).then((r) => r.data),

  approve: (id: string, comments?: string) =>
    apiClient.post(`/results/${id}/approve/`, { comments: comments || '' }).then((r) => r.data),

  reject: (id: string, reason: string) =>
    apiClient.post(`/results/${id}/reject/`, { rejection_reason: reason, comments: reason }).then((r) => r.data),

  requestCorrection: (id: string, comments: string) =>
    apiClient.post(`/results/${id}/request_correction/`, { comments }).then((r) => r.data),

  getCriticalResults: () =>
    apiClient.get('/results/critical_results/').then((r) => r.data),
}
