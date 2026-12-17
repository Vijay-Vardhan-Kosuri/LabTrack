import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { Plus, Calendar, Check, X } from 'lucide-react'
import toast from 'react-hot-toast'
import { appointmentsApi } from '../../api/appointments'
import { patientsApi } from '../../api/patients'
import apiClient from '../../api/client'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { usePagination } from '../../hooks/usePagination'
import { formatDate } from '../../utils/formatters'
import type { Appointment, PaginatedResponse, Patient } from '../../types'

interface CreateAppointmentForm {
  laboratory: string
  patient: string
  appointment_date: string
  appointment_time: string
  appointment_type: string
  notes?: string
}

export default function AppointmentsPage() {
  const queryClient = useQueryClient()
  const [statusFilter, setStatusFilter] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<Appointment>>({
    queryKey: ['appointments', statusFilter, page, pageSize],
    queryFn: () =>
      appointmentsApi.list({ status: statusFilter || undefined, page, page_size: pageSize }),
  })

  const { data: patientsData } = useQuery({
    queryKey: ['patients-select'],
    queryFn: () => patientsApi.list({ page_size: 50 }).then((r) => r.results ?? []),
    enabled: showCreate,
  })

  const { data: labsData } = useQuery({
    queryKey: ['laboratories'],
    queryFn: () => apiClient.get('/laboratory/').then((r) => r.data?.results ?? []),
    enabled: showCreate,
  })

  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm<CreateAppointmentForm>()

  const createMutation = useMutation({
    mutationFn: (payload: CreateAppointmentForm) => appointmentsApi.create(payload),
    onSuccess: () => {
      toast.success('Appointment scheduled.')
      queryClient.invalidateQueries({ queryKey: ['appointments'] })
      setShowCreate(false)
      reset()
    },
    onError: () => toast.error('Failed to schedule appointment.'),
  })

  const actionMutation = useMutation({
    mutationFn: ({ id, action }: { id: string; action: 'confirm' | 'check_in' | 'cancel' }) => {
      if (action === 'confirm') return appointmentsApi.confirm(id)
      if (action === 'check_in') return appointmentsApi.checkIn(id)
      return appointmentsApi.cancel(id, 'Cancelled by staff')
    },
    onSuccess: () => {
      toast.success('Appointment updated.')
      queryClient.invalidateQueries({ queryKey: ['appointments'] })
    },
    onError: () => toast.error('Action failed.'),
  })

  const appointments = data?.results ?? []

  return (
    <div>
      <PageHeader
        title="Appointments"
        subtitle="Schedule and manage patient laboratory appointments."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Appointments' }]}
        actions={
          <button className="btn-primary btn-sm" onClick={() => setShowCreate(true)}>
            <Plus size={15} /> Schedule Appointment
          </button>
        }
      />

      <div className="card p-4 mb-4 flex gap-3 items-center">
        <select
          value={statusFilter}
          onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }}
          className="form-select w-44"
        >
          <option value="">All statuses</option>
          <option value="scheduled">Scheduled</option>
          <option value="confirmed">Confirmed</option>
          <option value="checked_in">Checked In</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : appointments.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<Calendar size={40} className="text-neutral-300" />}
            title="No appointments found"
            message="Schedule an appointment for a patient to begin."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Appointment #</th>
                <th>Patient</th>
                <th>Date & Time</th>
                <th>Type</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {appointments.map((apt) => (
                <tr key={apt.id}>
                  <td className="font-mono text-xs text-neutral-500">{apt.appointment_number}</td>
                  <td className="font-medium text-neutral-900">{apt.patient_name}</td>
                  <td>
                    {formatDate(apt.scheduled_date)} at {apt.scheduled_time}
                  </td>
                  <td className="capitalize">{apt.appointment_type?.replace('_', ' ')}</td>
                  <td><StatusBadge status={apt.status} /></td>
                  <td>
                    <div className="flex gap-1">
                      {apt.status === 'scheduled' && (
                        <button
                          onClick={() => actionMutation.mutate({ id: apt.id, action: 'confirm' })}
                          className="btn-ghost btn-sm text-lab-700"
                          title="Confirm"
                        >
                          <Check size={14} />
                        </button>
                      )}
                      {['scheduled', 'confirmed'].includes(apt.status) && (
                        <>
                          <button
                            onClick={() => actionMutation.mutate({ id: apt.id, action: 'check_in' })}
                            className="btn-secondary btn-sm text-xs"
                          >
                            Check In
                          </button>
                          <button
                            onClick={() => actionMutation.mutate({ id: apt.id, action: 'cancel' })}
                            className="btn-ghost btn-sm text-danger-600"
                            title="Cancel"
                          >
                            <X size={14} />
                          </button>
                        </>
                      )}
                    </div>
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

      <Modal isOpen={showCreate} onClose={() => setShowCreate(false)} title="Schedule Appointment">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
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
            <label className="form-label">Patient</label>
            <select className="form-select" {...register('patient', { required: true })}>
              <option value="">Select patient</option>
              {(patientsData || []).map((p: Patient) => (
                <option key={p.id} value={p.id}>{p.full_name} ({p.patient_id})</option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="form-label">Date</label>
              <input type="date" className="form-input" {...register('appointment_date', { required: true })} />
            </div>
            <div>
              <label className="form-label">Time</label>
              <input type="time" className="form-input" {...register('appointment_time', { required: true })} />
            </div>
          </div>
          <div>
            <label className="form-label">Type</label>
            <select className="form-select" {...register('appointment_type')}>
              <option value="scheduled">Scheduled Visit</option>
              <option value="walk_in">Walk-In</option>
              <option value="home_collection">Home Collection</option>
            </select>
          </div>
          <div>
            <label className="form-label">Notes</label>
            <textarea className="form-textarea w-full" rows={2} {...register('notes')} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" className="btn-secondary btn-sm" onClick={() => setShowCreate(false)}>
              Cancel
            </button>
            <button type="submit" className="btn-primary btn-sm" disabled={isSubmitting || createMutation.isPending}>
              Schedule
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
