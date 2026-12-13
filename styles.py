import streamlit as st
import textwrap


def inject_custom_css(dark_mode=False):
    """Inject a polished clinical theme for the Streamlit app with optional dark mode."""
    # Base CSS (always injected first)
    css_content = """
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
    :root {
        --teal: #0294a5;
        --teal-dark: #017987;
        --teal-light: #4ecdc4;
        --lavender: #7d7bf2;
        --lavender-light: #a8b4ff;
        --mint-bg: #d8f3f6;
        --lavender-bg: #e2e5fc;
        --pink: #ff6b9d;
        --orange: #ffa726;
        --purple: #9b59b6;
        --success: #14ba96;
        --ink: #0f172a;
        --muted: #64748b;
        --line: rgba(15, 23, 42, 0.08);
        --panel: rgba(255, 255, 255, 0.92);
        --shadow: 0 18px 45px rgba(15, 23, 42, 0.12);
        --shadow-color: 0 22px 55px rgba(2, 148, 165, 0.15);
        --radius: 18px;
    }

    html, body, [class*="css"] {
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        font-size: 16px;
        line-height: 1.6;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
    }

    .stApp {
        color: var(--ink);
        background:
            radial-gradient(circle at 10% 20%, rgba(78, 205, 196, 0.25) 0%, transparent 50%),
            radial-gradient(circle at 90% 80%, rgba(168, 180, 255, 0.25) 0%, transparent 50%),
            radial-gradient(circle at 50% 50%, rgba(255, 107, 157, 0.12) 0%, transparent 60%),
            linear-gradient(135deg, #e8f8f9 0%, #f0f4ff 50%, #f5e8ff 100%);
    }

    .block-container {
        max-width: 1240px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    #MainMenu, footer { visibility: hidden; }

    header[data-testid="stHeader"] {
        background: transparent !important;
        pointer-events: none;
    }

    header[data-testid="stHeader"] * {
        pointer-events: auto;
    }

    h1, h2, h3, h4, h5, h6 {
        color: var(--ink) !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
        line-height: 1.2 !important;
        margin-bottom: 0.75rem !important;
    }
    
    h1 { font-size: clamp(2rem, 4vw, 3rem) !important; }
    h2 { font-size: clamp(1.5rem, 3vw, 2.25rem) !important; }
    h3 { font-size: clamp(1.25rem, 2.5vw, 1.75rem) !important; }
    h4 { font-size: clamp(1.1rem, 2vw, 1.4rem) !important; }

    p, li, label, span, div { line-height: 1.6; }
    p { color: var(--muted); margin-bottom: 0.75rem; }
    label { font-weight: 500; color: var(--ink); }

    section[data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.88) !important;
        border-right: 1px solid rgba(2, 148, 165, 0.15) !important;
        backdrop-filter: blur(20px) !important;
        z-index: 100 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding: 1.25rem 1rem;
    }

    .sidebar-user-card {
        background: rgba(255, 255, 255, 0.75);
        border: 1px solid rgba(2, 148, 165, 0.18);
        border-radius: 16px;
        padding: 16px;
        margin: 14px 0;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.05);
    }
    
    .sidebar-info-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        font-size: 0.85rem;
    }
    .sidebar-info-row:last-child {
        margin-bottom: 0;
    }
    .sidebar-info-label {
        color: #64748b;
        font-weight: 600;
    }
    .sidebar-info-val {
        font-weight: 700;
        color: #0f172a;
    }

    .clinical-card, .auth-glass, .stat-card, .innovation-card, .timeline-content, .product-card {
        background: rgba(255, 255, 255, 0.96);
        border: 1px solid rgba(255, 255, 255, 0.9);
        box-shadow: 0 20px 50px rgba(15, 23, 42, 0.08), 0 8px 20px rgba(2, 148, 165, 0.06);
        backdrop-filter: blur(20px);
    }

    .auth-glass {
        background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(216,243,246,0.92) 50%, rgba(226,229,252,0.92) 100%);
        border: 2px solid rgba(2, 148, 165, 0.2);
        box-shadow: 0 25px 60px rgba(2, 148, 165, 0.2), 0 10px 30px rgba(125, 123, 242, 0.15);
    }
    .auth-glass h1, .auth-glass h2, .auth-glass h3 { color: #0f172a !important; font-size: clamp(1.5rem, 2.5vw, 2rem) !important; font-weight: 800 !important; }
    .auth-glass p, .auth-glass label { color: #0f172a !important; font-size: clamp(0.95rem, 1.4vw, 1.1rem) !important; font-weight: 600 !important; }

    .clinical-card {
        border-radius: var(--radius);
        padding: clamp(16px, 2.5vw, 24px);
        margin-bottom: clamp(16px, 2vw, 20px);
        overflow-wrap: break-word;
        word-wrap: break-word;
        hyphens: auto;
    }
    .clinical-card h3, .clinical-card h4 { color: #0f172a !important; font-size: clamp(1.2rem, 2vw, 1.5rem) !important; font-weight: 800 !important; }
    .clinical-card p, .clinical-card li { color: #0f172a !important; font-size: clamp(0.95rem, 1.4vw, 1.1rem) !important; font-weight: 500 !important; }

    .clinical-card:hover, .innovation-card:hover, .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 22px 55px rgba(15, 23, 42, 0.1);
    }

    .welcome-hero {
        background: linear-gradient(135deg, rgba(255,255,255,0.98), rgba(216,243,246,0.85), rgba(226,229,252,0.85));
        border: 2px solid rgba(255,255,255,0.95);
        border-radius: 22px;
        box-shadow: 0 25px 60px rgba(2, 148, 165, 0.12), 0 12px 30px rgba(125, 123, 242, 0.08);
        padding: clamp(24px, 4vw, 40px);
        margin-bottom: clamp(20px, 3vw, 28px);
    }

    .welcome-hero h2 {
        margin: 0 !important;
        font-size: clamp(1.75rem, 3vw, 2.35rem) !important;
        color: #0f172a !important;
        font-weight: 800 !important;
    }
    .welcome-hero p { color: #0f172a !important; font-size: clamp(1rem, 1.5vw, 1.15rem) !important; font-weight: 600 !important; }

    .hero-score-card {
        color: white !important;
        background: linear-gradient(135deg, #0294a5 0%, #14ba96 46%, #7d7bf2 100%);
        border-radius: 22px;
        padding: clamp(22px, 3vw, 30px);
        box-shadow: 0 25px 60px rgba(2, 148, 165, 0.3), 0 12px 30px rgba(125, 123, 242, 0.2);
        margin-bottom: 22px;
        min-height: 210px;
        border: 2px solid rgba(255, 255, 255, 0.3);
    }

    .hero-score-card h1, .hero-score-card h2, .hero-score-card h3, .hero-score-card p, .hero-score-card span {
        color: white !important;
    }

    .stat-card {
        border-radius: 16px;
        padding: clamp(14px, 2.5vw, 20px);
        margin-bottom: clamp(12px, 2vw, 16px);
        min-height: clamp(120px, 15vw, 150px);
        transition: transform 0.22s ease, box-shadow 0.22s ease;
        background: linear-gradient(135deg, rgba(255,255,255,0.98), rgba(255,255,255,0.92));
        border: 2px solid rgba(2,148,165,0.15);
    }
    .stat-card h3, .stat-card h4 { color: #0f172a !important; font-size: clamp(1.1rem, 1.8vw, 1.3rem) !important; font-weight: 800 !important; }
    .stat-card p, .stat-card span { color: #0f172a !important; font-size: clamp(0.9rem, 1.3vw, 1rem) !important; font-weight: 600 !important; }

    .badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: clamp(4px, 1vw, 8px) clamp(8px, 1.5vw, 14px);
        border-radius: 999px;
        font-size: clamp(0.7rem, 1.2vw, 0.8rem);
        font-weight: 700;
        white-space: nowrap;
        letter-spacing: 0.02em;
    }
    .badge-success { background: rgba(20, 186, 150, 0.14); color: #07866d; }
    .badge-warning { background: rgba(245, 158, 11, 0.16); color: #b45309; }
    .badge-error { background: rgba(239, 68, 68, 0.14); color: #dc2626; }

    div.stButton > button, div[data-testid="stDownloadButton"] button {
        min-height: clamp(50px, 7vw, 60px);
        border: 0 !important;
        border-radius: 13px !important;
        background: #0294a5 !important;
        color: #ffffff !important;
        font-weight: 800 !important;
        letter-spacing: 0.03em !important;
        box-shadow: 0 8px 20px rgba(2, 148, 165, 0.2) !important;
        transition: transform 0.18s ease, box-shadow 0.18s ease !important;
        white-space: normal !important;
        line-height: 1.2 !important;
        padding: clamp(14px, 3vw, 22px) clamp(20px, 4vw, 35px) !important;
        font-size: clamp(1.3rem, 2vw, 1.55rem) !important;
        text-shadow: none !important;
    }

    div.stButton > button p, 
    div.stButton > button span,
    div[data-testid="stDownloadButton"] button p,
    div[data-testid="stDownloadButton"] button span {
        color: #ffffff !important;
        font-size: inherit !important;
        font-weight: inherit !important;
    }

    div.stButton > button:hover, div[data-testid="stDownloadButton"] button:hover {
        transform: translateY(-1px);
        box-shadow: 0 12px 25px rgba(2, 148, 165, 0.3) !important;
        background: #017987 !important;
        color: #ffffff !important;
    }

    div.stButton > button:hover p, 
    div.stButton > button:hover span,
    div[data-testid="stDownloadButton"] button:hover p,
    div[data-testid="stDownloadButton"] button:hover span {
        color: #ffffff !important;
    }

    .stTextInput input, .stTextArea textarea, .stNumberInput input, .stSelectbox [data-baseweb="select"] {
        border-radius: 12px !important;
        border-color: rgba(15, 23, 42, 0.12) !important;
        background: rgba(255, 255, 255, 0.96) !important;
        font-size: clamp(0.9rem, 1.2vw, 1rem) !important;
        padding: clamp(8px, 1.5vw, 12px) !important;
    }

    div[data-testid="stChatMessage"] {
        border-radius: 16px;
        background: rgba(255,255,255,0.72);
        border: 1px solid rgba(255,255,255,0.7);
        padding: 0.25rem 0.45rem;
    }

    .auth-glass {
        border-radius: 22px;
        padding: clamp(22px, 3vw, 32px);
        margin-top: 10px;
    }

    .innovation-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 16px;
        margin: 24px 0;
    }

    .innovation-header {
        grid-column: 1 / -1;
        text-align: center;
        background: rgba(255,255,255,0.72);
        border: 1px solid rgba(255,255,255,0.72);
        border-radius: 20px;
        padding: clamp(22px, 3vw, 34px);
        box-shadow: var(--shadow);
    }
    .innovation-header h2 { color: #0f172a !important; font-size: clamp(1.6rem, 2.8vw, 2rem) !important; font-weight: 800 !important; }
    .innovation-header p { color: #0f172a !important; font-size: clamp(1rem, 1.5vw, 1.15rem) !important; font-weight: 600 !important; }

    .innovation-card {
        border-radius: 16px;
        padding: clamp(14px, 2.5vw, 20px);
        min-height: clamp(130px, 18vw, 160px);
        transition: transform 0.22s ease, box-shadow 0.22s ease;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        background: linear-gradient(135deg, rgba(255,255,255,0.98), rgba(255,255,255,0.92));
        border: 2px solid rgba(2,148,165,0.15);
    }

    .innovation-icon { font-size: clamp(1.5rem, 2.5vw, 1.9rem); margin-bottom: clamp(6px, 1vw, 8px); }
    .innovation-card h4 { margin: 0 0 clamp(5px, 0.8vw, 7px) 0 !important; color: #0f172a !important; font-size: clamp(1.1rem, 1.6vw, 1.25rem) !important; font-weight: 800 !important; }
    .innovation-card p { margin: 0; font-size: clamp(0.95rem, 1.4vw, 1.05rem); color: #0f172a !important; line-height: 1.5; font-weight: 500 !important; }

    .product-card {
        display: flex;
        gap: clamp(10px, 2vw, 14px);
        border-radius: 16px;
        padding: clamp(12px, 2vw, 16px);
        margin-bottom: clamp(10px, 1.5vw, 14px);
        align-items: center;
        flex-wrap: wrap;
    }
    .product-img-container {
        width: clamp(48px, 7vw, 58px);
        height: clamp(48px, 7vw, 58px);
        border-radius: 14px;
        background: linear-gradient(135deg, rgba(216,243,246,0.95), rgba(226,229,252,0.95));
        display: flex;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        flex: 0 0 clamp(48px, 7vw, 58px);
        border: 2px solid rgba(2,148,165,0.15);
    }
    .product-image {
        width: 100%;
        height: 100%;
        object-fit: cover;
        border-radius: 12px;
    }
    .product-img-placeholder {
        width: clamp(48px, 7vw, 58px);
        height: clamp(48px, 7vw, 58px);
        border-radius: 14px;
        background: linear-gradient(135deg, rgba(216,243,246,0.95), rgba(226,229,252,0.95));
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: clamp(1.3rem, 2vw, 1.6rem);
        flex: 0 0 clamp(48px, 7vw, 58px);
    }
    .product-info h4 { margin: clamp(2px, 0.3vw, 4px) 0 !important; font-size: clamp(1rem, 1.5vw, 1.15rem) !important; color: #0f172a !important; font-weight: 800 !important; }
    .product-category { font-size: clamp(0.75rem, 1.1vw, 0.82rem); text-transform: uppercase; color: var(--lavender); font-weight: 800; letter-spacing: 0.05em; }
    .product-meta { display: flex; gap: clamp(8px, 1.5vw, 12px); flex-wrap: wrap; margin: clamp(2px, 0.3vw, 4px) 0; }
    .product-price { font-weight: 800; color: var(--teal); font-size: clamp(0.95rem, 1.3vw, 1.05rem); }
    .product-rating { color: #d97706; font-weight: 700; font-size: clamp(0.9rem, 1.3vw, 1rem); }
    .product-benefit { font-size: clamp(0.85rem, 1.3vw, 0.95rem); color: #0f172a !important; margin: 0; line-height: 1.4; font-weight: 500 !important; }

    .timeline-step { display: flex; gap: clamp(10px, 2vw, 14px); margin-bottom: clamp(12px, 2vw, 16px); }
    .timeline-dot {
        width: clamp(11px, 1.5vw, 13px);
        height: clamp(11px, 1.5vw, 13px);
        border-radius: 50%;
        flex: 0 0 clamp(11px, 1.5vw, 13px);
        margin-top: clamp(6px, 1vw, 8px);
        box-shadow: 0 0 0 clamp(4px, 0.8vw, 5px) rgba(2,148,165,0.12);
    }
    .timeline-content { flex: 1; border-radius: 15px; padding: clamp(12px, 2vw, 16px); min-width: 0; }
    .timeline-content h4, .timeline-content strong { color: #0f172a !important; font-size: clamp(1rem, 1.5vw, 1.15rem) !important; font-weight: 800 !important; }
    .timeline-content p, .timeline-content span { color: #0f172a !important; font-size: clamp(0.9rem, 1.3vw, 1rem) !important; font-weight: 500 !important; }

    .ai-loading-screen {
        text-align: center;
        padding: 54px 20px;
        background: rgba(255,255,255,0.9);
        border-radius: 20px;
        box-shadow: var(--shadow);
    }
    .ai-spinner {
        width: 58px;
        height: 58px;
        margin: 0 auto 18px;
        border: 4px solid rgba(2,148,165,0.14);
        border-top-color: var(--teal);
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    .loading-bar { width: min(82%, 420px); height: 7px; background: rgba(15,23,42,0.07); border-radius: 99px; margin: 18px auto 0; overflow: hidden; }
    .loading-bar-fill { height: 100%; background: linear-gradient(90deg, var(--teal), var(--lavender)); animation: loadingProgress 2.5s ease-in-out infinite; }

    .diagnosis-panel {
        background: linear-gradient(135deg, rgba(216,243,246,0.62), rgba(226,229,252,0.62));
        border-radius: 18px;
        padding: clamp(16px, 2.5vw, 22px);
        border: 1px solid rgba(2,148,165,0.18);
        margin-top: clamp(10px, 1.5vw, 14px);
    }
    .diagnosis-panel h4 { color: var(--teal) !important; margin-top: 0 !important; font-size: clamp(1rem, 1.5vw, 1.2rem) !important; }

    .capture-progress-bar { height: clamp(6px, 1vw, 8px); background: rgba(15,23,42,0.08); border-radius: 999px; overflow: hidden; margin: clamp(10px, 1.5vw, 14px) 0; }
    .capture-progress-fill { height: 100%; background: linear-gradient(90deg, var(--teal), var(--lavender)); border-radius: 999px; transition: width 0.35s ease; }

    .comparison-container { display: grid; grid-template-columns: 1fr 1fr; gap: clamp(12px, 2vw, 16px); margin-top: clamp(12px, 2vw, 16px); }

    @keyframes fadeInUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes spin { to { transform: rotate(360deg); } }
    @keyframes loadingProgress { 0% { width: 0%; } 50% { width: 72%; } 100% { width: 100%; } }
    .animate-fade-in { animation: fadeInUp 0.42s ease forwards; }

    @media (max-width: 900px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .comparison-container { grid-template-columns: 1fr; }
        .hero-score-card { min-height: auto; }
        .clinical-card, .stat-card { padding: 16px; }
        .innovation-grid { grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); }
        .chat-container { padding: 20px; margin: 12px 0; }
        .chat-opening-container { padding: 32px 20px; }
        .chat-header { padding: 16px 20px; }
        .chat-suggestions { gap: 8px; }
        .suggestion-chip { padding: 8px 14px; font-size: 12px; }
    }

    @media (max-width: 640px) {
        .clinical-card, .auth-glass { padding: 14px; border-radius: 14px; }
        .product-card { align-items: flex-start; flex-direction: column; }
        .welcome-hero h2 { font-size: 1.5rem !important; }
        .stat-card { min-height: auto; padding: 12px; }
        .chat-container { padding: 16px; border-radius: 20px; }
        .chat-opening-container { padding: 24px 16px; }
        .chat-opening-icon { width: 64px; height: 64px; }
        .chat-header { padding: 14px 16px; }
        .chat-header h3 { font-size: 16px !important; }
        .chat-header p { font-size: 12px !important; }
        .chat-suggestions { gap: 6px; }
        .suggestion-chip { padding: 6px 12px; font-size: 11px; }
        .product-img-container { width: 44px; height: 44px; }
        .product-info h4 { font-size: 0.95rem !important; }
        .product-category { font-size: 0.7rem; }
        .product-price { font-size: 0.9rem; }
        .product-rating { font-size: 0.85rem; }
        .product-benefit { font-size: 0.8rem; }
    }

    @media (max-width: 480px) {
        .innovation-grid { grid-template-columns: 1fr; }
        .chat-container { padding: 12px; border-radius: 16px; }
        .chat-opening-container { padding: 20px 12px; }
        .chat-opening-icon { width: 56px; height: 56px; }
        .chat-header { padding: 12px 16px; }
        .chat-header h3 { font-size: 15px !important; }
        .chat-header p { font-size: 11px !important; }
        .suggestion-chip { padding: 5px 10px; font-size: 10px; }
        .product-card { padding: 10px; gap: 8px; }
        .product-img-container { width: 40px; height: 40px; }
        h1 { font-size: 1.75rem !important; }
        h2 { font-size: 1.4rem !important; }
        h3 { font-size: 1.2rem !important; }
        .innovation-card { min-height: auto; }
        .timeline-step { flex-direction: column; }
        .timeline-dot { margin-bottom: 8px; }
    }

    /* Accessibility improvements */
    *:focus {
        outline: 3px solid #0294a5 !important;
        outline-offset: 2px !important;
    }
    
    /* Skip link for keyboard navigation */
    .skip-link {
        position: absolute;
        top: -40px;
        left: 0;
        background: #0294a5;
        color: white;
        padding: 8px 16px;
        z-index: 10000;
        text-decoration: none;
        font-weight: 600;
    }
    
    .skip-link:focus {
        top: 0;
    }
    
    /* High contrast mode support */
    @media (prefers-contrast: high) {
        .product-card, .chat-container, .clinical-card {
            border: 2px solid #000;
        }
    }
    
    /* Reduced motion support */
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }

    /* Mobile-specific chatbot styling */
    @media (max-width: 768px) {
        div[data-testid="stChatInput"] textarea {
            font-size: 16px !important; /* Prevent iOS zoom */
        }
        
        div[data-testid="stChatMessage"] {
            padding: 0.5rem 0.75rem;
        }
        
        .stChatMessage {
            font-size: 0.9rem;
        }
    }

    /* Hide sidebar on very small screens and make it collapsible */
    @media (max-width: 480px) {
        section[data-testid="stSidebar"] {
            width: 100% !important;
            min-width: 100% !important;
        }
        
        .block-container {
            padding-left: 0.5rem;
            padding-right: 0.5rem;
        }
    }


    /* Colorful presentation refresh */
    .stApp {
        background:
            radial-gradient(circle at 9% 8%, rgba(255, 255, 255, 0.95), transparent 22rem),
            radial-gradient(circle at 86% 9%, rgba(125, 123, 242, 0.28), transparent 24rem),
            radial-gradient(circle at 22% 92%, rgba(20, 186, 150, 0.24), transparent 24rem),
            linear-gradient(135deg, #d8f3f6 0%, #f2fbfc 42%, #e2e5fc 100%) !important;
    }

    .block-container { padding-top: 1rem; }

    div[data-testid="stMarkdownContainer"] > p:empty { display: none; }
    .stCaptionContainer { color: #64748b !important; font-size: 0.82rem !important; }

    .welcome-hero {
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, rgba(255,255,255,0.94), rgba(216,243,246,0.76) 48%, rgba(226,229,252,0.84)) !important;
        border: 1px solid rgba(255,255,255,0.82) !important;
    }
    .welcome-hero::after {
        content: '';
        position: absolute;
        right: -44px;
        top: -44px;
        width: 150px;
        height: 150px;
        border-radius: 999px;
        background: linear-gradient(135deg, rgba(2,148,165,0.18), rgba(125,123,242,0.22));
        pointer-events: none;
    }

    .clinical-card, .stat-card, .innovation-card, .auth-glass, .timeline-content, .product-card {
        background: linear-gradient(145deg, rgba(255,255,255,0.94), rgba(255,255,255,0.72)) !important;
        border: 1px solid rgba(255,255,255,0.82) !important;
    }

    .clinical-card:nth-of-type(3n+1), .innovation-card:nth-child(3n+1) { border-top: 4px solid #0294a5 !important; }
    .clinical-card:nth-of-type(3n+2), .innovation-card:nth-child(3n+2) { border-top: 4px solid #7d7bf2 !important; }
    .clinical-card:nth-of-type(3n), .innovation-card:nth-child(3n) { border-top: 4px solid #14ba96 !important; }

    .hero-score-card {
        background: linear-gradient(135deg, #0294a5 0%, #14ba96 46%, #7d7bf2 100%) !important;
        border: 1px solid rgba(255,255,255,0.25);
        box-shadow: 0 20px 55px rgba(2, 148, 165, 0.30) !important;
    }

    .stat-card {
        min-height: 132px;
        position: relative;
        overflow: hidden;
    }
    .stat-card::after {
        content: '';
        position: absolute;
        right: -28px;
        bottom: -28px;
        width: 86px;
        height: 86px;
        border-radius: 999px;
        background: rgba(125,123,242,0.10);
    }

    .innovation-header {
        background: linear-gradient(135deg, rgba(255,255,255,0.96), rgba(216,243,246,0.70), rgba(226,229,252,0.78)) !important;
    }
    .innovation-icon {
        width: 46px;
        height: 46px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 14px;
        color: white;
        font-size: 1.4rem !important;
        background: linear-gradient(135deg, #0294a5, #7d7bf2);
        box-shadow: 0 10px 22px rgba(125,123,242,0.25);
    }

    .product-img-placeholder {
        color: white;
        font-size: 1.35rem !important;
        font-weight: 800;
        background: linear-gradient(135deg, #0294a5, #14ba96, #7d7bf2) !important;
    }

    div.stButton > button, div[data-testid="stDownloadButton"] button {
        background: #0294a5 !important;
        color: #ffffff !important;
        font-weight: 800 !important;
        font-size: clamp(1.3rem, 2vw, 1.55rem) !important;
        box-shadow: 0 8px 20px rgba(2,148,165,0.2) !important;
        text-shadow: none !important;
        border: none !important;
        min-height: clamp(50px, 7vw, 60px);
        padding: clamp(14px, 3vw, 22px) clamp(20px, 4vw, 35px) !important;
        letter-spacing: 0.03em !important;
        line-height: 1.2 !important;
    }

    div.stButton > button p, 
    div.stButton > button span,
    div[data-testid="stDownloadButton"] button p,
    div[data-testid="stDownloadButton"] button span {
        color: #ffffff !important;
        font-size: inherit !important;
        font-weight: inherit !important;
    }

    div.stButton > button:hover, div[data-testid="stDownloadButton"] button:hover {
        background: #017987 !important;
        color: #ffffff !important;
        box-shadow: 0 12px 25px rgba(2, 148, 165, 0.3) !important;
    }

    div.stButton > button:hover p, 
    div.stButton > button:hover span,
    div[data-testid="stDownloadButton"] button:hover p,
    div[data-testid="stDownloadButton"] button:hover span {
        color: #ffffff !important;
    }

    div[data-testid="stChatInput"] textarea {
        border-radius: 16px !important;
        border: 1px solid rgba(2,148,165,0.18) !important;
        background: rgba(255,255,255,0.95) !important;
    }

    </style>
    """
    
    # Dark mode CSS - injected AFTER base CSS to override
    if dark_mode:
        dark_mode_css = """
    <style>
    .stApp {
        background:
            radial-gradient(circle at 10% 20%, rgba(2, 148, 165, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 90% 80%, rgba(125, 123, 242, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 50% 50%, rgba(255, 107, 157, 0.08) 0%, transparent 60%),
            linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #1a1f35 100%) !important;
    }

    .clinical-card, .stat-card, .innovation-card, .auth-glass, .timeline-content, .product-card {
        background: rgba(30, 41, 59, 0.85) !important;
        border: 1px solid rgba(125, 123, 242, 0.2) !important;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.3), 0 8px 20px rgba(2, 148, 165, 0.1);
    }

    .clinical-card h3, .clinical-card h4, .clinical-card p, .clinical-card li,
    .stat-card h3, .stat-card h4, .stat-card p, .stat-card span,
    .innovation-card h4, .innovation-card p,
    .timeline-content h4, .timeline-content strong, .timeline-content p, .timeline-content span {
        color: #e2e8f0 !important;
    }

    .welcome-hero {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.85) 48%, rgba(26, 31, 53, 0.9)) !important;
        border: 1px solid rgba(125, 123, 242, 0.3) !important;
    }

    .welcome-hero h2, .welcome-hero p {
        color: #e2e8f0 !important;
    }

    h1, h2, h3, h4, h5, h6 {
        color: #e2e8f0 !important;
    }

    p, label {
        color: #94a3b8 !important;
    }

    section[data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.92) !important;
        border-right: 1px solid rgba(125, 123, 242, 0.25) !important;
        backdrop-filter: blur(20px) !important;
        z-index: 100 !important;
    }

    .sidebar-user-card {
        background: rgba(30, 41, 59, 0.85) !important;
        border: 1px solid rgba(125, 123, 242, 0.25) !important;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.25) !important;
    }
    .sidebar-info-label {
        color: #94a3b8 !important;
    }
    .sidebar-info-val {
        color: #e2e8f0 !important;
    }

    .product-img-container {
        background: linear-gradient(135deg, rgba(2, 148, 165, 0.25), rgba(125, 123, 242, 0.3)) !important;
        border: 1.5px solid rgba(125, 123, 242, 0.35) !important;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3) !important;
    }

    .stTextInput input, .stTextArea textarea, .stNumberInput input, .stSelectbox [data-baseweb="select"] {
        background: rgba(30, 41, 59, 0.9) !important;
        border-color: rgba(125, 123, 242, 0.3) !important;
        color: #e2e8f0 !important;
    }

    .innovation-header {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.85), rgba(26, 31, 53, 0.9)) !important;
    }

    .innovation-header h2, .innovation-header p {
        color: #e2e8f0 !important;
    }

    .diagnosis-panel {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7), rgba(26, 31, 53, 0.7)) !important;
        border: 1px solid rgba(2, 148, 165, 0.3) !important;
    }

    .diagnosis-panel h4 {
        color: #4ecdc4 !important;
    }

    .ai-loading-screen {
        background: rgba(15, 23, 42, 0.9) !important;
    }

    .capture-progress-bar {
        background: rgba(148, 163, 184, 0.2) !important;
    }

    .badge-success {
        background: rgba(20, 186, 150, 0.2) !important;
        color: #4ecdc4 !important;
    }

    .badge-warning {
        background: rgba(245, 158, 11, 0.2) !important;
        color: #fbbf24 !important;
    }

    .badge-error {
        background: rgba(239, 68, 68, 0.2) !important;
        color: #f87171 !important;
    }
    </style>
    """
        css_content += dark_mode_css
    
    clean_css = "".join(line.strip() for line in css_content.splitlines() if line.strip())
    st.markdown(clean_css, unsafe_allow_html=True)


