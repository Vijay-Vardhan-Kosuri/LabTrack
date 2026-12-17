import apiClient from './client'
import type { User, LoginResponse } from '../types'

export const authApi = {
  login: (email: string, password: string): Promise<LoginResponse> =>
    apiClient.post('/auth/login/', { email, password }).then((r) => r.data),

  logout: (refresh: string): Promise<void> =>
    apiClient.post('/auth/logout/', { refresh }).then(() => {}),

  register: (data: {
    email: string
    first_name: string
    last_name: string
    phone: string
    password: string
    confirm_password: string
  }) => apiClient.post('/auth/register/', data).then((r) => r.data),

  me: (): Promise<{ success: boolean; data: User }> =>
    apiClient.get('/auth/me/').then((r) => r.data),

  updateProfile: (data: Partial<User>) =>
    apiClient.patch('/auth/me/', data).then((r) => r.data),

  changePassword: (data: {
    current_password: string
    new_password: string
    confirm_new_password: string
  }) => apiClient.post('/auth/change-password/', data).then((r) => r.data),

  requestPasswordReset: (email: string) =>
    apiClient.post('/auth/password-reset/', { email }).then((r) => r.data),

  confirmPasswordReset: (data: {
    token: string
    new_password: string
    confirm_password: string
  }) => apiClient.post('/auth/password-reset/confirm/', data).then((r) => r.data),

  listUsers: (params?: Record<string, unknown>) =>
    apiClient.get('/auth/users/', { params }).then((r) => r.data),

  createUser: (data: unknown) =>
    apiClient.post('/auth/users/', data).then((r) => r.data),

  updateUser: (id: string, data: unknown) =>
    apiClient.patch(`/auth/users/${id}/`, data).then((r) => r.data),

  activateUser: (id: string) =>
    apiClient.post(`/auth/users/${id}/activate/`).then((r) => r.data),

  deactivateUser: (id: string) =>
    apiClient.post(`/auth/users/${id}/deactivate/`).then((r) => r.data),

  assignRole: (userId: string, data: unknown) =>
    apiClient.post(`/auth/users/${userId}/assign_role/`, data).then((r) => r.data),

  loginHistory: (userId: string) =>
    apiClient.get(`/auth/users/${userId}/login_history/`).then((r) => r.data),

  listRoles: () =>
    apiClient.get('/auth/roles/').then((r) => r.data),

  listPermissions: (params?: Record<string, unknown>) =>
    apiClient.get('/auth/permissions/', { params }).then((r) => r.data),
}
