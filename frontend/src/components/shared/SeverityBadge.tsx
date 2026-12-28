'use client'
import { severityColor, severityLabel } from '@/lib/utils'

interface SeverityBadgeProps {
  severity: number
  showLabel?: boolean
  size?: 'sm' | 'md'
}

export function SeverityBadge({ severity, showLabel = true, size = 'md' }: SeverityBadgeProps) {
  const colorClass = severityColor(severity)
  const label = severityLabel(severity)
  const sizeClass = size === 'sm' ? 'text-xs px-1.5 py-0.5' : 'text-xs px-2 py-1'

  return (
    <span className={`inline-flex items-center gap-1 rounded-full font-semibold ${colorClass} ${sizeClass}`}>
      <span className="font-bold">{severity}</span>
      {showLabel && <span>·</span>}
      {showLabel && <span>{label}</span>}
    </span>
  )
}