def render_circular_gauge(score, label="Excellent", text_color="white", width=150, stroke_width=12):
    """Generate an inline SVG circular gauge for health scores."""
    radius = (width - stroke_width) / 2
    circumference = 2 * 3.14159 * radius
    stroke_dashoffset = circumference - (score / 100) * circumference
    return f"""
    <div class="gauge-container" style="position: relative; width: {width}px; height: {width}px; margin: 0 auto;">
        <svg width="{width}" height="{width}" viewBox="0 0 {width} {width}" style="transform: rotate(-90deg);">
            <circle cx="{width/2}" cy="{width/2}" r="{radius}" fill="none" stroke="rgba(255,255,255,0.18)" stroke-width="{stroke_width}" />
            <circle cx="{width/2}" cy="{width/2}" r="{radius}" fill="none" stroke="#ffffff" stroke-width="{stroke_width}"
                    stroke-dasharray="{circumference}" stroke-dashoffset="{stroke_dashoffset}" stroke-linecap="round" />
        </svg>
        <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;">
            <span style="font-size:2.1rem;font-weight:800;color:{text_color};">{score}</span>
            <span style="font-size:0.75rem;font-weight:700;text-transform:uppercase;color:{text_color};opacity:0.82;">{label}</span>
        </div>
    </div>
    """


