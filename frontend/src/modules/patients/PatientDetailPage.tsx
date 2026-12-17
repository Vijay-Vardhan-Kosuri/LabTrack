import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Plus, Calendar, FlaskConical, Edit } from 'lucide-react'
import { patientsApi } from '../../api/patients'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { formatDate, formatDateTime } from '../../utils/formatters'
import type { Patient } from '../../types'

export default function PatientDetailPage() {
  const { id } = useParams<{ id: string }>()

  const { data, isLoading } = useQuery<{ data: Patient }>({
    queryKey: ['patient', id],
    queryFn: () => patientsApi.get(id!),
    enabled: !!id,
  })

  const patient = data?.data

  if (isLoading) return <PageLoader />
  if (!patient) return <div className="text-sm text-neutral-500 py-16 text-center">Patient not found.</div>

  return (
    <div>
      <PageHeader
        title={patient.full_name}
        subtitle={`Patient ID: ${patient.patient_id}`}
        breadcrumbs={[
          { label: 'Dashboard', to: '/dashboard' },
          { label: 'Patients', to: '/patients' },
          { label: patient.full_name },
        ]}
        actions={
          <div className="flex gap-2">
            <Link to={`/orders/create?patient=${patient.id}`} className="btn-primary btn-sm">
              <FlaskConical size={14} /> New Order
            </Link>
            <Link to={`/appointments?patient=${patient.id}`} className="btn-secondary btn-sm">
              <Calendar size={14} /> Appointment
            </Link>
            <Link to={`/patients/${patient.id}/edit`} className="btn-secondary btn-sm">
              <Edit size={14} /> Edit
            </Link>
          </div>
        }
      />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {/* Demographics card */}
        <div className="card p-5 col-span-2">
          <h3 className="text-sm font-semibold text-neutral-700 mb-4">Patient Information</h3>
          <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
            <div>
              <span className="text-neutral-500">Full name</span>
              <p className="font-medium text-neutral-900">{patient.full_name}</p>
            </div>
            <div>
              <span className="text-neutral-500">Date of birth</span>
              <p className="font-medium text-neutral-900">{formatDate(patient.date_of_birth)} ({patient.age} years)</p>
            </div>
            <div>
              <span className="text-neutral-500">Gender</span>
              <p className="font-medium capitalize">{patient.gender}</p>
            </div>
            <div>
              <span className="text-neutral-500">Blood group</span>
              <p className="font-medium">{patient.blood_group || '—'}</p>
            </div>
            <div>
              <span className="text-neutral-500">Phone</span>
              <p className="font-medium">{patient.phone}</p>
            </div>
            <div>
              <span className="text-neutral-500">Email</span>
              <p className="font-medium">{patient.email || '—'}</p>
            </div>
            <div className="col-span-2">
              <span className="text-neutral-500">Address</span>
              <p className="font-medium">
                {[patient.address_line1, patient.city, patient.state, patient.pincode].filter(Boolean).join(', ') || '—'}
              </p>
            </div>
          </div>
        </div>

        {/* Status / Meta */}
        <div className="space-y-5">
          <div className="card p-5">
            <h3 className="text-sm font-semibold text-neutral-700 mb-4">Status</h3>
            <div className="space-y-3 text-sm">
              <div className="flex items-center justify-between">
                <span className="text-neutral-500">Account status</span>
                <StatusBadge status={patient.is_active ? 'active' : 'inactive'} label={patient.is_active ? 'Active' : 'Inactive'} />
              </div>
              <div className="flex items-center justify-between">
                <span className="text-neutral-500">Registered</span>
                <span className="font-medium">{formatDate(patient.created_at)}</span>
              </div>
              {patient.registered_by_name && (
                <div className="flex items-center justify-between">
                  <span className="text-neutral-500">Registered by</span>
                  <span className="font-medium">{patient.registered_by_name}</span>
                </div>
              )}
            </div>
          </div>

          {patient.emergency_contact_name && (
            <div className="card p-5">
              <h3 className="text-sm font-semibold text-neutral-700 mb-3">Emergency Contact</h3>
              <div className="text-sm space-y-1">
                <p className="font-medium">{patient.emergency_contact_name}</p>
                <p className="text-neutral-500">{patient.emergency_contact_relation}</p>
                <p>{patient.emergency_contact_phone}</p>
              </div>
            </div>
          )}
        </div>

        {/* Medical info */}
        {patient.medical_info && (
          <div className="card p-5 col-span-2">
            <h3 className="text-sm font-semibold text-neutral-700 mb-4">Medical Information</h3>
            <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
              {patient.medical_info.allergies && (
                <div>
                  <span className="text-neutral-500">Allergies</span>
                  <p className="font-medium">{patient.medical_info.allergies}</p>
                </div>
              )}
              {patient.medical_info.chronic_conditions && (
                <div>
                  <span className="text-neutral-500">Chronic conditions</span>
                  <p className="font-medium">{patient.medical_info.chronic_conditions}</p>
                </div>
              )}
              {patient.medical_info.current_medications && (
                <div>
                  <span className="text-neutral-500">Current medications</span>
                  <p className="font-medium">{patient.medical_info.current_medications}</p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
