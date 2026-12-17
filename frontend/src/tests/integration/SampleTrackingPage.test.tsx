import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider } from '../../context/AuthContext'
import SampleTrackingPage from '../../modules/samples/SampleTrackingPage'

describe('SampleTrackingPage', () => {
  it('renders Sample Tracking heading and barcode input', () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AuthProvider>
            <SampleTrackingPage />
          </AuthProvider>
        </MemoryRouter>
      </QueryClientProvider>
    )
    expect(screen.getByRole('heading', { name: 'Sample Tracking' })).toBeInTheDocument()
    expect(screen.getByPlaceholderText(/Enter or scan sample barcode/i)).toBeInTheDocument()
  })
})
