'use client';

import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { WatchlistSummary } from '@/components/dashboard/WatchlistSummary';
import { EventCard } from '@/components/dashboard/EventCard';
import { DailyBrief } from '@/components/dashboard/DailyBrief';
import { ParticleRays } from '@/components/shared/ParticleRays';
import { fetchEvents, fetchCompanyList } from '@/lib/api';
import { ShieldCheck, Plus, Sparkles, Filter } from 'lucide-react';
import Link from 'next/link';

// Mock sample data if backend is warming up
const SAMPLE_COMPANIES = [
  { id: 1, ticker: 'NVDA', name: 'NVIDIA Corporation', sector: 'Technology', latest_price: 135.40, price_change_1d_pct: 3.12 },
  { id: 2, ticker: 'AAPL', name: 'Apple Inc.', sector: 'Technology', latest_price: 228.80, price_change_1d_pct: -0.45 },
  { id: 3, ticker: 'MSFT', name: 'Microsoft Corporation', sector: 'Technology', latest_price: 418.50, price_change_1d_pct: 0.82 },
  { id: 4, ticker: 'XOM', name: 'Exxon Mobil Corp.', sector: 'Energy', latest_price: 119.20, price_change_1d_pct: 1.64 },
  { id: 5, ticker: 'TSLA', name: 'Tesla Inc.', sector: 'Consumer Discretionary', latest_price: 245.10, price_change_1d_pct: -2.10 },
  { id: 6, ticker: 'JPM', name: 'JPMorgan Chase & Co.', sector: 'Financials', latest_price: 215.30, price_change_1d_pct: 0.35 },
];

const SAMPLE_EVENTS = [
  {
    id: 'evt-1',
    title: 'Middle East Maritime Route Disruptions Accelerate Container Freight Rates',
    summary: 'Rerouting around the Cape of Good Hope drives 18% weekly increase in global spot rates, impacting high-volume electronic component supply chains.',
    region: 'Middle East',
    event_type: 'supply_disruption',
    severity: 4,
    sectors: ['Technology', 'Industrials', 'Energy'],
    commodities: ['Crude Oil', 'Container Freight'],
    first_seen_at: new Date(Date.now() - 3600000 * 12).toISOString(),
    last_updated_at: new Date().toISOString(),
    article_count: 24,
  },
  {
    id: 'evt-2',
    title: 'European Union Finalizes Critical Raw Materials Subsidy & Procurement Framework',
    summary: 'New regulation targets 10% domestic extraction and 40% processing of strategic battery metals by 2030, offering expedited permitting for certified facilities.',
    region: 'Europe',
    event_type: 'policy',
    severity: 3,
    sectors: ['Materials', 'Automotive'],
    commodities: ['Lithium', 'Cobalt', 'Nickel'],
    first_seen_at: new Date(Date.now() - 3600000 * 36).toISOString(),
    last_updated_at: new Date().toISOString(),
    article_count: 15,
  },
  {
    id: 'evt-3',
    title: 'Export Control Revisions Proposed on Advanced Computing Accelerators',
    summary: 'Commerce department drafts revised performance density thresholds impacting semiconductor equipment and fabrication dependencies in East Asia.',
    region: 'East Asia',
    event_type: 'sanctions',
    severity: 4,
    sectors: ['Technology', 'Semiconductors'],
    commodities: ['Silicon Wafers'],
    first_seen_at: new Date(Date.now() - 3600000 * 50).toISOString(),
    last_updated_at: new Date().toISOString(),
    article_count: 42,
  },
];

export default function DashboardPage() {
  const { data: events, isLoading: eventsLoading } = useQuery({
    queryKey: ['events-feed'],
    queryFn: () => fetchEvents({ limit: 10 }),
    placeholderData: SAMPLE_EVENTS,
  });

  const { data: companies, isLoading: companiesLoading } = useQuery({
    queryKey: ['companies-list'],
    queryFn: fetchCompanyList,
    placeholderData: SAMPLE_COMPANIES,
  });

  const displayEvents = events && events.length > 0 ? events : SAMPLE_EVENTS;
  const displayCompanies = companies && companies.length > 0 ? companies : SAMPLE_COMPANIES;

  return (
    <PageWrapper
      title="Intelligence Radar"
      subtitle="Geopolitical and macro events mapped to company exposures with verified citations."
      action={
        <div className="flex items-center gap-3">
          <Link
            href="/chat"
            className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md shadow-indigo-600/20 transition-all"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Ask GeoLens Chat</span>
          </Link>
        </div>
      }
    >
      {/* Ambient ParticleRays Feature Banner */}
      <div className="relative overflow-hidden rounded-2xl border border-slate-800/80 bg-[#0B1120]/90 p-5 mb-2">
        <div className="absolute inset-0 opacity-70">
          <ParticleRays
            color="#ff4d3d"
            particleColor="#ff9270"
            angle={0}
            spread={1}
            particleCount={16500}
            sparkle={1}
            rippleStrength={1}
            intro={true}
          />
        </div>
        <div className="relative z-10 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-wider text-rose-300/90">
              Live World-to-Company Radar
            </p>
            <h2 className="text-sm font-semibold text-white mt-0.5">
              See which global events touch your watchlist — with citations, not guesses.
            </h2>
          </div>
          <Link
            href="/events"
            className="shrink-0 inline-flex items-center px-3.5 py-1.5 rounded-lg bg-slate-950/70 hover:bg-slate-900 border border-white/15 text-xs font-medium text-slate-100 transition-colors"
          >
            Explore Events →
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-7">
        {/* Left Column: Watchlist Panel (4 cols) */}
        <div className="lg:col-span-4 space-y-6">
          <div className="p-5 rounded-2xl bg-[#0F172A]/70 border border-slate-800/80 space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-slate-800/60">
              <div>
                <h2 className="font-semibold text-sm text-slate-100">Monitored Watchlist</h2>
                <p className="text-[11px] text-slate-400">US Equities · 30 Tickers Seeded</p>
              </div>
              <button className="p-1.5 rounded-lg bg-slate-800 text-slate-300 hover:text-white border border-slate-700/60 transition-colors">
                <Plus className="w-4 h-4" />
              </button>
            </div>

            <WatchlistSummary companies={displayCompanies} isLoading={companiesLoading} />
          </div>

          <DailyBrief />
        </div>

        {/* Right Area: Event Exposures Feed (8 cols) */}
        <div className="lg:col-span-8 space-y-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <h2 className="font-semibold text-base text-slate-100">
                Active Events Touching Watchlist
              </h2>
              <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 font-mono">
                {displayEvents.length}
              </span>
            </div>

            <div className="flex items-center gap-2">
              <button className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 hover:text-white transition-colors">
                <Filter className="w-3.5 h-3.5 text-slate-400" />
                <span>Severity ≥ 3</span>
              </button>
            </div>
          </div>

          <div className="space-y-4">
            {displayEvents.map((event) => (
              <EventCard key={event.id} event={event} />
            ))}
          </div>
        </div>
      </div>
    </PageWrapper>
  );
}
