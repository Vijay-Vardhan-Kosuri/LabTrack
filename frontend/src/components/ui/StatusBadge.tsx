import { getStatusColor, getStatusLabel } from '../../utils/formatters'

interface StatusBadgeProps {
  status: string
  label?: string
  size?: 'sm' | 'md'
}

export default function StatusBadge({ status, label, size = 'md' }: StatusBadgeProps) {
  const color = getStatusColor(status)
  const displayLabel = label || getStatusLabel(status)
  const sizeClass = size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-2.5 py-0.5 text-xs'

  const colorClasses: Record<string, string> = {
    green: 'bg-lab-100 text-lab-700',
    blue: 'bg-primary-100 text-primary-700',
    yellow: 'bg-warning-100 text-warning-700',
    red: 'bg-danger-100 text-danger-700',
    gray: 'bg-neutral-100 text-neutral-600',
    purple: 'bg-purple-100 text-purple-700',
    orange: 'bg-orange-100 text-orange-700',
  }

  return (
    <span className={`inline-flex items-center rounded-full font-medium ${sizeClass} ${colorClasses[color] || colorClasses.gray}`}>
      {displayLabel}
    </span>
  )
}
