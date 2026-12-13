import React, { createContext, useContext, useState, useEffect } from 'react';
import { User, ScanDetail } from '../types';
import { api } from '../api';

interface AuthContextType {
  user: User | null;
  token: string | null;
  activeScan: ScanDetail | null;
  activeTab: string;
  login: (token: string, user: User) => void;
  logout: () => void;
  setActiveScan: (scan: ScanDetail | null) => void;
  setActiveTab: (tab: string) => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [token, setToken] = useState<string | null>(localStorage.getItem('dermavision_token'));
  const [user, setUser] = useState<User | null>(() => {
    try {
      const saved = localStorage.getItem('dermavision_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      localStorage.removeItem('dermavision_user');
      return null;
    }
  });
  const [activeScan, setActiveScan] = useState<ScanDetail | null>(null);
  const [activeTab, setActiveTab] = useState<string>('Dashboard');

  // Apply persisted theme immediately on initial app load
  useEffect(() => {
    if (localStorage.getItem('dermavision_theme') === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, []);

  const login = (newToken: string, newUser: User) => {
    setToken(newToken);
    setUser(newUser);
    localStorage.setItem('dermavision_token', newToken);
    localStorage.setItem('dermavision_user', JSON.stringify(newUser));
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    setActiveScan(null);
    localStorage.removeItem('dermavision_token');
    localStorage.removeItem('dermavision_user');
  };

  const refreshUser = async () => {
    if (!token) return;
    try {
      const u = await api.getMe();
      setUser(u);
      localStorage.setItem('dermavision_user', JSON.stringify(u));
    } catch {
      logout();
    }
  };

  useEffect(() => {
    if (token) {
      refreshUser();
    }
  }, [token]);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        activeScan,
        activeTab,
        login,
        logout,
        setActiveScan,
        setActiveTab,
        refreshUser
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within an AuthProvider');
  return context;
};
