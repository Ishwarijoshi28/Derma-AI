import React, { useEffect, useState } from 'react';
import { api } from '../api';
import { ScanSummary, ScanDetail } from '../types';
import { TrendingUp, ArrowUpRight, ArrowDownRight, Sliders, Calendar } from 'lucide-react';

export const ProgressView: React.FC = () => {
  const [scans, setScans] = useState<ScanSummary[]>([]);
  const [sliderPos, setSliderPos] = useState(50);
  const [selectedScanA, setSelectedScanA] = useState<ScanDetail | null>(null);
  const [selectedScanB, setSelectedScanB] = useState<ScanDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getScans()
      .then(async (list) => {
        setScans(list);
        if (list.length >= 2) {
          const [a, b] = await Promise.all([api.getScan(list[1].id), api.getScan(list[0].id)]);
          setSelectedScanA(a);
          setSelectedScanB(b);
        } else if (list.length === 1) {
          const single = await api.getScan(list[0].id);
          setSelectedScanA(single);
          setSelectedScanB(single);
        }
      })
      .catch((err: any) => setError(err?.message || 'Failed to load progress history'))
      .finally(() => setLoading(false));
  }, []);

  const latest = scans[0];
  const previous = scans[1];

  const skinDelta = latest && previous ? latest.skin_health_score - previous.skin_health_score : 0;
  const hairDelta = latest && previous ? latest.hair_health_score - previous.hair_health_score : 0;

  return (
    <div className="space-y-8 max-w-5xl mx-auto animate-in fade-in duration-300">
      <div>
        <h2 className="text-2xl font-black text-slate-800 dark:text-slate-100">Clinical Progress & Trajectory</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
          Track recovery velocity and compare before & after scans with an interactive dual-image slider.
        </p>
      </div>

      {error && (
        <div className="bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 px-4 py-3 rounded-2xl text-xs">
          {error}
        </div>
      )}

      {loading ? (
        <div className="p-12 text-center text-xs text-slate-400">Loading diagnostic history...</div>
      ) : scans.length === 0 ? (
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-8 text-center text-xs text-slate-500 dark:text-slate-400 border border-slate-200 dark:border-slate-800">
          No scans recorded yet. Complete two or more scans to track recovery trajectory.
        </div>
      ) : (
        <>

      {/* Delta Score Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
          <div className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase">Skin Health Trajectory</div>
          <div className="flex items-baseline space-x-3 mt-2">
            <span className="text-4xl font-black text-mint-600 dark:text-mint-400">{latest?.skin_health_score || 0}</span>
            <span className="text-xs text-slate-400">/ 100</span>
            {previous && (
              <span className={`inline-flex items-center text-xs font-bold px-2 py-0.5 rounded-full ${skinDelta >= 0 ? 'bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300' : 'bg-rose-100 dark:bg-rose-950 text-rose-700 dark:text-rose-300'}`}>
                {skinDelta >= 0 ? <ArrowUpRight className="w-3.5 h-3.5 mr-0.5" /> : <ArrowDownRight className="w-3.5 h-3.5 mr-0.5" />}
                {skinDelta >= 0 ? `+${skinDelta}` : skinDelta} pts
              </span>
            )}
          </div>
          <p className="text-[11px] text-slate-400 mt-2">Compared to scan on {previous ? new Date(previous.created_at).toLocaleDateString() : 'earlier date'}</p>
        </div>

        <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
          <div className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase">Hair Health Trajectory</div>
          <div className="flex items-baseline space-x-3 mt-2">
            <span className="text-4xl font-black text-lavender-600 dark:text-lavender-400">{latest?.hair_health_score || 0}</span>
            <span className="text-xs text-slate-400">/ 100</span>
            {previous && (
              <span className={`inline-flex items-center text-xs font-bold px-2 py-0.5 rounded-full ${hairDelta >= 0 ? 'bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300' : 'bg-rose-100 dark:bg-rose-950 text-rose-700 dark:text-rose-300'}`}>
                {hairDelta >= 0 ? <ArrowUpRight className="w-3.5 h-3.5 mr-0.5" /> : <ArrowDownRight className="w-3.5 h-3.5 mr-0.5" />}
                {hairDelta >= 0 ? `+${hairDelta}` : hairDelta} pts
              </span>
            )}
          </div>
          <p className="text-[11px] text-slate-400 mt-2">Compared to scan on {previous ? new Date(previous.created_at).toLocaleDateString() : 'earlier date'}</p>
        </div>
      </div>

      {/* Interactive Before & After Comparison Slider */}
      {selectedScanA && selectedScanB && (
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100 flex items-center space-x-1.5">
                <Sliders className="w-4 h-4 text-mint-600 dark:text-mint-400" />
                <span>Interactive Before & After Comparison</span>
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">Drag slider left and right to inspect biomarker changes.</p>
            </div>
            <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center space-x-2">
              <span className="px-2 py-1 rounded bg-slate-100 dark:bg-slate-800 font-semibold text-slate-700 dark:text-slate-300">Left: Earlier Scan</span>
              <span className="px-2 py-1 rounded bg-mint-50 dark:bg-mint-950/60 text-mint-700 dark:text-mint-300 font-semibold">Right: Recent Scan</span>
            </div>
          </div>

          <div className="relative aspect-video max-w-2xl mx-auto rounded-2xl overflow-hidden select-none bg-slate-900 border border-slate-200 dark:border-slate-700">
            {/* Image B (Recent) background */}
            <img
              src={selectedScanB.images.front || selectedScanB.skin_analysis?.heatmap_data || ''}
              alt="Recent Scan"
              className="absolute inset-0 w-full h-full object-cover"
            />
            {/* Image A (Earlier) clipped on top */}
            <div
              className="absolute inset-0 overflow-hidden"
              style={{ width: `${sliderPos}%` }}
            >
              <img
                src={selectedScanA.images.front || selectedScanA.skin_analysis?.heatmap_data || ''}
                alt="Earlier Scan"
                className="absolute inset-0 w-full h-full object-cover max-w-none"
                style={{ width: '100%', height: '100%' }}
              />
            </div>

            {/* Slider bar line */}
            <div
              className="absolute top-0 bottom-0 w-1 bg-white shadow-xl cursor-ew-resize flex items-center justify-center"
              style={{ left: `${sliderPos}%` }}
            >
              <div className="w-6 h-6 rounded-full bg-white shadow-md border border-slate-300 flex items-center justify-center text-[10px] font-bold text-slate-700">
                ⬌
              </div>
            </div>

            <input
              type="range"
              min="0"
              max="100"
              value={sliderPos}
              onChange={(e) => setSliderPos(Number(e.target.value))}
              className="absolute inset-0 opacity-0 cursor-ew-resize w-full h-full"
            />
          </div>
        </div>
      )}

      {/* Historical Scans Timeline */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
        <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100 mb-4">Historical Diagnostic Timeline</h3>
        <div className="space-y-3">
          {scans.map((s) => (
            <div key={s.id} className="flex items-center justify-between p-3.5 rounded-2xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200/60 dark:border-slate-750">
              <div className="flex items-center space-x-3.5">
                <span className="w-7 h-7 rounded-full bg-mint-100 dark:bg-mint-950/60 text-mint-700 dark:text-mint-300 text-xs font-bold flex items-center justify-center font-mono">
                  #{s.id}
                </span>
                <div>
                  <div className="text-xs font-bold text-slate-800 dark:text-slate-100">
                    Scan on {new Date(s.created_at).toLocaleDateString()} at {new Date(s.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </div>
                  <div className="text-[11px] text-slate-400">Archived biometric scan</div>
                </div>
              </div>
              <div className="flex items-center space-x-6 text-xs text-slate-700 dark:text-slate-300">
                <div>Skin: <strong className="text-mint-600 dark:text-mint-400">{s.skin_health_score}/100</strong></div>
                <div>Hair: <strong className="text-lavender-600 dark:text-lavender-400">{s.hair_health_score}/100</strong></div>
              </div>
            </div>
          ))}
        </div>
      </div>
        </>
      )}
    </div>
  );
};
