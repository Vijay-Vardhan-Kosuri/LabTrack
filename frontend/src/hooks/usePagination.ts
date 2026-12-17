import { useState, useCallback } from 'react'

interface PaginationState {
  page: number
  pageSize: number
}

interface UsePaginationReturn extends PaginationState {
  setPage: (page: number) => void
  setPageSize: (size: number) => void
  nextPage: () => void
  prevPage: () => void
  reset: () => void
}

export function usePagination(initialPage = 1, initialPageSize = 25): UsePaginationReturn {
  const [state, setState] = useState<PaginationState>({
    page: initialPage,
    pageSize: initialPageSize,
  })

  const setPage = useCallback((page: number) => {
    setState((prev) => ({ ...prev, page }))
  }, [])

  const setPageSize = useCallback((pageSize: number) => {
    setState({ page: 1, pageSize })
  }, [])

  const nextPage = useCallback(() => {
    setState((prev) => ({ ...prev, page: prev.page + 1 }))
  }, [])

  const prevPage = useCallback(() => {
    setState((prev) => ({ ...prev, page: Math.max(1, prev.page - 1) }))
  }, [])

  const reset = useCallback(() => {
    setState({ page: initialPage, pageSize: initialPageSize })
  }, [initialPage, initialPageSize])

  return { ...state, setPage, setPageSize, nextPage, prevPage, reset }
}
