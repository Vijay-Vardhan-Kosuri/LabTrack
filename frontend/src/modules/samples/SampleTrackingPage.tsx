import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, Activity } from 'lucide-react'
import { samplesApi } from '../../api/samples'
import PageHeader from '../../components/ui/PageHeader'
import StatusBadge from '../../components/ui/StatusBadge'
import EmptyState from '../../components/ui/EmptyState'
import { PageLoader } from '../../components/ui/LoadingSpinner'
import { formatDateTime } from '../../utils/formatters'
import type { Sample, SampleTrackingEvent } from '../../types'

export default function SampleTrackingPage() {
  const [barcode, setBarcode] = useState('')
  const [searchedBarcode, setSearchedBarcode] = useState('')
  const [selectedSample, setSelectedSample] = useState<Sample | null>(null)

  const { data: scanResult, isFetching } = useQuery({
    queryKey: ['sample-scan', searchedBarcode],
    queryFn: () => samplesApi.list({ search: searchedBarcode }).then((r) => ({ data: r.results?.[0] ?? null })),
    enabled: !!searchedBarcode,
  })

  const { data: historyData } = useQuery<{ results: SampleTrackingEvent[] }>({
    queryKey: ['sample-history', selectedSample?.id || scanResult?.data?.id],
    queryFn: () => samplesApi.getTrackingEvents((selectedSample?.id || scanResult?.data?.id)!),
    enabled: !!(selectedSample?.id || scanResult?.data?.id),
  })

  const { data: recentSamples, isLoading } = useQuery({
    queryKey: ['samples-recent'],
    queryFn: () => samplesApi.list({ page_size: 15 }).then((r) => r.results ?? []),
  })

  const activeSample: Sample | null = scanResult?.data || selectedSample
  const events = historyData?.results ?? []

  return (
    <div>
      <PageHeader
        title="Sample Tracking"
        subtitle="Scan sample barcodes and inspect chain-of-custody lifecycle events."
        breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Sample Tracking' }]}
      />

      <div className="card p-4 mb-6">
        <form
          onSubmit={(e) => {
            e.preventDefault()
            setSelectedSample(null)
            setSearchedBarcode(barcode.trim())
          }}
          className="flex gap-3 max-w-lg"
        >
          <div className="relative flex-1">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400" />
            <input
              className="form-input pl-9"
              placeholder="Enter or scan sample barcode..."
              value={barcode}
              onChange={(e) => setBarcode(e.target.value)}
            />
          </div>
          <button type="submit" className="btn-primary btn-sm" disabled={isFetching}>
            Track
          </button>
        </form>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-neutral-800 mb-4">Recent Samples</h3>
          {isLoading ? (
            <PageLoader />
          ) : (recentSamples || []).length === 0 ? (
            <EmptyState title="No samples" message="No sample records available." />
          ) : (
            <div className="divide-y divide-neutral-100">
              {(recentSamples || []).map((s: Sample) => (
                <button
                  key={s.id}
                  onClick={() => {
                    setSearchedBarcode('')
                    setSelectedSample(s)
                  }}
                  className={`w-full text-left py-3 px-2 rounded hover:bg-neutral-50 flex items-center justify-between ${
                    activeSample?.id === s.id ? 'bg-primary-50' : ''
                  }`}
                >
                  <div>
                    <p className="font-mono text-xs font-medium text-neutral-900">{s.sample_id}</p>
                    <p className="text-xs text-neutral-500">{s.patient_name} &middot; {s.sample_type}</p>
                  </div>
                  <StatusBadge status={s.status} />
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="card p-5">
          <h3 className="text-sm font-semibold text-neutral-800 mb-4">Chain of Custody</h3>
          {!activeSample ? (
            <EmptyState
              icon={<Activity size={36} className="text-neutral-300" />}
              title="Select a sample"
              message="Click a sample or scan a barcode to view tracking history."
            />
          ) : (
            <div>
              <div className="bg-neutral-50 rounded-lg p-3 mb-4 text-sm flex items-center justify-between">
                <div>
                  <p className="font-mono font-semibold text-neutral-900">{activeSample.sample_id}</p>
                  <p className="text-xs text-neutral-500">Barcode: {activeSample.barcode}</p>
                </div>
                <StatusBadge status={activeSample.status} />
              </div>

              {events.length === 0 ? (
                <p className="text-xs text-neutral-400">No tracking events recorded yet.</p>
              ) : (
                <ol className="space-y-3 border-l-2 border-primary-200 pl-4 ml-2">
                  {events.map((ev) => (
                    <li key={ev.id} className="text-sm">
                      <div className="flex items-center justify-between">
                        <StatusBadge status={ev.to_status} />
                        <span className="text-xs text-neutral-400">{formatDateTime(ev.event_at)}</span>
                      </div>
                      {ev.location && <p className="text-xs text-neutral-600 mt-1">Location: {ev.location}</p>}
                      {ev.notes && <p className="text-xs text-neutral-500 mt-0.5">{ev.notes}</p>}
                    </li>
                  ))}
                </ol>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
