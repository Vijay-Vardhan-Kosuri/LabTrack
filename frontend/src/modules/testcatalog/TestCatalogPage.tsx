import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { Plus, Search, FlaskConical } from 'lucide-react'
import toast from 'react-hot-toast'
import { testCatalogApi } from '../../api/testCatalog'
import apiClient from '../../api/client'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { useDebounce } from '../../hooks/useDebounce'
import { usePagination } from '../../hooks/usePagination'
import { useAuth } from '../../context/AuthContext'
import { formatCurrency } from '../../utils/formatters'
import type { DiagnosticTest, PaginatedResponse } from '../../types'

interface TestForm {
  laboratory: string
  category: string
  code: string
  name: string
  sample_type: string
  result_type: string
  unit: string
  price: string
  processing_time_hours: number
  methodology: string
}

export default function TestCatalogPage() {
  const { hasAnyRole } = useAuth()
  const queryClient = useQueryClient()
  const [search, setSearch] = useState('')
  const [showModal, setShowModal] = useState(false)
  const debouncedSearch = useDebounce(search)
  const { page, pageSize, setPage, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<DiagnosticTest>>({
    queryKey: ['diagnostic-tests', debouncedSearch, page, pageSize],
    queryFn: () =>
      testCatalogApi.listTests({ search: debouncedSearch, page, page_size: pageSize }),
  })

  const { data: categories } = useQuery({
    queryKey: ['test-categories'],
    queryFn: () => testCatalogApi.listCategories().then((r) => r.results ?? r.data ?? []),
  })

  const { data: labsData } = useQuery({
    queryKey: ['laboratories'],
    queryFn: () => apiClient.get('/laboratory/').then((r) => r.data?.results ?? []),
    enabled: showModal,
  })

  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm<TestForm>()

  const createMutation = useMutation({
    mutationFn: (payload: TestForm) => testCatalogApi.createTest(payload),
    onSuccess: () => {
      toast.success('Diagnostic test added to catalog.')
      queryClient.invalidateQueries({ queryKey: ['diagnostic-tests'] })
      setShowModal(false)
      reset()
    },
    onError: () => toast.error('Failed to add diagnostic test.'),
  })

  const tests = data?.results ?? []
  const canManage = hasAnyRole(['super_admin', 'lab_admin'])

  return (
    <div>
      <PageHeader
        title="Test Catalog"
        subtitle="Browse diagnostic tests, specimen requirements, and pricing."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Test Catalog' }]}
        actions={
          canManage ? (
            <button className="btn-primary btn-sm" onClick={() => setShowModal(true)}>
              <Plus size={15} /> Add Test
            </button>
          ) : null
        }
      />

      <div className="card p-4 mb-4">
        <div className="relative max-w-md">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
          <input
            type="search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            placeholder="Search by test name or code..."
            className="form-input pl-9"
          />
        </div>
      </div>

      {isLoading ? (
        <PageLoader />
      ) : tests.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<FlaskConical size={40} className="text-neutral-300" />}
            title="No diagnostic tests found"
            message="Add tests to the catalog to enable test ordering."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Code</th>
                <th>Test Name</th>
                <th>Category</th>
                <th>Sample Type</th>
                <th>TAT (hrs)</th>
                <th>Price</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {tests.map((test) => (
                <tr key={test.id}>
                  <td className="font-mono text-xs text-neutral-500">{test.code}</td>
                  <td className="font-medium text-neutral-900">{test.name}</td>
                  <td>{test.category_name}</td>
                  <td className="capitalize">{test.sample_type}</td>
                  <td>{test.processing_time_hours}h</td>
                  <td className="font-medium">{formatCurrency(test.price)}</td>
                  <td>
                    <StatusBadge status={test.is_active ? 'active' : 'inactive'} label={test.is_active ? 'Active' : 'Inactive'} />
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

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Add Diagnostic Test" size="lg">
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
              <label className="form-label">Category</label>
              <select className="form-select" {...register('category', { required: true })}>
                <option value="">Select category</option>
                {(categories || []).map((c: { id: string; name: string }) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="form-label">Test Code</label>
              <input className="form-input" placeholder="e.g. CBC" {...register('code', { required: true })} />
            </div>
            <div>
              <label className="form-label">Test Name</label>
              <input className="form-input" placeholder="Complete Blood Count" {...register('name', { required: true })} />
            </div>
            <div>
              <label className="form-label">Sample Type</label>
              <select className="form-select" {...register('sample_type')}>
                <option value="blood">Blood</option>
                <option value="serum">Serum</option>
                <option value="plasma">Plasma</option>
                <option value="urine">Urine</option>
                <option value="stool">Stool</option>
                <option value="swab">Swab</option>
              </select>
            </div>
            <div>
              <label className="form-label">Result Type</label>
              <select className="form-select" {...register('result_type')}>
                <option value="numeric">Numeric</option>
                <option value="text">Text</option>
                <option value="qualitative">Qualitative</option>
              </select>
            </div>
            <div>
              <label className="form-label">Unit</label>
              <input className="form-input" placeholder="mg/dL" {...register('unit')} />
            </div>
            <div>
              <label className="form-label">Price</label>
              <input type="number" step="0.01" className="form-input" {...register('price', { required: true })} />
            </div>
            <div>
              <label className="form-label">Processing Time (hours)</label>
              <input type="number" className="form-input" defaultValue={6} {...register('processing_time_hours')} />
            </div>
            <div>
              <label className="form-label">Methodology</label>
              <input className="form-input" placeholder="Spectrophotometry" {...register('methodology')} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" className="btn-secondary btn-sm" onClick={() => setShowModal(false)}>Cancel</button>
            <button type="submit" className="btn-primary btn-sm" disabled={isSubmitting}>Create Test</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
