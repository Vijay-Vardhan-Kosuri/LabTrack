import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useQuery } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { patientsApi } from '../../api/patients'
import apiClient from '../../api/client'
import PageHeader from '../../components/ui/PageHeader'
import LoadingSpinner from '../../components/ui/LoadingSpinner'

const schema = z.object({
  laboratory: z.string().min(1, 'Select a laboratory.'),
  first_name: z.string().min(1, 'First name is required.'),
  last_name: z.string().min(1, 'Last name is required.'),
  date_of_birth: z.string().min(1, 'Date of birth is required.'),
  gender: z.enum(['male', 'female', 'other']),
  blood_group: z.string().optional(),
  phone: z.string().min(10, 'Enter a valid phone number.'),
  alternate_phone: z.string().optional(),
  email: z.string().email().optional().or(z.literal('')),
  address_line1: z.string().optional(),
  city: z.string().optional(),
  state: z.string().optional(),
  pincode: z.string().optional(),
  emergency_contact_name: z.string().optional(),
  emergency_contact_phone: z.string().optional(),
  emergency_contact_relation: z.string().optional(),
  notes: z.string().optional(),
})

type FormData = z.infer<typeof schema>

export default function PatientRegisterPage() {
  const navigate = useNavigate()

  const { data: labsData } = useQuery({
    queryKey: ['laboratories'],
    queryFn: () => apiClient.get('/laboratory/').then((r) => r.data?.results ?? []),
  })

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  const onSubmit = async (data: FormData) => {
    try {
      const result = await patientsApi.create(data)
      toast.success('Patient registered successfully.')
      navigate(`/patients/${result.data?.id || result.id}`)
    } catch (err: unknown) {
      const error = err as { response?: { data?: { detail?: Record<string, string[]> } } }
      const detail = error?.response?.data?.detail
      if (detail) {
        const firstError = Object.values(detail)[0]?.[0]
        toast.error(firstError || 'Registration failed.')
      } else {
        toast.error('Failed to register patient.')
      }
    }
  }

  return (
    <div>
      <PageHeader
        title="Register Patient"
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Patients', to: '/patients' }, { label: 'Register' }]}
      />

      <form onSubmit={handleSubmit(onSubmit)} className="max-w-3xl space-y-6">
        {/* Laboratory */}
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-neutral-900 mb-4">Laboratory</h3>
          <div>
            <label className="form-label">Laboratory <span className="text-danger-500">*</span></label>
            <select className={`form-select ${errors.laboratory ? 'border-danger-500' : ''}`} {...register('laboratory')}>
              <option value="">Select laboratory</option>
              {(labsData || []).map((lab: { id: string; name: string }) => (
                <option key={lab.id} value={lab.id}>{lab.name}</option>
              ))}
            </select>
            {errors.laboratory && <p className="form-error">{errors.laboratory.message}</p>}
          </div>
        </div>

        {/* Demographics */}
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-neutral-900 mb-4">Personal Information</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="form-label">First name <span className="text-danger-500">*</span></label>
              <input className={`form-input ${errors.first_name ? 'border-danger-500' : ''}`} {...register('first_name')} />
              {errors.first_name && <p className="form-error">{errors.first_name.message}</p>}
            </div>
            <div>
              <label className="form-label">Last name <span className="text-danger-500">*</span></label>
              <input className={`form-input ${errors.last_name ? 'border-danger-500' : ''}`} {...register('last_name')} />
              {errors.last_name && <p className="form-error">{errors.last_name.message}</p>}
            </div>
            <div>
              <label className="form-label">Date of birth <span className="text-danger-500">*</span></label>
              <input type="date" className={`form-input ${errors.date_of_birth ? 'border-danger-500' : ''}`} {...register('date_of_birth')} />
              {errors.date_of_birth && <p className="form-error">{errors.date_of_birth.message}</p>}
            </div>
            <div>
              <label className="form-label">Gender <span className="text-danger-500">*</span></label>
              <select className={`form-select ${errors.gender ? 'border-danger-500' : ''}`} {...register('gender')}>
                <option value="">Select gender</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
              {errors.gender && <p className="form-error">{errors.gender.message}</p>}
            </div>
            <div>
              <label className="form-label">Blood group</label>
              <select className="form-select" {...register('blood_group')}>
                <option value="unknown">Unknown</option>
                {['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'].map((g) => (
                  <option key={g} value={g}>{g}</option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Contact */}
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-neutral-900 mb-4">Contact Information</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="form-label">Phone <span className="text-danger-500">*</span></label>
              <input type="tel" className={`form-input ${errors.phone ? 'border-danger-500' : ''}`} {...register('phone')} />
              {errors.phone && <p className="form-error">{errors.phone.message}</p>}
            </div>
            <div>
              <label className="form-label">Alternate phone</label>
              <input type="tel" className="form-input" {...register('alternate_phone')} />
            </div>
            <div className="col-span-2">
              <label className="form-label">Email</label>
              <input type="email" className="form-input" {...register('email')} />
            </div>
            <div className="col-span-2">
              <label className="form-label">Address</label>
              <input className="form-input" placeholder="Street address" {...register('address_line1')} />
            </div>
            <div>
              <label className="form-label">City</label>
              <input className="form-input" {...register('city')} />
            </div>
            <div>
              <label className="form-label">State</label>
              <input className="form-input" {...register('state')} />
            </div>
            <div>
              <label className="form-label">PIN code</label>
              <input className="form-input" {...register('pincode')} />
            </div>
          </div>
        </div>

        {/* Emergency contact */}
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-neutral-900 mb-4">Emergency Contact</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="form-label">Contact name</label>
              <input className="form-input" {...register('emergency_contact_name')} />
            </div>
            <div>
              <label className="form-label">Contact phone</label>
              <input type="tel" className="form-input" {...register('emergency_contact_phone')} />
            </div>
            <div>
              <label className="form-label">Relation</label>
              <input className="form-input" placeholder="e.g., Spouse, Parent" {...register('emergency_contact_relation')} />
            </div>
          </div>
        </div>

        {/* Notes */}
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-neutral-900 mb-4">Additional Notes</h3>
          <textarea rows={3} className="form-textarea w-full" {...register('notes')} />
        </div>

        <div className="flex gap-3">
          <button type="submit" className="btn-primary" disabled={isSubmitting}>
            {isSubmitting ? <><LoadingSpinner size="sm" /> Registering...</> : 'Register Patient'}
          </button>
          <button type="button" className="btn-secondary" onClick={() => navigate('/patients')}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}
