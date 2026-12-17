import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import DataTable from '../../components/tables/DataTable'

interface Row {
  id: string
  name: string
}

describe('DataTable', () => {
  it('renders headers, rows, and handles row clicks', () => {
    const onRowClick = vi.fn()
    const rows: Row[] = [
      { id: '1', name: 'Hemoglobin' },
      { id: '2', name: 'Glucose' },
    ]
    render(
      <DataTable
        columns={[{ key: 'name', header: 'Test Name', render: (r) => r.name }]}
        data={rows}
        keyExtractor={(r) => r.id}
        onRowClick={onRowClick}
      />
    )
    expect(screen.getByText('Test Name')).toBeInTheDocument()
    fireEvent.click(screen.getByText('Hemoglobin'))
    expect(onRowClick).toHaveBeenCalledWith(rows[0])
  })
})
