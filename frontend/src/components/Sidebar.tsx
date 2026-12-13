import React from 'react';
import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard,
  Camera,
  Activity,
  HeartHandshake,
  CalendarCheck,
  TrendingUp,
  FileText,
  ShieldAlert,
  UserCircle
} from 'lucide-react';

export const Sidebar: React.FC = () => {
  const { activeTab, setActiveTab, user } = useAuth();

  const navItems = [
    { key: 'Dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { key: 'New Scan', label: 'New Scan', icon: Camera, highlight: true },
    { key: 'Analysis', label: 'Analysis', icon: Activity },
    { key: 'Recommendations', label: 'Recommendations', icon: HeartHandshake },
    { key: 'Routine', label: 'Routine', icon: CalendarCheck },
    { key: 'Progress', label: 'Progress', icon: TrendingUp },
    { key: 'Reports', label: 'Reports', icon: FileText },
    { key: 'Profile', label: 'Profile & Settings', icon: UserCircle },
  ];

  if (user?.is_admin) {
    navItems.push({ key: 'Admin', label: 'Admin', icon: ShieldAlert, highlight: false });
  }

  return (
    <aside className="w-64 bg-white/90 dark:bg-slate-900/90 backdrop-blur-md border-r border-slate-200/80 dark:border-slate-800 min-h-[calc(100vh-65px)] px-4 py-5 flex flex-col shrink-0 shadow-sm transition-colors">
      <nav className="space-y-2">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.key;
          return (
            <button
              key={item.key}
              onClick={() => setActiveTab(item.key)}
              className={`w-full flex items-center space-x-3 px-3.5 py-2.5 rounded-xl text-sm font-semibold transition-all duration-200 ${
                isActive
                  ? 'bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white shadow-md shadow-[#0294a5]/25 translate-x-1'
                  : item.highlight
                  ? 'bg-mint-100/60 dark:bg-mint-950/40 text-mint-700 dark:text-mint-400 hover:bg-mint-100 dark:hover:bg-mint-900/50 font-bold border border-mint-200/60 dark:border-mint-800/50'
                  : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100/80 dark:hover:bg-slate-800/60'
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? 'text-white' : item.highlight ? 'text-mint-600 dark:text-mint-400' : 'text-slate-500 dark:text-slate-400'}`} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>
    </aside>
  );
};
