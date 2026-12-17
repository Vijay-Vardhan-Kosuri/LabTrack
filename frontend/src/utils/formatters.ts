import { format, parseISO, formatDistanceToNow } from 'date-fns'

export function formatDate(dateStr: string | null | undefined): string {
  if (!dateStr) return '—'
  try {
    return format(parseISO(dateStr), 'dd MMM yyyy')
  } catch {
    return dateStr
  }
}

export function formatDateTime(dateStr: string | null | undefined): string {
  if (!dateStr) return '—'
  try {
    return format(parseISO(dateStr), 'dd MMM yyyy, HH:mm')
  } catch {
    return dateStr
  }
}

export function formatTimeAgo(dateStr: string | null | undefined): string {
  if (!dateStr) return '—'
  try {
    return formatDistanceToNow(parseISO(dateStr), { addSuffix: true })
  } catch {
    return dateStr
  }
}

export function formatCurrency(amount: string | number | null | undefined, currency = 'INR'): string {
  if (amount === null || amount === undefined || amount === '') return '—'
  const num = typeof amount === 'string' ? parseFloat(amount) : amount
  if (isNaN(num)) return '—'
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency,
    minimumFractionDigits: 2,
  }).format(num)
}

export function formatPhone(phone: string | null | undefined): string {
  if (!phone) return '—'
  return phone
}

type BadgeVariant = 'green' | 'blue' | 'yellow' | 'red' | 'gray' | 'purple' | 'orange'

const statusColorMap: Record<string, BadgeVariant> = {
  // Order statuses
  pending: 'yellow',
  confirmed: 'blue',
  sample_collection: 'purple',
  processing: 'blue',
  completed: 'green',
  cancelled: 'gray',

  // Invoice statuses
  draft: 'gray',
  issued: 'blue',
  paid: 'green',
  partially_paid: 'yellow',
  overdue: 'red',
  refunded: 'purple',

  // Sample statuses
  collection_requested: 'yellow',
  collection_assigned: 'blue',
  collected: 'blue',
  received: 'purple',
  accepted: 'blue',
  rejected: 'red',
  recollection_required: 'orange',
  archived: 'gray',

  // Result statuses
  entered: 'blue',
  submitted: 'purple',
  under_review: 'yellow',
  approved: 'green',
  corrected: 'orange',
  in_progress: 'blue',

  // Report statuses
  pending_approval: 'yellow',
  released: 'green',

  // Equipment statuses
  active: 'green',
  under_maintenance: 'yellow',
  out_of_service: 'red',
  decommissioned: 'gray',

  // Appointment statuses
  scheduled: 'blue',
  checked_in: 'purple',
  no_show: 'red',

  // General
  active_status: 'green',
  inactive: 'gray',
  failed: 'red',
  success: 'green',
  passed: 'green',
  low: 'yellow',
  high: 'red',
  normal: 'green',
  critical_low: 'red',
  critical_high: 'red',
  abnormal: 'red',
}

export function getStatusColor(status: string): BadgeVariant {
  return statusColorMap[status?.toLowerCase()] ?? 'gray'
}

export function getStatusLabel(status: string): string {
  if (!status) return '—'
  return status
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (c) => c.toUpperCase())
}

export function truncate(str: string, maxLength: number): string {
  if (str.length <= maxLength) return str
  return str.slice(0, maxLength) + '…'
}

export function cn(...classes: (string | undefined | null | false)[]): string {
  return classes.filter(Boolean).join(' ')
}
