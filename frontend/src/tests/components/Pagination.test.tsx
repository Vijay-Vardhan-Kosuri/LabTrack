import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import Pagination from '../../components/ui/Pagination'

describe('Pagination', () => {
  it('hides when totalPages is 1', () => {
    const { container } = render(
      <Pagination page={1} totalPages={1} onPrev={vi.fn()} onNext={vi.fn()} />
    )
    expect(container.firstChild).toBeNull()
  })

  it('disables previous on page 1 and calls onNext', () => {
    const onNext = vi.fn()
    render(<Pagination page={1} totalPages={3} totalCount={75} onPrev={vi.fn()} onNext={onNext} />)
    expect(screen.getByText('Previous')).toBeDisabled()
    fireEvent.click(screen.getByText('Next'))
    expect(onNext).toHaveBeenCalledTimes(1)
  })
})
