import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider } from '../../context/AuthContext'
import TechnicianWorkspacePage from '../../modules/laboratory/TechnicianWorkspacePage'

describe('TechnicianWorkspacePage', () => {
  it('renders Technician Workspace heading', () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AuthProvider>
            <TechnicianWorkspacePage />
          </AuthProvider>
        </MemoryRouter>
      </QueryClientProvider>
    )
    expect(screen.getByRole('heading', { name: 'Technician Workspace' })).toBeInTheDocument()
  })
})
