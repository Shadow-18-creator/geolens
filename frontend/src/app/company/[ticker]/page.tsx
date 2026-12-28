'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useQuery } from '@tanstack/react-query';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { RatioGrid } from '@/components/company/RatioGrid';
import { ExposureTable } from '@/components/company/ExposureTable';
import { fetchCompany, fetchCompanyExposures, enqueueReport, fetchJobStatus } from '@/lib/api';
import { formatCurrency, formatPercent } from '@/lib/utils';
import {
  ArrowUpRight,
  ArrowDownRight,
  Sparkles,
  ShieldCheck,
  ExternalLink,
} from 'lucide-react';

interface CompanyPageProps {
  params: {
    ticker: string;
  };
}

export default function CompanyDetailPage({ params }: CompanyPageProps) {
  const ticker = params.ticker.toUpperCase();
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<'overview' | 'filings' | 'exposures'>('overview');
  const [isGenerating, setIsGenerating] = useState(false);
  const [genError, setGenError] = useState<string | null>(null);

  const { data: company } = useQuery({
    queryKey: ['company-detail', ticker],
    queryFn: () => fetchCompany(ticker),
    placeholderData: {
      id: 3,
      ticker: ticker,
      name: `${ticker} Corporation`,
      exchange: 'US',
      sector: 'Technology',
      latest_price: 135.40,
      price_change_1d_pct: 2.15,
      market_cap_usd: 3300000000000,
      ratios: {
        pe_ttm: 35.2,
        ev_ebitda: 28.4,
        debt_to_equity: 0.38,
        fcf_margin_pct: 27.5,
        gross_margin_pct: 75.1,
        rev_cagr_5y_pct: 42.1,
        roe_pct: 64.2,
      },
      as_of: new Date().toISOString(),
    },
  });

  const { data: exposures } = useQuery({
    queryKey: ['company-exposures', ticker],
    queryFn: () => fetchCompanyExposures(ticker) as Promise<any[]>,
  });

  const isPositive = (company?.price_change_1d_pct ?? 0) >= 0;

  const handleGenerateReport = async () => {
    setIsGenerating(true);
    setGenError(null);
    try {
      const res = await enqueueReport(ticker, false);
      if (res.cached_report_id) {
        router.push(`/reports/${res.cached_report_id}`);
        return;
      }
      if (!res.job_id) {
        throw new Error('No job ID returned');
      }

      // Poll job status up to 20s
      for (let i = 0; i < 20; i++) {
        await new Promise((r) => setTimeout(r, 700));
        const job = await fetchJobStatus(res.job_id);
        if (job.status === 'succeeded' && job.result_ref_id) {
          router.push(`/reports/${job.result_ref_id}`);
          return;
        }
        if (job.status === 'failed') {
          throw new Error(job.error_message || 'Report generation failed');
        }
      }
      throw new Error('Report generation timed out');
    } catch (e: any) {
      setGenError(e?.message || 'Could not generate report. Ensure backend is running.');
    } finally {
      setIsGenerating(false);
    }
  };

  const formattedExposures = (exposures || []).map((e: any) => ({
    company_id: company?.id ?? 0,
    ticker,
    company_name: e.event_title,
    exposure_score: e.exposure_score,
    direction: e.direction,
    channels: e.channels || [],
    evidence_summary: e.evidence_summary || '',
  }));

  return (
    <PageWrapper>
      {/* Hero Header */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-[#0F172A] via-[#111A30] to-[#0F172A] border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-2">
          <div className="flex items-center gap-3">
            <h1 className="text-3xl font-bold tracking-tight text-white">{company?.name}</h1>
            <span className="text-sm font-mono font-bold px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
              {company?.ticker}
            </span>
            <span className="text-xs text-slate-400 font-medium px-2 py-0.5 rounded bg-slate-800 border border-slate-700">
              {company?.sector}
            </span>
          </div>

          <div className="flex items-center gap-4 text-xs text-slate-400">
            <span>Market Cap: <strong className="text-slate-200">{formatCurrency(company?.market_cap_usd)}</strong></span>
            <span>·</span>
            <span>Exchange: <strong className="text-slate-200">{company?.exchange}</strong></span>
            <span>·</span>
            <span className="flex items-center gap-1 text-emerald-400">
              <ShieldCheck className="w-3.5 h-3.5" /> SEC Verified
            </span>
          </div>
        </div>

        {/* Price & Action */}
        <div className="flex items-center gap-5">
          <div className="text-right">
            <div className="text-3xl font-extrabold text-white tracking-tight">
              {formatCurrency(company?.latest_price)}
            </div>
            <div className={`flex items-center justify-end text-xs font-semibold gap-1 mt-0.5 ${isPositive ? 'text-emerald-400' : 'text-rose-400'}`}>
              {isPositive ? <ArrowUpRight className="w-4 h-4" /> : <ArrowDownRight className="w-4 h-4" />}
              <span>{formatPercent(company?.price_change_1d_pct)} (1D)</span>
            </div>
          </div>

          <button
            onClick={handleGenerateReport}
            disabled={isGenerating}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-indigo-500 hover:from-indigo-500 hover:to-indigo-400 text-white text-xs font-semibold shadow-lg shadow-indigo-600/30 transition-all disabled:opacity-50"
          >
            <Sparkles className="w-4 h-4" />
            <span>{isGenerating ? 'Generating Report...' : 'Generate AI Report'}</span>
          </button>
        </div>
      </div>

      {genError && (
        <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 text-xs text-rose-300">
          {genError}
        </div>
      )}

      {/* Tab Navigation */}
      <div className="flex items-center gap-2 border-b border-slate-800 pb-px">
        {[
          { key: 'overview', label: 'Financial Ratios & Fundamentals' },
          { key: 'exposures', label: `Geopolitical Event Exposures (${formattedExposures.length})` },
          { key: 'filings', label: 'SEC Filings & Risk Factors' },
        ].map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key as 'overview' | 'exposures' | 'filings')}
            className={`px-4 py-2.5 text-xs font-semibold rounded-t-xl transition-all border-b-2 ${
              activeTab === tab.key
                ? 'text-indigo-300 border-indigo-500 bg-indigo-500/10'
                : 'text-slate-400 border-transparent hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Contents */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-slate-100 flex items-center gap-2">
              <span>Deterministic Financial Ratios</span>
              <span className="text-[11px] font-normal text-slate-400 bg-slate-800 px-2 py-0.5 rounded">
                Calculated strictly from code & XBRL
              </span>
            </h2>
          </div>
          <RatioGrid ratios={company?.ratios ?? {}} />
        </div>
      )}

      {activeTab === 'exposures' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-semibold text-slate-100">
                Active Geopolitical & Supply Chain Transmission Graph
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Calculated using GeoLens Exposure Formula: ExposureScore = min(100, 100 × RawMatch × S_E / 5)
              </p>
            </div>
          </div>
          <ExposureTable exposures={formattedExposures} />
        </div>
      )}

      {activeTab === 'filings' && (
        <div className="p-6 rounded-2xl bg-[#0F172A]/70 border border-slate-800 space-y-4 text-xs">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <div>
              <h3 className="font-semibold text-sm text-slate-100">Latest 10-K Annual Filing Parsing</h3>
              <p className="text-slate-400 text-[11px]">Item 1A Risk Factors & Item 7 MD&A Hybrid Chunks</p>
            </div>
            <a
              href="https://www.sec.gov/edgar/searchedgar/companysearch"
              target="_blank"
              rel="noreferrer"
              className="text-indigo-400 hover:text-indigo-300 flex items-center gap-1 font-medium"
            >
              <span>View on SEC EDGAR</span>
              <ExternalLink className="w-3.5 h-3.5" />
            </a>
          </div>

          <div className="space-y-3 leading-relaxed text-slate-300">
            <p className="p-3 rounded-xl bg-slate-900 border border-slate-800">
              <strong className="text-slate-100 block mb-1">Geographic Concentration of Revenue:</strong>
              International regional segments and export control frameworks are tracked against SEC Item 1A & Segment disclosures.
            </p>
            <p className="p-3 rounded-xl bg-slate-900 border border-slate-800">
              <strong className="text-slate-100 block mb-1">Supplier & Commodity Dependencies:</strong>
              Extracted from 10-K risk factors and mapped into static exposure weights for event scoring.
            </p>
          </div>
        </div>
      )}
    </PageWrapper>
  );
}
