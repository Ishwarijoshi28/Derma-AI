import React, { useEffect, useState } from 'react';
import { api } from '../api';
import { AnalyticsSummary, User } from '../types';
import { ShieldCheck, Users, Activity, MessageSquare, Star, Send } from 'lucide-react';

export const AdminView: React.FC = () => {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [feedbacks, setFeedbacks] = useState<any[]>([]);
  const [rating, setRating] = useState(5);
  const [message, setMessage] = useState('');
  const [feedbackSent, setFeedbackSent] = useState(false);

  useEffect(() => {
    api.getAnalytics().then(setAnalytics).catch(() => {});
    api.getAllUsers().then(setUsers).catch(() => {});
    api.getFeedbackList().then(setFeedbacks).catch(() => {});
  }, []);

  const handleFeedbackSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;
    try {
      await api.submitFeedback(rating, message);
      setMessage('');
      setFeedbackSent(true);
      api.getFeedbackList().then(setFeedbacks).catch(() => {});
      setTimeout(() => setFeedbackSent(false), 3000);
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="space-y-8 max-w-5xl mx-auto animate-in fade-in duration-300">
      <div>
        <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800 text-indigo-700 dark:text-indigo-300 text-xs font-bold uppercase mb-2">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>System Administration & Metrics</span>
        </div>
        <h2 className="text-2xl font-black text-slate-800 dark:text-slate-100">Hospital Administration & Analytics</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
          System telemetry, user registries, and real-time patient feedback.
        </p>
      </div>

      {/* Analytics KPI Stat Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-5 border border-slate-200 dark:border-slate-800 shadow-sm text-center transition-colors">
          <div className="text-[11px] font-bold text-slate-400 uppercase">Total Patients</div>
          <div className="text-3xl font-black text-slate-800 dark:text-slate-100 mt-1">{analytics?.total_users || 0}</div>
        </div>
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-5 border border-slate-200 dark:border-slate-800 shadow-sm text-center transition-colors">
          <div className="text-[11px] font-bold text-slate-400 uppercase">Total Scans</div>
          <div className="text-3xl font-black text-mint-600 dark:text-mint-400 mt-1">{analytics?.total_scans || 0}</div>
        </div>
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-5 border border-slate-200 dark:border-slate-800 shadow-sm text-center transition-colors">
          <div className="text-[11px] font-bold text-slate-400 uppercase">Avg Skin Score</div>
          <div className="text-3xl font-black text-indigo-600 dark:text-indigo-400 mt-1">{analytics?.avg_skin_score || 0}</div>
        </div>
        <div className="bg-white dark:bg-slate-900 rounded-3xl p-5 border border-slate-200 dark:border-slate-800 shadow-sm text-center transition-colors">
          <div className="text-[11px] font-bold text-slate-400 uppercase">Model Engine</div>
          <div className="text-2xl font-black text-emerald-600 dark:text-emerald-400 mt-1">
            {analytics?.model_accuracy && analytics.model_accuracy > 0 ? `${analytics.model_accuracy}%` : 'Baseline CV'}
          </div>
        </div>
      </div>

      {/* User Directory */}
      <div className="bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
        <h3 className="font-bold text-sm text-slate-800 dark:text-slate-100 mb-4 flex items-center space-x-2">
          <Users className="w-4 h-4 text-mint-600 dark:text-mint-400" />
          <span>Registered Patient Directory</span>
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-400 uppercase">
                <th className="py-2.5 px-3">Patient ID</th>
                <th className="py-2.5 px-3">Username</th>
                <th className="py-2.5 px-3">Email</th>
                <th className="py-2.5 px-3">Age</th>
                <th className="py-2.5 px-3">Skin Type</th>
                <th className="py-2.5 px-3">Registered</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id} className="border-b border-slate-100 dark:border-slate-800/60 hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                  <td className="py-2.5 px-3 font-mono font-bold text-mint-700 dark:text-mint-400">{u.patient_id}</td>
                  <td className="py-2.5 px-3 font-bold text-slate-800 dark:text-slate-100">{u.username}</td>
                  <td className="py-2.5 px-3 text-slate-500 dark:text-slate-400">{u.email}</td>
                  <td className="py-2.5 px-3 text-slate-700 dark:text-slate-300">{u.age}</td>
                  <td className="py-2.5 px-3 text-slate-700 dark:text-slate-300">{u.skin_type}</td>
                  <td className="py-2.5 px-3 text-slate-400">{new Date(u.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Feedback Submission & Feed */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-3xl p-6 border border-slate-200/80 shadow-md">
          <h3 className="font-bold text-sm text-slate-800 mb-1">Submit Application Feedback</h3>
          <p className="text-xs text-slate-500 mb-4">Rate diagnostic quality and share user feedback.</p>

          <form onSubmit={handleFeedbackSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Rating</label>
              <div className="flex items-center space-x-2">
                {[1, 2, 3, 4, 5].map((star) => (
                  <button
                    type="button"
                    key={star}
                    onClick={() => setRating(star)}
                    className="p-1 focus:outline-none"
                  >
                    <Star
                      className={`w-6 h-6 ${
                        star <= rating ? 'text-amber-400 fill-amber-400' : 'text-slate-200'
                      }`}
                    />
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Message</label>
              <textarea
                rows={3}
                required
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Share your diagnostic experience or comments..."
                className="w-full p-3 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-mint-500 focus:outline-none"
              />
            </div>

            <button
              type="submit"
              className="w-full py-2.5 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white font-bold rounded-xl text-xs uppercase shadow-md"
            >
              Submit Feedback
            </button>
            {feedbackSent && (
              <div className="text-center text-xs font-bold text-emerald-600">Feedback submitted! Thank you.</div>
            )}
          </form>
        </div>

        <div className="bg-white rounded-3xl p-6 border border-slate-200/80 shadow-md flex flex-col justify-between">
          <div>
            <h3 className="font-bold text-sm text-slate-800 mb-4">Recent Patient Feedback</h3>
            <div className="space-y-3 overflow-y-auto max-h-64">
              {feedbacks.length === 0 ? (
                <div className="text-center text-xs text-slate-400 py-8">No feedback records yet.</div>
              ) : (
                feedbacks.map((f, i) => (
                  <div key={i} className="p-3 rounded-xl bg-slate-50 border border-slate-200/60">
                    <div className="flex items-center justify-between text-[11px] mb-1">
                      <span className="font-bold text-slate-700">{f.username}</span>
                      <span className="text-amber-500 font-bold">★ {f.rating}/5</span>
                    </div>
                    <p className="text-xs text-slate-600">{f.message}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