def render_colored_circular_gauge(score, label="Score", width=140, stroke_width=10):
    """Generate an inline SVG circular gauge with teal-to-purple gradient."""
    radius = (width - stroke_width) / 2
    circumference = 2 * 3.14159 * radius
    stroke_dashoffset = circumference - (score / 100) * circumference
    classification = "Need Attention"
    if score >= 80:
        classification = "Excellent"
    elif score >= 60:
        classification = "Good"
    elif score >= 40:
        classification = "Moderate"
    grad_id = f"colored-gauge-grad-{width}-{score}"
    return f"""
    <div class="gauge-container" style="position: relative; width: {width}px; height: {width}px; margin: 0 auto;">
        <svg width="{width}" height="{width}" viewBox="0 0 {width} {width}" style="transform: rotate(-90deg);">
            <defs><linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#0294a5"/><stop offset="100%" stop-color="#7d7bf2"/></linearGradient></defs>
            <circle cx="{width/2}" cy="{width/2}" r="{radius}" fill="none" stroke="rgba(2,148,165,0.1)" stroke-width="{stroke_width}" />
            <circle cx="{width/2}" cy="{width/2}" r="{radius}" fill="none" stroke="url(#{grad_id})" stroke-width="{stroke_width}"
                    stroke-dasharray="{circumference}" stroke-dashoffset="{stroke_dashoffset}" stroke-linecap="round" />
        </svg>
        <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;">
            <span style="font-size:1.75rem;font-weight:800;color:#0f172a;">{score}</span>
            <span style="font-size:0.72rem;font-weight:700;text-transform:uppercase;color:#64748b;">{classification}</span>
        </div>
    </div>
    """


