import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api';
import { Sparkles, LogOut, ShieldCheck, Sun, Moon } from 'lucide-react';

export const Navbar: React.FC = () => {
  const { user, logout, setActiveTab } = useAuth();
  const [isDark, setIsDark] = useState<boolean>(() => {
    return document.documentElement.classList.contains('dark') ||
      localStorage.getItem('dermavision_theme') === 'dark';
  });

  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('dermavision_theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('dermavision_theme', 'light');
    }
  }, [isDark]);

  const toggleTheme = () => {
    const nextDark = !isDark;
    setIsDark(nextDark);
    if (user) {
      api.updateProfile({ dark_mode: nextDark }).catch(() => {});
    }
  };

  return (
    <header className="sticky top-0 z-40 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border-b border-slate-200/80 dark:border-slate-800 px-6 py-3.5 flex items-center justify-between shadow-sm transition-colors">
      <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setActiveTab('Dashboard')}>
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-[#0294a5] to-[#7d7bf2] flex items-center justify-center text-white shadow-md shadow-[#0294a5]/20">
          <Sparkles className="w-5 h-5" />
        </div>
        <div>
          <h1 className="text-xl font-extrabold bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] bg-clip-text text-transparent tracking-tight">
            Dr.Derma
          </h1>
          <p className="text-[11px] font-medium text-slate-500 dark:text-slate-400 tracking-wide">
            Intelligent AI Skin &amp; Hair Analysis
          </p>
        </div>
      </div>

      <div className="flex items-center space-x-3 sm:space-x-4">
        {user && (
          <div
            onClick={() => setActiveTab('Profile')}
            className="hidden sm:flex items-center space-x-2 bg-gradient-to-r from-mint-50 to-lavender-50 dark:from-slate-800 dark:to-slate-850 border border-mint-200/60 dark:border-slate-700 px-3 py-1.5 rounded-full text-xs font-semibold text-slate-700 dark:text-slate-200 shadow-sm cursor-pointer hover:border-mint-400 transition-colors"
          >
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span>Patient ID:</span>
            <span className="text-mint-700 dark:text-mint-400 font-mono font-bold">{user.patient_id}</span>
          </div>
        )}

        {/* Theme toggle */}
        <button
          onClick={toggleTheme}
          title={isDark ? "Switch to Light Mode" : "Switch to Dark Mode"}
          className="p-2 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-600 dark:text-slate-300 transition-colors"
        >
          {isDark ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-600" />}
        </button>

        {user && (
          <div className="flex items-center space-x-2 pl-2 border-l border-slate-200 dark:border-slate-800">
            {user.is_admin && (
              <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-indigo-100 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
                <ShieldCheck className="w-3 h-3 mr-1" /> Admin
              </span>
            )}
            <button
              onClick={() => setActiveTab('Profile')}
              className="text-right hidden md:block hover:opacity-80 transition-opacity"
            >
              <div className="text-xs font-bold text-slate-800 dark:text-slate-100">{user.username}</div>
              <div className="text-[10px] text-slate-500 dark:text-slate-400">{user.skin_type} Skin</div>
            </button>
            <button
              onClick={logout}
              title="Sign Out"
              className="p-2 text-slate-500 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 rounded-lg transition-colors"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    </header>
  );
};
