import { describe, it, expect } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import RegisterPage from '../../modules/auth/RegisterPage'

describe('RegisterPage', () => {
  it('validates required registration fields', async () => {
    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>
    )
    expect(screen.getByText('Patient registration')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /create account/i }))
    expect(await screen.findByText(/First name is required/i)).toBeInTheDocument()
  })
})
