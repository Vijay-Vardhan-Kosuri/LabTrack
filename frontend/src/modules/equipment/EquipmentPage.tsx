import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { Plus, Wrench } from 'lucide-react'
import toast from 'react-hot-toast'
import { equipmentApi } from '../../api/equipment'
import apiClient from '../../api/client'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { usePagination } from '../../hooks/usePagination'
import { formatDate } from '../../utils/formatters'
import type { Equipment, PaginatedResponse } from '../../types'

interface EquipmentForm {
  laboratory: string
  equipment_code: string
  name: string
  category: string
  manufacturer: string
  model_number: string
  serial_number: string
  location: string
}

export default function EquipmentPage() {
  const queryClient = useQueryClient()
  const [showCreate, setShowCreate] = useState(false)
  const { page, pageSize, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<Equipment>>({
    queryKey: ['equipment', page, pageSize],
    queryFn: () => equipmentApi.list({ page, page_size: pageSize }),
  })

  const { data: labsData } = useQuery({
    queryKey: ['laboratories'],
    queryFn: () => apiClient.get('/laboratory/').then((r) => r.data?.results ?? []),
    enabled: showCreate,
  })

  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm<EquipmentForm>()

  const createMutation = useMutation({
    mutationFn: (payload: EquipmentForm) => equipmentApi.create(payload),
    onSuccess: () => {
      toast.success('Equipment registered.')
      queryClient.invalidateQueries({ queryKey: ['equipment'] })
      setShowCreate(false)
      reset()
    },
    onError: () => toast.error('Failed to register equipment.'),
  })

  const statusMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) =>
      equipmentApi.updateStatus(id, status),
    onSuccess: () => {
      toast.success('Equipment status updated.')
      queryClient.invalidateQueries({ queryKey: ['equipment'] })
    },
    onError: () => toast.error('Could not update equipment status.'),
  })

  const items = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Laboratory Equipment"
        subtitle="Track analyzers, calibration schedules, and maintenance status."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Equipment' }]}
        actions={
          <button className="btn-primary btn-sm" onClick={() => setShowCreate(true)}>
            <Plus size={15} /> Register Equipment
          </button>
        }
      />

      {isLoading ? (
        <PageLoader />
      ) : items.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<Wrench size={40} className="text-neutral-300" />}
            title="No equipment registered"
            message="Register laboratory instruments to track calibrations and maintenance."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Code</th>
                <th>Name</th>
                <th>Category</th>
                <th>Manufacturer / Serial</th>
                <th>Next Calibration</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map((eq) => (
                <tr key={eq.id}>
                  <td className="font-mono text-xs text-neutral-500">{eq.equipment_code}</td>
                  <td className="font-medium text-neutral-900">{eq.name}</td>
                  <td className="capitalize">{eq.category}</td>
                  <td className="text-xs text-neutral-600">{eq.manufacturer} &middot; {eq.serial_number}</td>
                  <td className="text-xs">{formatDate(eq.warranty_expiry)}</td>
                  <td><StatusBadge status={eq.status} /></td>
                  <td>
                    <select
                      className="form-select text-xs py-1 w-36"
                      value={eq.status}
                      onChange={(e) => statusMutation.mutate({ id: eq.id, status: e.target.value })}
                    >
                      <option value="active">Active</option>
                      <option value="under_maintenance">Under Maintenance</option>
                      <option value="out_of_service">Out of Service</option>
                    </select>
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

      <Modal isOpen={showCreate} onClose={() => setShowCreate(false)} title="Register Equipment" size="lg">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="form-label">Laboratory</label>
              <select className="form-select" {...register('laboratory', { required: true })}>
                <option value="">Select laboratory</option>
                {(labsData || []).map((l: { id: string; name: string }) => (
                  <option key={l.id} value={l.id}>{l.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="form-label">Equipment Code</label>
              <input className="form-input" placeholder="EQ-001" {...register('equipment_code', { required: true })} />
            </div>
            <div>
              <label className="form-label">Name</label>
              <input className="form-input" placeholder="Hematology Analyzer" {...register('name', { required: true })} />
            </div>
            <div>
              <label className="form-label">Category</label>
              <select className="form-select" {...register('category')}>
                <option value="analyzer">Analyzer</option>
                <option value="centrifuge">Centrifuge</option>
                <option value="microscope">Microscope</option>
                <option value="incubator">Incubator</option>
                <option value="refrigerator">Refrigerator</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div>
              <label className="form-label">Manufacturer</label>
              <input className="form-input" {...register('manufacturer', { required: true })} />
            </div>
            <div>
              <label className="form-label">Model Number</label>
              <input className="form-input" {...register('model_number')} />
            </div>
            <div>
              <label className="form-label">Serial Number</label>
              <input className="form-input" {...register('serial_number', { required: true })} />
            </div>
            <div>
              <label className="form-label">Location</label>
              <input className="form-input" placeholder="Lab Room 1" {...register('location')} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" className="btn-secondary btn-sm" onClick={() => setShowCreate(false)}>Cancel</button>
            <button type="submit" className="btn-primary btn-sm" disabled={isSubmitting}>Register</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
