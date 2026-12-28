'use client'
import { useAppStore } from '@/lib/store'
import { AlertTriangle, X } from 'lucide-react'

export function DisclaimerBanner() {
  const { disclaimerDismissed, setDisclaimerDismissed } = useAppStore()

  if (disclaimerDismissed) return null

  return (
    <div className="fixed bottom-0 left-0 right-0 z-50 bg-navy-800/95 backdrop-blur-md border-t-2 border-amber-500/60 px-6 py-3 flex items-center gap-3">
      <AlertTriangle className="w-4 h-4 text-amber-400 flex-shrink-0" />
      <p className="text-xs text-slate-400 flex-1">
        <span className="text-amber-400 font-semibold">Research only. </span>
        GeoLens is for research and educational purposes only. Nothing here constitutes investment advice.
        Past performance does not predict future results. Always consult a qualified financial professional.
      </p>
      <button
        onClick={() => setDisclaimerDismissed(true)}
        className="text-slate-500 hover:text-slate-300 transition-colors flex-shrink-0"
        aria-label="Dismiss disclaimer"
      >
        <X className="w-4 h-4" />
      </button>
    </div>
  )
}
