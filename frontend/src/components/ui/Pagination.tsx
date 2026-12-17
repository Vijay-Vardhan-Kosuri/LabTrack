interface PaginationProps {
  page: number
  totalPages: number
  totalCount?: number
  onPrev: () => void
  onNext: () => void
}

export default function Pagination({
  page,
  totalPages,
  totalCount,
  onPrev,
  onNext,
}: PaginationProps) {
  if (totalPages <= 1) return null

  return (
    <div className="mt-4 flex items-center justify-between text-sm text-neutral-600">
      <span>
        Page {page} of {totalPages}
        {totalCount !== undefined ? ` · ${totalCount} total` : ''}
      </span>
      <div className="flex gap-2">
        <button
          type="button"
          onClick={onPrev}
          disabled={page <= 1}
          className="btn-secondary btn-sm disabled:opacity-40"
        >
          Previous
        </button>
        <button
          type="button"
          onClick={onNext}
          disabled={page >= totalPages}
          className="btn-secondary btn-sm disabled:opacity-40"
        >
          Next
        </button>
      </div>
    </div>
  )
}
