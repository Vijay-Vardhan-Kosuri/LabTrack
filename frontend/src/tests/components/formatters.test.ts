import { describe, it, expect } from 'vitest'
import { formatCurrency, formatDate, getStatusColor, getStatusLabel, truncate } from '../../utils/formatters'

describe('formatters', () => {
  it('formats currency in INR', () => {
    expect(formatCurrency(500)).toContain('500.00')
    expect(formatCurrency(null)).toBe('—')
  })

  it('formats dates and status labels', () => {
    expect(formatDate('2026-12-14')).toBe('14 Dec 2026')
    expect(getStatusLabel('collection_requested')).toBe('Collection Requested')
    expect(getStatusColor('paid')).toBe('green')
    expect(truncate('abcdef', 3)).toBe('abc…')
  })
})
