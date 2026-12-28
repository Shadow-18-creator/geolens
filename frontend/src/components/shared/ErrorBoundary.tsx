'use client'
import { AlertCircle, RefreshCw } from 'lucide-react'

interface ErrorBoundaryProps {
  error: Error | unknown
  onRetry?: () => void
  title?: string
}

export function ErrorDisplay({ error, onRetry, title = 'Something went wrong' }: ErrorBoundaryProps) {
  const message = error instanceof Error ? error.message : 'An unexpected error occurred'

  return (
    <div className="glass-card p-6 border border-rose-900/40 flex flex-col items-center gap-4 text-center">
      <div className="w-12 h-12 rounded-full bg-rose-900/30 flex items-center justify-center">
        <AlertCircle className="w-6 h-6 text-rose-400" />
      </div>
      <div>
        <h3 className="text-slate-200 font-semibold mb-1">{title}</h3>
        <p className="text-sm text-slate-500">{message}</p>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium rounded-lg transition-colors"
        >
          <RefreshCw className="w-4 h-4" />
          Try again
        </button>
      )}
    </div>
  )
}
