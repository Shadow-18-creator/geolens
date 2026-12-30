'use client';

import React, { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import ReactMarkdown from 'react-markdown';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import {
  FolderOpen,
  FileText,
  Download,
  BarChart3,
  GitBranch,
  Sparkles,
  Trash2,
  Search,
  Plus,
} from 'lucide-react';
import { PageWrapper } from '@/components/layout/PageWrapper';
import {
  fetchRagFiles,
  addRagNote,
  deleteRagFile,
  searchRag,
  studioGenerate,
  studioArticle,
  studioReport,
  studioExportPdf,
  studioGraph,
  studioMindMap,
} from '@/lib/api';

type StudioTab = 'rag' | 'article' | 'report' | 'graph' | 'mindmap' | 'genai';

export default function StudioPage() {
  const qc = useQueryClient();
  const [tab, setTab] = useState<StudioTab>('rag');

  // Shared inputs
  const [topic, setTopic] = useState('Semiconductor supply chain risks');
  const [ticker, setTicker] = useState('NVDA');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // RAG state
  const [noteName, setNoteName] = useState('my-note.md');
  const [noteBody, setNoteBody] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchHits, setSearchHits] = useState<{ citation_key: string; filename: string; score: number; excerpt: string }[]>([]);
  const { data: ragData } = useQuery({
    queryKey: ['rag-files'],
    queryFn: fetchRagFiles,
  });

  // Outputs
  const [articleOut, setArticleOut] = useState<{ title: string; markdown: string; engine: string } | null>(null);
  const [reportOut, setReportOut] = useState<{ title: string; markdown: string; engine: string } | null>(null);
  const [genOut, setGenOut] = useState<{ answer: string; engine: string; sources: any[] } | null>(null);
  const [graphMode, setGraphMode] = useState('exposures');
  const [chartType, setChartType] = useState<'bar' | 'line'>('bar');
  const [graphOut, setGraphOut] = useState<{ title: string; chart_type: string; data: { label: string; value: number }[] } | null>(null);
  const [mindOut, setMindOut] = useState<{ root: string; branches: { label: string; children: string[] }[]; mermaid: string } | null>(null);

  const run = async (fn: () => Promise<void>) => {
    setBusy(true);
    setError(null);
    try {
      await fn();
    } catch (e: any) {
      setError(e?.message || 'Action failed. Make sure the backend is running on port 8000.');
    } finally {
      setBusy(false);
    }
  };

  const tabs: { key: StudioTab; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { key: 'rag', label: 'RAG Folder', icon: FolderOpen },
    { key: 'genai', label: 'Gen AI Ask', icon: Sparkles },
    { key: 'article', label: 'Article Writer', icon: FileText },
    { key: 'report', label: 'Report & PDF', icon: Download },
    { key: 'graph', label: 'Graph Maker', icon: BarChart3 },
    { key: 'mindmap', label: 'Mind Map', icon: GitBranch },
  ];

  return (
    <PageWrapper
      title="AI Studio"
      subtitle="Upload notes to your local RAG folder and create cited articles, PDF reports, graphs, and mind maps."
    >
      <div className="max-w-6xl mx-auto space-y-5">
        {/* Tabs */}
        <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-3">
          {tabs.map((t) => {
            const Icon = t.icon;
            const active = tab === t.key;
            return (
              <button
                key={t.key}
                onClick={() => setTab(t.key)}
                className={`inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-semibold transition-all border ${
                  active
                    ? 'bg-indigo-600/20 text-indigo-300 border-indigo-500/40'
                    : 'bg-slate-900/50 text-slate-400 border-slate-800 hover:text-slate-200'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{t.label}</span>
              </button>
            );
          })}
        </div>

        {error && (
          <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 text-xs text-rose-300">
            {error}
          </div>
        )}

        {/* 1. RAG FOLDER */}
        {tab === 'rag' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            <div className="lg:col-span-6 p-5 rounded-2xl bg-[#0F172A]/80 border border-slate-800 space-y-3">
              <h2 className="text-sm font-semibold text-white">Add Note to RAG Folder</h2>
              <input
                value={noteName}
                onChange={(e) => setNoteName(e.target.value)}
                placeholder="filename.md (.txt, .md, .csv, .json)"
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200"
              />
              <textarea
                rows={5}
                value={noteBody}
                onChange={(e) => setNoteBody(e.target.value)}
                placeholder="Paste research notes, filing excerpts, or facts..."
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200"
              />
              <button
                disabled={busy || !noteBody.trim()}
                onClick={() =>
                  run(async () => {
                    await addRagNote(noteName, noteBody);
                    setNoteBody('');
                    await qc.invalidateQueries({ queryKey: ['rag-files'] });
                  })
                }
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold disabled:opacity-50"
              >
                <Plus className="w-3.5 h-3.5" /> Save to RAG Folder
              </button>
            </div>

            <div className="lg:col-span-6 p-5 rounded-2xl bg-[#0F172A]/80 border border-slate-800 space-y-4">
              <h2 className="text-sm font-semibold text-white">
                Indexed Files ({ragData?.files?.length || 0})
              </h2>
              <div className="space-y-2 max-h-40 overflow-y-auto">
                {(ragData?.files || []).length === 0 ? (
                  <p className="text-xs text-slate-500">No files added yet.</p>
                ) : (
                  (ragData?.files || []).map((f) => (
                    <div key={f.filename} className="flex items-center justify-between px-3 py-2 rounded-lg bg-slate-900 border border-slate-800 text-xs">
                      <span className="text-slate-200 font-mono truncate">{f.filename}</span>
                      <div className="flex items-center gap-3 shrink-0">
                        <span className="text-slate-500">{f.chunk_count} chunk(s)</span>
                        <button
                          onClick={() =>
                            run(async () => {
                              await deleteRagFile(f.filename);
                              await qc.invalidateQueries({ queryKey: ['rag-files'] });
                            })
                          }
                          className="text-rose-400 hover:text-rose-300"
                          aria-label={`Delete ${f.filename}`}
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>

              <div className="pt-3 border-t border-slate-800 space-y-2">
                <div className="flex gap-2">
                  <input
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Search your RAG folder..."
                    className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200"
                  />
                  <button
                    disabled={busy || !searchQuery.trim()}
                    onClick={() =>
                      run(async () => {
                        const res = await searchRag(searchQuery);
                        setSearchHits(res.results);
                      })
                    }
                    className="inline-flex items-center gap-1 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-100 text-xs"
                  >
                    <Search className="w-3.5 h-3.5" /> Search
                  </button>
                </div>
                {searchHits.map((h) => (
                  <div key={h.citation_key} className="p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-[11px] text-slate-300">
                    <span className="font-mono text-indigo-300 font-bold mr-1.5">[{h.citation_key}]</span>
                    <span className="text-slate-400 mr-1.5">{h.filename}:</span>
                    {h.excerpt}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* 2. GEN AI ASK */}
        {tab === 'genai' && (
          <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-slate-800 space-y-4">
            <div className="flex gap-2">
              <input
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="Ask anything grounded in your RAG folder..."
                className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-200"
              />
              <button
                disabled={busy}
                onClick={() => run(async () => setGenOut(await studioGenerate(topic)))}
                className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold disabled:opacity-50"
              >
                {busy ? 'Thinking...' : 'Generate Answer'}
              </button>
            </div>
            {genOut && (
              <div className="p-5 rounded-xl bg-slate-900 border border-slate-800 space-y-2 prose prose-invert prose-sm max-w-none">
                <div className="text-[10px] font-mono text-slate-400">Engine: {genOut.engine}</div>
                <ReactMarkdown>{genOut.answer}</ReactMarkdown>
              </div>
            )}
          </div>
        )}

        {/* 3. ARTICLE WRITER */}
        {tab === 'article' && (
          <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-slate-800 space-y-4">
            <div className="flex flex-wrap gap-2">
              <input
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="Article topic..."
                className="flex-1 min-w-[220px] bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-200"
              />
              <input
                value={ticker}
                onChange={(e) => setTicker(e.target.value.toUpperCase())}
                placeholder="Ticker (optional)"
                className="w-28 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2.5 text-xs font-mono text-slate-200"
              />
              <button
                disabled={busy}
                onClick={() => run(async () => setArticleOut(await studioArticle(topic, ticker)))}
                className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold disabled:opacity-50"
              >
                {busy ? 'Writing...' : 'Write Article'}
              </button>
            </div>
            {articleOut && (
              <div className="p-6 rounded-xl bg-slate-900 border border-slate-800 space-y-3 prose prose-invert prose-sm max-w-none">
                <div className="flex items-center justify-between not-prose">
                  <span className="text-[10px] font-mono text-slate-400">Engine: {articleOut.engine}</span>
                  <button
                    onClick={() => run(() => studioExportPdf(articleOut.title, articleOut.markdown))}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-500/15 text-amber-300 border border-amber-500/30 text-xs font-semibold"
                  >
                    <Download className="w-3.5 h-3.5" /> Export PDF
                  </button>
                </div>
                <ReactMarkdown>{articleOut.markdown}</ReactMarkdown>
              </div>
            )}
          </div>
        )}

        {/* 4. REPORT & PDF */}
        {tab === 'report' && (
          <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-slate-800 space-y-4">
            <div className="flex flex-wrap gap-2">
              <input
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="Report title..."
                className="flex-1 min-w-[220px] bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-200"
              />
              <input
                value={ticker}
                onChange={(e) => setTicker(e.target.value.toUpperCase())}
                placeholder="Ticker"
                className="w-28 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2.5 text-xs font-mono text-slate-200"
              />
              <button
                disabled={busy}
                onClick={() => run(async () => setReportOut(await studioReport(topic, ticker)))}
                className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold disabled:opacity-50"
              >
                {busy ? 'Building...' : 'Create Report'}
              </button>
            </div>
            {reportOut && (
              <div className="p-6 rounded-xl bg-slate-900 border border-slate-800 space-y-3 prose prose-invert prose-sm max-w-none">
                <div className="flex items-center justify-between not-prose">
                  <span className="text-[10px] font-mono text-slate-400">Engine: {reportOut.engine}</span>
                  <button
                    onClick={() => run(() => studioExportPdf(reportOut.title, reportOut.markdown))}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-500/15 text-amber-300 border border-amber-500/30 text-xs font-semibold"
                  >
                    <Download className="w-3.5 h-3.5" /> Download PDF
                  </button>
                </div>
                <ReactMarkdown>{reportOut.markdown}</ReactMarkdown>
              </div>
            )}
          </div>
        )}

        {/* 5. GRAPH MAKER */}
        {tab === 'graph' && (
          <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-slate-800 space-y-4">
            <div className="flex flex-wrap gap-2">
              <select
                value={graphMode}
                onChange={(e) => setGraphMode(e.target.value)}
                className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200"
              >
                <option value="exposures">Company Event Exposures</option>
                <option value="prices">Recent Prices</option>
                <option value="events_severity">Event Severity (1-5)</option>
              </select>
              <select
                value={chartType}
                onChange={(e) => setChartType(e.target.value as 'bar' | 'line')}
                className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200"
              >
                <option value="bar">Bar Chart</option>
                <option value="line">Line Chart</option>
              </select>
              <input
                value={ticker}
                onChange={(e) => setTicker(e.target.value.toUpperCase())}
                className="w-28 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs font-mono text-slate-200"
              />
              <button
                disabled={busy}
                onClick={() => run(async () => setGraphOut(await studioGraph(graphMode, ticker, chartType)))}
                className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold disabled:opacity-50"
              >
                {busy ? 'Loading...' : 'Build Graph'}
              </button>
            </div>
            {graphOut && (
              <div className="p-5 rounded-xl bg-slate-900 border border-slate-800 space-y-3">
                <h3 className="text-sm font-semibold text-white">{graphOut.title}</h3>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    {graphOut.chart_type === 'line' ? (
                      <LineChart data={graphOut.data}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                        <XAxis dataKey="label" stroke="#94A3B8" fontSize={11} />
                        <YAxis stroke="#94A3B8" fontSize={11} />
                        <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', fontSize: 12 }} />
                        <Line type="monotone" dataKey="value" stroke="#6366F1" strokeWidth={2.5} dot={{ r: 3 }} />
                      </LineChart>
                    ) : (
                      <BarChart data={graphOut.data}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                        <XAxis dataKey="label" stroke="#94A3B8" fontSize={11} />
                        <YAxis stroke="#94A3B8" fontSize={11} />
                        <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', fontSize: 12 }} />
                        <Bar dataKey="value" fill="#6366F1" radius={[6, 6, 0, 0]} />
                      </BarChart>
                    )}
                  </ResponsiveContainer>
                </div>
              </div>
            )}
          </div>
        )}

        {/* 6. MIND MAP MAKER */}
        {tab === 'mindmap' && (
          <div className="p-5 rounded-2xl bg-[#0F172A]/80 border border-slate-800 space-y-4">
            <div className="flex flex-wrap gap-2">
              <input
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="Mind map topic..."
                className="flex-1 min-w-[220px] bg-slate-950 border border-slate-800 rounded-xl px-3.5 py-2.5 text-xs text-slate-200"
              />
              <input
                value={ticker}
                onChange={(e) => setTicker(e.target.value.toUpperCase())}
                placeholder="Ticker"
                className="w-28 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2.5 text-xs font-mono text-slate-200"
              />
              <button
                disabled={busy}
                onClick={() => run(async () => setMindOut(await studioMindMap(topic, ticker)))}
                className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold disabled:opacity-50"
              >
                {busy ? 'Mapping...' : 'Build Mind Map'}
              </button>
            </div>
            {mindOut && (
              <div className="space-y-4">
                <div className="p-5 rounded-xl bg-slate-900 border border-slate-800 space-y-4">
                  <div className="text-center">
                    <span className="inline-block px-4 py-2 rounded-full bg-indigo-600/20 text-indigo-200 border border-indigo-500/40 text-sm font-bold">
                      {mindOut.root}
                    </span>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                    {mindOut.branches.map((br) => (
                      <div key={br.label} className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2">
                        <div className="text-xs font-semibold text-emerald-300">{br.label}</div>
                        <ul className="space-y-1">
                          {br.children.map((ch) => (
                            <li key={ch} className="text-[11px] text-slate-300">
                              • {ch}
                            </li>
                          ))}
                        </ul>
                      </div>
                    ))}
                  </div>
                </div>
                <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-[11px] text-slate-300 overflow-x-auto">
                  {mindOut.mermaid}
                </pre>
              </div>
            )}
          </div>
        )}
      </div>
    </PageWrapper>
  );
}
