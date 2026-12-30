'use client';

import React from 'react';
import Link from 'next/link';
import { useQuery } from '@tanstack/react-query';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { SeverityBadge } from '@/components/shared/SeverityBadge';
import { fetchEvent, analyzeSentiment } from '@/lib/api';
import { directionColor, formatDate } from '@/lib/utils';
import { ArrowLeft, Globe, ExternalLink, Newspaper, ShieldAlert, Activity } from 'lucide-react';

interface EventDetailPageProps {
  params: { id: string };
}

export default function EventDetailPage({ params }: EventDetailPageProps) {
  const { data: event, isLoading, isError } = useQuery({
    queryKey: ['event-detail', params.id],
    queryFn: () => fetchEvent(params.id) as Promise<any>,
  });

  const { data: sentiment } = useQuery({
    queryKey: ['event-sentiment', params.id],
    queryFn: () => analyzeSentiment(`${event.title}. ${event.summary}`),
    enabled: Boolean(event?.title),
  });

  if (isLoading) {
    return (
      <PageWrapper title="Loading Event...">
        <div className="space-y-4 max-w-5xl mx-auto">
          <div className="h-36 rounded-2xl bg-slate-900/50 border border-slate-800 animate-pulse" />
          <div className="h-64 rounded-2xl bg-slate-900/50 border border-slate-800 animate-pulse" />
        </div>
      </PageWrapper>
    );
  }

  if (isError || !event) {
    return (
      <PageWrapper title="Event Not Found">
        <div className="max-w-3xl mx-auto p-8 rounded-2xl bg-slate-900/60 border border-slate-800 text-center space-y-4">
          <p className="text-sm text-slate-400">
            Could not load details for this event. Make sure the backend is running on port 8000.
          </p>
          <Link
            href="/events"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 text-white text-xs font-semibold"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Back to Events
          </Link>
        </div>
      </PageWrapper>
    );
  }

  return (
    <PageWrapper>
      <div className="max-w-5xl mx-auto space-y-6">
        <Link
          href="/events"
          className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-indigo-300 transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Geopolitical Events</span>
        </Link>

        {/* Event Header Card */}
        <div className="p-6 rounded-2xl bg-[#0F172A]/80 border border-slate-800 space-y-4">
          <div className="flex flex-wrap items-center gap-2.5">
            <SeverityBadge severity={event.severity} />
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700 flex items-center gap-1">
              <Globe className="w-3 h-3 text-slate-400" />
              {event.region}
            </span>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 capitalize">
              {String(event.event_type || '').replace('_', ' ')}
            </span>
            <span className="text-xs text-slate-500 ml-auto font-mono">
              First seen: {formatDate(event.first_seen_at)}
            </span>
          </div>

          <h1 className="text-2xl font-bold text-white leading-snug">{event.title}</h1>
          <p className="text-sm text-slate-300 leading-relaxed">{event.summary}</p>

          <div className="flex flex-wrap gap-2 pt-2">
            {(event.sectors || []).map((s: string) => (
              <span key={s} className="text-[11px] px-2.5 py-1 rounded-lg bg-slate-800/80 text-slate-300 border border-slate-700/60">
                Sector: {s}
              </span>
            ))}
            {(event.commodities || []).map((c: string) => (
              <span key={c} className="text-[11px] px-2.5 py-1 rounded-lg bg-amber-500/10 text-amber-300 border border-amber-500/20">
                Commodity: {c}
              </span>
            ))}
          </div>

          {/* FinBERT Sentiment Bar */}
          {sentiment && (
            <div className="mt-4 pt-4 border-t border-slate-800/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="flex items-center gap-2.5">
                <Activity className="w-4 h-4 text-indigo-400" />
                <span className="text-xs font-semibold text-slate-200">FinBERT Sentiment:</span>
                <span
                  className={`text-xs font-bold uppercase px-2 py-0.5 rounded-full border ${
                    sentiment.label === 'positive'
                      ? 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30'
                      : sentiment.label === 'negative'
                      ? 'bg-rose-500/10 text-rose-300 border-rose-500/30'
                      : 'bg-slate-800 text-slate-300 border-slate-700'
                  }`}
                >
                  {sentiment.label} ({Math.round(sentiment.confidence * 100)}%)
                </span>
                <span className="text-[10px] font-mono text-slate-500">via {sentiment.source}</span>
              </div>

              <div className="flex items-center gap-3 text-[11px] text-slate-400">
                {(['positive', 'neutral', 'negative'] as const).map((k) => {
                  const pct = Math.round((sentiment.scores?.[k] ?? 0) * 100);
                  const bar =
                    k === 'positive' ? 'bg-emerald-500' : k === 'negative' ? 'bg-rose-500' : 'bg-slate-500';
                  return (
                    <div key={k} className="flex items-center gap-1.5">
                      <span className="capitalize">{k}</span>
                      <div className="w-14 h-1.5 rounded-full bg-slate-800 overflow-hidden">
                        <div className={`h-full rounded-full ${bar}`} style={{ width: `${pct}%` }} />
                      </div>
                      <span className="font-mono text-slate-300">{pct}%</span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        {/* Impacted Companies Table */}
        <div className="space-y-3">
          <h2 className="text-base font-semibold text-slate-100 flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-indigo-400" />
            <span>Affected Companies & Exposure Scores</span>
          </h2>

          {event.exposures && event.exposures.length > 0 ? (
            <div className="rounded-2xl border border-slate-800 bg-slate-900/40 overflow-hidden">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-800 bg-slate-900/80 text-slate-400 font-medium">
                    <th className="py-3 px-4">Company</th>
                    <th className="py-3 px-4">Exposure Score</th>
                    <th className="py-3 px-4">Direction</th>
                    <th className="py-3 px-4">Channels</th>
                    <th className="py-3 px-4">Evidence</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {event.exposures.map((exp: any) => {
                    const barColor =
                      exp.exposure_score > 60
                        ? 'bg-rose-500'
                        : exp.exposure_score > 30
                        ? 'bg-amber-500'
                        : 'bg-emerald-500';
                    return (
                      <tr key={exp.ticker} className="hover:bg-slate-800/30 transition-colors">
                        <td className="py-3.5 px-4">
                          <Link href={`/company/${exp.ticker}`} className="group flex items-center gap-2">
                            <span className="font-mono font-bold text-indigo-300 group-hover:underline">
                              {exp.ticker}
                            </span>
                            <span className="text-slate-300">{exp.company_name}</span>
                          </Link>
                        </td>
                        <td className="py-3.5 px-4">
                          <div className="flex items-center gap-2">
                            <div className="w-20 h-2 rounded-full bg-slate-800 overflow-hidden">
                              <div className={`h-full rounded-full ${barColor}`} style={{ width: `${exp.exposure_score}%` }} />
                            </div>
                            <span className="font-mono font-semibold text-slate-200">{exp.exposure_score.toFixed(0)}</span>
                          </div>
                        </td>
                        <td className="py-3.5 px-4 capitalize font-semibold">
                          <span className={directionColor(exp.direction)}>{exp.direction}</span>
                        </td>
                        <td className="py-3.5 px-4">
                          <div className="flex flex-wrap gap-1">
                            {(exp.channels || []).map((ch: any, idx: number) => (
                              <span key={idx} className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-[11px]">
                                {ch.match} ({ch.contribution}%)
                              </span>
                            ))}
                          </div>
                        </td>
                        <td className="py-3.5 px-4 text-slate-400 text-[11px] max-w-[260px]">
                          {exp.evidence_summary}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="p-6 rounded-2xl bg-slate-900/40 border border-slate-800 text-xs text-slate-400">
              No watchlist companies have direct static exposure matches for this event yet.
            </div>
          )}
        </div>

        {/* Source Articles */}
        <div className="space-y-3">
          <h2 className="text-base font-semibold text-slate-100 flex items-center gap-2">
            <Newspaper className="w-4 h-4 text-emerald-400" />
            <span>Clustered Source Articles ({event.articles?.length || 0})</span>
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {(event.articles || []).map((art: any) => (
              <a
                key={art.id}
                href={art.url}
                target="_blank"
                rel="noreferrer"
                className="p-4 rounded-2xl bg-slate-900/50 border border-slate-800 hover:border-indigo-500/40 transition-all space-y-2 block group"
              >
                <div className="flex items-center justify-between text-[11px] text-slate-400">
                  <span className="font-semibold text-indigo-300">{art.source}</span>
                  <span className="flex items-center gap-1">
                    {formatDate(art.published_at)}
                    <ExternalLink className="w-3 h-3 opacity-60 group-hover:opacity-100" />
                  </span>
                </div>
                <h3 className="text-xs font-semibold text-slate-100 group-hover:text-indigo-300 transition-colors">
                  {art.title}
                </h3>
                <p className="text-[11px] text-slate-400 line-clamp-2">{art.snippet}</p>
              </a>
            ))}
          </div>
        </div>
      </div>
    </PageWrapper>
  );
}
