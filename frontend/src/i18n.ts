// English-only copy dictionary for Dr.Derma
export const TRANSLATIONS: Record<string, string> = {
  "app.title": "Dr.Derma - Intelligent AI Skin & Hair Analysis",
  "nav.dashboard": "Dashboard",
  "nav.new_scan": "New Scan",
  "nav.analysis": "Analysis",
  "nav.recommendations": "Recommendations",
  "nav.routine": "Routine",
  "nav.progress": "Progress",
  "nav.reports": "Reports",
  "nav.profile": "Profile & Settings",
  "nav.admin": "Admin",
  "nav.logout": "Sign Out",
  "btn.start_scan": "Start New Scan",
  "btn.mock_scan": "Generate Demo Scan",
  "btn.retake": "Retake Angle",
  "btn.capture": "Capture Photo",
  "btn.upload": "Upload File",
  "btn.submit_analysis": "Analyze Scan Now",
  "ui.patient_id": "Patient ID",
  "ui.skin_health": "Skin Health Score",
  "ui.hair_health": "Hair Health Score",
  "ui.detected_conditions": "Detected Biomarkers",
  "ui.recommendations": "Personalized Advice",
  "ui.routine": "Daily Care Regimen",
  "chat.title": "Dr.Derma Assistant",
  "chat.placeholder": "Ask anything about skin, hair, or scan results...",
  "chat.send": "Send"
};

export function t(key: string): string {
  return TRANSLATIONS[key] || key;
}
