import React from 'react';
import Link from 'next/link';
import { ArrowUpRight, ArrowDownRight, TrendingUp } from 'lucide-react';
import { CompanyListItem } from '@/lib/types';
import { formatCurrency, formatPercent } from '@/lib/utils';

interface WatchlistSummaryProps {
  companies: CompanyListItem[];
  isLoading?: boolean;
}

export function WatchlistSummary({ companies, isLoading }: WatchlistSummaryProps) {
  if (isLoading) {
    return (
      <div className="space-y-2.5">
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} className="h-16 rounded-xl bg-slate-900/60 animate-pulse border border-slate-800/60" />
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {companies.map((c) => {
        const isPositive = (c.price_change_1d_pct ?? 0) >= 0;
        return (
          <Link
            key={c.id}
            href={`/company/${c.ticker}`}
            className="group flex items-center justify-between p-3 rounded-xl bg-slate-900/40 hover:bg-slate-800/60 border border-slate-800/70 hover:border-slate-700/80 transition-all duration-150"
          >
            <div className="flex items-center gap-3 min-w-0">
              <div className="w-9 h-9 rounded-lg bg-indigo-950/60 border border-indigo-500/20 flex items-center justify-center text-xs font-bold text-indigo-300 group-hover:bg-indigo-900/80 transition-colors">
                {c.ticker.slice(0, 3)}
              </div>
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-sm text-slate-100 group-hover:text-indigo-300 transition-colors">
                    {c.ticker}
                  </span>
                  <span className="text-[10px] text-slate-500 font-mono">US</span>
                </div>
                <p className="text-xs text-slate-400 truncate max-w-[130px]">{c.name}</p>
              </div>
            </div>

            <div className="text-right shrink-0">
              <div className="font-medium text-sm text-slate-200">
                {formatCurrency(c.latest_price ?? 180.25)}
              </div>
              <div
                className={`flex items-center justify-end text-xs font-semibold gap-0.5 ${
                  isPositive ? 'text-emerald-400' : 'text-rose-400'
                }`}
              >
                {isPositive ? <ArrowUpRight className="w-3.5 h-3.5" /> : <ArrowDownRight className="w-3.5 h-3.5" />}
                <span>{formatPercent(c.price_change_1d_pct ?? 1.25)}</span>
              </div>
            </div>
          </Link>
        );
      })}
    </div>
  );
}
