'use client'

export function LoadingSkeleton({ lines = 3, className = '' }: { lines?: number; className?: string }) {
  return (
    <div className={`space-y-3 ${className}`} role="status" aria-label="Loading...">
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className={`h-4 bg-navy-700/60 rounded animate-pulse ${i === lines - 1 ? 'w-3/4' : 'w-full'}`}
        />
      ))}
    </div>
  )
}

export function CardSkeleton({ className = '' }: { className?: string }) {
  return (
    <div className={`glass-card p-5 animate-pulse ${className}`}>
      <div className="h-3 bg-navy-600/60 rounded w-1/3 mb-4" />
      <div className="h-8 bg-navy-600/60 rounded w-2/3 mb-2" />
      <div className="h-3 bg-navy-600/60 rounded w-1/2" />
    </div>
  )
}

export function TableSkeleton({ rows = 5 }: { rows?: number }) {
  return (
    <div className="space-y-2" role="status">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="h-12 bg-navy-700/40 rounded animate-pulse" />
      ))}
    </div>
  )
}

export function ChartSkeleton({ height = 300 }: { height?: number }) {
  return (
    <div
      className="bg-navy-700/40 rounded-xl animate-pulse w-full"
      style={{ height }}
      role="status"
      aria-label="Loading chart..."
    />
  )
}
