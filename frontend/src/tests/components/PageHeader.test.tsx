import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import PageHeader from '../../components/ui/PageHeader'

describe('PageHeader', () => {
  it('renders title, subtitle, and breadcrumbs', () => {
    render(
      <MemoryRouter>
        <PageHeader
          title="Patients"
          subtitle="Manage patient records"
          breadcrumbs={[{ label: 'Dashboard', to: '/dashboard' }, { label: 'Patients' }]}
        />
      </MemoryRouter>
    )
    expect(screen.getByRole('heading', { name: 'Patients' })).toBeInTheDocument()
    expect(screen.getByText('Manage patient records')).toBeInTheDocument()
    expect(screen.getByText('Dashboard')).toBeInTheDocument()
  })
})
