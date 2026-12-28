'use client';

import React from 'react';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { useQuery } from '@tanstack/react-query';
import { fetchEvents } from '@/lib/api';
import { EventCard } from '@/components/dashboard/EventCard';
import { Globe, Filter, Sparkles } from 'lucide-react';

export default function EventsFeedPage() {
  const { data: events, isLoading } = useQuery({
    queryKey: ['events-page-list'],
    queryFn: () => fetchEvents({ limit: 30 }),
  });

  return (
    <PageWrapper
      title="Geopolitical Event Clustering"
      subtitle="Raw world news deduplicated, embedded, and clustered into events tagged with severity and impacted supply chains."
    >
      <div className="max-w-5xl mx-auto space-y-5">
        {/* Controls Bar */}
        <div className="flex items-center justify-between p-4 rounded-xl bg-slate-900/40 border border-slate-800">
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold text-slate-300">Region:</span>
            <select className="bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1 text-xs text-slate-300 focus:outline-none">
              <option>All Regions</option>
              <option>East Asia</option>
              <option>Middle East</option>
              <option>Europe</option>
              <option>North America</option>
            </select>
          </div>

          <div className="flex items-center gap-2 text-xs text-slate-400">
            <span>Clustered by Centroid Vector Similarity (HNSW ≥ 0.78)</span>
          </div>
        </div>

        {/* Events Feed */}
        <div className="space-y-4">
          {events && events.length > 0 ? (
            events.map((e) => <EventCard key={e.id} event={e} />)
          ) : (
            [1, 2, 3].map((i) => (
              <div key={i} className="h-32 rounded-2xl bg-slate-900/40 border border-slate-800 animate-pulse" />
            ))
          )}
        </div>
      </div>
    </PageWrapper>
  );
}
