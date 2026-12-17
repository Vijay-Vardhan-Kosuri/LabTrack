import { useEffect } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { patientsApi } from '../../api/patients'
import PageHeader from '../../components/ui/PageHeader'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import type { Patient } from '../../types'

interface EditPatientForm {
  first_name: string
  last_name: string
  phone: string
  alternate_phone?: string
  email?: string
  blood_group?: string
  address_line1?: string
  city?: string
  state?: string
  pincode?: string
  emergency_contact_name?: string
  emergency_contact_phone?: string
  emergency_contact_relation?: string
  notes?: string
}

export default function PatientEditPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery<{ data: Patient }>({
    queryKey: ['patient', id],
    queryFn: () => patientsApi.get(id!),
    enabled: !!id,
  })

  const patient = data?.data
  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm<EditPatientForm>()

  useEffect(() => {
    if (patient) {
      reset({
        first_name: patient.first_name,
        last_name: patient.last_name,
        phone: patient.phone,
        alternate_phone: patient.alternate_phone || '',
        email: patient.email || '',
        blood_group: patient.blood_group || 'unknown',
        address_line1: patient.address_line1 || '',
        city: patient.city || '',
        state: patient.state || '',
        pincode: patient.pincode || '',
        emergency_contact_name: patient.emergency_contact_name || '',
        emergency_contact_phone: patient.emergency_contact_phone || '',
        emergency_contact_relation: patient.emergency_contact_relation || '',
        notes: patient.notes || '',
      })
    }
  }, [patient, reset])

  const updateMutation = useMutation({
    mutationFn: (formData: EditPatientForm) => patientsApi.update(id!, formData),
    onSuccess: () => {
      toast.success('Patient record updated.')
      queryClient.invalidateQueries({ queryKey: ['patient', id] })
      navigate(`/patients/${id}`)
    },
    onError: () => toast.error('Failed to update patient record.'),
  })

  if (isLoading) return <PageLoader />
  if (!patient) return <div className="py-16 text-center text-sm text-neutral-500">Patient not found.</div>

  return (
    <div>
      <PageHeader
        title={`Edit ${patient.full_name}`}
        subtitle={`Patient ID: ${patient.patient_id}`}
        breadcrumbs={[
          { label: 'Dashboard', to: '/dashboard' },
          { label: 'Patients', to: '/patients' },
          { label: patient.full_name, to: `/patients/${id}` },
          { label: 'Edit' },
        ]}
      />

      <form onSubmit={handleSubmit((d) => updateMutation.mutate(d))} className="max-w-3xl space-y-6">
        <div className="card p-5 grid grid-cols-2 gap-4">
          <div>
            <label className="form-label">First name</label>
            <input className="form-input" {...register('first_name', { required: true })} />
          </div>
          <div>
            <label className="form-label">Last name</label>
            <input className="form-input" {...register('last_name', { required: true })} />
          </div>
          <div>
            <label className="form-label">Phone</label>
            <input className="form-input" {...register('phone', { required: true })} />
          </div>
          <div>
            <label className="form-label">Email</label>
            <input type="email" className="form-input" {...register('email')} />
          </div>
          <div>
            <label className="form-label">Blood group</label>
            <select className="form-select" {...register('blood_group')}>
              <option value="unknown">Unknown</option>
              {['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'].map((bg) => (
                <option key={bg} value={bg}>{bg}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="form-label">Address</label>
            <input className="form-input" {...register('address_line1')} />
          </div>
          <div>
            <label className="form-label">City</label>
            <input className="form-input" {...register('city')} />
          </div>
          <div>
            <label className="form-label">State</label>
            <input className="form-input" {...register('state')} />
          </div>
        </div>

        <div className="card p-5 grid grid-cols-3 gap-4">
          <div>
            <label className="form-label">Emergency contact</label>
            <input className="form-input" {...register('emergency_contact_name')} />
          </div>
          <div>
            <label className="form-label">Emergency phone</label>
            <input className="form-input" {...register('emergency_contact_phone')} />
          </div>
          <div>
            <label className="form-label">Relation</label>
            <input className="form-input" {...register('emergency_contact_relation')} />
          </div>
        </div>

        <div className="flex gap-3">
          <button type="submit" className="btn-primary" disabled={isSubmitting || updateMutation.isPending}>
            Save Changes
          </button>
          <button type="button" className="btn-secondary" onClick={() => navigate(`/patients/${id}`)}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}
