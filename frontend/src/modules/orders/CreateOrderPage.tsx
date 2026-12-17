import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Plus, Trash2, Search } from 'lucide-react'
import toast from 'react-hot-toast'
import { testCatalogApi } from '../../api/testCatalog'
import { patientsApi } from '../../api/patients'
import PageHeader from '../../components/ui/PageHeader'
import { useDebounce } from '../../hooks/useDebounce'
import { formatCurrency } from '../../utils/formatters'
import type { DiagnosticTest, Patient } from '../../types'

interface CartItem {
  id: string
  name: string
  price: number
  type: 'test' | 'package'
}

export default function CreateOrderPage() {
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const [step, setStep] = useState(1)
  const [selectedPatient, setSelectedPatient] = useState<Patient | null>(null)
  const [patientSearch, setPatientSearch] = useState('')
  const [testSearch, setTestSearch] = useState('')
  const [cart, setCart] = useState<CartItem[]>([])
  const [priority, setPriority] = useState('routine')
  const [clinicalNotes, setClinicalNotes] = useState('')

  const debouncedPatientSearch = useDebounce(patientSearch)
  const debouncedTestSearch = useDebounce(testSearch)

  const { data: patientsData } = useQuery({
    queryKey: ['patients-search', debouncedPatientSearch],
    queryFn: () => patientsApi.list({ search: debouncedPatientSearch, page_size: 10 }).then((r) => r.results ?? []),
    enabled: debouncedPatientSearch.length > 1,
  })

  const { data: testsData } = useQuery({
    queryKey: ['tests-search', debouncedTestSearch],
    queryFn: () => testCatalogApi.listTests({ search: debouncedTestSearch, is_active: true, page_size: 20 }).then((r) => r.results ?? []),
  })

  const { data: labsData } = useQuery({
    queryKey: ['laboratories'],
    queryFn: () => import('../../api/client').then(({ default: api }) => api.get('/laboratory/').then((r) => r.data?.results ?? [])),
  })

  const createMutation = useMutation({
    mutationFn: (orderData: unknown) => testCatalogApi.createOrder(orderData),
    onSuccess: (result: { data?: { id: string }; id?: string }) => {
      toast.success('Order created successfully.')
      navigate(`/orders/${result?.data?.id || result?.id}`)
    },
    onError: () => toast.error('Failed to create order.'),
  })

  const addToCart = (test: DiagnosticTest) => {
    if (cart.find((i) => i.id === test.id)) return
    setCart((prev) => [...prev, { id: test.id, name: test.name, price: parseFloat(test.price), type: 'test' }])
  }

  const removeFromCart = (id: string) => setCart((prev) => prev.filter((i) => i.id !== id))

  const totalAmount = cart.reduce((sum, item) => sum + item.price, 0)

  const handleSubmit = () => {
    if (!selectedPatient) return
    const labs = labsData || []
    const labId = labs[0]?.id
    if (!labId) { toast.error('No laboratory configured.'); return }

    createMutation.mutate({
      laboratory: labId,
      patient: selectedPatient.id,
      priority,
      clinical_notes: clinicalNotes,
      items: cart.map((item) => ({
        item_type: item.type,
        test_id: item.type === 'test' ? item.id : undefined,
        package_id: item.type === 'package' ? item.id : undefined,
        quantity: 1,
      })),
    })
  }

  return (
    <div>
      <PageHeader
        title="New Test Order"
        breadcrumbs={[
          { label: 'Dashboard', to: '/dashboard' },
          { label: 'Test Orders', to: '/orders' },
          { label: 'New Order' },
        ]}
      />

      {/* Steps */}
      <div className="flex gap-1 mb-6">
        {['Select Patient', 'Add Tests', 'Review & Confirm'].map((label, i) => (
          <div key={i} className={`flex items-center gap-2 px-3 py-1.5 rounded text-xs font-medium ${step === i + 1 ? 'bg-primary-100 text-primary-700' : 'text-neutral-400'}`}>
            <span className={`w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold ${step === i + 1 ? 'bg-primary-600 text-white' : 'bg-neutral-200 text-neutral-500'}`}>{i + 1}</span>
            {label}
          </div>
        ))}
      </div>

      {/* Step 1: Select patient */}
      {step === 1 && (
        <div className="card p-5 max-w-xl">
          <h3 className="text-sm font-semibold text-neutral-700 mb-4">Search and select patient</h3>
          <div className="relative mb-4">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
            <input
              className="form-input pl-9"
              placeholder="Search by name, ID, or phone..."
              value={patientSearch}
              onChange={(e) => setPatientSearch(e.target.value)}
            />
          </div>

          {patientsData && patientsData.length > 0 && (
            <div className="border border-neutral-200 rounded-md divide-y divide-neutral-100 mb-4">
              {patientsData.map((p: Patient) => (
                <button
                  key={p.id}
                  onClick={() => setSelectedPatient(p)}
                  className={`w-full text-left px-4 py-3 hover:bg-neutral-50 transition-colors ${selectedPatient?.id === p.id ? 'bg-primary-50' : ''}`}
                >
                  <p className="font-medium text-sm text-neutral-900">{p.full_name}</p>
                  <p className="text-xs text-neutral-500">{p.patient_id} &middot; {p.phone} &middot; {p.age}yr</p>
                </button>
              ))}
            </div>
          )}

          {selectedPatient && (
            <div className="bg-primary-50 border border-primary-200 rounded-md p-3 mb-4 text-sm">
              <p className="font-semibold text-primary-900">{selectedPatient.full_name}</p>
              <p className="text-primary-700">{selectedPatient.patient_id} &middot; {selectedPatient.gender} &middot; {selectedPatient.age} years</p>
            </div>
          )}

          <div className="flex gap-2">
            <button className="btn-primary" onClick={() => setStep(2)} disabled={!selectedPatient}>Next: Add Tests</button>
          </div>
        </div>
      )}

      {/* Step 2: Add tests */}
      {step === 2 && (
        <div className="grid grid-cols-5 gap-5">
          <div className="col-span-3 card p-5">
            <h3 className="text-sm font-semibold text-neutral-700 mb-4">Search and add tests</h3>
            <div className="relative mb-4">
              <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
              <input
                className="form-input pl-9"
                placeholder="Search tests by name or code..."
                value={testSearch}
                onChange={(e) => setTestSearch(e.target.value)}
              />
            </div>
            <div className="max-h-96 overflow-y-auto scrollbar-thin">
              {(testsData || []).map((test: DiagnosticTest) => (
                <div key={test.id} className="flex items-center justify-between py-2.5 border-b border-neutral-100 last:border-0">
                  <div>
                    <p className="text-sm font-medium text-neutral-900">{test.name}</p>
                    <p className="text-xs text-neutral-500">{test.code} &middot; {test.category_name}</p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-semibold text-neutral-700">{formatCurrency(test.price)}</span>
                    <button
                      onClick={() => addToCart(test)}
                      disabled={!!cart.find((i) => i.id === test.id)}
                      className="btn-primary btn-sm disabled:opacity-40"
                    >
                      <Plus size={13} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="col-span-2 space-y-4">
            <div className="card p-5">
              <h3 className="text-sm font-semibold text-neutral-700 mb-3">Cart ({cart.length})</h3>
              {cart.length === 0 ? (
                <p className="text-xs text-neutral-400">No tests added yet.</p>
              ) : (
                <div className="space-y-2 mb-3">
                  {cart.map((item) => (
                    <div key={item.id} className="flex items-center justify-between text-sm">
                      <span className="flex-1 truncate pr-2">{item.name}</span>
                      <span className="text-neutral-700 font-medium mr-2">{formatCurrency(item.price)}</span>
                      <button onClick={() => removeFromCart(item.id)} className="text-danger-500 hover:text-danger-700">
                        <Trash2 size={13} />
                      </button>
                    </div>
                  ))}
                </div>
              )}
              <div className="border-t border-neutral-100 pt-2 flex justify-between text-sm font-semibold">
                <span>Total</span>
                <span>{formatCurrency(totalAmount)}</span>
              </div>
            </div>

            <div className="flex gap-2">
              <button className="btn-secondary btn-sm" onClick={() => setStep(1)}>Back</button>
              <button className="btn-primary btn-sm" onClick={() => setStep(3)} disabled={cart.length === 0}>Review</button>
            </div>
          </div>
        </div>
      )}

      {/* Step 3: Review */}
      {step === 3 && (
        <div className="max-w-2xl space-y-5">
          <div className="card p-5">
            <h3 className="text-sm font-semibold text-neutral-700 mb-4">Order Summary</h3>
            <div className="text-sm space-y-2 mb-4">
              <div className="flex justify-between"><span className="text-neutral-500">Patient</span><span className="font-medium">{selectedPatient?.full_name}</span></div>
              <div className="flex justify-between"><span className="text-neutral-500">Tests</span><span className="font-medium">{cart.length} test(s)</span></div>
              <div className="flex justify-between font-semibold"><span>Total</span><span>{formatCurrency(totalAmount)}</span></div>
            </div>

            <div className="space-y-3">
              <div>
                <label className="form-label">Priority</label>
                <select className="form-select" value={priority} onChange={(e) => setPriority(e.target.value)}>
                  <option value="routine">Routine</option>
                  <option value="urgent">Urgent</option>
                  <option value="stat">STAT</option>
                </select>
              </div>
              <div>
                <label className="form-label">Clinical notes</label>
                <textarea className="form-textarea w-full" rows={3} value={clinicalNotes} onChange={(e) => setClinicalNotes(e.target.value)} />
              </div>
            </div>
          </div>

          <div className="flex gap-2">
            <button className="btn-secondary" onClick={() => setStep(2)}>Back</button>
            <button
              className="btn-primary"
              onClick={handleSubmit}
              disabled={createMutation.isPending}
            >
              {createMutation.isPending ? 'Creating...' : 'Confirm Order'}
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
