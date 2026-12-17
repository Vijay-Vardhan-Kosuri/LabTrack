import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import EmptyState from '../../components/ui/EmptyState'

describe('EmptyState', () => {
  it('renders title, message, and optional action', () => {
    render(
      <EmptyState
        title="No records"
        message="Nothing found."
        action={<button>Add New</button>}
      />
    )
    expect(screen.getByText('No records')).toBeInTheDocument()
    expect(screen.getByText('Nothing found.')).toBeInTheDocument()
    expect(screen.getByText('Add New')).toBeInTheDocument()
  })
})