def render_svg_chart(data, labels, height=180):
    """Generate a compact responsive SVG bar chart."""
    if not data:
        return ""
    max_val = 100
    num_bars = len(data)
    padding = 40
    chart_height = height - padding
    bars_svg = ""
    labels_svg = ""
    grid_svg = ""
    for grid_val in [25, 50, 75, 100]:
        y_pos = chart_height - (grid_val / max_val) * (chart_height - 20)
        grid_svg += f'<line x1="30" y1="{y_pos}" x2="95%" y2="{y_pos}" stroke="rgba(15,23,42,0.06)" stroke-width="1" stroke-dasharray="4,4" />'
    for i, val in enumerate(data):
        label = labels[i]
        col_width = 90 / max(num_bars, 1)
        x_pos_pct = 8 + i * col_width + (col_width * 0.18)
        bar_width_pct = col_width * 0.64
        bar_height = (val / max_val) * (chart_height - 20)
        y_pos = chart_height - bar_height
        bars_svg += f'<rect x="{x_pos_pct}%" y="{y_pos}" width="{bar_width_pct}%" height="{bar_height}" rx="6" fill="url(#bar-gradient)" />'
        bars_svg += f'<text x="{x_pos_pct + bar_width_pct/2}%" y="{y_pos - 6}" font-size="10" font-weight="700" fill="#7d7bf2" text-anchor="middle">{val}</text>'
        labels_svg += f'<text x="{x_pos_pct + bar_width_pct/2}%" y="{chart_height + 20}" font-size="10" font-weight="600" fill="#64748b" text-anchor="middle">{label}</text>'
    return f"""
    <svg width="100%" height="{height}" style="overflow: visible;">
        <defs><linearGradient id="bar-gradient" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#7d7bf2"/><stop offset="100%" stop-color="#0294a5" stop-opacity="0.62"/></linearGradient></defs>
        {grid_svg}{bars_svg}{labels_svg}
        <line x1="30" y1="{chart_height}" x2="95%" y2="{chart_height}" stroke="rgba(15,23,42,0.08)" stroke-width="1" />
    </svg>
    """


