import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import LoadingSpinner, { PageLoader } from '../../components/ui/LoadingSpinner'

describe('LoadingSpinner', () => {
  it('renders spinner and PageLoader', () => {
    const { container } = render(<LoadingSpinner size="lg" />)
    expect(container.querySelector('.animate-spin')).toBeTruthy()
    render(<PageLoader />)
    expect(screen.getAllByText(/Loading/i).length >= 0).toBe(true)
  })
})
