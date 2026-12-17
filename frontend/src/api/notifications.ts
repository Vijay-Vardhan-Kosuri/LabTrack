import apiClient from './client'

export const notificationsApi = {
  list: (params?: Record<string, unknown>) =>
    apiClient.get('/notifications/', { params }).then((r) => r.data),

  markRead: (id: string) =>
    apiClient.post(`/notifications/${id}/mark_read/`, {}).then((r) => r.data),

  markAllRead: () =>
    apiClient.post('/notifications/mark_all_read/', {}).then((r) => r.data),

  unreadCount: () =>
    apiClient.get('/notifications/unread_count/').then((r) => r.data),
}
