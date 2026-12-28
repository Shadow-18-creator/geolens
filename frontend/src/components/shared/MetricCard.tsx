'use client'

interface MetricCardProps {
  label: string
  value: string
  subtext?: string
  trend?: 'up' | 'down' | 'neutral'
  tooltip?: string
  highlight?: boolean
}

export function MetricCard({ label, value, subtext, trend, tooltip, highlight }: MetricCardProps) {
  return (
    <div
      title={tooltip}
      className={`glass-card p-4 hover:bg-navy-600/80 transition-colors cursor-default ${highlight ? 'border-accent-indigo/30' : ''}`}
    >
      <p className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-1">{label}</p>
      <div className="flex items-center gap-2">
        <p className="text-2xl font-bold text-slate-100">{value}</p>
        {trend === 'up' && (
          <span className="text-emerald-400 text-sm font-semibold">↑</span>
        )}
        {trend === 'down' && (
          <span className="text-rose-400 text-sm font-semibold">↓</span>
        )}
      </div>
      {subtext && <p className="text-xs text-slate-500 mt-1">{subtext}</p>}
      {tooltip && (
        <p className="text-xs text-slate-600 mt-1 italic">{tooltip}</p>
      )}
    </div>
  )
}
