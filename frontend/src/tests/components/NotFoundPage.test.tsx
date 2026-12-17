import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import NotFoundPage from '../../modules/auth/NotFoundPage'

describe('NotFoundPage', () => {
  it('displays Page Not Found message and return link', () => {
    render(
      <MemoryRouter>
        <NotFoundPage />
      </MemoryRouter>
    )
    expect(screen.getByText('Page Not Found')).toBeInTheDocument()
    expect(screen.getByText('Return to Dashboard')).toHaveAttribute('href', '/dashboard')
  })
})
