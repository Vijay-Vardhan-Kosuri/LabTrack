import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Plus, Search, UserPlus, Eye } from 'lucide-react'
import { patientsApi } from '../../api/patients'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { useDebounce } from '../../hooks/useDebounce'
import { usePagination } from '../../hooks/usePagination'
import { formatDate } from '../../utils/formatters'
import type { Patient, PaginatedResponse } from '../../types'

export default function PatientsListPage() {
  const navigate = useNavigate()
  const [search, setSearch] = useState('')
  const debouncedSearch = useDebounce(search)
  const [genderFilter, setGenderFilter] = useState('')
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading, error } = useQuery<PaginatedResponse<Patient>>({
    queryKey: ['patients', debouncedSearch, genderFilter, page, pageSize],
    queryFn: () =>
      patientsApi
        .list({ search: debouncedSearch, gender: genderFilter || undefined, page, page_size: pageSize })
        .then((r) => r),
  })

  const patients = data?.results ?? []
  const totalPages = data?.total_pages ?? 1

  if (error) {
    return (
      <div className="text-center py-16">
        <p className="text-sm text-danger-600">Failed to load patients. Check your connection and try again.</p>
      </div>
    )
  }

  return (
    <div>
      <PageHeader
        title="Patients"
        subtitle="Search and manage registered patients."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Patients' }]}
        actions={
          <Link to="/patients/register" className="btn-primary btn-sm">
            <UserPlus size={15} /> Register Patient
          </Link>
        }
      />

      {/* Filters */}
      <div className="card p-4 mb-4 flex flex-wrap gap-3 items-center">
        <div className="relative flex-1 min-w-[200px]">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search by name, ID, or phone..."
            className="form-input pl-9"
          />
        </div>
        <select
          value={genderFilter}
          onChange={(e) => { setGenderFilter(e.target.value); setPage(1) }}
          className="form-select w-32"
        >
          <option value="">All genders</option>
          <option value="male">Male</option>
          <option value="female">Female</option>
          <option value="other">Other</option>
        </select>
      </div>

      {/* Table */}
      {isLoading ? (
        <PageLoader />
      ) : patients.length === 0 ? (
        <div className="card">
          <EmptyState
            title="No patients found"
            message={search ? 'Try a different search term.' : 'No patients have been registered yet.'}
            action={
              <Link to="/patients/register" className="btn-primary btn-sm">
                <Plus size={14} /> Register first patient
              </Link>
            }
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Patient ID</th>
                <th>Name</th>
                <th>Age / Gender</th>
                <th>Phone</th>
                <th>Registered</th>
                <th>Status</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {patients.map((patient) => (
                <tr key={patient.id}>
                  <td className="font-mono text-xs text-neutral-500">{patient.patient_id}</td>
                  <td className="font-medium text-neutral-900">{patient.full_name}</td>
                  <td className="text-neutral-600">
                    {patient.age} yr / <span className="capitalize">{patient.gender}</span>
                  </td>
                  <td>{patient.phone}</td>
                  <td>{formatDate(patient.created_at)}</td>
                  <td>
                    <StatusBadge status={patient.is_active ? 'active' : 'inactive'} label={patient.is_active ? 'Active' : 'Inactive'} />
                  </td>
                  <td>
                    <button
                      onClick={() => navigate(`/patients/${patient.id}`)}
                      className="btn-ghost btn-sm"
                      title="View patient"
                    >
                      <Eye size={15} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="mt-4 flex items-center justify-between text-sm text-neutral-600">
          <span>
            Page {page} of {totalPages} &middot; {data?.count} total
          </span>
          <div className="flex gap-2">
            <button onClick={prevPage} disabled={page <= 1} className="btn-secondary btn-sm disabled:opacity-40">
              Previous
            </button>
            <button onClick={nextPage} disabled={page >= totalPages} className="btn-secondary btn-sm disabled:opacity-40">
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
