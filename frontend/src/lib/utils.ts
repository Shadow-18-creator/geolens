export function formatCurrency(value?: number | null, compact = true): string {
  if (value == null) return 'N/A'
  if (compact && Math.abs(value) >= 1e12) return `$${(value / 1e12).toFixed(1)}T`
  if (compact && Math.abs(value) >= 1e9) return `$${(value / 1e9).toFixed(1)}B`
  if (compact && Math.abs(value) >= 1e6) return `$${(value / 1e6).toFixed(1)}M`
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
}

export function formatPercent(value?: number | null, decimals = 1): string {
  if (value == null) return 'N/A'
  const prefix = value >= 0 ? '+' : ''
  return `${prefix}${value.toFixed(decimals)}%`
}

export function formatMultiple(value?: number | null): string {
  if (value == null) return 'N/M'
  return `${value.toFixed(1)}x`
}

export function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

export function formatRelativeTime(dateStr: string): string {
  const date = new Date(dateStr)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffMins < 1) return 'just now'
  if (diffMins < 60) return `${diffMins}m ago`
  if (diffHours < 24) return `${diffHours}h ago`
  if (diffDays < 7) return `${diffDays}d ago`
  return formatDate(dateStr)
}

export function severityColor(severity: number): string {
  const colors: Record<number, string> = {
    1: 'bg-slate-600 text-slate-200',
    2: 'bg-blue-700 text-blue-100',
    3: 'bg-amber-600 text-amber-100',
    4: 'bg-orange-600 text-orange-100',
    5: 'bg-rose-600 text-rose-100',
  }
  return colors[severity] ?? 'bg-slate-600 text-slate-200'
}

export function severityLabel(severity: number): string {
  const labels: Record<number, string> = {
    1: 'Very Low',
    2: 'Low',
    3: 'Moderate',
    4: 'High',
    5: 'Critical',
  }
  return labels[severity] ?? 'Unknown'
}

export function directionColor(direction: string): string {
  const colors: Record<string, string> = {
    positive: 'text-emerald-400',
    negative: 'text-rose-400',
    mixed: 'text-amber-400',
    uncertain: 'text-slate-400',
  }
  return colors[direction] ?? 'text-slate-400'
}

export function directionBgColor(direction: string): string {
  const colors: Record<string, string> = {
    positive: 'bg-emerald-900/40 text-emerald-300 border border-emerald-700/40',
    negative: 'bg-rose-900/40 text-rose-300 border border-rose-700/40',
    mixed: 'bg-amber-900/40 text-amber-300 border border-amber-700/40',
    uncertain: 'bg-slate-800/40 text-slate-300 border border-slate-700/40',
  }
  return colors[direction] ?? 'bg-slate-800/40 text-slate-300'
}

export function exposureScoreColor(score: number): string {
  if (score < 30) return 'bg-emerald-500'
  if (score < 60) return 'bg-amber-500'
  return 'bg-rose-500'
}

export function cn(...classes: (string | undefined | null | false)[]): string {
  return classes.filter(Boolean).join(' ')
}
