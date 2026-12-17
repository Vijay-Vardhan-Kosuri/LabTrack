import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { Plus, Package, AlertTriangle } from 'lucide-react'
import toast from 'react-hot-toast'
import { inventoryApi } from '../../api/inventory'
import apiClient from '../../api/client'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import Modal from '../../components/ui/Modal'
import Pagination from '../../components/ui/Pagination'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { usePagination } from '../../hooks/usePagination'
import type { InventoryItem, PaginatedResponse } from '../../types'

interface ItemForm {
  laboratory: string
  item_code: string
  name: string
  category: string
  unit_of_measure: string
  minimum_stock_level: number
}

export default function InventoryPage() {
  const queryClient = useQueryClient()
  const [showCreate, setShowCreate] = useState(false)
  const { page, pageSize, prevPage, nextPage } = usePagination()

  const { data, isLoading } = useQuery<PaginatedResponse<InventoryItem>>({
    queryKey: ['inventory-items', page, pageSize],
    queryFn: () => inventoryApi.listItems({ page, page_size: pageSize }),
  })

  const { data: labsData } = useQuery({
    queryKey: ['laboratories'],
    queryFn: () => apiClient.get('/laboratory/').then((r) => r.data?.results ?? []),
    enabled: showCreate,
  })

  const { register, handleSubmit, reset, formState: { isSubmitting } } = useForm<ItemForm>()

  const createMutation = useMutation({
    mutationFn: (payload: ItemForm) => inventoryApi.createItem(payload),
    onSuccess: () => {
      toast.success('Inventory item created.')
      queryClient.invalidateQueries({ queryKey: ['inventory-items'] })
      setShowCreate(false)
      reset()
    },
    onError: () => toast.error('Failed to create inventory item.'),
  })

  const items = data?.results ?? []
  const lowStockCount = items.filter((i) => i.low_stock_alert).length

  return (
    <div>
      <PageHeader
        title="Inventory Management"
        subtitle="Manage reagents, consumables, batch expiry, and stock levels."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Inventory' }]}
        actions={
          <button className="btn-primary btn-sm" onClick={() => setShowCreate(true)}>
            <Plus size={15} /> Add Item
          </button>
        }
      />

      {lowStockCount > 0 && (
        <div className="bg-warning-50 border border-warning-200 rounded-lg p-3.5 mb-4 flex items-center gap-3 text-sm text-warning-800">
          <AlertTriangle size={18} className="text-warning-600 flex-shrink-0" />
          <span>{lowStockCount} inventory item(s) are at or below their reorder level.</span>
        </div>
      )}

      {isLoading ? (
        <PageLoader />
      ) : items.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<Package size={40} className="text-neutral-300" />}
            title="No inventory items"
            message="Add reagents and consumables to track stock and batch expiry."
          />
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Code</th>
                <th>Item Name</th>
                <th>Category</th>
                <th>Current Stock</th>
                <th>Reorder Level</th>
                <th>Stock Status</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td className="font-mono text-xs text-neutral-500">{item.item_code}</td>
                  <td className="font-medium text-neutral-900">{item.name}</td>
                  <td className="capitalize">{item.category}</td>
                  <td className="font-medium">{item.current_stock_quantity} {item.unit_of_measure}</td>
                  <td className="text-neutral-500">{item.minimum_stock_level} {item.unit_of_measure}</td>
                  <td>
                    <StatusBadge
                      status={item.low_stock_alert ? 'low' : 'active'}
                      label={item.low_stock_alert ? 'Low Stock' : 'In Stock'}
                    />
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

      <Modal isOpen={showCreate} onClose={() => setShowCreate(false)} title="Add Inventory Item">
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
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="form-label">Item Code</label>
              <input className="form-input" placeholder="RGT-001" {...register('item_code', { required: true })} />
            </div>
            <div>
              <label className="form-label">Category</label>
              <select className="form-select" {...register('category')}>
                <option value="reagent">Reagent</option>
                <option value="consumable">Consumable</option>
                <option value="kit">Test Kit</option>
                <option value="control">Control Material</option>
              </select>
            </div>
          </div>
          <div>
            <label className="form-label">Item Name</label>
            <input className="form-input" {...register('name', { required: true })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="form-label">Unit</label>
              <input className="form-input" placeholder="mL / boxes" {...register('unit_of_measure', { required: true })} />
            </div>
            <div>
              <label className="form-label">Reorder Level</label>
              <input type="number" className="form-input" defaultValue={10} {...register('minimum_stock_level')} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" className="btn-secondary btn-sm" onClick={() => setShowCreate(false)}>Cancel</button>
            <button type="submit" className="btn-primary btn-sm" disabled={isSubmitting}>Add Item</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
