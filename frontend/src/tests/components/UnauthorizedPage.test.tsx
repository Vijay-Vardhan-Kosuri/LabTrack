import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import UnauthorizedPage from '../../modules/auth/UnauthorizedPage'

describe('UnauthorizedPage', () => {
  it('displays Access Denied message and link to dashboard', () => {
    render(
      <MemoryRouter>
        <UnauthorizedPage />
      </MemoryRouter>
    )
    expect(screen.getByText('Access Denied')).toBeInTheDocument()
    expect(screen.getByText('Back to Dashboard')).toHaveAttribute('href', '/dashboard')
  })
})
