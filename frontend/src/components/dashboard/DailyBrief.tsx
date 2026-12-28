import React from 'react';
import { Sparkles, Calendar, BookOpen, ExternalLink } from 'lucide-react';
import Link from 'next/link';

export function DailyBrief() {
  return (
    <div className="p-5 rounded-2xl bg-gradient-to-br from-indigo-950/40 via-slate-900/60 to-slate-900/40 border border-indigo-500/20 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center">
            <Sparkles className="w-4 h-4 text-indigo-400" />
          </div>
          <div>
            <h3 className="font-semibold text-sm text-slate-100">Daily Radar Brief</h3>
            <p className="text-[10px] text-slate-400">Automated Watchlist Synthesis</p>
          </div>
        </div>
        <span className="text-[11px] font-mono text-indigo-300 bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20">
          Today
        </span>
      </div>

      <div className="space-y-2.5 text-xs text-slate-300 leading-relaxed">
        <p>
          <strong className="text-slate-100">Semiconductor & Energy Shift:</strong> Escalated shipping reroutes through the Cape of Good Hope maintain upward pressure on transport delivery intervals for tech hardware manufacturers.
        </p>
        <div className="p-2.5 rounded-xl bg-slate-900/80 border border-slate-800 text-[11px] text-slate-400 space-y-1">
          <div className="text-slate-300 font-medium flex items-center justify-between">
            <span>Primary Watchlist Impacts</span>
            <span className="text-indigo-400">3 companies</span>
          </div>
          <div className="flex gap-1.5 pt-1">
            <span className="px-1.5 py-0.5 rounded bg-slate-800 font-mono text-slate-300 text-[10px]">NVDA</span>
            <span className="px-1.5 py-0.5 rounded bg-slate-800 font-mono text-slate-300 text-[10px]">AAPL</span>
            <span className="px-1.5 py-0.5 rounded bg-slate-800 font-mono text-slate-300 text-[10px]">TSLA</span>
          </div>
        </div>
      </div>

      <div className="pt-2 flex items-center justify-between text-xs">
        <Link
          href="/chat"
          className="text-indigo-400 hover:text-indigo-300 font-medium flex items-center gap-1 transition-colors"
        >
          Ask Radar Assistant →
        </Link>
        <span className="text-[10px] text-slate-500">Cited from 14 source articles</span>
      </div>
    </div>
  );
}
