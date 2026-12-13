const API_BASE = '/api';

function getAuthHeaders(): HeadersInit {
  const token = localStorage.getItem('dermavision_token');
  return {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {})
  };
}

export const api = {
  // Auth
  async register(data: any) {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Registration failed');
    }
    return res.json();
  },

  async login(data: any) {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Login failed');
    }
    return res.json();
  },

  async getMe() {
    const res = await fetch(`${API_BASE}/auth/me`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Not authenticated');
    return res.json();
  },

  async forgotPassword(email: string) {
    const res = await fetch(`${API_BASE}/auth/forgot-password`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email })
    });
    return res.json();
  },

  async resetPassword(token: string, new_password: string) {
    const res = await fetch(`${API_BASE}/auth/reset-password`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token, new_password })
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Reset failed');
    }
    return res.json();
  },

  // Users
  async updateProfile(updates: any) {
    const res = await fetch(`${API_BASE}/users/profile`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify(updates)
    });
    if (!res.ok) throw new Error('Failed to update profile');
    return res.json();
  },

  // Scans
  async getScans() {
    const res = await fetch(`${API_BASE}/scans`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to fetch scans');
    return res.json();
  },

  async getScan(id: number) {
    const res = await fetch(`${API_BASE}/scans/${id}`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to fetch scan details');
    return res.json();
  },

  async analyzeScan(formData: FormData) {
    const token = localStorage.getItem('dermavision_token');
    const res = await fetch(`${API_BASE}/scans/analyze`, {
      method: 'POST',
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {})
      },
      body: formData
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Scan analysis failed');
    }
    return res.json();
  },

  async createMockScan() {
    const res = await fetch(`${API_BASE}/scans/mock`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to generate mock scan');
    return res.json();
  },

  async deleteScan(id: number) {
    const res = await fetch(`${API_BASE}/scans/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to delete scan');
    }
    return res.json();
  },

  async deleteAllScans() {
    const res = await fetch(`${API_BASE}/scans`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to delete scan history');
    }
    return res.json();
  },

  async deleteAccount(password: string, confirm_text: string) {
    const res = await fetch(`${API_BASE}/users/profile`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
      body: JSON.stringify({ password, confirm_text })
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to delete account');
    }
    return res.json();
  },

  // Recommendations & Routines
  async getLatestRecommendations() {
    const res = await fetch(`${API_BASE}/recommendations/latest`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to fetch recommendations');
    return res.json();
  },

  async getRoutine() {
    const res = await fetch(`${API_BASE}/recommendations/routine`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to fetch routine');
    return res.json();
  },

  // Chatbot
  async sendChatMessage(message: string, scan_id?: number) {
    const res = await fetch(`${API_BASE}/chatbot/message`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ message, scan_id })
    });
    if (!res.ok) throw new Error('Failed to send message');
    return res.json();
  },

  // Reports
  async getReportHtml(scan_id: number) {
    const res = await fetch(`${API_BASE}/reports/${scan_id}/html`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to load report');
    return res.text();
  },

  async downloadScansCsv() {
    const token = localStorage.getItem('dermavision_token');
    const res = await fetch(`${API_BASE}/reports/export/csv`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {}
    });
    if (!res.ok) throw new Error('Failed to export CSV');
    return res.blob();
  },

  // Admin & Feedback
  async getAnalytics() {
    const res = await fetch(`${API_BASE}/admin/analytics`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to fetch analytics');
    return res.json();
  },

  async getAllUsers() {
    const res = await fetch(`${API_BASE}/admin/users`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to fetch users');
    return res.json();
  },

  async submitFeedback(rating: number, message: string) {
    const res = await fetch(`${API_BASE}/admin/feedback`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ rating, message })
    });
    if (!res.ok) throw new Error('Failed to submit feedback');
    return res.json();
  },

  async getFeedbackList() {
    const res = await fetch(`${API_BASE}/admin/feedback`, {
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to fetch feedback');
    return res.json();
  }
};
