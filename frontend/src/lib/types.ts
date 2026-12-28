export interface CompanyOverview {
  id: number
  ticker: string
  name: string
  exchange: string
  sector?: string
  latest_price?: number
  price_change_1d_pct?: number
  market_cap_usd?: number
  ratios: CompanyRatios
  as_of: string
}

export interface CompanyListItem {
  id: number
  ticker: string
  name: string
  sector?: string
  latest_price?: number
  price_change_1d_pct?: number
}

export interface CompanyRatios {
  pe_ttm?: number
  ev_ebitda?: number
  debt_to_equity?: number
  fcf_margin_pct?: number
  gross_margin_pct?: number
  rev_cagr_5y_pct?: number
  roe_pct?: number
}

export interface PricePoint {
  date: string
  close: number
  adj_close: number
  volume?: number
}

export interface RevenuePoint {
  year: number
  revenue_bn: number
  gross_margin_pct: number
}

export interface EventResponse {
  id: string
  title: string
  summary: string
  region: string
  event_type: string
  severity: number
  sectors: string[]
  commodities: string[]
  first_seen_at: string
  last_updated_at: string
  article_count: number
}

export interface EventDetail extends EventResponse {
  key_dates: { date: string; description: string }[]
  articles: ArticleSource[]
}

export interface ArticleSource {
  title: string
  source: string
  url: string
  published_at: string
}

export interface EventExposure {
  event_id: string
  event_title: string
  severity: number
  exposure_score: number
  direction: 'positive' | 'negative' | 'mixed' | 'uncertain'
  channels: string[]
  evidence: string
}

export interface ExposureChannel {
  type: string
  match: string
  weight: number
  contribution: number
}

export interface ExposureRow {
  company_id: number
  ticker: string
  company_name: string
  exposure_score: number
  direction: 'positive' | 'negative' | 'mixed' | 'uncertain' | string
  channels: ExposureChannel[]
  evidence_summary: string
}

export interface ReportResponse {
  id: string
  company_id: number
  ticker: string
  title: string
  markdown_body: string
  sources: ReportSource[]
  critic_passed: boolean
  citation_coverage?: number
  model_version: string
  created_at: string
}

export interface ReportSource {
  citation_key: string
  source_type: string
  title: string
  url?: string
  excerpt: string
}

export interface JobStatus {
  job_id: string
  status: 'queued' | 'running' | 'succeeded' | 'failed'
  progress_pct?: number
  result_ref_id?: string
  error_message?: string
  created_at: string
}

export interface Watchlist {
  id: string
  name: string
  description?: string
  created_at: string
}

export interface WatchlistItem {
  id: string
  watchlist_id: string
  company: CompanyOverview
  added_at: string
  notes?: string
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  citations?: ChatCitation[]
  created_at: string
}

export interface ChatCitation {
  citation_key: string
  title: string
  source_type: string
  excerpt: string
}

export interface FilingSummary {
  filing_type: string
  filed_at: string
  sec_url?: string
  ai_summary: string
  risk_factors: { title: string; severity: 'low' | 'medium' | 'high'; description: string }[]
  citations: ReportSource[]
}
