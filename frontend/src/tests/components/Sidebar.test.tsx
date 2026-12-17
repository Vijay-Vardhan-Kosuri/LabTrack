import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider } from '../../context/AuthContext'
import Sidebar from '../../components/layout/Sidebar'

describe('Sidebar', () => {
  it('renders LabTrack brand title when expanded', () => {
    const qc = new QueryClient()
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AuthProvider>
            <Sidebar collapsed={false} />
          </AuthProvider>
        </MemoryRouter>
      </QueryClientProvider>
    )
    expect(screen.getByText('LabTrack')).toBeInTheDocument()
    expect(screen.getByText('Lab Management')).toBeInTheDocument()
  })
})
