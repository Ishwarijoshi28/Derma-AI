import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api';
import { ScanSummary } from '../types';
import { FileText, Download, Printer, CheckCircle } from 'lucide-react';

export const ReportsView: React.FC = () => {
  const { user } = useAuth();
  const [scans, setScans] = useState<ScanSummary[]>([]);
  const [selectedScanId, setSelectedScanId] = useState<number | null>(null);
  const [htmlContent, setHtmlContent] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getScans()
      .then((list) => {
        setScans(list);
        if (list.length > 0) {
          setSelectedScanId(list[0].id);
        }
      })
      .catch((err: any) => setError(err?.message || 'Failed to load scans'))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (selectedScanId) {
      setError(null);
      api.getReportHtml(selectedScanId)
        .then(setHtmlContent)
        .catch((err: any) => setError(err?.message || 'Failed to load clinical report'));
    }
  }, [selectedScanId]);

  const handlePrint = () => {
    const iframe = document.getElementById('report-frame') as HTMLIFrameElement;
    if (iframe && iframe.contentWindow) {
      iframe.contentWindow.print();
    }
  };

  const handleCsvDownload = async () => {
    setError(null);
    try {
      const blob = await api.downloadScansCsv();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `dermavision_${user?.patient_id || 'scans'}.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (err: any) {
      setError(err?.message || 'CSV export failed');
    }
  };

  return (
    <div className="space-y-6 max-w-5xl mx-auto animate-in fade-in duration-300">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-black text-slate-800 dark:text-slate-100">Clinical Reports & Export</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Hospital-ready diagnostic documentation formatted for print and CSV data exports.
          </p>
        </div>

        <div className="flex items-center space-x-2.5">
          <button
            onClick={handlePrint}
            className="px-4 py-2 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white font-bold rounded-xl text-xs flex items-center space-x-2 shadow-md hover:opacity-95 transition-opacity"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>Print Report (PDF)</span>
          </button>
          <button
            onClick={handleCsvDownload}
            className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 font-semibold rounded-xl text-xs flex items-center space-x-2 border border-slate-200 dark:border-slate-700 transition-colors"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export CSV</span>
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 px-4 py-2.5 rounded-xl text-xs">
          {error}
        </div>
      )}

      {scans.length > 0 && (
        <div className="flex items-center space-x-2 overflow-x-auto pb-2">
          {scans.map((s) => (
            <button
              key={s.id}
              onClick={() => setSelectedScanId(s.id)}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold shrink-0 transition-colors ${
                selectedScanId === s.id
                  ? 'bg-slate-800 dark:bg-mint-600 text-white shadow-sm'
                  : 'bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-750'
              }`}
            >
              Scan #{s.id} ({new Date(s.created_at).toLocaleDateString()})
            </button>
          ))}
        </div>
      )}

      {/* HTML Report Iframe Preview */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-4 border border-slate-200 dark:border-slate-800 shadow-md transition-colors">
        {htmlContent ? (
          <iframe
            id="report-frame"
            srcDoc={htmlContent}
            className="w-full h-[700px] rounded-2xl border-none bg-white"
            title="Clinical Report"
          />
        ) : (
          <div className="h-64 flex items-center justify-center text-xs text-slate-400">
            {loading ? 'Preparing report...' : 'No scans available to display report.'}
          </div>
        )}
      </div>
    </div>
  );
};
