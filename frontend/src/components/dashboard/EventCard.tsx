import React from 'react';
import Link from 'next/link';
import { Globe, ArrowRight, ShieldAlert, Layers } from 'lucide-react';
import { EventResponse } from '@/lib/types';
import { SeverityBadge } from '@/components/shared/SeverityBadge';

interface EventCardProps {
  event: EventResponse;
}

export function EventCard({ event }: EventCardProps) {
  return (
    <div className="p-5 rounded-2xl bg-slate-900/40 hover:bg-slate-900/70 border border-slate-800/80 hover:border-slate-700 transition-all duration-200 group">
      <div className="flex items-start justify-between gap-3 mb-2.5">
        <div className="flex items-center gap-2 flex-wrap">
          <SeverityBadge severity={event.severity} />
          <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700/60 flex items-center gap-1">
            <Globe className="w-3 h-3 text-slate-400" />
            {event.region}
          </span>
          <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 capitalize">
            {event.event_type.replace('_', ' ')}
          </span>
        </div>

        <span className="text-[11px] text-slate-500 font-mono">
          {new Date(event.first_seen_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}
        </span>
      </div>

      <Link href={`/events/${event.id}`}>
        <h3 className="font-semibold text-base text-slate-100 group-hover:text-indigo-300 transition-colors mb-2 leading-snug">
          {event.title}
        </h3>
      </Link>

      <p className="text-xs text-slate-400 leading-relaxed line-clamp-2 mb-4">
        {event.summary}
      </p>

      {/* Sectors and impacted watchlist indicators */}
      <div className="pt-3 border-t border-slate-800/60 flex items-center justify-between text-xs">
        <div className="flex items-center gap-1.5 flex-wrap">
          {event.sectors?.slice(0, 3).map((sector) => (
            <span key={sector} className="text-[10px] bg-slate-800/80 text-slate-400 px-2 py-0.5 rounded border border-slate-700/40">
              {sector}
            </span>
          ))}
          {event.commodities?.length > 0 && (
            <span className="text-[10px] bg-amber-500/10 text-amber-300 px-2 py-0.5 rounded border border-amber-500/20">
              {event.commodities[0]}
            </span>
          )}
        </div>

        <Link
          href={`/events/${event.id}`}
          className="text-xs font-semibold text-indigo-400 hover:text-indigo-300 flex items-center gap-1 transition-colors"
        >
          <span>Exposures</span>
          <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
        </Link>
      </div>
    </div>
  );
}
