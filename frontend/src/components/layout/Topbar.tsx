import React from 'react';
import { Search, Bell, Sparkles } from 'lucide-react';
import { FreshnessTag } from '@/components/shared/FreshnessTag';

export function Topbar() {
  return (
    <header className="h-16 border-b border-slate-800/80 bg-[#0B1120]/80 backdrop-blur-md px-6 flex items-center justify-between z-10 shrink-0">
      {/* Search Input */}
      <div className="flex items-center gap-3 w-96">
        <div className="relative w-full">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search tickers (e.g. NVDA, AAPL) or geopolitical events..."
            className="w-full bg-slate-900/90 border border-slate-700/60 rounded-xl pl-10 pr-12 py-2 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500/80 focus:ring-1 focus:ring-indigo-500/30 transition-all"
          />
          <kbd className="absolute right-3 top-1/2 -translate-y-1/2 text-[10px] font-mono uppercase bg-slate-800 px-1.5 py-0.5 rounded text-slate-400 border border-slate-700">
            ⌘K
          </kbd>
        </div>
      </div>

      {/* Right controls */}
      <div className="flex items-center gap-4">
        {/* Freshness Tag indicator */}
        <FreshnessTag label="EDGAR & EOD" asOf={new Date().toISOString()} />

        <div className="h-4 w-px bg-slate-800"></div>

        {/* Quick action button */}
        <button className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-indigo-600/20 text-indigo-300 border border-indigo-500/30 text-xs font-medium hover:bg-indigo-600/30 transition-all">
          <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
          <span>Briefing Digest</span>
        </button>

        {/* Notification bell */}
        <button className="w-9 h-9 rounded-lg bg-slate-900 border border-slate-800 flex items-center justify-center text-slate-400 hover:text-slate-200 transition-colors relative">
          <Bell className="w-4 h-4" />
          <span className="w-2 h-2 rounded-full bg-indigo-500 absolute top-2 right-2 ring-2 ring-[#0B1120]"></span>
        </button>

        {/* User avatar */}
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-xs font-semibold text-white shadow-sm shadow-indigo-950">
          AN
        </div>
      </div>
    </header>
  );
}
