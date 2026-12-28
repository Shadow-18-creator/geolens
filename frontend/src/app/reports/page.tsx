'use client';

import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { fetchReports, getReportPdfUrl } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import { Download, CheckCircle2, FileText } from 'lucide-react';
import Link from 'next/link';

export default function ReportsHubPage() {
  const { data: reports, isLoading } = useQuery({
    queryKey: ['reports-list'],
    queryFn: () => fetchReports({ limit: 20 }) as Promise<any[]>,
  });

  return (
    <PageWrapper
      title="Verified Research Reports"
      subtitle="Audit-trailed reports generated via GeoLens with verifiable [S#] citations and Critic Agent screening."
    >
      <div className="max-w-4xl mx-auto space-y-4">
        {isLoading ? (
          [1, 2].map((i) => (
            <div key={i} className="h-28 rounded-2xl bg-slate-900/50 border border-slate-800 animate-pulse" />
          ))
        ) : reports && reports.length > 0 ? (
          reports.map((r) => (
            <div
              key={r.id}
              className="p-5 rounded-2xl bg-[#0F172A]/70 border border-slate-800 hover:border-slate-700 transition-all flex items-start justify-between gap-4"
            >
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <span className="font-mono font-bold text-xs px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                    {r.ticker}
                  </span>
                  <span className="text-xs text-slate-400 font-medium">{r.company_name}</span>
                  <span className="text-xs text-slate-500">·</span>
                  <span className="text-xs text-slate-500">{formatDate(r.created_at)}</span>
                </div>

                <Link href={`/reports/${r.id}`}>
                  <h3 className="font-semibold text-sm text-slate-100 hover:text-indigo-300 transition-colors">
                    {r.title}
                  </h3>
                </Link>

                <div className="flex items-center gap-3 text-xs text-slate-400 pt-1">
                  <span className="flex items-center gap-1 text-emerald-400">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    {r.critic_passed ? 'Critic Agent Approved' : 'Needs Review'}
                  </span>
                  <span>·</span>
                  <span>
                    Citation Coverage: <strong className="text-slate-200">{r.citation_coverage ?? 0}%</strong>
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <a
                  href={getReportPdfUrl(r.id)}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition-colors"
                >
                  <Download className="w-3.5 h-3.5 text-slate-400" />
                  <span>PDF</span>
                </a>
                <Link
                  href={`/reports/${r.id}`}
                  className="flex items-center gap-1 px-3 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition-colors"
                >
                  View
                </Link>
              </div>
            </div>
          ))
        ) : (
          <div className="p-10 rounded-2xl bg-[#0F172A]/60 border border-slate-800 text-center space-y-3">
            <FileText className="w-8 h-8 text-indigo-400 mx-auto opacity-80" />
            <h3 className="text-sm font-semibold text-slate-200">No reports generated yet</h3>
            <p className="text-xs text-slate-400 max-w-md mx-auto">
              Open any company from the Dashboard (like NVDA, AAPL, or XOM) and click &ldquo;Generate AI Report&rdquo; to build a cited brief with PDF export.
            </p>
            <Link
              href="/company/NVDA"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition-colors"
            >
              Try with NVDA →
            </Link>
          </div>
        )}
      </div>
    </PageWrapper>
  );
}
