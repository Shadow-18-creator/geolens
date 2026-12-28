import React from 'react';
import { ExposureRow } from '@/lib/types';
import { directionColor } from '@/lib/utils';
import { ShieldAlert, ArrowRight, CheckCircle2 } from 'lucide-react';

interface ExposureTableProps {
  exposures: ExposureRow[];
}

export function ExposureTable({ exposures }: ExposureTableProps) {
  if (!exposures || exposures.length === 0) {
    return (
      <div className="p-8 text-center rounded-2xl bg-slate-900/40 border border-slate-800 text-slate-400 text-sm">
        No direct high-severity geopolitical exposures registered for this company.
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-slate-800/80 bg-slate-900/40 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="border-b border-slate-800/80 bg-slate-900/80 text-slate-400 font-medium">
              <th className="py-3 px-4">Event & Dimension</th>
              <th className="py-3 px-4">Exposure Score</th>
              <th className="py-3 px-4">Direction</th>
              <th className="py-3 px-4">Transmission Channels</th>
              <th className="py-3 px-4">Filing Citation & Evidence</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {exposures.map((exp, idx) => {
              const score = exp.exposure_score;
              const barColor = score > 60 ? 'bg-rose-500' : score > 30 ? 'bg-amber-500' : 'bg-emerald-500';

              return (
                <tr key={idx} className="hover:bg-slate-800/30 transition-colors">
                  <td className="py-3.5 px-4 font-medium text-slate-200 max-w-[200px]">
                    {exp.company_name}
                  </td>

                  <td className="py-3.5 px-4">
                    <div className="flex items-center gap-2">
                      <div className="w-24 h-2 rounded-full bg-slate-800 overflow-hidden">
                        <div className={`h-full rounded-full ${barColor}`} style={{ width: `${score}%` }}></div>
                      </div>
                      <span className="font-mono font-semibold text-slate-200">{score.toFixed(0)}</span>
                    </div>
                  </td>

                  <td className="py-3.5 px-4 font-semibold capitalize">
                    <span className={directionColor(exp.direction)}>
                      {exp.direction}
                    </span>
                  </td>

                  <td className="py-3.5 px-4">
                    <div className="flex flex-wrap gap-1.5">
                      {exp.channels?.map((ch, cIdx) => (
                        <span key={cIdx} className="px-2 py-0.5 rounded bg-slate-800/90 text-[11px] text-slate-300 border border-slate-700/60">
                          {ch.match} ({ch.contribution}%)
                        </span>
                      ))}
                    </div>
                  </td>

                  <td className="py-3.5 px-4 text-slate-400 text-[11px] leading-relaxed max-w-[280px]">
                    {exp.evidence_summary}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
