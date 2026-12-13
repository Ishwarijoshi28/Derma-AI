import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api';
import { Activity, Layers, Eye, EyeOff, ShieldCheck } from 'lucide-react';

export const AnalysisView: React.FC = () => {
  const { activeScan, setActiveScan, setActiveTab } = useAuth();
  const [showBoundingBoxes, setShowBoundingBoxes] = useState(true);

  useEffect(() => {
    if (activeScan && !activeScan.multi_angle_analysis?.regional_findings) {
      api.getScan(activeScan.id)
        .then((fresh) => {
          if (fresh?.multi_angle_analysis?.regional_findings) {
            setActiveScan(fresh);
          }
        })
        .catch(() => {});
    }
  }, [activeScan?.id]);

  if (!activeScan) {
    return (
      <div className="text-center py-16 bg-white rounded-3xl border border-slate-200/80 p-8 max-w-md mx-auto">
        <Activity className="w-12 h-12 text-slate-300 mx-auto mb-3" />
        <h3 className="text-lg font-bold text-slate-700">No Active Scan Selected</h3>
        <p className="text-xs text-slate-500 mt-1">
          Perform a new scan or select one from your dashboard history to view detailed biomarkers.
        </p>
        <button
          onClick={() => setActiveTab('New Scan')}
          className="mt-4 px-5 py-2.5 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white text-xs font-bold rounded-xl"
        >
          Start New Scan
        </button>
      </div>
    );
  }

  const skin = activeScan.skin_analysis;
  const hair = activeScan.hair_analysis;
  const regionalFindings = activeScan.multi_angle_analysis?.regional_findings || [];

  const getRegionBadge = (severity: string) => {
    if (severity === 'High') return 'bg-rose-100 text-rose-700 border-rose-200';
    if (severity === 'Moderate') return 'bg-amber-100 text-amber-700 border-amber-200';
    if (severity === 'Mild') return 'bg-sky-100 text-sky-700 border-sky-200';
    return 'bg-emerald-100 text-emerald-700 border-emerald-200';
  };

  const skinConditions = [
    { name: 'Acne Lesions', conf: skin?.acne_conf || 0 },
    { name: 'Pimples', conf: skin?.pimples_conf || 0 },
    { name: 'Blackheads', conf: skin?.blackheads_conf || 0 },
    { name: 'Whiteheads', conf: skin?.whiteheads_conf || 0 },
    { name: 'Hyperpigmentation', conf: skin?.pigmentation_conf || 0 },
    { name: 'Dark Spots', conf: skin?.dark_spots_conf || 0 },
    { name: 'UV Tanning', conf: skin?.tanning_conf || 0 },
    { name: 'Redness & Irritation', conf: skin?.redness_conf || 0 },
    { name: 'Open Pores', conf: skin?.pores_conf || 0 },
    { name: 'Wrinkles & Fine Lines', conf: skin?.wrinkles_conf || 0 },
    { name: 'Uneven Skin Tone', conf: skin?.uneven_conf || 0 },
  ];

  const getSeverityBadge = (conf: number) => {
    if (conf >= 0.75) return { label: 'Severe', bg: 'bg-rose-100 text-rose-700 border-rose-200' };
    if (conf >= 0.45) return { label: 'Moderate', bg: 'bg-amber-100 text-amber-700 border-amber-200' };
    if (conf >= 0.15) return { label: 'Mild', bg: 'bg-emerald-100 text-emerald-700 border-emerald-200' };
    return { label: 'Clear', bg: 'bg-slate-100 text-slate-500 border-slate-200' };
  };

  return (
    <div className="space-y-6 max-w-6xl mx-auto animate-in fade-in duration-300">
      {/* Header with scores */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md flex flex-col md:flex-row md:items-center md:justify-between gap-4 transition-colors">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-mint-600 dark:text-mint-400">Scan ID: DRM-SCN-{activeScan.id}</span>
          <h2 className="text-2xl font-black text-slate-800 dark:text-slate-100">Biomarker Diagnostic Analysis</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Recorded on {new Date(activeScan.created_at).toLocaleString()}
          </p>
        </div>

        <div className="flex items-center space-x-4">
          <div className="bg-gradient-to-br from-mint-50 to-mint-100/50 dark:from-mint-950/40 dark:to-mint-900/30 border border-mint-200 dark:border-mint-800 px-5 py-3 rounded-2xl text-center min-w-[120px]">
            <div className="text-[10px] font-bold text-mint-700 dark:text-mint-300 uppercase">Skin Score</div>
            <div className="text-3xl font-black text-mint-600 dark:text-mint-400">{activeScan.skin_health_score}</div>
            <div className="text-[10px] text-mint-500 dark:text-mint-400 font-semibold">/ 100 PTS</div>
          </div>
          <div className="bg-gradient-to-br from-lavender-50 to-lavender-100/50 dark:from-lavender-950/40 dark:to-lavender-900/30 border border-lavender-200 dark:border-lavender-800 px-5 py-3 rounded-2xl text-center min-w-[120px]">
            <div className="text-[10px] font-bold text-lavender-700 dark:text-lavender-300 uppercase">Hair Score</div>
            <div className="text-3xl font-black text-lavender-600 dark:text-lavender-400">{activeScan.hair_health_score}</div>
            <div className="text-[10px] text-lavender-500 dark:text-lavender-400 font-semibold">/ 100 PTS</div>
          </div>
        </div>
      </div>

      {/* Main Image Heatmap & Bounding Boxes Viewer */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-5 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100">Computer Vision Overlay Heatmap</h3>
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                Red = Inflammation, Cyan = Texture/Wrinkles, Orange = Pigmentation
              </p>
            </div>
            <button
              onClick={() => setShowBoundingBoxes(!showBoundingBoxes)}
              className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-750 text-xs font-semibold flex items-center space-x-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 transition-colors"
            >
              {showBoundingBoxes ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
              <span>{showBoundingBoxes ? 'Hide Heatmap' : 'Show Heatmap'}</span>
            </button>
          </div>

          <div className="relative aspect-square sm:aspect-[4/3] rounded-2xl bg-slate-900 overflow-hidden flex items-center justify-center border border-slate-800">
            {showBoundingBoxes && skin?.heatmap_data ? (
              <img src={skin.heatmap_data} alt="Heatmap Overlay" className="w-full h-full object-cover" />
            ) : activeScan.images.front ? (
              <img src={activeScan.images.front} alt="Original Front" className="w-full h-full object-cover" />
            ) : (
              <div className="text-slate-400 text-xs">No image available</div>
            )}
          </div>
        </div>

        {/* Scalp View & Hair Diagnostics */}
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-5 border border-slate-200/80 dark:border-slate-800 shadow-md flex flex-col justify-between transition-colors">
          <div>
            <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100 mb-1">Hair & Scalp Condition Diagnostics</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">Trichological density, sebum, and follicle indicators.</p>

            <div className="space-y-3">
              {hair &&
                Object.entries(hair).map(([key, data]) => {
                  const conf = data.confidence || 0;
                  const sev = data.severity || 'None';
                  const badge = getSeverityBadge(conf);
                  return (
                    <div key={key} className="p-3 bg-slate-50 dark:bg-slate-800/60 rounded-xl border border-slate-200/60 dark:border-slate-750 flex items-center justify-between">
                      <div>
                        <div className="text-xs font-bold text-slate-800 dark:text-slate-200 capitalize">
                          {key.replace('_', ' ')}
                        </div>
                        <div className="w-36 h-1.5 bg-slate-200 dark:bg-slate-700 rounded-full mt-1.5 overflow-hidden">
                          <div
                            className="h-full bg-gradient-to-r from-lavender-500 to-[#0294a5]"
                            style={{ width: `${Math.min(100, conf * 100)}%` }}
                          />
                        </div>
                      </div>
                      <div className="text-right">
                        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${badge.bg}`}>
                          {sev}
                        </span>
                        <div className="text-[10px] text-slate-400 dark:text-slate-500 font-mono mt-0.5">{Math.round(conf * 100)}% conf</div>
                      </div>
                    </div>
                  );
                })}
            </div>
          </div>

          <button
            onClick={() => setActiveTab('Recommendations')}
            className="w-full mt-4 py-3 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white font-bold rounded-xl text-xs uppercase tracking-wider shadow-md hover:opacity-95 transition-opacity"
          >
            View Personalized Clinical Care
          </button>
        </div>
      </div>

      {/* Region-Wise Facial Findings (7 Independent Regions) */}
      {regionalFindings.length > 0 && (
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
          <div className="mb-4">
            <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100">Region-Wise Facial Findings</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Independent per-zone variation indicators from your facial scan.
            </p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
            {regionalFindings.map((item) => (
              <div
                key={item.region}
                className="p-3.5 rounded-2xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200/70 dark:border-slate-750 flex flex-col justify-between gap-2"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-800 dark:text-slate-200">{item.label}</span>
                  {item.status === 'unable_to_assess' ? (
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full border bg-slate-100 text-slate-500 border-slate-200">
                      Unable to assess
                    </span>
                  ) : item.status === 'clear' ? (
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full border bg-emerald-100 text-emerald-700 border-emerald-200">
                      Clear
                    </span>
                  ) : (
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full border bg-amber-50 text-amber-700 border-amber-200">
                      {item.findings.length} {item.findings.length === 1 ? 'Indicator' : 'Indicators'}
                    </span>
                  )}
                </div>

                {item.findings.length > 0 ? (
                  <div className="space-y-1.5">
                    {item.findings.map((f, idx) => (
                      <div key={idx} className="flex items-center justify-between text-xs">
                        <span className="text-slate-600 dark:text-slate-300">{f.condition}</span>
                        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${getRegionBadge(f.severity)}`}>
                          {f.severity}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 dark:text-slate-400">{item.summary}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 11 Skin Conditions Breakdown Grid */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
        <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100 mb-4">Skin Biomarker Confidence Breakdown</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {skinConditions.map((cond) => {
            const badge = getSeverityBadge(cond.conf);
            return (
              <div key={cond.name} className="p-3.5 rounded-2xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200/70 dark:border-slate-750 flex items-center justify-between">
                <div>
                  <div className="text-xs font-bold text-slate-800 dark:text-slate-200">{cond.name}</div>
                  <div className="w-28 h-1.5 bg-slate-200 dark:bg-slate-700 rounded-full mt-1.5 overflow-hidden">
                    <div
                      className="h-full bg-[#0294a5]"
                      style={{ width: `${Math.min(100, cond.conf * 100)}%` }}
                    />
                  </div>
                </div>
                <div className="text-right">
                  <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${badge.bg}`}>
                    {badge.label}
                  </span>
                  <div className="text-[10px] text-slate-400 dark:text-slate-500 font-mono mt-0.5">{Math.round(cond.conf * 100)}%</div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
