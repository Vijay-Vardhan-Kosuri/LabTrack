import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider } from '../../context/AuthContext'
import TestOrdersPage from '../../modules/orders/TestOrdersPage'

describe('TestOrdersPage', () => {
  it('renders Test Orders heading and filters', () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AuthProvider>
            <TestOrdersPage />
          </AuthProvider>
        </MemoryRouter>
      </QueryClientProvider>
    )
    expect(screen.getByRole('heading', { name: 'Test Orders' })).toBeInTheDocument()
    expect(screen.getByPlaceholderText(/Search by order ID or patient/i)).toBeInTheDocument()
  })
})
