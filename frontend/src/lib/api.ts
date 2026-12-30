import {
  CompanyOverview,
  PricePoint,
  EventResponse,
  EventDetail,
  EventExposure,
  ReportResponse,
  JobStatus,
  Watchlist,
  WatchlistItem,
  FilingSummary,
} from './types'

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000'

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })
  if (!res.ok) {
    const errorText = await res.text().catch(() => 'Unknown error')
    throw new Error(`API error ${res.status}: ${errorText}`)
  }
  return res.json()
}

// Companies
export async function fetchCompany(ticker: string): Promise<CompanyOverview> {
  return apiFetch<CompanyOverview>(`/api/v1/companies/${ticker}`)
}

export async function fetchCompanyList(): Promise<any[]> {
  try {
    return await apiFetch<any[]>(`/api/v1/companies/`)
  } catch {
    return []
  }
}

export async function fetchCompanyPrices(ticker: string, days = 365): Promise<PricePoint[]> {
  return apiFetch<PricePoint[]>(`/api/v1/companies/${ticker}/prices?days=${days}`)
}

export async function fetchCompanyExposures(ticker: string): Promise<EventExposure[]> {
  return apiFetch<EventExposure[]>(`/api/v1/companies/${ticker}/exposures`)
}

export async function fetchCompanyFiling(ticker: string): Promise<FilingSummary> {
  return apiFetch<FilingSummary>(`/api/v1/companies/${ticker}/filing`)
}

export async function searchCompanies(query: string): Promise<CompanyOverview[]> {
  return apiFetch<CompanyOverview[]>(`/api/v1/companies/search?q=${encodeURIComponent(query)}`)
}

// Events
export async function fetchEvents(params?: {
  region?: string
  min_severity?: number
  event_type?: string
  limit?: number
  offset?: number
}): Promise<EventResponse[]> {
  const qs = new URLSearchParams(
    Object.fromEntries(
      Object.entries(params ?? {})
        .filter(([, v]) => v != null && v !== '')
        .map(([k, v]) => [k, String(v)])
    )
  ).toString()
  return apiFetch<EventResponse[]>(`/api/v1/events?${qs}`)
}

export async function fetchEvent(eventId: string): Promise<EventDetail> {
  return apiFetch<EventDetail>(`/api/v1/events/${eventId}`)
}

export interface SentimentResponse {
  label: 'positive' | 'negative' | 'neutral'
  direction: 'positive' | 'negative' | 'mixed' | 'uncertain'
  confidence: number
  scores: Record<string, number>
  source: string
}

export async function analyzeSentiment(text: string): Promise<SentimentResponse> {
  return apiFetch<SentimentResponse>('/api/v1/events/sentiment', {
    method: 'POST',
    body: JSON.stringify({ text }),
  })
}

export async function fetchEventExposures(
  eventId: string
): Promise<{ company: CompanyOverview; exposure: EventExposure }[]> {
  return apiFetch(`/api/v1/events/${eventId}/exposures`)
}

// Reports
export async function enqueueReport(
  ticker: string,
  force_refresh = false
): Promise<{ job_id: string | null; status: string; cached_report_id?: string | null }> {
  return apiFetch(`/api/v1/reports/?ticker=${ticker}&force_refresh=${force_refresh}`, {
    method: 'POST',
  })
}

export function getReportPdfUrl(reportId: string): string {
  return `${API_BASE}/api/v1/reports/${reportId}/pdf`
}

export async function fetchJobStatus(jobId: string): Promise<JobStatus> {
  return apiFetch<JobStatus>(`/api/v1/jobs/${jobId}`)
}

export async function fetchReport(reportId: string): Promise<ReportResponse> {
  return apiFetch<ReportResponse>(`/api/v1/reports/${reportId}`)
}

export async function fetchReports(params?: {
  ticker?: string
  limit?: number
}): Promise<ReportResponse[]> {
  const qs = new URLSearchParams(
    Object.fromEntries(
      Object.entries(params ?? {})
        .filter(([, v]) => v != null)
        .map(([k, v]) => [k, String(v)])
    )
  ).toString()
  return apiFetch<ReportResponse[]>(`/api/v1/reports?${qs}`)
}

// Watchlists
export async function fetchWatchlists(): Promise<Watchlist[]> {
  return apiFetch<Watchlist[]>('/api/v1/watchlists/')
}

export async function fetchWatchlistItems(watchlistId: string): Promise<WatchlistItem[]> {
  return apiFetch<WatchlistItem[]>(`/api/v1/watchlists/${watchlistId}/items`)
}

// Chat streaming
export function streamChat(
  question: string,
  onToken: (text: string) => void,
  onDone: (meta: Record<string, unknown>) => void,
  onCitation: (citation: { key: string; title: string; url?: string }) => void,
  watchlistId?: string
): () => void {
  const url = `${API_BASE}/api/v1/chat/stream`
  const controller = new AbortController()

  fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream' },
    body: JSON.stringify({ question, watchlist_id: watchlistId }),
    signal: controller.signal,
  })
    .then((res) => {
      const reader = res.body!.getReader()
      const decoder = new TextDecoder()

      function read() {
        reader
          .read()
          .then(({ done, value }) => {
            if (done) return
            const text = decoder.decode(value)
            const lines = text.split('\n')
            let event = ''
            for (const line of lines) {
              if (line.startsWith('event: ')) event = line.slice(7).trim()
              if (line.startsWith('data: ')) {
                try {
                  const payload = JSON.parse(line.slice(6))
                  if (event === 'token') onToken(payload.text)
                  if (event === 'done') onDone(payload)
                  if (event === 'citation') onCitation(payload)
                } catch {
                  // ignore parse errors
                }
              }
            }
            read()
          })
          .catch(() => {
            // stream ended or aborted
          })
      }
      read()
    })
    .catch(() => {
      // fetch aborted
    })

  return () => controller.abort()
}