def render_line_chart(data, labels, height=200, color="#0294a5"):
    """Generate an inline SVG line chart."""
    if not data:
        return ""
    max_val = max(max(data), 1)
    padding = 30
    chart_h = height - padding
    n = len(data)
    points = []
    dots = ""
    labels_svg = ""
    for i, (val, lbl) in enumerate(zip(data, labels)):
        x = 40 + (i / max(n - 1, 1)) * 52
        y = chart_h - (val / max_val) * (chart_h - 20)
        points.append(f"{x}%,{y}")
        dots += f'<circle cx="{x}%" cy="{y}" r="5" fill="{color}" stroke="white" stroke-width="2"/>'
        dots += f'<text x="{x}%" y="{y - 10}" font-size="10" fill="#7d7bf2" text-anchor="middle" font-weight="700">{val}</text>'
        labels_svg += f'<text x="{x}%" y="{chart_h + 18}" font-size="10" fill="#64748b" text-anchor="middle">{lbl}</text>'
    return f"""
    <svg width="100%" height="{height}" style="overflow:visible;">
        <defs><linearGradient id="line-grad" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#0294a5"/><stop offset="100%" stop-color="#7d7bf2"/></linearGradient></defs>
        <polyline points="{' '.join(points)}" fill="none" stroke="url(#line-grad)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
        {dots}{labels_svg}
        <line x1="35" y1="{chart_h}" x2="98%" y2="{chart_h}" stroke="rgba(15,23,42,0.08)" stroke-width="1"/>
    </svg>"""


