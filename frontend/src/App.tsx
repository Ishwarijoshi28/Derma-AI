import React from 'react';
import { useAuth } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { Sidebar } from './components/Sidebar';
import { ChatbotDrawer } from './components/ChatbotDrawer';
import { AuthView } from './views/AuthView';
import { DashboardView } from './views/DashboardView';
import { NewScanView } from './views/NewScanView';
import { AnalysisView } from './views/AnalysisView';
import { RecommendationsView } from './views/RecommendationsView';
import { RoutineView } from './views/RoutineView';
import { ProgressView } from './views/ProgressView';
import { ReportsView } from './views/ReportsView';
import { AdminView } from './views/AdminView';
import { ProfileView } from './views/ProfileView';

export const App: React.FC = () => {
  const { user, activeTab } = useAuth();

  if (!user) {
    return <AuthView />;
  }

  const renderActiveTab = () => {
    switch (activeTab) {
      case 'Dashboard':
        return <DashboardView />;
      case 'New Scan':
        return <NewScanView />;
      case 'Analysis':
        return <AnalysisView />;
      case 'Recommendations':
        return <RecommendationsView />;
      case 'Routine':
        return <RoutineView />;
      case 'Progress':
        return <ProgressView />;
      case 'Reports':
        return <ReportsView />;
      case 'Profile':
        return <ProfileView />;
      case 'Admin':
        return user.is_admin ? <AdminView /> : <DashboardView />;
      default:
        return <DashboardView />;
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-br from-[#d8f3f6]/40 via-white/50 to-[#e2e5fc]/40 dark:from-slate-950 dark:via-slate-900 dark:to-slate-950 text-slate-800 dark:text-slate-100 transition-colors">
      <Navbar />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <main className="flex-1 overflow-y-auto p-6 md:p-8">
          {renderActiveTab()}
        </main>
      </div>
      <ChatbotDrawer />
    </div>
  );
};
