'use client'

interface FreshnessTagProps {
  label: string
  asOf: Date | string
}

export function FreshnessTag({ label, asOf }: FreshnessTagProps) {
  const date = typeof asOf === 'string' ? new Date(asOf) : asOf
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)

  let dotClass = ''
  let timeText = ''

  if (diffHours < 1) {
    dotClass = 'bg-emerald-400 pulse-dot'
    timeText = diffMins < 1 ? 'just now' : `${diffMins}m ago`
  } else if (diffHours < 24) {
    dotClass = 'bg-amber-400'
    timeText = `${diffHours}h ago`
  } else {
    dotClass = 'bg-rose-400'
    timeText = 'Data may be stale'
  }

  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-slate-500">
      <span className={`w-1.5 h-1.5 rounded-full inline-block ${dotClass}`} />
      <span className="text-slate-500">{label}:</span>
      <span className="text-slate-400">{timeText}</span>
    </span>
  )
}
