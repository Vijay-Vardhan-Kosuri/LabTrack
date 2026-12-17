import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider } from '../../context/AuthContext'
import Header from '../../components/layout/Header'

describe('Header', () => {
  it('renders menu toggle button and triggers callback', () => {
    const onToggle = vi.fn()
    const qc = new QueryClient()
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AuthProvider>
            <Header onToggleSidebar={onToggle} />
          </AuthProvider>
        </MemoryRouter>
      </QueryClientProvider>
    )
    const buttons = screen.getAllByRole('button')
    fireEvent.click(buttons[0])
    expect(onToggle).toHaveBeenCalled()
  })
})
