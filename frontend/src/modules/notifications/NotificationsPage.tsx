import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Bell, CheckCheck } from 'lucide-react'
import toast from 'react-hot-toast'
import { notificationsApi } from '../../api/notifications'
import PageHeader from '../../components/ui/PageHeader'
import EmptyState from '../../components/ui/EmptyState'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { formatTimeAgo } from '../../utils/formatters'
import type { Notification, PaginatedResponse } from '../../types'

export default function NotificationsPage() {
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery<PaginatedResponse<Notification>>({
    queryKey: ['notifications-list'],
    queryFn: () => notificationsApi.list({ page_size: 50 }),
  })

  const markReadMutation = useMutation({
    mutationFn: (id: string) => notificationsApi.markRead(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications-list'] })
      queryClient.invalidateQueries({ queryKey: ['notifications-unread'] })
    },
  })

  const markAllMutation = useMutation({
    mutationFn: () => notificationsApi.markAllRead(),
    onSuccess: () => {
      toast.success('All notifications marked as read.')
      queryClient.invalidateQueries({ queryKey: ['notifications-list'] })
      queryClient.invalidateQueries({ queryKey: ['notifications-unread'] })
    },
  })

  const notifications = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Notifications"
        subtitle="Alerts for sample status, critical results, reports, and inventory."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Notifications' }]}
        actions={
          notifications.some((n) => !n.is_read) ? (
            <button
              className="btn-secondary btn-sm"
              onClick={() => markAllMutation.mutate()}
              disabled={markAllMutation.isPending}
            >
              <CheckCheck size={15} /> Mark All Read
            </button>
          ) : null
        }
      />

      {isLoading ? (
        <PageLoader />
      ) : notifications.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<Bell size={40} className="text-neutral-300" />}
            title="No notifications"
            message="You are all caught up."
          />
        </div>
      ) : (
        <div className="card divide-y divide-neutral-100">
          {notifications.map((n) => (
            <div
              key={n.id}
              className={`p-4 flex items-start justify-between gap-4 ${
                n.is_read ? 'bg-white' : 'bg-primary-50/40'
              }`}
            >
              <div>
                <div className="flex items-center gap-2">
                  {!n.is_read && <span className="w-2 h-2 rounded-full bg-primary-600" />}
                  <p className="text-sm font-semibold text-neutral-900">{n.title}</p>
                  <span className="text-xs text-neutral-400">{formatTimeAgo(n.created_at)}</span>
                </div>
                <p className="text-sm text-neutral-600 mt-1">{n.message}</p>
              </div>
              {!n.is_read && (
                <button
                  onClick={() => markReadMutation.mutate(n.id)}
                  className="btn-ghost btn-sm text-xs whitespace-nowrap"
                >
                  Mark read
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
