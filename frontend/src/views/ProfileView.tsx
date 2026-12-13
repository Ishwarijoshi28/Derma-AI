import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api';
import { ScanSummary } from '../types';
import {
  Save,
  CheckCircle,
  Copy,
  Shield,
  Trash2,
  AlertTriangle,
  Database,
  FileText,
  RefreshCw,
  UserX,
  Lock
} from 'lucide-react';

export const ProfileView: React.FC = () => {
  const { user, activeScan, setActiveScan, setActiveTab, refreshUser, logout } = useAuth();
  const [age, setAge] = useState(user?.age || 25);
  const [skinType, setSkinType] = useState(user?.skin_type || 'Normal');
  const [hairType, setHairType] = useState(user?.hair_type || 'Straight');
  const [gender, setGender] = useState(user?.gender || 'Not specified');
  const [history, setHistory] = useState(user?.medical_history || '');
  const [saved, setSaved] = useState(false);
  const [profileError, setProfileError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [loading, setLoading] = useState(false);

  // Data Management & Privacy state
  const [scans, setScans] = useState<ScanSummary[]>([]);
  const [scansLoading, setScansLoading] = useState(true);
  const [dataSuccess, setDataSuccess] = useState<string | null>(null);
  const [dataError, setDataError] = useState<string | null>(null);

  const [confirmDeleteScanId, setConfirmDeleteScanId] = useState<number | null>(null);
  const [deletingScanId, setDeletingScanId] = useState<number | null>(null);

  const [confirmDeleteAll, setConfirmDeleteAll] = useState(false);
  const [deletingAll, setDeletingAll] = useState(false);

  const [showAccountDelete, setShowAccountDelete] = useState(false);
  const [deletePassword, setDeletePassword] = useState('');
  const [deleteConfirmText, setDeleteConfirmText] = useState('');
  const [deletingAccount, setDeletingAccount] = useState(false);
  const [accountDeleteError, setAccountDeleteError] = useState<string | null>(null);

  useEffect(() => {
    if (user) {
      setAge(user.age || 25);
      setSkinType(user.skin_type || 'Normal');
      setHairType(user.hair_type || 'Straight');
      setGender(user.gender || 'Not specified');
      setHistory(user.medical_history || '');
    }
  }, [user]);

  const loadScans = async () => {
    setScansLoading(true);
    setDataError(null);
    try {
      const list = await api.getScans();
      setScans(list);
    } catch (err: any) {
      setDataError(err?.message || 'Failed to load scan history.');
    } finally {
      setScansLoading(false);
    }
  };

  useEffect(() => {
    loadScans();
  }, []);

  const copyPatientId = () => {
    if (user?.patient_id) {
      navigator.clipboard.writeText(user.patient_id);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setProfileError(null);
    setSaved(false);
    try {
      await api.updateProfile({
        age: Number(age),
        skin_type: skinType,
        hair_type: hairType,
        gender,
        medical_history: history
      });
      await refreshUser();
      setSaved(true);
      setTimeout(() => setSaved(false), 2500);
    } catch (err: any) {
      setProfileError(err?.message || 'Failed to update clinical profile.');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteSingleScan = async (scanId: number) => {
    setDeletingScanId(scanId);
    setDataError(null);
    setDataSuccess(null);
    try {
      await api.deleteScan(scanId);
      if (activeScan?.id === scanId) {
        setActiveScan(null);
      }
      setConfirmDeleteScanId(null);
      await loadScans();
      setDataSuccess(`Scan #${scanId} and its associated images and clinical records have been permanently deleted.`);
    } catch (err: any) {
      setDataError(err?.message || `Failed to delete Scan #${scanId}.`);
    } finally {
      setDeletingScanId(null);
    }
  };

  const handleDeleteAllScans = async () => {
    setDeletingAll(true);
    setDataError(null);
    setDataSuccess(null);
    try {
      const res = await api.deleteAllScans();
      setActiveScan(null);
      setConfirmDeleteAll(false);
      await loadScans();
      setDataSuccess(res?.message || 'All scan history and associated files have been permanently deleted.');
    } catch (err: any) {
      setDataError(err?.message || 'Failed to delete scan history.');
    } finally {
      setDeletingAll(false);
    }
  };

  const handleViewScan = async (scanId: number) => {
    setDataError(null);
    try {
      const detail = await api.getScan(scanId);
      setActiveScan(detail);
      setActiveTab('Analysis');
    } catch (err: any) {
      setDataError(err?.message || `Unable to open Scan #${scanId}.`);
    }
  };

  const handleDeleteAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    setAccountDeleteError(null);
    if (deleteConfirmText.trim().toUpperCase() !== 'DELETE') {
      setAccountDeleteError('Please type DELETE in confirmation field to proceed.');
      return;
    }
    if (!deletePassword) {
      setAccountDeleteError('Please enter your current password.');
      return;
    }

    setDeletingAccount(true);
    try {
      await api.deleteAccount(deletePassword, deleteConfirmText.trim());
      logout();
    } catch (err: any) {
      setAccountDeleteError(err?.message || 'Failed to delete account.');
    } finally {
      setDeletingAccount(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6 animate-in fade-in duration-300 pb-10">
      <div>
        <h2 className="text-2xl font-black text-slate-800 dark:text-slate-100">Patient Profile &amp; Settings</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
          Manage clinical demographics, hospital-grade patient identifiers, and personal data privacy controls.
        </p>
      </div>

      {/* Patient ID Banner */}
      <div className="bg-gradient-to-r from-mint-500/10 via-lavender-500/10 to-transparent p-6 rounded-3xl border border-mint-200 dark:border-mint-800/60 bg-white/60 dark:bg-slate-900/60 backdrop-blur-md flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="flex items-center space-x-4">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-[#0294a5] to-[#7d7bf2] text-white flex items-center justify-center font-bold text-lg shadow-md shadow-[#0294a5]/20">
            {user?.username?.charAt(0).toUpperCase() || 'P'}
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100">{user?.username}</h3>
              {user?.is_admin && (
                <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300">
                  Admin
                </span>
              )}
            </div>
            <div className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{user?.email}</div>
          </div>
        </div>

        <div className="flex items-center space-x-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 px-3.5 py-2 rounded-2xl shadow-sm">
          <div className="text-right">
            <div className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Patient Identifier</div>
            <div className="text-xs font-mono font-bold text-mint-600 dark:text-mint-400">{user?.patient_id}</div>
          </div>
          <button
            onClick={copyPatientId}
            title="Copy Patient ID"
            className="p-1.5 hover:bg-slate-100 dark:hover:bg-slate-700 rounded-lg text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 transition-colors"
          >
            {copied ? <CheckCircle className="w-4 h-4 text-emerald-500" /> : <Copy className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* Main Settings Form */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
        <form onSubmit={handleSave} className="space-y-4">
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Biological Demographics</h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Age</label>
              <input
                type="number"
                min="1"
                max="120"
                value={age}
                onChange={(e) => setAge(Number(e.target.value))}
                className="w-full px-3.5 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs focus:ring-2 focus:ring-mint-500/20 outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Gender</label>
              <select
                value={gender}
                onChange={(e) => setGender(e.target.value)}
                className="w-full px-3.5 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs focus:ring-2 focus:ring-mint-500/20 outline-none"
              >
                <option value="Not specified">Not specified</option>
                <option value="Female">Female</option>
                <option value="Male">Male</option>
                <option value="Non-binary">Non-binary</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Skin Type</label>
              <select
                value={skinType}
                onChange={(e) => setSkinType(e.target.value)}
                className="w-full px-3.5 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs focus:ring-2 focus:ring-mint-500/20 outline-none"
              >
                <option value="Normal">Normal</option>
                <option value="Oily">Oily</option>
                <option value="Dry">Dry</option>
                <option value="Combination">Combination</option>
                <option value="Sensitive">Sensitive</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Hair Type</label>
              <select
                value={hairType}
                onChange={(e) => setHairType(e.target.value)}
                className="w-full px-3.5 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs focus:ring-2 focus:ring-mint-500/20 outline-none"
              >
                <option value="Straight">Straight</option>
                <option value="Wavy">Wavy</option>
                <option value="Curly">Curly</option>
                <option value="Coily">Coily</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Medical &amp; Allergy History</label>
            <textarea
              rows={3}
              value={history}
              onChange={(e) => setHistory(e.target.value)}
              placeholder="e.g. Eczema tendencies, sensitive to benzoyl peroxide, history of contact dermatitis..."
              className="w-full p-3 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs focus:ring-2 focus:ring-mint-500/20 outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white font-bold rounded-xl text-xs uppercase flex items-center justify-center space-x-2 shadow-md hover:opacity-95 transition-opacity disabled:opacity-60"
          >
            <Save className="w-4 h-4" />
            <span>{loading ? 'Saving...' : 'Update Clinical Profile'}</span>
          </button>

          {saved && (
            <div className="text-center text-xs font-bold text-emerald-600 dark:text-emerald-400 flex items-center justify-center space-x-1">
              <CheckCircle className="w-4 h-4" />
              <span>Profile updated successfully!</span>
            </div>
          )}
          {profileError && (
            <div className="text-center text-xs font-semibold text-rose-600 dark:text-rose-400">
              {profileError}
            </div>
          )}
        </form>
      </div>

      {/* Data Management & Privacy Section */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md space-y-6 transition-colors">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-slate-200/70 dark:border-slate-800 pb-4">
          <div className="flex items-start space-x-3">
            <div className="w-10 h-10 rounded-xl bg-mint-50 dark:bg-mint-950/50 text-[#0294a5] dark:text-mint-400 flex items-center justify-center shrink-0">
              <Shield className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-extrabold text-slate-800 dark:text-slate-100">
                Data Management &amp; Privacy
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Review stored scans, delete individual records, clear scan history, or permanently erase your account.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={loadScans}
            disabled={scansLoading}
            className="self-start sm:self-auto px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 flex items-center space-x-1.5 transition-colors"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${scansLoading ? 'animate-spin' : ''}`} />
            <span>Refresh List</span>
          </button>
        </div>

        {dataSuccess && (
          <div className="bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 text-emerald-700 dark:text-emerald-300 px-4 py-3 rounded-xl text-xs font-medium flex items-center space-x-2">
            <CheckCircle className="w-4 h-4 shrink-0" />
            <span>{dataSuccess}</span>
          </div>
        )}

        {dataError && (
          <div className="bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 px-4 py-3 rounded-xl text-xs font-medium flex items-center space-x-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{dataError}</span>
          </div>
        )}

        {/* A. Individual Scan History List */}
        <div className="space-y-3">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 flex items-center space-x-1.5">
              <Database className="w-3.5 h-3.5" />
              <span>Stored Scan History ({scans.length})</span>
            </h4>

            {/* B. Delete All Scan History Trigger */}
            {scans.length > 0 && !confirmDeleteAll && (
              <button
                type="button"
                onClick={() => {
                  setConfirmDeleteAll(true);
                  setConfirmDeleteScanId(null);
                  setDataSuccess(null);
                  setDataError(null);
                }}
                className="self-start sm:self-auto px-3 py-1.5 rounded-xl bg-rose-50 dark:bg-rose-950/40 hover:bg-rose-100 dark:hover:bg-rose-900/50 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 text-xs font-bold flex items-center space-x-1.5 transition-colors"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>Delete All Scan History</span>
              </button>
            )}
          </div>

          {/* Explicit confirmation banner for Delete All */}
          {confirmDeleteAll && (
            <div className="p-4 rounded-2xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div className="text-xs text-rose-800 dark:text-rose-200">
                <span className="font-bold block">Confirm deleting all {scans.length} scan record(s)?</span>
                <span>This will permanently remove every scan, uploaded photo, heatmap, and clinical report for your account.</span>
              </div>
              <div className="flex items-center space-x-2 shrink-0">
                <button
                  type="button"
                  onClick={() => setConfirmDeleteAll(false)}
                  disabled={deletingAll}
                  className="px-3 py-1.5 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-300"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={handleDeleteAllScans}
                  disabled={deletingAll}
                  className="px-3.5 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold disabled:opacity-60"
                >
                  {deletingAll ? 'Deleting...' : 'Confirm Delete All'}
                </button>
              </div>
            </div>
          )}

          {scansLoading ? (
            <div className="py-8 text-center text-xs text-slate-400">Loading your stored scan records...</div>
          ) : scans.length === 0 ? (
            <div className="py-8 px-4 rounded-2xl bg-slate-50 dark:bg-slate-800/40 border border-dashed border-slate-200 dark:border-slate-700 text-center">
              <FileText className="w-8 h-8 text-slate-300 dark:text-slate-600 mx-auto mb-2" />
              <p className="text-xs font-semibold text-slate-600 dark:text-slate-300">No stored scans found</p>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Start a New Scan to capture facial and scalp biomarker diagnostics.
              </p>
            </div>
          ) : (
            <div className="space-y-2.5">
              {scans.map((scan) => {
                const isConfirming = confirmDeleteScanId === scan.id;
                const isDeleting = deletingScanId === scan.id;
                const hasFront = Boolean(scan.image_front);
                const hasScalp = Boolean(scan.image_top_scalp);

                return (
                  <div
                    key={scan.id}
                    className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200/80 dark:border-slate-700/80 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3"
                  >
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs font-mono font-bold text-[#0294a5] dark:text-mint-400">
                          DRM-SCN-{scan.id}
                        </span>
                        <span className="text-xs font-semibold text-slate-700 dark:text-slate-200">
                          {new Date(scan.created_at).toLocaleString()}
                        </span>
                      </div>
                      <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-500 dark:text-slate-400">
                        <span className="px-2 py-0.5 rounded-md bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 font-semibold text-slate-700 dark:text-slate-200">
                          Skin: {scan.skin_health_score}/100
                        </span>
                        <span className="px-2 py-0.5 rounded-md bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 font-semibold text-slate-700 dark:text-slate-200">
                          Hair: {scan.hair_health_score}/100
                        </span>
                        <span>
                          {hasFront && hasScalp
                            ? 'Facial & Scalp Images + Clinical Report'
                            : hasFront
                            ? 'Front Image + Clinical Report'
                            : 'Clinical Record'}
                        </span>
                      </div>
                    </div>

                    <div className="flex items-center space-x-2 shrink-0">
                      {!isConfirming ? (
                        <>
                          <button
                            type="button"
                            onClick={() => handleViewScan(scan.id)}
                            className="px-3 py-1.5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
                          >
                            View Analysis
                          </button>
                          <button
                            type="button"
                            onClick={() => {
                              setConfirmDeleteScanId(scan.id);
                              setConfirmDeleteAll(false);
                              setDataSuccess(null);
                              setDataError(null);
                            }}
                            className="px-3 py-1.5 rounded-xl bg-rose-50 dark:bg-rose-950/40 hover:bg-rose-100 dark:hover:bg-rose-900/50 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 text-xs font-bold flex items-center space-x-1 transition-colors"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                            <span>Delete</span>
                          </button>
                        </>
                      ) : (
                        <div className="flex items-center space-x-2">
                          <span className="text-[11px] font-bold text-rose-600 dark:text-rose-400">Delete scan?</span>
                          <button
                            type="button"
                            onClick={() => setConfirmDeleteScanId(null)}
                            disabled={isDeleting}
                            className="px-2.5 py-1 rounded-lg bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-600 dark:text-slate-300"
                          >
                            Cancel
                          </button>
                          <button
                            type="button"
                            onClick={() => handleDeleteSingleScan(scan.id)}
                            disabled={isDeleting}
                            className="px-3 py-1 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold disabled:opacity-60"
                          >
                            {isDeleting ? 'Deleting...' : 'Confirm'}
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* C. Patient Account & Personal Data Deletion */}
        <div className="pt-4 border-t border-slate-200/70 dark:border-slate-800 space-y-3">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-rose-600 dark:text-rose-400 flex items-center space-x-1.5">
                <UserX className="w-3.5 h-3.5" />
                <span>Account Deletion</span>
              </h4>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Permanently remove your Dr.Derma account, personal profile details, and all associated scan records.
              </p>
            </div>
            {!showAccountDelete && (
              <button
                type="button"
                onClick={() => {
                  setShowAccountDelete(true);
                  setAccountDeleteError(null);
                }}
                className="self-start sm:self-auto px-4 py-2 rounded-xl border border-rose-300 dark:border-rose-800 text-rose-700 dark:text-rose-300 hover:bg-rose-50 dark:hover:bg-rose-950/40 text-xs font-bold transition-colors"
              >
                Delete Account
              </button>
            )}
          </div>

          {showAccountDelete && (
            <form
              onSubmit={handleDeleteAccount}
              className="p-4 rounded-2xl bg-rose-50/70 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-800 space-y-3"
            >
              <div className="flex items-start space-x-2 text-xs text-rose-800 dark:text-rose-200">
                <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-rose-600 dark:text-rose-400" />
                <div>
                  <span className="font-bold">Permanent Action:</span> This permanently deletes your patient account (
                  <span className="font-mono font-bold">{user?.patient_id}</span>), all scan images, heatmaps, biomarker analysis, and clinical reports.
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-[11px] font-bold text-slate-700 dark:text-slate-300 mb-1">
                    Current Password
                  </label>
                  <div className="relative">
                    <Lock className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5" />
                    <input
                      type="password"
                      required
                      value={deletePassword}
                      onChange={(e) => setDeletePassword(e.target.value)}
                      placeholder="Enter your password"
                      className="w-full pl-8 pr-3 py-2 bg-white dark:bg-slate-900 border border-rose-200 dark:border-rose-800 rounded-xl text-xs text-slate-800 dark:text-slate-100 outline-none focus:ring-2 focus:ring-rose-500/30"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-[11px] font-bold text-slate-700 dark:text-slate-300 mb-1">
                    Type DELETE to confirm
                  </label>
                  <input
                    type="text"
                    required
                    value={deleteConfirmText}
                    onChange={(e) => setDeleteConfirmText(e.target.value)}
                    placeholder="DELETE"
                    className="w-full px-3 py-2 bg-white dark:bg-slate-900 border border-rose-200 dark:border-rose-800 rounded-xl text-xs font-mono text-slate-800 dark:text-slate-100 outline-none focus:ring-2 focus:ring-rose-500/30"
                  />
                </div>
              </div>

              {accountDeleteError && (
                <div className="text-xs font-semibold text-rose-700 dark:text-rose-300">{accountDeleteError}</div>
              )}

              <div className="flex items-center justify-end space-x-2 pt-1">
                <button
                  type="button"
                  onClick={() => {
                    setShowAccountDelete(false);
                    setDeletePassword('');
                    setDeleteConfirmText('');
                    setAccountDeleteError(null);
                  }}
                  disabled={deletingAccount}
                  className="px-3.5 py-2 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={deletingAccount}
                  className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold shadow-sm disabled:opacity-60"
                >
                  {deletingAccount ? 'Deleting Account...' : 'Permanently Delete Account'}
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};
