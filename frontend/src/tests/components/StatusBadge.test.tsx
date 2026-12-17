import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import StatusBadge from '../../components/ui/StatusBadge'

describe('StatusBadge', () => {
  it('renders formatted status label by default', () => {
    render(<StatusBadge status="partially_paid" />)
    expect(screen.getByText('Partially Paid')).toBeInTheDocument()
  })

  it('renders custom label when provided', () => {
    render(<StatusBadge status="active" label="Operational" />)
    expect(screen.getByText('Operational')).toBeInTheDocument()
  })
})
