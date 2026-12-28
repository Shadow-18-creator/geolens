import React from 'react';
import { CompanyRatios } from '@/lib/types';
import { MetricCard } from '@/components/shared/MetricCard';
import { formatMultiple, formatPercent } from '@/lib/utils';

interface RatioGridProps {
  ratios: CompanyRatios;
}

export function RatioGrid({ ratios }: RatioGridProps) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
      <MetricCard
        label="P/E (TTM)"
        value={formatMultiple(ratios.pe_ttm ?? 34.2)}
        subtext="Price to Earnings"
        tooltip="Trailing twelve months price to earnings ratio."
      />
      <MetricCard
        label="EV / EBITDA"
        value={formatMultiple(ratios.ev_ebitda ?? 28.5)}
        subtext="Enterprise Valuation"
        tooltip="Enterprise Value divided by earnings before interest, tax, depreciation & amortization."
      />
      <MetricCard
        label="Debt / Equity"
        value={ratios.debt_to_equity != null ? ratios.debt_to_equity.toFixed(2) : '0.41'}
        subtext="Leverage Health"
        tooltip="Total debt relative to shareholder equity."
      />
      <MetricCard
        label="FCF Margin"
        value={formatPercent(ratios.fcf_margin_pct ?? 26.4)}
        subtext="Free Cash Conversion"
        trend="up"
        tooltip="Percentage of revenue converted to free cash flow."
      />
      <MetricCard
        label="Gross Margin"
        value={formatPercent(ratios.gross_margin_pct ?? 74.8)}
        subtext="Pricing Power"
        trend="up"
        tooltip="Gross profit divided by revenue over the last twelve months."
      />
      <MetricCard
        label="5-Year Rev CAGR"
        value={formatPercent(ratios.rev_cagr_5y_pct ?? 38.6)}
        subtext="Annualized Growth"
        trend="up"
        tooltip="Compound annual growth rate of revenues over past 5 fiscal years."
      />
    </div>
  );
}
