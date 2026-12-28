'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { useQuery } from '@tanstack/react-query';
import ReactMarkdown from 'react-markdown';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { fetchReport, getReportPdfUrl } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import { ArrowLeft, CheckCircle2, Download, ExternalLink, FileText, ShieldAlert } from 'lucide-react';

interface ReportViewerPageProps {
  params: { id: string };
}

export default function ReportViewerPage({ params }: ReportViewerPageProps) {
  const [selectedKey, setSelectedKey] = useState<string | null>(null);

  const { data: report, isLoading, isError } = useQuery({
    queryKey: ['report-detail', params.id],
    queryFn: () => fetchReport(params.id),
  });

  if (isLoading) {
    return (
      <PageWrapper title="Loading Report...">
        <div className="max-w-6xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-8 h-96 rounded-2xl bg-slate-900/50 border border-slate-800 animate-pulse" />
          <div className="lg:col-span-4 h-96 rounded-2xl bg-slate-900/50 border border-slate-800 animate-pulse" />
        </div>
      </PageWrapper>
    );
  }

  if (isError || !report) {
    return (
      <PageWrapper title="Report Not Found">
        <div className="max-w-3xl mx-auto p-8 rounded-2xl bg-slate-900/60 border border-slate-800 text-center space-y-4">
          <p className="text-sm text-slate-400">Unable to load this report.</p>
          <Link
            href="/reports"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 text-white text-xs font-semibold"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Back to Reports
          </Link>
        </div>
      </PageWrapper>
    );
  }

  return (
    <PageWrapper>
      <div className="max-w-6xl mx-auto space-y-5">
        {/* Top Bar */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-3 border-b border-slate-800">
          <div className="space-y-1">
            <Link
              href="/reports"
              className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-indigo-300 transition-colors"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>All Research Reports</span>
            </Link>
            <h1 className="text-xl font-bold text-white">{report.title}</h1>
            <div className="flex flex-wrap items-center gap-3 text-xs text-slate-400">
              <span>Generated: {formatDate(report.created_at)}</span>
              <span>·</span>
              <span className="flex items-center gap-1 text-emerald-400 font-medium">
                {report.critic_passed ? (
                  <>
                    <CheckCircle2 className="w-3.5 h-3.5" /> Critic Verified
                  </>
                ) : (
                  <>
                    <ShieldAlert className="w-3.5 h-3.5 text-amber-400" /> Partial Verification
                  </>
                )}
              </span>
              {report.citation_coverage != null && (
                <>
                  <span>·</span>
                  <span>
                    Citation Coverage: <strong className="text-slate-200">{report.citation_coverage}%</strong>
                  </span>
                </>
              )}
            </div>
          </div>

          <a
            href={getReportPdfUrl(report.id)}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-amber-500/15 hover:bg-amber-500/25 text-amber-300 border border-amber-500/30 text-xs font-semibold transition-all shrink-0"
          >
            <Download className="w-4 h-4" />
            <span>Download PDF</span>
          </a>
        </div>

        {/* Two-column Report + Sticky Source Inspector */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left: Markdown Report (65% / 8 cols) */}
          <div className="lg:col-span-8 p-7 rounded-2xl bg-[#0F172A]/80 border border-slate-800 prose prose-invert prose-sm max-w-none prose-headings:text-white prose-p:text-slate-300 prose-li:text-slate-300 prose-strong:text-slate-100">
            <ReactMarkdown>{report.markdown_body}</ReactMarkdown>
          </div>

          {/* Right: Sticky Source Inspector (35% / 4 cols) */}
          <div className="lg:col-span-4 lg:sticky lg:top-6 p-5 rounded-2xl bg-[#0F172A]/90 border border-slate-800 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h2 className="text-sm font-semibold text-white flex items-center gap-2">
                <FileText className="w-4 h-4 text-indigo-400" />
                <span>Verified Sources ({report.sources?.length || 0})</span>
              </h2>
            </div>

            <div className="space-y-3 max-h-[65vh] overflow-y-auto pr-1">
              {(report.sources || []).map((src) => {
                const isSelected = selectedKey === src.citation_key;
                return (
                  <div
                    key={src.citation_key}
                    onClick={() => setSelectedKey(src.citation_key)}
                    className={`p-3.5 rounded-xl border transition-all cursor-pointer space-y-1.5 ${
                      isSelected
                        ? 'bg-indigo-950/50 border-indigo-500/60'
                        : 'bg-slate-900/70 border-slate-800 hover:border-slate-700'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 font-mono text-[11px] font-bold">
                        [{src.citation_key}]
                      </span>
                      <span className="text-[10px] uppercase tracking-wider text-slate-400">
                        {src.source_type}
                      </span>
                    </div>

                    <div className="text-xs font-semibold text-slate-100">{src.title}</div>
                    <p className="text-[11px] text-slate-400 leading-relaxed">{src.excerpt}</p>

                    {src.url && (
                      <a
                        href={src.url}
                        target={src.url.startsWith('http') ? '_blank' : undefined}
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-[11px] text-indigo-400 hover:text-indigo-300 pt-1"
                      >
                        <span>Open source</span>
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </PageWrapper>
  );
}
