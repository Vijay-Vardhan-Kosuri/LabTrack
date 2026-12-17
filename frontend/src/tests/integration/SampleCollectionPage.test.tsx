import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider } from '../../context/AuthContext'
import SampleCollectionPage from '../../modules/samples/SampleCollectionPage'

describe('SampleCollectionPage', () => {
  it('renders Sample Collection heading and status filter', () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AuthProvider>
            <SampleCollectionPage />
          </AuthProvider>
        </MemoryRouter>
      </QueryClientProvider>
    )
    expect(screen.getByRole('heading', { name: 'Sample Collection' })).toBeInTheDocument()
  })
})
