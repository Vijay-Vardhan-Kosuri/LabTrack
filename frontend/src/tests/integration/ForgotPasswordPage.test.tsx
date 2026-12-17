import { describe, it, expect } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import ForgotPasswordPage from '../../modules/auth/ForgotPasswordPage'

describe('ForgotPasswordPage', () => {
  it('validates email input on submit', async () => {
    render(
      <MemoryRouter>
        <ForgotPasswordPage />
      </MemoryRouter>
    )
    expect(screen.getByText('Reset your password')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /send reset link/i }))
    expect(await screen.findByText(/Enter a valid email address/i)).toBeInTheDocument()
  })
})