def render_radar_chart(values, labels, size=220):
    """Generate an inline SVG radar chart."""
    import math
    n = len(values)
    if n == 0:
        return ""
    cx, cy = size / 2, size / 2
    r = size / 2 - 32
    grid = ""
    for level in [0.25, 0.5, 0.75, 1.0]:
        pts = []
        for i in range(n):
            angle = (2 * math.pi * i / n) - math.pi / 2
            pts.append(f"{cx + r * level * math.cos(angle)},{cy + r * level * math.sin(angle)}")
        joined_pts = " ".join(pts)
        grid += f'<polygon points="{joined_pts}" fill="none" stroke="rgba(15,23,42,0.08)" stroke-width="1"/>'
    data_pts = []
    label_svg = ""
    for i, (val, lbl) in enumerate(zip(values, labels)):
        angle = (2 * math.pi * i / n) - math.pi / 2
        vr = r * min(val / 100.0, 1.0)
        data_pts.append(f"{cx + vr * math.cos(angle)},{cy + vr * math.sin(angle)}")
        lx = cx + (r + 21) * math.cos(angle)
        ly = cy + (r + 21) * math.sin(angle)
        label_svg += f'<text x="{lx}" y="{ly}" font-size="9" fill="#64748b" text-anchor="middle">{lbl[:12]}</text>'
    joined_data_pts = " ".join(data_pts)
    return f"""
    <svg width="100%" height="{size}" viewBox="0 0 {size} {size}">
        {grid}
        <polygon points="{joined_data_pts}" fill="rgba(2,148,165,0.22)" stroke="#0294a5" stroke-width="2"/>
        {label_svg}
    </svg>"""
