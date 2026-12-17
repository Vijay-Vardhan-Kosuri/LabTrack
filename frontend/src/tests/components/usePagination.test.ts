import { describe, it, expect } from 'vitest'
import { renderHook, act } from '@testing-library/react'
import { usePagination } from '../../hooks/usePagination'

describe('usePagination', () => {
  it('handles page navigation and reset', () => {
    const { result } = renderHook(() => usePagination(1, 25))
    expect(result.current.page).toBe(1)
    act(() => result.current.nextPage())
    expect(result.current.page).toBe(2)
    act(() => result.current.prevPage())
    expect(result.current.page).toBe(1)
  })
})
