import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api';
import { ScanSummary } from '../types';
import {
  Camera,
  Activity,
  Award,
  ChevronRight,
  ShieldCheck,
  Zap,
  TrendingUp,
  FileCheck,
  Layers,
  Sparkles
} from 'lucide-react';

export const DashboardView: React.FC = () => {
  const { user, setActiveTab, setActiveScan } = useAuth();
  const [scans, setScans] = useState<ScanSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getScans()
      .then(setScans)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const latest = scans[0];

  const innovationCards = [
    { id: '01', title: 'Multi-Angle 3D Capture', desc: '5 guided viewpoints including profile and crown density.', icon: Camera },
    { id: '02', title: '11 Skin Biomarkers', desc: 'Acne, pigmentation, wrinkles, pores, redness, and tanning detection.', icon: Activity },
    { id: '03', title: '7 Scalp Conditions', desc: 'Dandruff, thinning, hair loss indices, and sebum analysis.', icon: Layers },
    { id: '04', title: 'Personalized Regimens', desc: 'Root causes, home remedies, dermatologist actives & tiered products.', icon: Award },
    { id: '05', title: 'Clinical Progress Tracker', desc: 'Before/after visual slider and percentage recovery score metrics.', icon: TrendingUp },
    { id: '06', title: 'Groq Cloud AI Assistant', desc: 'Conversational dermatology support with real-time web verification.', icon: Sparkles },
    { id: '07', title: 'Unique Patient ID Protocol', desc: 'Hospital-grade anonymous health identifiers (DRM-XXXXXXXX).', icon: ShieldCheck },
    { id: '08', title: 'Printable Medical Reports', desc: 'One-click clinical PDF documentation for dermatology visits.', icon: FileCheck },
  ];

  const viewScan = async (id: number) => {
    try {
      const detail = await api.getScan(id);
      setActiveScan(detail);
      setActiveTab('Analysis');
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Welcome Hero Banner */}
      <div className="relative rounded-3xl bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] p-8 text-white shadow-xl overflow-hidden">
        <div className="relative z-10 max-w-2xl">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-white/20 backdrop-blur-md text-xs font-semibold uppercase tracking-wider mb-4">
            <Zap className="w-3.5 h-3.5 text-yellow-300" />
            <span>Intelligent AI Skin &amp; Hair Analysis</span>
          </div>
          <h2 className="text-3xl font-extrabold tracking-tight">
            Welcome, {user?.username}
          </h2>
          <p className="mt-2 text-sm text-white/90 leading-relaxed">
            Record guided facial and scalp scans to analyze skin barrier health, detect conditions, and receive custom dermatologist-backed routines.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <button
              onClick={() => setActiveTab('New Scan')}
              className="px-5 py-2.5 bg-white text-slate-800 font-bold rounded-xl shadow-lg hover:bg-slate-50 transition-all text-xs uppercase tracking-wider flex items-center space-x-2"
            >
              <Camera className="w-4 h-4 text-mint-600" />
              <span>Start New Scan</span>
            </button>
            {latest && (
              <button
                onClick={() => viewScan(latest.id)}
                className="px-5 py-2.5 bg-white/20 hover:bg-white/30 text-white font-semibold rounded-xl backdrop-blur-md transition-all text-xs flex items-center space-x-2"
              >
                <span>View Latest Analysis</span>
                <ChevronRight className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>

        {/* Hero stat badges */}
        {latest && (
          <div className="mt-6 md:mt-0 md:absolute md:top-8 md:right-8 flex space-x-3 z-10">
            <div className="bg-white/20 backdrop-blur-lg rounded-2xl p-4 text-center border border-white/20 min-w-[110px]">
              <div className="text-[11px] font-semibold text-white/80">SKIN HEALTH</div>
              <div className="text-3xl font-black mt-1">{latest.skin_health_score}</div>
              <div className="text-[10px] text-emerald-300 font-bold mt-0.5">/ 100 PTS</div>
            </div>
            <div className="bg-white/20 backdrop-blur-lg rounded-2xl p-4 text-center border border-white/20 min-w-[110px]">
              <div className="text-[11px] font-semibold text-white/80">HAIR HEALTH</div>
              <div className="text-3xl font-black mt-1">{latest.hair_health_score}</div>
              <div className="text-[10px] text-indigo-200 font-bold mt-0.5">/ 100 PTS</div>
            </div>
          </div>
        )}
      </div>

      {/* Innovation Features Showcase */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-lg font-bold text-slate-800 dark:text-slate-100">Project Innovations</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">Core clinical capabilities delivered by Dr.Derma</p>
          </div>
          <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-mint-100 dark:bg-mint-950 text-mint-700 dark:text-mint-300 border border-mint-200 dark:border-mint-800">
            8 AI Systems Active
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {innovationCards.map((item) => {
            const Icon = item.icon;
            return (
              <div
                key={item.id}
                className="bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border border-slate-200/80 dark:border-slate-800 rounded-2xl p-5 hover:shadow-lg hover:border-mint-200 dark:hover:border-mint-700 transition-all duration-200 group"
              >
                <div className="flex items-center justify-between mb-3">
                  <div className="w-8 h-8 rounded-xl bg-mint-50 dark:bg-mint-950/60 group-hover:bg-mint-100 dark:group-hover:bg-mint-900/60 flex items-center justify-center text-mint-600 dark:text-mint-400 transition-colors">
                    <Icon className="w-4 h-4" />
                  </div>
                  <span className="text-[11px] font-mono font-bold text-slate-400">{item.id}</span>
                </div>
                <h4 className="text-sm font-bold text-slate-800 dark:text-slate-100 group-hover:text-mint-700 dark:group-hover:text-mint-400 transition-colors">
                  {item.title}
                </h4>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Recent Scans Section */}
      <div>
        <h3 className="text-lg font-bold text-slate-800 dark:text-slate-100 mb-3">Recent Scans</h3>
        {loading ? (
          <div className="bg-white dark:bg-slate-900 rounded-2xl p-6 text-center text-xs text-slate-400">Loading scans...</div>
        ) : scans.length === 0 ? (
          <div className="bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border border-slate-200 dark:border-slate-800 rounded-3xl p-8 text-center max-w-md mx-auto">
            <Camera className="w-10 h-10 text-slate-300 dark:text-slate-600 mx-auto mb-3" />
            <h4 className="font-bold text-sm text-slate-700 dark:text-slate-200">No scans recorded yet</h4>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">Capture your first multi-angle scan or try a demo scan.</p>
            <button
              onClick={() => setActiveTab('New Scan')}
              className="mt-4 px-4 py-2 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white text-xs font-bold rounded-xl"
            >
              Start First Scan
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {scans.slice(0, 3).map((scan) => (
              <div
                key={scan.id}
                onClick={() => viewScan(scan.id)}
                className="bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 cursor-pointer hover:shadow-md hover:border-mint-200 dark:hover:border-mint-700 transition-all"
              >
                <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400 mb-3">
                  <span>{new Date(scan.created_at).toLocaleDateString()}</span>
                  <span className="font-bold text-mint-600 dark:text-mint-400">Scan #{scan.id}</span>
                </div>
                <div className="flex items-center space-x-4">
                  <div className="w-16 h-16 rounded-xl bg-slate-100 dark:bg-slate-800 overflow-hidden shrink-0 border border-slate-200 dark:border-slate-700">
                    {scan.image_front ? (
                      <img src={scan.image_front} alt="Front" className="w-full h-full object-cover" />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-slate-300 dark:text-slate-600 text-xs">Scan</div>
                    )}
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-slate-700 dark:text-slate-200">Skin Score: <span className="text-mint-600 dark:text-mint-400 font-bold">{scan.skin_health_score}/100</span></div>
                    <div className="text-xs font-semibold text-slate-700 dark:text-slate-200 mt-0.5">Hair Score: <span className="text-lavender-600 dark:text-lavender-400 font-bold">{scan.hair_health_score}/100</span></div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
