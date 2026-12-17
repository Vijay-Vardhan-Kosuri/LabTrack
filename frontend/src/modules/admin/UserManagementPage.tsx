import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { Plus, UserCog, Search } from 'lucide-react'
import toast from 'react-hot-toast'
import { adminApi } from '../../api/admin'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { useDebounce } from '../../hooks/useDebounce'
import { usePagination } from '../../hooks/usePagination'
import type { User, PaginatedResponse } from '../../types'

interface CreateUserForm {
  first_name: string
  last_name: string
  email: string
  phone: string
  password: string
}

export default function UserManagementPage() {
  const queryClient = useQueryClient()
  const [search, setSearch] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const debouncedSearch = useDebounce(search)
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<User>>({
    queryKey: ['admin-users', debouncedSearch, page, pageSize],
    queryFn: () =>
      adminApi.listUsers({ search: debouncedSearch, page, page_size: pageSize }),
  })

  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm<CreateUserForm>()

  const createMutation = useMutation({
    mutationFn: (payload: CreateUserForm) => adminApi.createUser({ ...payload }),
    onSuccess: () => {
      toast.success('User account created.')
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
      setShowCreate(false)
      reset()
    },
    onError: () => toast.error('Could not create user.'),
  })

  const toggleActiveMutation = useMutation({
    mutationFn: (u: User) =>
      u.is_active ? adminApi.deactivateUser(u.id) : adminApi.activateUser(u.id),
    onSuccess: () => {
      toast.success('User status updated.')
      queryClient.invalidateQueries({ queryKey: ['admin-users'] })
    },
    onError: () => toast.error('Could not update user status.'),
  })

  const users = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="User Management"
        subtitle="Manage laboratory staff accounts, roles, and access status."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Users' }]}
        actions={
          <button className="btn-primary btn-sm" onClick={() => setShowCreate(true)}>
            <Plus size={15} /> Create User
          </button>
        }
      />

      <div className="card p-4 mb-4">
        <div className="relative max-w-md">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search by name or email..."
            className="form-input pl-9"
          />
        </div>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : users.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<UserCog size={40} className="text-neutral-300" />}
            title="No users found"
            message="Create staff accounts to grant laboratory access."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Roles</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="font-medium text-neutral-900">{u.full_name}</td>
                  <td>{u.email}</td>
                  <td>
                    <div className="flex flex-wrap gap-1">
                      {(u.roles || []).map((r) => (
                        <span key={r} className="badge badge-blue capitalize">
                          {r.replace('_', ' ')}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td>
                    <StatusBadge
                      status={u.is_active ? 'active' : 'inactive'}
                      label={u.is_active ? 'Active' : 'Inactive'}
                    />
                  </td>
                  <td>
                    <button
                      onClick={() => toggleActiveMutation.mutate(u)}
                      className="btn-secondary btn-sm text-xs"
                    >
                      {u.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Pagination
        page={page}
        totalPages={data?.total_pages ?? 1}
        totalCount={data?.count}
        onPrev={prevPage}
        onNext={nextPage}
      />

      <Modal isOpen={showCreate} onClose={() => setShowCreate(false)} title="Create User">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="form-label">First name</label>
              <input className="form-input" {...register('first_name', { required: true })} />
            </div>
            <div>
              <label className="form-label">Last name</label>
              <input className="form-input" {...register('last_name', { required: true })} />
            </div>
          </div>
          <div>
            <label className="form-label">Email</label>
            <input type="email" className="form-input" {...register('email', { required: true })} />
          </div>
          <div>
            <label className="form-label">Phone</label>
            <input className="form-input" {...register('phone')} />
          </div>
          <div>
            <label className="form-label">Temporary Password</label>
            <input type="password" className="form-input" {...register('password', { required: true, minLength: 10 })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" className="btn-secondary btn-sm" onClick={() => setShowCreate(false)}>Cancel</button>
            <button type="submit" className="btn-primary btn-sm" disabled={isSubmitting}>Create</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
