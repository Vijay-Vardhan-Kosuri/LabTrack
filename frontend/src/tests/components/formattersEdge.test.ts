import { describe, it, expect } from 'vitest'
import { formatDateTime, formatPhone, cn } from '../../utils/formatters'

describe('formatters edge cases', () => {
  it('handles null and invalid dates safely', () => {
    expect(formatDateTime(null)).toBe('—')
    expect(formatDateTime('invalid-date')).toBe('invalid-date')
    expect(formatPhone(undefined)).toBe('—')
    expect(cn('a', false, 'b', undefined)).toBe('a b')
  })
})
