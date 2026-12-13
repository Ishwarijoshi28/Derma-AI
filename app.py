
import os
import streamlit as st

# 1. MUST BE FIRST: Initialize Streamlit page settings
st.set_page_config(
    page_title="Dr.Derma - Skin & Hair Analyzer",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

    
import database as db
import styles as st_styles
import textwrap
import ai_engine as ai
import recommendations as rec_engine
import pdf_report as report_gen
import routine_generator as routine_gen
import groq_chatbot as chatbot
import ui_components as ui
import translations as trans
from PIL import Image
import io
import csv
import base64
from datetime import datetime
import time
import cv2
import numpy as np

# Initialize translation manager with caching
if "translation_manager" not in st.session_state:
    st.session_state.translation_manager = trans.get_translation_manager()

# Set language from user profile if available (cached)
if st.session_state.get("user_profile") and st.session_state.user_profile.get("language"):
    current_lang_code = st.session_state.translation_manager.current_language
    user_lang_name = st.session_state.user_profile.get("language")
    # Convert language name to code
    lang_name_to_code = {
        "English": "en", "Hindi": "hi", "Marathi": "mr", "Gujarati": "gu",
        "Tamil": "ta", "Telugu": "te", "Kannada": "kn", "Malayalam": "ml",
        "Punjabi": "pa", "Bengali": "bn", "Urdu": "ur"
    }
    user_lang_code = lang_name_to_code.get(user_lang_name, "en")
    if current_lang_code != user_lang_code:
        trans.set_language(user_lang_code)
        st.session_state.translation_manager.set_language(user_lang_code)
        st.rerun()

# Performance optimization: Cache expensive operations
@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_cached_user_scans(user_id):
    """Cached version of get_user_scans for performance."""
    return db.get_user_scans(user_id)

@st.cache_data(ttl=600)  # Cache for 10 minutes  
def get_cached_scan_details(scan_id):
    """Cached version of get_scan_details for performance."""
    return db.get_scan_details(scan_id)


# Initialize chatbot on app startup
if not hasattr(chatbot, '_chatbot_instance') or chatbot._chatbot_instance is None:
    try:
        chatbot._chatbot_instance = chatbot.get_chatbot()
    except Exception as e:
        print(f"Chatbot initialization warning: {e}")
        chatbot._chatbot_instance = chatbot.MockChatbot(str(e))
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

# Inject CSS with dark mode toggle capability
st_styles.inject_custom_css(dark_mode=False)

# Accessibility improvements - Add ARIA labels and keyboard navigation
st.markdown("""
<style>
/* Accessibility improvements */
button:focus, input:focus, select:focus, textarea:focus {
    outline: 3px solid #7d7bf2 !important;
    outline-offset: 2px !important;
}

/* Skip to main content link for screen readers */
.skip-to-content {
    position: absolute;
    top: -40px;
    left: 0;
    background: #0294a5;
    color: white;
    padding: 8px;
    z-index: 10000;
    transition: top 0.3s;
}

.skip-to-content:focus {
    top: 0;
}

/* High contrast mode support */
@media (prefers-contrast: high) {
    .clinical-card {
        border: 2px solid #000 !important;
    }
    
    button {
        border: 2px solid #000 !important;
    }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
    * {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}
</style>
""", unsafe_allow_html=True)

# Session State
_DEFAULTS = {
    "logged_in": False, "user_id": None, "username": "", "patient_id": "",
    "user_profile": {}, "current_tab": "Dashboard", "captured_images": {},
    "active_scan_id": None, "active_angle_wizard_index": 0,
    "selected_diagnosis": None, "chat_history": [], "show_chat": False,
    "auth_mode": "login", "reset_token": "",
    "scan_input_versions": {},  # Track version numbers for camera inputs
    "dark_mode": False,
}
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v if not isinstance(v, (dict, list)) else (v.copy() if isinstance(v, dict) else [])

# Sync dark mode from user profile if available
if st.session_state.get("user_profile") and st.session_state.user_profile.get("dark_mode") is not None:
    st.session_state.dark_mode = st.session_state.user_profile["dark_mode"]

SCAN_ANGLES = [
    ("front", "Front Face", "Look directly into the camera with a neutral expression."),
    ("left", "Left Side", "Turn your head 90 degrees to the right to capture your left profile."),
    ("right", "Right Side", "Turn your head 90 degrees to the left to capture your right profile."),
    ("hairline", "Hairline & Forehead", "Pull hair back to reveal your natural hairline boundary and capture your forehead area."),
    ("top_scalp", "Scalp View", "Tilt head down to capture hair density on the crown."),
]

# DB column aliases for angle keys
_ANGLE_DB_MAP = {}


def get_base64_placeholder(color_hex, label):
    try:
        color_hex = color_hex.lstrip("#")
        rgb = tuple(int(color_hex[i:i + 2], 16) for i in (0, 2, 4))
        bgr = (rgb[2], rgb[1], rgb[0])
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        img[:] = bgr
        cv2.putText(img, label, (150, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        cv2.putText(img, trans.t('ui.derma_vision_ai'), (230, 420), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        _, buffer = cv2.imencode(".jpg", img)
        return f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"
    except Exception as e:
        st.markdown(f"<p>{trans.t('ui.error_generating_placeholder')} {e}</p>", unsafe_allow_html=True)
        return ""


def images_for_db(captured):
    """Map wizard angle keys to database column keys."""
    out = {}
    for k, v in captured.items():
        db_key = _ANGLE_DB_MAP.get(k, k)
        out[db_key] = v
    return out


def normalize_capture_file(file_obj):
    """Return a safe JPEG data URI for a camera/upload file, or an error string."""
    try:
        raw = file_obj.getvalue() if hasattr(file_obj, "getvalue") else file_obj.read()
        if not raw:
            return None, trans.t('ui.no_image_data')

        image = Image.open(io.BytesIO(raw))
        image.verify()
        image = Image.open(io.BytesIO(raw)).convert("RGB")
        image.thumbnail((1280, 1280))

        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=88, optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
        return f"data:image/jpeg;base64,{encoded}", None
    except Exception:
        return None, trans.t('ui.image_not_read')


def reset_angle_input(angle_key):
    versions = st.session_state.setdefault("scan_input_versions", {})
    versions[angle_key] = versions.get(angle_key, 0) + 1


def create_mock_history_for_user(user_id):
    try:
        front_img = get_base64_placeholder("#c5e0e3", trans.t('ui.front_angle_scan'))
        top_img = get_base64_placeholder("#cfcbeb", trans.t('ui.scalp_top_scan'))
        if not front_img or not top_img:
            return
        for days_ago, skin_s, hair_s, skin_m, hair_m in [
            (14, 62, 68, {"Acne": 0.65, "Pimples": 0.58, "Blackheads": 0.40, "Pigmentation": 0.42,
                           "Dark Spots": 0.38, "Tanning": 0.52, "Redness": 0.68, "Open Pores": 0.48,
                           "Wrinkles": 0.30, "Uneven Skin Tone": 0.45, "Whiteheads": 0.35},
             {"Dandruff": {"confidence": 0.65, "severity": "Moderate"}, "Hair Thinning": {"confidence": 0.55, "severity": "Moderate"},
              "Hair Loss Indicators": {"confidence": 0.45, "severity": "Mild"}, "Dry Hair": {"confidence": 0.58, "severity": "Moderate"},
              "Oily Scalp": {"confidence": 0.40, "severity": "Mild"}, "Split Ends": {"confidence": 0.35, "severity": "Mild"},
              "Receding Hairline": {"confidence": 0.50, "severity": "Moderate"}}),
            (7, 69, 74, {"Acne": 0.48, "Pimples": 0.42, "Blackheads": 0.35, "Pigmentation": 0.38,
                         "Dark Spots": 0.32, "Tanning": 0.42, "Redness": 0.48, "Open Pores": 0.42,
                         "Wrinkles": 0.28, "Uneven Skin Tone": 0.38, "Whiteheads": 0.28},
             {"Dandruff": {"confidence": 0.48, "severity": "Mild"}, "Hair Thinning": {"confidence": 0.48, "severity": "Mild"},
              "Hair Loss Indicators": {"confidence": 0.40, "severity": "Mild"}, "Dry Hair": {"confidence": 0.42, "severity": "Mild"},
              "Oily Scalp": {"confidence": 0.35, "severity": "Mild"}, "Split Ends": {"confidence": 0.30, "severity": "None"},
              "Receding Hairline": {"confidence": 0.48, "severity": "Mild"}}),
        ]:
            iso_date = datetime.fromtimestamp(time.time() - days_ago * 86400).isoformat()
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO scans (user_id, created_at, skin_health_score, hair_health_score, image_front, image_top_scalp) VALUES (?,?,?,?,?,?)",
                (user_id, iso_date, skin_s, hair_s, front_img, top_img),
            )
            sid = cursor.lastrowid
            conn.commit()
            conn.close()
            db.insert_skin_analysis(sid, skin_m, [], front_img)
            db.insert_hair_analysis(sid, hair_m)
            profile = db.get_user_by_id(user_id)
            for r in rec_engine.generate_recommendations_for_scan(skin_m, hair_m, profile["age"], profile["skin_type"], profile["hair_type"]):
                db.insert_recommendation(sid, r["category"], r["problem"], r)
    except Exception as e:
        st.error(f"{trans.t('ui.error_mock_history')} {e}")


def extended_skin_metrics(skin_analysis):
    if not skin_analysis:
        return {}
    base = {
        "Acne": skin_analysis.get("acne_conf", 0),
        "Pimples": skin_analysis.get("pimples_conf", 0),
        "Pigmentation": skin_analysis.get("pigmentation_conf", 0),
        "Hyperpigmentation": skin_analysis.get("pigmentation_conf", 0) * 0.9,
        "Dark Spots": skin_analysis.get("dark_spots_conf", 0),
        "Blackheads": skin_analysis.get("blackheads_conf", 0),
        "Whiteheads": skin_analysis.get("whiteheads_conf", 0),
        "Wrinkles": skin_analysis.get("wrinkles_conf", 0),
        "Fine Lines": skin_analysis.get("wrinkles_conf", 0) * 0.75,
        "Tanning": skin_analysis.get("tanning_conf", 0),
        "Uneven Skin Tone": skin_analysis.get("uneven_conf", 0),
        "Redness": skin_analysis.get("redness_conf", 0),
        "Enlarged Pores": skin_analysis.get("pores_conf", 0),
        "Sun Damage": skin_analysis.get("tanning_conf", 0) * 0.85,
        "Skin Texture Issues": skin_analysis.get("uneven_conf", 0) * 0.8,
    }
    stype = st.session_state.user_profile.get("skin_type", "Combination")
    base["Dry Skin"] = 0.55 if stype == "Dry" else 0.15
    base["Oily Skin"] = 0.55 if stype == "Oily" else 0.15
    base["Combination Skin"] = 0.50 if stype == "Combination" else 0.12
    return base


def extended_hair_metrics(hair_analysis):
    if not hair_analysis:
        return {}
    thin = hair_analysis.get("thinning_conf", 0)
    return {
        "Dandruff": {"conf": hair_analysis.get("dandruff_conf", 0), "sev": hair_analysis.get("dandruff_severity", "None")},
        "Hair Fall": {"conf": hair_analysis.get("loss_conf", 0), "sev": hair_analysis.get("loss_severity", "None")},
        "Hair Thinning": {"conf": thin, "sev": hair_analysis.get("thinning_severity", "None")},
        "Receding Hairline": {"conf": hair_analysis.get("receding_conf", 0), "sev": hair_analysis.get("receding_severity", "None")},
        "Scalp Dryness": {"conf": hair_analysis.get("dryness_conf", 0), "sev": hair_analysis.get("dryness_severity", "None")},
        "Oily Scalp": {"conf": hair_analysis.get("oily_scalp_conf", 0), "sev": hair_analysis.get("oily_scalp_severity", "None")},
        "Hair Density": {"conf": max(0, 1 - thin), "sev": "Good" if thin < 0.4 else "Low"},
        "Split Ends": {"conf": hair_analysis.get("split_ends_conf", 0), "sev": hair_analysis.get("split_ends_severity", "None")},
        "Hair Damage": {"conf": hair_analysis.get("split_ends_conf", 0) * 0.9, "sev": hair_analysis.get("split_ends_severity", "None")},
        "Scalp Irritation": {"conf": hair_analysis.get("dandruff_conf", 0) * 0.7, "sev": hair_analysis.get("dandruff_severity", "None")},
    }


def calc_progress_score(scans):
    if len(scans) < 2:
        return 0
    return scans[0]["skin_health_score"] - scans[-1]["skin_health_score"]


def severity_badge(conf, is_hair=False, sev=None):
    if is_hair and sev:
        severity = sev
    else:
        severity = "Severe" if conf >= 0.75 else ("Moderate" if conf >= 0.45 else "Mild")
    cls = "badge-error" if severity == "Severe" else ("badge-warning" if severity == "Moderate" else "badge-success")
    return severity, cls


# AUTH
def render_auth_page():
    # Hide sidebar completely on auth/login page
    st.markdown("""
    <style>
        section[data-testid="stSidebar"] { display: none !important; }
        [data-testid="stSidebarCollapsedControl"] { display: none !important; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align:center;margin-top:clamp(20px, 3vw, 30px);margin-bottom:clamp(8px, 1.5vw, 12px);">
        <div style="background:linear-gradient(135deg,rgba(2,148,165,0.1),rgba(125,123,242,0.1));padding:clamp(20px, 3vw, 30px);border-radius:24px;border:2px solid rgba(2,148,165,0.2);margin-bottom:clamp(15px, 2vw, 20px);">
            <h1 style="font-size:clamp(2rem, 5vw, 3rem);color:#0294a5!important;margin-bottom:clamp(8px, 1.5vw, 12px);line-height:1.2;">Dr.<span style="color:#7d7bf2;">Derma</span></h1>
            <p style="font-size:clamp(0.95rem, 1.5vw, 1.15rem);color:#64748b;line-height:1.6;max-width:600px;margin:0 auto;">Medical-grade AI Skin & Hair Analyzer</p>
        </div>
    </div>""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.6, 1])
    with col2:
        tabs = st.tabs([trans.t('auth.login'), trans.t('auth.register'), trans.t('auth.forgot_password')])
        with tabs[0]:
            st.markdown('<div class="auth-glass">', unsafe_allow_html=True)
            user_in = st.text_input(trans.t('auth.username') + " " + trans.t('auth.email'))
            pwd_in = st.text_input(trans.t('auth.password'), type="password")
            if st.button(trans.t('auth.access_dashboard'), key="login_btn", width='stretch'):
                try:
                    user = db.verify_user(user_in, pwd_in)
                    if user:
                        st.session_state.update(logged_in=True, user_id=user["id"], username=user["username"],
                                                patient_id=user["patient_id"], user_profile=user)
                        st.rerun()
                    else:
                        st.error(trans.t('auth.invalid_credentials'))
                except Exception as e:
                    st.error(f"{trans.t('auth.login_error')} {e}")
            st.markdown('</div>', unsafe_allow_html=True)

        with tabs[1]:
            st.markdown('<div class="auth-glass">', unsafe_allow_html=True)
            r_user = st.text_input(trans.t('auth.username'), key="reg_u")
            r_email = st.text_input(trans.t('auth.email'), key="reg_e")
            r_pwd = st.text_input(trans.t('auth.password'), type="password", key="reg_p")
            c1, c2, c3 = st.columns(3)
            with c1:
                r_age = st.number_input(trans.t('auth.age'), 12, 100, 25)
                r_gender = st.selectbox(trans.t('auth.gender'), [trans.t('profile.gender_female'), trans.t('profile.gender_male'), trans.t('profile.gender_nonbinary'), trans.t('profile.gender_prefer_not')])
            with c2:
                r_skin = st.selectbox(trans.t('auth.skin_type'), [trans.t('profile.skin_oily'), trans.t('profile.skin_dry'), trans.t('profile.skin_combination'), trans.t('profile.skin_sensitive'), trans.t('profile.skin_normal')])
            with c3:
                r_hair = st.selectbox(trans.t('auth.hair_type'), [trans.t('profile.hair_straight'), trans.t('profile.hair_wavy'), trans.t('profile.hair_curly'), trans.t('profile.hair_coily')])
            r_history = st.text_area(trans.t('auth.medical_history'), placeholder=trans.t('auth.medical_history_placeholder'))
            if st.button(trans.t('auth.generate_patient_id'), key="reg_btn", use_container_width=True):
                if r_user and r_email and r_pwd:
                    try:
                        uid, pid, vtoken = db.create_user(r_user, r_email, r_pwd, r_age, r_skin, r_hair, r_gender, r_history)
                        st.success(f"{trans.t('auth.registered')} **{pid}**")
                        st.info(f"{trans.t('auth.email_verification_demo')} `{vtoken}` {trans.t('auth.use_profile_verify')}")
                    except ValueError as e:
                        st.error(str(e))
                    except Exception as e:
                        st.error(f"{trans.t('auth.registration_error')} {e}")
                else:
                    st.error(trans.t('auth.fill_required_fields'))
            st.markdown('</div>', unsafe_allow_html=True)

        with tabs[2]:
            st.markdown('<div class="auth-glass">', unsafe_allow_html=True)
            fp_email = st.text_input(trans.t('auth.registered_email'), key="fp_email")
            if st.button(trans.t('auth.send_reset_link'), key="fp_send", use_container_width=True):
                try:
                    token = db.create_password_reset(fp_email)
                    if token:
                        st.session_state.reset_token = token
                        st.success(f"{trans.t('auth.reset_token_demo')} **{token}**")
                    else:
                        st.error(trans.t('auth.email_not_found'))
                except Exception as e:
                    st.error(f"{trans.t('auth.password_reset_error')} {e}")
            if st.session_state.reset_token:
                new_pwd = st.text_input(trans.t('auth.new_password'), type="password", key="fp_new")
                if st.button(trans.t('auth.reset_password'), key="fp_reset", use_container_width=True):
                    try:
                        if db.reset_password(st.session_state.reset_token, new_pwd):
                            st.success(trans.t('auth.password_updated'))
                            st.session_state.reset_token = ""
                        else:
                            st.error(trans.t('auth.invalid_expired_token'))
                    except Exception as e:
                        st.error(f"{trans.t('auth.password_reset_error')} {e}")
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(ui.render_innovation_section(), unsafe_allow_html=True)


def render_sidebar():
    if not st.session_state.get("logged_in"):
        return

    prof = st.session_state.get("user_profile") or {}
    username = st.session_state.get("username") or "User"
    initial = username[0].upper() if username else "U"
    pic = prof.get("profile_picture")
    
    if pic:
        avatar_html = f'<img src="{pic}" style="width:68px;height:68px;border-radius:50%;object-fit:cover;border:3px solid #0294a5;box-shadow:0 8px 20px rgba(2,148,165,0.25);margin:0 auto 10px auto;display:block;">'
    else:
        avatar_html = f'<div style="width:68px;height:68px;border-radius:50%;background:linear-gradient(135deg,#0294a5,#7d7bf2);display:flex;align-items:center;justify-content:center;color:white;font-size:1.6rem;font-weight:800;margin:0 auto 10px auto;box-shadow:0 8px 20px rgba(2,148,165,0.25);">{initial}</div>'
    
    verified_label = trans.t('sidebar.verified') if prof.get("email_verified") else trans.t('sidebar.unverified')
    verified_badge_cls = "badge-success" if prof.get("email_verified") else "badge-warning"
    
    user_id = st.session_state.get("user_id") or prof.get("id", "N/A")
    patient_id = st.session_state.get("patient_id") or prof.get("patient_id", "N/A")
    scans = db.get_user_scans(user_id) if user_id and user_id != "N/A" else []
    scan_count = len(scans)
    
    skin_type = prof.get("skin_type", trans.t('profile.skin_normal'))
    hair_type = prof.get("hair_type", trans.t('profile.hair_straight'))

    html_parts = [
        '<div style="text-align:center;padding:12px 0 6px 0;">',
        f'{avatar_html}',
        f'<h3 style="color:#0294a5!important;margin:10px 0 4px 0;font-size:1.25rem;font-weight:800;word-break:break-word;">{username}</h3>',
        f'<span class="badge {verified_badge_cls}">{verified_label}</span>',
        '</div>',
        '<div class="sidebar-user-card">',
        '<div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.05em;color:#0294a5;font-weight:800;margin-bottom:12px;">USER DETAILS & ID</div>',
        '<div class="sidebar-info-row">',
        f'<span class="sidebar-info-label">{trans.t("sidebar.user_id")}</span>',
        f'<code style="background:rgba(2,148,165,0.12);color:#0294a5;padding:2px 8px;border-radius:6px;font-weight:700;">#{user_id}</code>',
        '</div>',
        '<div class="sidebar-info-row">',
        f'<span class="sidebar-info-label">{trans.t("sidebar.analysis_id")}</span>',
        f'<code style="background:rgba(125,123,242,0.12);color:#7d7bf2;padding:2px 8px;border-radius:6px;font-weight:700;">{patient_id}</code>',
        '</div>',
        '<div class="sidebar-info-row">',
        f'<span class="sidebar-info-label">{trans.t("sidebar.skin")}:</span>',
        f'<span class="sidebar-info-val">{skin_type}</span>',
        '</div>',
        '<div class="sidebar-info-row">',
        f'<span class="sidebar-info-label">{trans.t("sidebar.hair")}:</span>',
        f'<span class="sidebar-info-val">{hair_type}</span>',
        '</div>',
        '<div class="sidebar-info-row">',
        f'<span class="sidebar-info-label">{trans.t("sidebar.total_scans")}</span>',
        f'<span style="background:linear-gradient(135deg,#0294a5,#7d7bf2);color:white;padding:2px 10px;border-radius:999px;font-weight:800;font-size:0.8rem;">{scan_count}</span>',
        '</div>',
        '</div>'
    ]
    clean_html = "\n".join(line.strip() for line in html_parts)
    st.sidebar.markdown(clean_html, unsafe_allow_html=True)

    st.sidebar.markdown("---")
    if st.sidebar.button(trans.t('sidebar.logout'), key="logout_btn", use_container_width=True):
        for k in _DEFAULTS:
            st.session_state[k] = _DEFAULTS[k] if not isinstance(_DEFAULTS[k], (dict, list)) else ({} if isinstance(_DEFAULTS[k], dict) else [])
        st.rerun()


def render_navigation_bar():
    """Render navigation buttons in the main frame with 5 columns x 2 rows layout."""
    nav_items = [
        ("Dashboard", "navigation.dashboard"),
        ("New Scan", "navigation.new_scan"),
        ("Analysis", "navigation.analysis"),
        ("Recommendations", "navigation.recommendations"),
        ("Routine", "navigation.routine"),
        ("Progress", "navigation.progress"),
        ("Analytics", "navigation.analytics"),
        ("Reports", "navigation.reports"),
        ("Profile", "navigation.profile"),
        ("Admin", "navigation.admin"),
    ]
    
    # Split into 2 rows of 5 columns each
    row1_items = nav_items[:5]
    row2_items = nav_items[5:]
    
    # Row 1
    cols_row1 = st.columns(5)
    for col, (key, translation_key) in zip(cols_row1, row1_items):
        is_active = st.session_state.current_tab == key
        btn_type = "primary" if is_active else "secondary"
        translated_key = trans.t(translation_key)
        
        with col:
            if st.button(translated_key, key=f"nav_{key}", type=btn_type, use_container_width=True):
                st.session_state.current_tab = key
                st.rerun()
    
    # Row 2
    cols_row2 = st.columns(5)
    for col, (key, translation_key) in zip(cols_row2, row2_items):
        is_active = st.session_state.current_tab == key
        btn_type = "primary" if is_active else "secondary"
        translated_key = trans.t(translation_key)
        
        with col:
            if st.button(translated_key, key=f"nav_{key}", type=btn_type, use_container_width=True):
                st.session_state.current_tab = key
                st.rerun()


def render_profile():
    profile_title = trans.t('profile.patient_profile')
    title_parts = profile_title.split(' &') if ' &' in profile_title else [profile_title, '']
    st.markdown(f"## <span style='color:#0294a5;'>{title_parts[0]}</span> & <span style='color:#7d7bf2;'>{title_parts[1] if len(title_parts) > 1 else ''}</span>", unsafe_allow_html=True)
    prof = st.session_state.user_profile
    c1, c2 = st.columns([1, 2])
    with c1:
        profile_photo_title = trans.t('profile.profile_photo')
        st.markdown(f'<div class="clinical-card"><h3>{profile_photo_title}</h3>', unsafe_allow_html=True)
        pic_file = st.file_uploader(trans.t('profile.profile_picture'), type=["jpg", "jpeg", "png"])
        if pic_file:
            try:
                b64 = base64.b64encode(pic_file.read()).decode()
                st.session_state.user_profile["profile_picture"] = f"data:image/jpeg;base64,{b64}"
                db.update_user_profile(st.session_state.user_id, {"profile_picture": st.session_state.user_profile["profile_picture"]})
                st.success(trans.t('profile.photo_updated'))
            except Exception as e:
                st.error(f"{trans.t('profile.error_uploading_photo')} {e}")
        if prof.get("profile_picture"):
            st.image(prof["profile_picture"], width=200)
        if not prof.get("email_verified"):
            vtoken = st.text_input(trans.t('profile.email_verification'))
            if st.button(trans.t('profile.verify_email')):
                if db.verify_email_token(vtoken):
                    st.session_state.user_profile["email_verified"] = 1
                    st.success(trans.t('profile.email_verified'))
                    st.rerun()
                else:
                    st.error(trans.t('profile.invalid_token'))
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        personal_info_title = trans.t('profile.personal_information')
        st.markdown(f'<div class="clinical-card"><h3>{personal_info_title}</h3>', unsafe_allow_html=True)
        with st.form("profile_form"):
            age = st.number_input(trans.t('profile.age'), 12, 100, prof.get("age", 25))
            gender_options = [trans.t('profile.gender_female'), trans.t('profile.gender_male'), trans.t('profile.gender_nonbinary'), trans.t('profile.gender_prefer_not')]
            gender = st.selectbox(trans.t('profile.gender'), gender_options,
                                  index=gender_options.index(prof.get("gender", trans.t('profile.gender_prefer_not'))) if prof.get("gender") in gender_options else 3)
            skin_options = [trans.t('profile.skin_oily'), trans.t('profile.skin_dry'), trans.t('profile.skin_combination'), trans.t('profile.skin_sensitive'), trans.t('profile.skin_normal')]
            current_skin = prof.get("skin_type", trans.t('profile.skin_normal'))
            
            # Normalize stored English values to current language
            skin_mapping = {
                "Oily": trans.t('profile.skin_oily'),
                "Dry": trans.t('profile.skin_dry'),
                "Combination": trans.t('profile.skin_combination'),
                "Sensitive": trans.t('profile.skin_sensitive'),
                "Normal": trans.t('profile.skin_normal')
            }
            if current_skin in skin_mapping:
                current_skin = skin_mapping[current_skin]
            
            skin_index = skin_options.index(current_skin) if current_skin in skin_options else 4
            skin = st.selectbox(trans.t('profile.skin_type'), skin_options, index=skin_index)
            hair_options = [trans.t('profile.hair_straight'), trans.t('profile.hair_wavy'), trans.t('profile.hair_curly'), trans.t('profile.hair_coily')]
            current_hair = prof.get("hair_type", trans.t('profile.hair_straight'))
            
            # Normalize stored English values to current language
            hair_mapping = {
                "Straight": trans.t('profile.hair_straight'),
                "Wavy": trans.t('profile.hair_wavy'),
                "Curly": trans.t('profile.hair_curly'),
                "Coily": trans.t('profile.hair_coily')
            }
            if current_hair in hair_mapping:
                current_hair = hair_mapping[current_hair]
            
            hair_index = hair_options.index(current_hair) if current_hair in hair_options else 0
            hair = st.selectbox(trans.t('profile.hair_type'), hair_options, index=hair_index)
            history = st.text_area(trans.t('profile.medical_history'), prof.get("medical_history", ""))
            if st.form_submit_button(trans.t('profile.save_profile')):
                try:
                    # Store translated values in English for consistency
                    skin_mapping_reverse = {
                        trans.t('profile.skin_oily'): "Oily",
                        trans.t('profile.skin_dry'): "Dry",
                        trans.t('profile.skin_combination'): "Combination",
                        trans.t('profile.skin_sensitive'): "Sensitive",
                        trans.t('profile.skin_normal'): "Normal"
                    }
                    hair_mapping_reverse = {
                        trans.t('profile.hair_straight'): "Straight",
                        trans.t('profile.hair_wavy'): "Wavy",
                        trans.t('profile.hair_curly'): "Curly",
                        trans.t('profile.hair_coily'): "Coily"
                    }
                    
                    skin_english = skin_mapping_reverse.get(skin, skin)
                    hair_english = hair_mapping_reverse.get(hair, hair)
                    
                    db.update_user_profile(st.session_state.user_id, {"age": age, "gender": gender, "skin_type": skin_english, "hair_type": hair_english, "medical_history": history})
                    st.session_state.user_profile = db.get_user_by_id(st.session_state.user_id)
                    st.success(trans.t('profile.profile_saved'))
                except Exception as e:
                    st.error(f"{trans.t('profile.error_saving_profile')} {e}")
        st.markdown('</div>', unsafe_allow_html=True)

    # Language & Settings Section
    language_settings_title = trans.t('profile.language_settings')
    st.markdown(f'<div class="clinical-card"><h3>{language_settings_title}</h3>', unsafe_allow_html=True)
    
    # Language Selection
    languages = {
        "English": "en",
        "Hindi": "hi", 
        "Marathi": "mr",
        "Gujarati": "gu",
        "Tamil": "ta",
        "Telugu": "te",
        "Kannada": "kn",
        "Malayalam": "ml",
        "Punjabi": "pa",
        "Bengali": "bn",
        "Urdu": "ur"
    }
    
    current_lang = prof.get("language", "English")
    selected_lang = st.selectbox(
        trans.t('profile.choose_language'),
        options=list(languages.keys()),
        index=list(languages.keys()).index(current_lang) if current_lang in languages else 0
    )
    
    if selected_lang != current_lang:
        # Update database
        db.update_user_profile(st.session_state.user_id, {"language": selected_lang})
        # Update session state
        st.session_state.user_profile["language"] = selected_lang
        # Update translation manager with the language code
        lang_code = languages[selected_lang]
        trans.set_language(lang_code)
        # Update session state translation manager
        st.session_state.translation_manager.set_language(lang_code)
        st.success(f"{trans.t('profile.language_changed')} {selected_lang}")
        st.rerun()
    
    # Settings Options
    st.markdown("---")
    st.markdown(f"### {trans.t('profile.app_settings')}")
    
    col1, col2 = st.columns(2)
    with col1:
        dark_mode = st.checkbox(trans.t('profile.dark_mode'), value=prof.get("dark_mode", False))
        if dark_mode != prof.get("dark_mode", False):
            db.update_user_profile(st.session_state.user_id, {"dark_mode": dark_mode})
            st.session_state.user_profile["dark_mode"] = dark_mode
            st.session_state.dark_mode = dark_mode
            st.rerun()
    
    with col2:
        notifications = st.checkbox(trans.t('profile.notifications'), value=prof.get("notifications", True))
        if notifications != prof.get("notifications", True):
            db.update_user_profile(st.session_state.user_id, {"notifications": notifications})
            st.session_state.user_profile["notifications"] = notifications
    
    # Privacy & About Links
    st.markdown("---")
    col3, col4, col5 = st.columns(3)
    with col3:
        if st.button(trans.t('profile.privacy_policy'), use_container_width=True):
            st.info(trans.t('profile.privacy_policy_text'))
    with col4:
        if st.button(trans.t('profile.terms_of_service'), use_container_width=True):
            st.info(trans.t('profile.terms_of_service_text'))
    with col5:
        if st.button(trans.t('profile.about'), use_container_width=True):
            st.info(trans.t('profile.about_text'))
    
    st.markdown('</div>', unsafe_allow_html=True)

    # Data Management Section
    data_management_title = trans.t('profile.data_management')
    st.markdown(f'<div class="clinical-card"><h3>{data_management_title}</h3>', unsafe_allow_html=True)
    st.warning(trans.t('profile.warning_cannot_undo'))
    
    c_del1, c_del2 = st.columns(2)
    with c_del1:
        if st.button(trans.t('profile.delete_scans'), use_container_width=True):
            if st.session_state.get("confirm_delete_scans"):
                db.delete_user_scans(st.session_state.user_id)
                st.success(trans.t('profile.scans_deleted'))
                st.session_state.confirm_delete_scans = False
                st.rerun()
            else:
                st.session_state.confirm_delete_scans = True
                st.error(trans.t('profile.confirm_delete'))
    
    with c_del2:
        if st.button(trans.t('profile.reset_all_data'), use_container_width=True):
            if st.session_state.get("confirm_reset_all"):
                db.delete_all_data()
                st.success(trans.t('profile.data_reset'))
                st.session_state.clear()
                st.rerun()
            else:
                st.session_state.confirm_reset_all = True
                st.error(trans.t('profile.confirm_reset'))
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_dashboard():
    # Use cached scans for better performance
    scans = get_cached_user_scans(st.session_state.user_id)
    progress = calc_progress_score(scans)
    last_scan = datetime.fromisoformat(scans[0]["created_at"]).strftime("%b %d, %Y") if scans else trans.t('dashboard.never')

    st.markdown(f"""
    <div class="welcome-hero">
        <h2 style="margin:0;font-size:clamp(1.6rem, 3vw, 2.2rem);line-height:1.2;word-break:break-word;">{trans.t('dashboard.welcome')}, {st.session_state.username}</h2>
        <p style="margin:clamp(8px, 1.5vw, 12px) 0 0;color:#64748b;font-size:clamp(0.85rem, 1.3vw, 0.95rem);line-height:1.6;">{trans.t('dashboard.analysis_id')} <strong>{st.session_state.patient_id}</strong> | {trans.t('dashboard.last_scan')} {last_scan} | {trans.t('dashboard.total_scans')} {len(scans)} | {trans.t('dashboard.progress_score_label')} <strong style="color:#14ba96;">{'+' if progress>=0 else ''}{progress}</strong></p>
    </div>""", unsafe_allow_html=True)

    qa1, qa2, qa3 = st.columns(3)
    with qa1:
        if st.button(trans.t('dashboard.quick_scan'), use_container_width=True):
            st.session_state.current_tab = "New Scan"
            st.rerun()
    with qa2:
        if st.button(trans.t('dashboard.upload_images'), use_container_width=True):
            st.session_state.current_tab = "New Scan"
            st.rerun()
    with qa3:
        if st.button(trans.t('dashboard.view_analytics'), use_container_width=True):
            st.session_state.current_tab = "Analytics"
            st.rerun()

    if not scans:
        st.info(trans.t('dashboard.no_scans'))
        st.markdown(ui.render_innovation_section(), unsafe_allow_html=True)
        return

    latest = scans[0]
    skin_s, hair_s = latest["skin_health_score"], latest["hair_health_score"]
    skin_diff = skin_s - scans[1]["skin_health_score"] if len(scans) > 1 else 0
    improve_pct = max(0, int((skin_diff / max(scans[-1]["skin_health_score"], 1)) * 100)) if len(scans) > 1 else 0

    c1, c2, c3, c4 = st.columns(4)
    for col, html in zip([c1, c2, c3, c4], [
        ui.render_stat_card(trans.t('dashboard.skin_health_score'), f"{skin_s}/100", f"{'+' if skin_diff>=0 else ''}{skin_diff} {trans.t('dashboard.vs_last')}", "#0294a5", "Skin"),
        ui.render_stat_card(trans.t('dashboard.hair_health_score'), f"{hair_s}/100", trans.t('dashboard.scalp_density'), "#7d7bf2", "Hair"),
        ui.render_stat_card(trans.t('dashboard.skin_improvement'), f"{improve_pct}%", trans.t('dashboard.since_first'), "#14ba96", "Track"),
        ui.render_stat_card(trans.t('dashboard.progress_score'), f"{'+' if progress>=0 else ''}{progress}", trans.t('dashboard.overall_trajectory'), "#6366f1", "Goal"),
    ]):
        col.markdown(html, unsafe_allow_html=True)

    c_score1, c_score2 = st.columns(2)
    with c_score1:
        st.markdown(f"""
        <div class="hero-score-card">
            <h3 style="font-size:clamp(1rem, 1.5vw, 1.2rem);margin-bottom:clamp(10px, 1.5vw, 15px);">{trans.t('dashboard.ai_skin_health_score')}</h3>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-top:clamp(10px, 1.5vw, 15px);gap:clamp(10px, 2vw, 20px);">
                <div><span style="font-size:clamp(2.5rem, 5vw, 4rem);font-weight:700;line-height:1;">{skin_s}</span><span style="font-size:clamp(1rem, 1.5vw, 1.5rem);opacity:0.8;">/100</span></div>
                <div>{st_styles.render_circular_gauge(skin_s, trans.t('dashboard.skin'), "white", 120)}</div>
            </div>
        </div>""", unsafe_allow_html=True)
    with c_score2:
        st.markdown(f"""
        <div class="clinical-card" style="min-height:clamp(200px, 25vw, 260px);">
            <h3 style="color:#7d7bf2!important;font-size:clamp(1rem, 1.5vw, 1.2rem);margin-bottom:clamp(10px, 1.5vw, 15px);">{trans.t('dashboard.hair_health_score_title')}</h3>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:clamp(10px, 2vw, 20px);">
                <div><span style="font-size:clamp(2.2rem, 4vw, 3.5rem);font-weight:700;color:#7d7bf2;line-height:1;">{hair_s}</span><span style="color:#64748b;font-size:clamp(0.9rem, 1.3vw, 1rem);">/100</span></div>
                <div>{st_styles.render_colored_circular_gauge(hair_s, trans.t('dashboard.hair'), 105)}</div>
            </div>
        </div>""", unsafe_allow_html=True)

    c_wk, c_mo = st.columns(2)
    with c_wk:
        st.markdown(f'<div class="clinical-card"><h3>{trans.t("dashboard.weekly_progress")}</h3>', unsafe_allow_html=True)
        wk_data = [s["skin_health_score"] for s in reversed(scans[:7])] or [60, 65, skin_s]
        wk_lbl = [datetime.fromisoformat(s["created_at"]).strftime("%a") for s in reversed(scans[:7])] or ["W1", "W2", trans.t('dashboard.now')]
        st.markdown(st_styles.render_line_chart(wk_data, wk_lbl, 180), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c_mo:
        st.markdown(f'<div class="clinical-card"><h3>{trans.t("dashboard.monthly_progress")}</h3>', unsafe_allow_html=True)
        mo_data = [s["skin_health_score"] for s in reversed(scans[:6])]
        mo_lbl = [datetime.fromisoformat(s["created_at"]).strftime("%b %d") for s in reversed(scans[:6])]
        while len(mo_data) < 3:
            mo_data.insert(0, 58)
            mo_lbl.insert(0, trans.t('dashboard.base'))
        st.markdown(st_styles.render_svg_chart(mo_data, mo_lbl, 200), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    c_hist, c_ba = st.columns([1.2, 1])
    with c_hist:
        st.markdown(f'<div class="clinical-card"><h3>{trans.t("dashboard.recent_analysis_history")}</h3>', unsafe_allow_html=True)
        for s in scans[:5]:
            dt = datetime.fromisoformat(s["created_at"]).strftime("%m/%d/%Y %I:%M %p")
            st.markdown(f"""<div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid rgba(0,0,0,0.05);">
                <div><strong>{trans.t('dashboard.full_scan')}</strong><br><small style="color:#64748b;">{dt}</small></div>
                <div style="text-align:right;"><span style="color:#0294a5;font-weight:600;">{trans.t('dashboard.skin')} {s['skin_health_score']}</span><br>
                <span style="color:#7d7bf2;">{trans.t('dashboard.hair')} {s['hair_health_score']}</span></div></div>""", unsafe_allow_html=True)
            if st.button(f"{trans.t('dashboard.view_scan')}{s['id']}", key=f"dash_v_{s['id']}"):
                st.session_state.active_scan_id = s["id"]
                st.session_state.current_tab = "Analysis"
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with c_ba:
        if len(scans) >= 2:
            st.markdown(f'<div class="clinical-card"><h3>{trans.t("dashboard.before_vs_after")}</h3>', unsafe_allow_html=True)
            diff = scans[0]["skin_health_score"] - scans[-1]["skin_health_score"]
            st.markdown(f'<p style="color:#14ba96;font-size:1.4rem;font-weight:700;">+{diff}% {trans.t("dashboard.improvement")}</p>', unsafe_allow_html=True)
            bc, ac = st.columns(2)
            with bc:
                st.caption(trans.t('dashboard.before'))
                if scans[-1].get("image_front"):
                    st.image(scans[-1]["image_front"], use_container_width=True)
            with ac:
                st.caption(trans.t('dashboard.after'))
                if scans[0].get("image_front"):
                    st.image(scans[0]["image_front"], use_container_width=True)
            if st.button(trans.t('dashboard.open_comparison_tool')):
                st.session_state.current_tab = "Progress"
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(ui.render_innovation_section(), unsafe_allow_html=True)


def capture_from_camera(camera_index):
    """Capture image from specified camera using OpenCV."""
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        return None
    
    try:
        ret, frame = cap.read()
        if ret:
            # Keep BGR format for JPEG encoding (OpenCV standard)
            _, buffer = cv2.imencode('.jpg', frame)
            b64_str = base64.b64encode(buffer).decode('utf-8')
            return f"data:image/jpeg;base64,{b64_str}"
        return None
    finally:
        cap.release()


def show_camera_preview(camera_index):
    """Show a single frame from camera as preview."""
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        return None
    
    try:
        ret, frame = cap.read()
        if ret:
            # Convert BGR to RGB for proper display in Streamlit
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            return frame_rgb
        return None
    finally:
        cap.release()


def live_camera_feed(camera_index):
    """Display real-time live camera feed using Streamlit's camera input."""
    st.info("📷 " + trans.t('scan.select_external_camera'))
    st.info("💡 " + trans.t('scan.camera_selection_tip'))
    return st.camera_input(trans.t('scan.live_camera_feed'), key=f"live_feed_{camera_index}")


def render_new_scan():
    st.markdown(f"## <span style='color:#0294a5;'>{trans.t('scan.multi_angle_capture').split(' ')[0]}</span> <span style='color:#7d7bf2;'>{' '.join(trans.t('scan.multi_angle_capture').split(' ')[1:])}</span>", unsafe_allow_html=True)
    
    # Camera selection (only show once)
    if "camera_index" not in st.session_state:
        st.session_state.camera_index = 0
    
    with st.expander(trans.t('scan.camera_settings'), expanded=False):
        camera_index = st.number_input(trans.t('scan.camera_device_index'), min_value=0, max_value=10, value=st.session_state.camera_index, help=trans.t('ui.camera_help'))
        st.session_state.camera_index = camera_index
        st.info(trans.t('scan.camera_tip'))
        
        if st.button(trans.t('scan.test_camera')):
            try:
                test_cap = cv2.VideoCapture(camera_index)
                if test_cap.isOpened():
                    ret, frame = test_cap.read()
                    if ret:
                        st.success(f"{trans.t('ui.camera_working_index')} {camera_index}")
                        st.image(frame, channels="BGR", caption=f"{trans.t('ui.camera_test_index')} {camera_index}")
                    else:
                        st.error(f"{trans.t('ui.camera_no_frame')} {camera_index}")
                    test_cap.release()
                else:
                    st.error(f"{trans.t('ui.cannot_open_camera')} {camera_index}")
            except Exception as e:
                st.error(f"{trans.t('ui.error_testing_camera')} {e}")
    
    captured = st.session_state.captured_images
    n_cap = len(captured)
    pct = int(n_cap / 5 * 100)
    st.markdown(f"""
    <p style="color:#64748b;font-size:clamp(0.85rem, 1.3vw, 0.95rem);line-height:1.6;">{trans.t('scan.capture_5_angles')}</p>
    <div class="capture-progress-bar"><div class="capture-progress-fill" style="width:{pct}%;"></div></div>
    <p style="font-weight:600;color:#0294a5;font-size:clamp(0.85rem, 1.3vw, 0.95rem);">{trans.t('scan.capturing_image')} {min(n_cap+1,5)} {trans.t('scan.of_5')} - {n_cap}/5 {trans.t('scan.complete_check')}</p>""", unsafe_allow_html=True)

    cols = st.columns(5)
    for i, (key, label, _) in enumerate(SCAN_ANGLES):
        color = "#14ba96" if key in captured else "#cbd5e1"
        cols[i].markdown(f'<div style="text-align:center;border-top:4px solid {color};padding-top:4px;font-size:clamp(0.6rem, 1vw, 0.7rem);word-break:break-word;">{label.split()[0]}</div>', unsafe_allow_html=True)

    idx = st.session_state.active_angle_wizard_index
    key, label, desc = SCAN_ANGLES[idx]
    
    # Get or initialize version for this angle (only increment when needed)
    if "scan_input_versions" not in st.session_state:
        st.session_state.scan_input_versions = {}
    if key not in st.session_state.scan_input_versions:
        st.session_state.scan_input_versions[key] = 0
    input_version = st.session_state.scan_input_versions[key]

    c1, c2 = st.columns([1, 1])
    with c1:
        st.markdown('<div class="clinical-card">', unsafe_allow_html=True)
        st.markdown(f'<span class="badge badge-success">{trans.t("scan.step")} {idx+1}/7</span><h3 style="font-size:clamp(1.1rem, 1.8vw, 1.3rem);word-break:break-word;">{label}</h3><p style="color:#64748b;font-size:clamp(0.85rem, 1.3vw, 0.95rem);line-height:1.6;">{desc}</p>', unsafe_allow_html=True)
        method = st.radio(trans.t('scan.input'), [trans.t('scan.live_camera'), trans.t('scan.upload_image')], horizontal=True, key=f"m_{key}_{input_version}")
        if "Camera" in method:
            st.info(trans.t('scan.camera_click_tip'))
            st.info(trans.t('scan.live_feed_tip'))
            
            # Use Streamlit's camera input with versioned key for fresh state
            cam = st.camera_input(f"{trans.t('scan.capture')} {label}", key=f"cam_{key}_{input_version}")
            if cam:
                try:
                    img_data = cam.getvalue()
                    if img_data and len(img_data) > 0:
                        st.session_state.captured_images[key] = f"data:image/jpeg;base64,{base64.b64encode(img_data).decode()}"
                        st.success(f"{trans.t('ui.verified_captured_label')} {label}")
                        # Auto-advance to next angle after successful capture
                        if idx < 4:
                            st.session_state.active_angle_wizard_index = idx + 1
                            st.rerun()
                    else:
                        st.error(trans.t('ui.no_image_data'))
                except Exception as e:
                    st.error(f"{trans.t('ui.error_capturing_image')} {e}")
        else:
            up = st.file_uploader(trans.t('scan.upload_image_text'), type=["jpg", "jpeg", "png"], key=f"up_{key}_{input_version}")
            if up:
                try:
                    img_data = up.read()
                    if img_data and len(img_data) > 0:
                        st.session_state.captured_images[key] = f"data:image/jpeg;base64,{base64.b64encode(img_data).decode()}"
                        st.success(f"{trans.t('ui.verified_uploaded_label')} {label}")
                        # Auto-advance to next angle after successful upload
                        if idx < 4:
                            st.session_state.active_angle_wizard_index = idx + 1
                            st.rerun()
                    else:
                        st.error(trans.t('ui.no_image_data'))
                except Exception as e:
                    st.error(f"{trans.t('ui.error_uploading_image')} {e}")
        n1, n2, n3 = st.columns(3)
        with n1:
            if idx > 0 and st.button(trans.t('scan.prev'), key=f"prev_{key}_{input_version}"):
                st.session_state.active_angle_wizard_index = idx - 1
                # Increment version for the new angle to reset its input
                new_key = SCAN_ANGLES[idx - 1][0]
                st.session_state.scan_input_versions[new_key] = st.session_state.scan_input_versions.get(new_key, 0) + 1
                st.rerun()
        with n2:
            if key in captured and st.button(trans.t('scan.retake'), key=f"retake_{key}_{input_version}"):
                del st.session_state.captured_images[key]
                # Increment version to reset the camera input
                st.session_state.scan_input_versions[key] += 1
                st.rerun()
        with n3:
            if idx < 4 and st.button(trans.t('scan.next'), key=f"next_{key}_{input_version}"):
                st.session_state.active_angle_wizard_index = idx + 1
                # Increment version for the new angle to reset its input
                new_key = SCAN_ANGLES[idx + 1][0]
                st.session_state.scan_input_versions[new_key] = st.session_state.scan_input_versions.get(new_key, 0) + 1
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="clinical-card" style="text-align:center;">', unsafe_allow_html=True)
        st.markdown(f"<h4 style='font-size:clamp(1rem, 1.5vw, 1.2rem);'>{trans.t('scan.preview')}</h4>", unsafe_allow_html=True)
        if key in captured:
            st.image(captured[key], width=300, use_container_width=True)
        else:
            st.markdown(f'<div style="width:clamp(200px, 30vw, 260px);height:clamp(200px, 30vw, 260px);margin:0 auto;border:2px dashed #0294a5;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#0294a5;padding:clamp(15px, 2vw, 20px);font-size:clamp(0.85rem, 1.2vw, 0.95rem);text-align:center;">{trans.t("scan.position_here")} {label.lower()}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    if n_cap >= 5:
        st.markdown('<div class="clinical-card" style="text-align:center;background:rgba(20,186,150,0.1);">', unsafe_allow_html=True)
        st.markdown(f"<h4>{trans.t('ui.all_angles_ready')}</h4>", unsafe_allow_html=True)
        if st.button(trans.t('scan.run_ai_analysis'), key="run_ai"):
            placeholder = st.empty()
            placeholder.markdown(ui.render_loading_analysis(), unsafe_allow_html=True)
            try:
                time.sleep(2.5)
                db_images = images_for_db(st.session_state.captured_images)
                skin_m, boxes, heatmap = ai.analyze_skin(db_images)
                hair_m = ai.analyze_hair(db_images)
                skin_sc, hair_sc = ai.calculate_health_scores(skin_m, hair_m)
                sid = db.insert_scan(st.session_state.user_id, skin_sc, hair_sc, db_images)
                db.insert_skin_analysis(sid, skin_m, boxes, heatmap)
                db.insert_hair_analysis(sid, hair_m)
                prof = st.session_state.user_profile
                for r in rec_engine.generate_recommendations_for_scan(skin_m, hair_m, prof["age"], prof["skin_type"], prof["hair_type"]):
                    db.insert_recommendation(sid, r["category"], r["problem"], r)
                st.session_state.captured_images = {}
                st.session_state.active_angle_wizard_index = 0
                st.session_state.active_scan_id = sid
                st.session_state.current_tab = "Analysis"
                placeholder.empty()
                st.rerun()
            except Exception as e:
                placeholder.empty()
                st.error(f"{trans.t('ui.error_ai_analysis')} {e}")
        st.markdown('</div>', unsafe_allow_html=True)


def render_analysis():
    st.markdown(f"## <span style='color:#0294a5;'>{trans.t('analysis.detailed_lab_diagnostics')}</span>", unsafe_allow_html=True)
    
    scans = get_cached_user_scans(st.session_state.user_id)
    if not scans:
        st.info(trans.t('dashboard.no_scans'))
        return
    
    if st.session_state.get("active_scan_id"):
        scan_id = st.session_state.active_scan_id
    else:
        scan_id = scans[0]["id"]
        st.session_state.active_scan_id = scan_id
    
    selected_scan_index = next((i for i, s in enumerate(scans) if s["id"] == scan_id), 0)
    
    c1, c2 = st.columns([1, 2])
    with c1:
        st.markdown(f"### {trans.t('analysis.select_scan')}")
        scan_options = [f"{s['id']} - {datetime.fromisoformat(s['created_at']).strftime('%b %d, %Y')}" for s in scans]
        selected_option = st.selectbox("", scan_options, index=selected_scan_index)
        selected_index = scan_options.index(selected_option)
        scan_id = scans[selected_index]["id"]
        st.session_state.active_scan_id = scan_id
    
    scan_details = get_cached_scan_details(scan_id)
    if not scan_details:
        st.error(trans.t('analysis.scan_details_not_found'))
        return
    
    skin_analysis = scan_details.get("skin_analysis", {})
    hair_analysis = scan_details.get("hair_analysis", {})
    
    with c2:
        st.markdown(f"### {trans.t('analysis.image_viewer')}")
        img_mode = st.radio("", [trans.t('analysis.original'), trans.t('analysis.heatmap')], horizontal=True)
        if img_mode == trans.t('analysis.original'):
            if scan_details.get("image_front"):
                st.image(scan_details["image_front"], use_container_width=True)
        else:
            if skin_analysis.get("heatmap"):
                st.image(skin_analysis["heatmap"], use_container_width=True)
    
    st.markdown("---")
    
    # Skin Analysis Section
    st.markdown(f"### {trans.t('analysis.skin_analysis')}")
    skin_score = scan_details["skin_health_score"]
    st.markdown(f"**{trans.t('analysis.skin_health_score')}:** {skin_score}/100")
    
    if skin_analysis:
        detected = skin_analysis.get("detected_conditions", [])
        if detected:
            st.markdown(f"#### {trans.t('analysis.detected_conditions')}")
            for cond in detected:
                problem = cond.get("problem", "Unknown")
                category = cond.get("category", "Skin")
                conf = cond.get("confidence", 0.5)
                severity = cond.get("severity", "Moderate")
                
                with st.expander(f"{problem} ({int(conf*100)}%)"):
                    render_diagnosis_detail(problem, category, conf, severity)
    
    # Hair Analysis Section
    st.markdown("---")
    st.markdown(f"### {trans.t('analysis.hair_analysis')}")
    hair_score = scan_details["hair_health_score"]
    st.markdown(f"**{trans.t('analysis.hair_health_score')}:** {hair_score}/100")
    
    if hair_analysis:
        detected = hair_analysis.get("detected_conditions", [])
        if detected:
            st.markdown(f"#### {trans.t('analysis.detected_conditions')}")
            for cond in detected:
                problem = cond.get("problem", "Unknown")
                category = cond.get("category", "Hair")
                conf = cond.get("confidence", 0.5)
                severity = cond.get("severity", "Moderate")
                
                with st.expander(f"{problem} ({int(conf*100)}%)"):
                    render_diagnosis_detail(problem, category, conf, severity)


def render_diagnosis_detail(problem, category, conf, severity):
    rec = rec_engine.get_personalized_recommendation(
        problem, category, severity,
        st.session_state.user_profile.get("age", 25),
        st.session_state.user_profile.get("skin_type", "Normal"),
        st.session_state.user_profile.get("hair_type", "Straight"),
    )
    desc_map = {
        "Acne": "Inflammatory skin condition where hair follicles become clogged with oil and dead skin cells, forming pimples and cysts.",
        "Pigmentation": "Localized overproduction of melanin causing dark patches, often triggered by sun exposure or inflammation.",
        "Dandruff": "Scalp flaking caused by yeast overgrowth, dryness, or product sensitivity.",
        "Hair Thinning": "Progressive reduction in hair shaft diameter and density, often androgen-related or stress-induced.",
    }
    st.markdown(f"<h4>🔍 {problem} - {trans.t('ui.detailed_report')}</h4>", unsafe_allow_html=True)
    st.markdown(f"<p><strong>{trans.t('ui.detection_confidence')}</strong> {int(conf*100)}% | <strong>{trans.t('ui.severity')}</strong> {severity}</p>", unsafe_allow_html=True)
    desc_text = f'{trans.t("ui.clinical_analysis_detected")} {problem} {trans.t("ui.severity_based")} {severity.lower()} {trans.t("ui.severity_lower")}.'
    st.markdown(f"<p>{desc_map.get(problem, desc_text)}</p>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"**{trans.t('ui.possible_causes')}**")
        for x in rec["causes"]:
            st.markdown(f"• {x}")
        st.markdown(f"**{trans.t('ui.things_to_avoid')}**")
        for x in rec["to_avoid"]:
            st.markdown(f"• {x}")
    with c2:
        st.markdown(f"**{trans.t('ui.home_remedies')}**")
        for x in rec["home_remedies"]:
            st.markdown(f"• {x}")
    with c3:
        st.markdown(f"**{trans.t('ui.recommended_ingredients')}**")
        for x in rec["ingredients"]:
            st.markdown(f"• {x}")
        
        st.markdown(f"**{trans.t('ui.premium_professional_care')}**")
        premium_list = rec["products"].get("premium", []) if isinstance(rec["products"], dict) else rec["products"]
        for p in premium_list:
            if isinstance(p, str):
                p_dict = {"name": p, "price": "$35 - $80", "rating": 4.7, "benefit": f"Targets {problem}"}
            else:
                p_dict = p
            st.markdown(ui.render_product_card(p_dict, category), unsafe_allow_html=True)
            
        st.markdown(f"**{trans.t('ui.affordable_daily_care')}**")
        affordable_list = rec["products"].get("affordable", []) if isinstance(rec["products"], dict) else []
        for p in affordable_list:
            if isinstance(p, str):
                p_dict = {"name": p, "price": "$6 - $15", "rating": 4.5, "benefit": f"Targets {problem}"}
            else:
                p_dict = p
            st.markdown(ui.render_product_card(p_dict, category), unsafe_allow_html=True)


def render_analysis():
    st.markdown("## <span style='color:#0294a5;'>Detailed Lab</span> <span style='color:#7d7bf2;'>Diagnostics</span>", unsafe_allow_html=True)
    scans = db.get_user_scans(st.session_state.user_id)
    if not scans:
        st.info(trans.t('ui.run_scan_first'))
        return
    opts = {s["id"]: f"{trans.t('ui.scan')} {datetime.fromisoformat(s['created_at']).strftime('%b %d, %Y')} - {trans.t('ui.skin_score_label')}{s['skin_health_score']} {trans.t('ui.hair_score_label')}{s['hair_health_score']}" for s in scans}
    if st.session_state.active_scan_id not in opts:
        st.session_state.active_scan_id = scans[0]["id"]
    sid = st.selectbox(trans.t('ui.select_scan'), list(opts.keys()), format_func=lambda x: opts[x],
                       index=list(opts.keys()).index(st.session_state.active_scan_id))
    if sid != st.session_state.active_scan_id:
        st.session_state.active_scan_id = sid
        st.rerun()
    scan = db.get_scan_details(sid)
    skin_m = extended_skin_metrics(scan.get("skin_analysis"))
    hair_m = extended_hair_metrics(scan.get("hair_analysis"))

    c_img, c_det = st.columns([1, 1.2])
    with c_img:
        st.markdown(f'<div class="clinical-card"><h3>{trans.t("analysis.image_viewer")}</h3>', unsafe_allow_html=True)
        mode = st.radio(trans.t('analysis.view'), [trans.t('ui.original'), trans.t('ui.heatmap')], horizontal=True)
        img = scan.get("image_front") if "Original" in mode else (scan.get("skin_analysis") or {}).get("heatmap_data")
        if img:
            st.image(img, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c_det:
        tab_s, tab_h = st.tabs([" " + trans.t('ui.skin_analysis'), " " + trans.t('ui.hair_analysis')])
        with tab_s:
            st.markdown(trans.t('ui.detected_conditions_click'))
            for prob, conf in sorted(skin_m.items(), key=lambda x: -x[1]):
                if conf > 0.12:
                    sev, cls = severity_badge(conf)
                    st.markdown(f'<div style="margin-bottom:clamp(6px, 1vw, 8px);"><strong style="font-size:clamp(0.9rem, 1.3vw, 1rem);word-break:break-word;">{prob}</strong> <span class="badge {cls}">{sev} {int(conf*100)}%</span></div><div style="height:6px;background:rgba(0,0,0,0.05);border-radius:3px;margin-bottom:clamp(6px, 1vw, 8px);"><div style="width:{int(conf*100)}%;height:100%;background:linear-gradient(90deg,#0294a5,#7d7bf2);border-radius:3px;"></div></div>', unsafe_allow_html=True)
                    if st.button(f"{trans.t('analysis.details')}: {prob}", key=f"det_s_{prob}_{sid}"):
                        st.session_state.selected_diagnosis = (prob, "skin", conf, sev)
            if st.session_state.selected_diagnosis and st.session_state.selected_diagnosis[1] == "skin":
                p, cat, c, sev = st.session_state.selected_diagnosis
                render_diagnosis_detail(p, cat, c, sev)
        with tab_h:
            density = int(hair_m.get("Hair Density", {}).get("conf", 0.5) * 100)
            growth = int(100 - hair_m.get("Hair Thinning", {}).get("conf", 0.3) * 100)
            st.markdown(f"**Hair Health Score:** {scan['hair_health_score']}/100 | **Density:** {density}% | **Growth Potential:** {growth}%")
            for prob, data in sorted(hair_m.items(), key=lambda x: -x[1].get("conf", 0)):
                conf, sev = data.get("conf", 0), data.get("sev", "None")
                if conf > 0.12:
                    _, cls = severity_badge(conf, True, sev if sev != "Good" else "Mild")
                    st.markdown(f'<strong>{prob}</strong> <span class="badge {cls}">{sev} {int(conf*100)}%</span>', unsafe_allow_html=True)
                    if st.button(f"{trans.t('analysis.details')}: {prob}", key=f"det_h_{prob}_{sid}"):
                        st.session_state.selected_diagnosis = (prob.replace("Hair Fall", "Hair Loss Indicators").replace("Scalp Dryness", "Dry Hair"), "hair", conf, sev)
            if st.session_state.selected_diagnosis and st.session_state.selected_diagnosis[1] == "hair":
                p, cat, c, sev = st.session_state.selected_diagnosis
                render_diagnosis_detail(p, cat, c, sev)


def render_recommendations():
    scan = db.get_scan_details(st.session_state.active_scan_id)
    if not scan:
        st.info(trans.t('ui.complete_scan_recommendations'))
        return
    st.markdown(f"## <span style='color:#0294a5;'>{trans.t('recommendations.personalized_recommendations')}</span> & <span style='color:#7d7bf2;'>{trans.t('recommendations.premium_care')}</span>", unsafe_allow_html=True)
    for r in scan.get("recommendations", []):
        st.markdown(f'<div class="clinical-card" style="border-left:5px solid {"#0294a5" if r["category"]=="skin" else "#7d7bf2"};"><h3>{r["problem"]}</h3>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"**{trans.t('ui.causes_avoid')}**")
            for x in r["causes"]:
                st.markdown(f"• {x}")
            for x in r["to_avoid"]:
                st.markdown(f"{trans.t('ui.avoid')} {x}")
        with c2:
            st.markdown(f"**{trans.t('ui.home_remedies')}**")
            for x in r["home_remedies"]:
                st.markdown(f"• {x}")
        with c3:
            # Dynamically fetch premium/affordable split if old list format or if missing affordable products
            products_data = r["products"]
            if not isinstance(products_data, dict) or not products_data.get("affordable"):
                if r["problem"] == "General Skin Maintenance":
                    products_data = {
                        "premium": [
                            {"name": "CeraVe Hydrating Facial Cleanser", "price": "$15 - $25", "rating": 4.8, "benefit": "Gentle daily wash"},
                            {"name": "La Roche-Posay Toleriane Double Repair Face Moisturizer", "price": "$20 - $35", "rating": 4.7, "benefit": "Ceramide-rich daily moisture"},
                            {"name": "EltaMD UV Daily Broad-Spectrum SPF 40", "price": "$35 - $48", "rating": 4.8, "benefit": "High contrast daily UV defense"}
                        ],
                        "affordable": [
                            {"name": "Cetaphil Gentle Skin Cleanser", "price": "$8 - $14", "rating": 4.6, "benefit": "Sensitive-skin daily wash"},
                            {"name": "Neutrogena Hydro Boost Water Gel", "price": "$12 - $20", "rating": 4.5, "benefit": "Lightweight hyaluronic boost"},
                            {"name": "Biore UV Aqua Rich SPF 50+", "price": "$10 - $16", "rating": 4.7, "benefit": "Ultra-light daily sunscreen"}
                        ]
                    }
                else:
                    profile = st.session_state.user_profile
                    dyn_rec = rec_engine.get_personalized_recommendation(
                        r["problem"], r["category"], r.get("severity", "Mild"),
                        profile.get("age", 25), profile.get("skin_type", "Normal"), profile.get("hair_type", "Straight")
                    )
                    products_data = dyn_rec["products"]
                    
            st.markdown(f"**{trans.t('ui.premium_professional_care')}**")
            premium_list = products_data.get("premium", []) if isinstance(products_data, dict) else products_data
            for p in premium_list:
                if isinstance(p, str):
                    p_dict = {"name": p, "price": "$35 - $80", "rating": 4.7, "benefit": r["problem"]}
                else:
                    p_dict = p
                st.markdown(ui.render_product_card(p_dict, r["category"]), unsafe_allow_html=True)
                
            st.markdown(f"**{trans.t('ui.affordable_daily_care')}**")
            affordable_list = products_data.get("affordable", []) if isinstance(products_data, dict) else []
            for p in affordable_list:
                if isinstance(p, str):
                    p_dict = {"name": p, "price": "$6 - $15", "rating": 4.5, "benefit": r["problem"]}
                else:
                    p_dict = p
                st.markdown(ui.render_product_card(p_dict, r["category"]), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def render_routine():
    scan = db.get_scan_details(st.session_state.active_scan_id)
    if not scan:
        st.info(trans.t('ui.run_scan_routine'))
        return
    skin_raw = extended_skin_metrics(scan.get("skin_analysis"))
    hair_raw = {k: {"confidence": v.get("conf", 0), "severity": v.get("sev", "None")} for k, v in extended_hair_metrics(scan.get("hair_analysis")).items()}
    routine = routine_gen.generate_routine(skin_raw, hair_raw, st.session_state.user_profile["age"],
                                           st.session_state.user_profile["skin_type"], st.session_state.user_profile["hair_type"])
    st.markdown(f"## <span style='color:#0294a5;'>{trans.t('routine.ai_skincare_routine_generator')}</span> <span style='color:#7d7bf2;'>{trans.t('ui.generator')}</span>", unsafe_allow_html=True)
    st.markdown(f"**{trans.t('ui.focus_areas')}** {', '.join(routine['focus_areas'])}")
    t1, t2, t3 = st.tabs([trans.t('ui.morning'), trans.t('ui.night'), trans.t('ui.weekly')])
    for tab, key, color in [(t1, "morning", "#0294a5"), (t2, "night", "#7d7bf2"), (t3, "weekly", "#14ba96")]:
        with tab:
            for step in routine[key]:
                tab.markdown(ui.render_timeline_step(step, color), unsafe_allow_html=True)
                tab.markdown(ui.render_product_card(step["product"], step["category"]), unsafe_allow_html=True)


def render_progress():
    scans = db.get_user_scans(st.session_state.user_id)
    if len(scans) < 1:
        st.info(trans.t('ui.need_scan_progress'))
        return
    st.markdown(f"## <span style='color:#0294a5;'>{trans.t('progress.before_after')}</span> <span style='color:#7d7bf2;'>{trans.t('progress.progress_tracking')}</span>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        base_id = st.selectbox(trans.t('progress.before_baseline'), [s["id"] for s in scans], format_func=lambda x: next(f"{trans.t('ui.scan')} {datetime.fromisoformat(s['created_at']).strftime('%b %d')} - {s['skin_health_score']}" for s in scans if s["id"] == x))
    with c2:
        curr_id = st.selectbox(trans.t('progress.after_current'), [s["id"] for s in scans], index=0,
                               format_func=lambda x: next(f"{trans.t('ui.scan')} {datetime.fromisoformat(s['created_at']).strftime('%b %d')} - {s['skin_health_score']}" for s in scans if s["id"] == x))
    base, curr = db.get_scan_details(base_id), db.get_scan_details(curr_id)
    if base and curr:
        sd = curr["skin_health_score"] - base["skin_health_score"]
        st.markdown(f"""
        <div style="display:flex;gap:16px;margin:16px 0;">
            {ui.render_stat_card(trans.t('progress.acne_reduction'), f"{max(0,sd)}%", trans.t('progress.skin_score_change'), "#0294a5")}
            {ui.render_stat_card(trans.t('progress.pigment_reduction'), f"{max(0,int(sd*0.8))}%", trans.t('progress.estimated'), "#7d7bf2")}
            {ui.render_stat_card(trans.t('progress.skin_glow_score'), f"{curr['skin_health_score']}", trans.t('progress.current'), "#14ba96")}
        </div>""", unsafe_allow_html=True)
        if base.get("image_front") and curr.get("image_front"):
            st.markdown(trans.t('ui.before_after_comparison'))
            bc, ac = st.columns(2)
            with bc:
                st.caption(trans.t('dashboard.before'))
                if base.get("image_front"):
                    st.image(base["image_front"], use_container_width=True)
            with ac:
                st.caption(trans.t('dashboard.after'))
                if curr.get("image_front"):
                    st.image(curr["image_front"], use_container_width=True)


def render_analytics():
    scans = db.get_user_scans(st.session_state.user_id)
    st.markdown(f"## <span style='color:#0294a5;'>{trans.t('analytics.weekly_monthly_analytics')}</span>", unsafe_allow_html=True)
    if not scans:
        st.info(trans.t('analytics.complete_scans'))
        return
    skin_scores = [s["skin_health_score"] for s in reversed(scans)]
    hair_scores = [s["hair_health_score"] for s in reversed(scans)]
    labels = [datetime.fromisoformat(s["created_at"]).strftime("%m/%d") for s in reversed(scans)]
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f'<div class="clinical-card"><h4>{trans.t("analytics.weekly_skin_score_trend")}</h4>', unsafe_allow_html=True)
        st.markdown(st_styles.render_line_chart(skin_scores, labels, 200), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="clinical-card"><h4>{trans.t("analytics.monthly_bar_chart")}</h4>', unsafe_allow_html=True)
        st.markdown(st_styles.render_svg_chart(skin_scores, labels, 200), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    with c3:
        st.markdown(f'<div class="clinical-card"><h4>{trans.t("analytics.hair_growth_trend")}</h4>', unsafe_allow_html=True)
        st.markdown(st_styles.render_line_chart(hair_scores, labels, 200, "#7d7bf2"), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="clinical-card"><h4>{trans.t("analytics.health_radar")}</h4>', unsafe_allow_html=True)
        latest = scans[0]
        radar_vals = [latest["skin_health_score"], latest["hair_health_score"],
                      max(0, 100 - (latest["skin_health_score"] - scans[-1]["skin_health_score"]) if len(scans) > 1 else 70),
                      min(100, latest["skin_health_score"] + 5), 85]
        st.markdown(st_styles.render_radar_chart(radar_vals, ["Skin", "Hair", "Barrier", "Glow", "Adherence"], 240), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def render_reports():
    user = db.get_user_by_id(st.session_state.user_id)
    scan = db.get_scan_details(st.session_state.active_scan_id)
    if not scan:
        st.info(trans.t('ui.select_analysis_first'))
        return
    st.markdown(f"## <span style='color:#0294a5;'>{trans.t('reports.clinical_report')}</span> <span style='color:#7d7bf2;'>{trans.t('ui.generator')}</span>", unsafe_allow_html=True)
    report_html = report_gen.generate_report_html(user, scan)
    b64_html = base64.b64encode(report_html.encode()).decode()
    fname = f"DermaVision_{user['patient_id']}_{datetime.now().strftime('%Y%m%d')}"

    c1, c2, c3, c4 = st.columns(4)
    html_pdf_btn_text = trans.t('ui.html_pdf_button')
    with c1:
        st.markdown(f'<a href="data:text/html;base64,{b64_html}" download="{fname}.html"><button style="background:linear-gradient(135deg,#0294a5,#7d7bf2);color:white;border:none;border-radius:12px;padding:12px 20px;cursor:pointer;width:100%;">{html_pdf_btn_text}</button></a>', unsafe_allow_html=True)
    with c2:
        rows = [{"Condition": r["problem"], "Category": r["category"], "Severity": r.get("severity", "")} for r in scan.get("recommendations", [])]
        rows += [{"Metric": "Skin Score", "Value": scan["skin_health_score"]}, {"Metric": "Hair Score", "Value": scan["hair_health_score"]}]
        csv_buffer = io.StringIO()
        fieldnames = sorted({field for row in rows for field in row})
        writer = csv.DictWriter(csv_buffer, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
        st.download_button(trans.t('ui.excel_export_button'), csv_buffer.getvalue().encode(), f"{fname}.csv", "text/csv", use_container_width=True)
    with c3:
        if st.button(trans.t('ui.email_report_button'), use_container_width=True):
            st.success(f"{trans.t('ui.report_queued')} {user['email']} {trans.t('ui.demo_simulation')}")
    with c4:
        st.download_button(trans.t('ui.print_pdf_button'), report_html.encode(), f"{fname}.html", "text/html", use_container_width=True)
    st.components.v1.html(report_html, height=700, scrolling=True)


def render_admin():
    if not st.session_state.user_profile.get("is_admin"):
        st.error(trans.t('admin.admin_access_required'))
        return
    st.markdown(trans.t('ui.admin_panel_title'))
    stats = db.get_analytics_summary()
    c1, c2, c3, c4 = st.columns(4)
    for col, (t, v) in zip([c1, c2, c3, c4], [("Users", stats["total_users"]), ("Scans", stats["total_scans"]),
                                                   ("Avg Skin", stats["avg_skin_score"]), ("Model Accuracy", f"{stats['model_accuracy']}%")]):
        col.markdown(ui.render_stat_card(t, str(v), trans.t('admin.platform_metric'), "#0294a5"), unsafe_allow_html=True)
    t1, t2, t3 = st.tabs([trans.t('admin.users_tab'), trans.t('admin.scan_history'), trans.t('admin.feedback')])
    with t1:
        for u in db.get_all_users():
            status = trans.t('ui.verified_status') if u.get('email_verified') else trans.t('ui.pending_status')
            st.markdown(trans.t('ui.user_info').format(username=u['username'], patient_id=u['patient_id'], email=u['email'], status=status))
    with t2:
        for s in db.get_all_scans():
            st.markdown(trans.t('ui.scan_info').format(id=s['id'], username=s['username'], patient_id=s['patient_id'], skin_score=s['skin_health_score'], hair_score=s['hair_health_score'], date=s['created_at'][:10]))
    with t3:
        st.markdown(trans.t('ui.submit_feedback'))
        rating = st.slider(trans.t('admin.rating'), 1, 5, 4)
        msg = st.text_area(trans.t('admin.message'))
        if st.button(trans.t('admin.submit')):
            db.insert_feedback(st.session_state.user_id, rating, msg)
            st.success(trans.t('ui.thank_you_feedback'))
        for f in db.get_feedback_list():
            username = f.get('username', trans.t('ui.anon'))
            st.markdown(trans.t('ui.rating_info').format(rating=f['rating'], username=username, message=f['message']))


def render_chatbot_panel():
    """Render the premium floating AI chatbot widget in corner of screen."""
    # Initialize chat visibility state
    if "chat_visible" not in st.session_state:
        st.session_state.chat_visible = False
    
    # Initialize chat history if not exists
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    # Initialize session ID for conversation memory
    if "chat_session_id" not in st.session_state:
        st.session_state.chat_session_id = str(st.session_state.user_id) if st.session_state.get("user_id") else "default"
    
    # CSS to position and style the chatbot toggle button as a modern floating widget
    st.markdown("""
    <style>
    /* Position the chat button container at bottom right */
    .st-key-chat_fab_toggle,
    div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stButton"] > button[key="chat_fab_toggle"]),
    div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stButton"] > button[title*="DermAI"]) {
        position: fixed !important;
        bottom: 28px !important;
        right: 28px !important;
        z-index: 99999 !important;
        width: auto !important;
        height: auto !important;
        margin: 0 !important;
    }
    
    /* Modern Aesthetic Floating Action Button Styling */
    .st-key-chat_fab_toggle button,
    button[data-testid="baseButton-primary"][help*="DermAI"],
    button[title*="DermAI"] {
        background: linear-gradient(135deg, #0294a5 0%, #14ba96 45%, #7d7bf2 100%) !important;
        color: #ffffff !important;
        border: 2px solid rgba(255, 255, 255, 0.9) !important;
        border-radius: 999px !important;
        padding: 12px 22px !important;
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif !important;
        font-size: 0.95rem !important;
        font-weight: 800 !important;
        letter-spacing: 0.02em !important;
        box-shadow: 0 14px 35px rgba(2, 148, 165, 0.38), 0 6px 18px rgba(125, 123, 242, 0.28) !important;
        cursor: pointer !important;
        transition: all 0.35s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 8px !important;
        backdrop-filter: blur(14px) !important;
        min-height: 52px !important;
        white-space: nowrap !important;
    }
    
    .st-key-chat_fab_toggle button:hover,
    button[data-testid="baseButton-primary"][help*="DermAI"]:hover,
    button[title*="DermAI"]:hover {
        transform: translateY(-4px) scale(1.04) !important;
        box-shadow: 0 20px 45px rgba(2, 148, 165, 0.55), 0 8px 25px rgba(125, 123, 242, 0.4) !important;
        background: linear-gradient(135deg, #017987 0%, #0fb08d 50%, #6b69e0 100%) !important;
    }

    .st-key-chat_fab_toggle button:active,
    button[title*="DermAI"]:active {
        transform: translateY(-1px) scale(0.98) !important;
    }

    /* Pulsing online status indicator inside the button */
    .st-key-chat_fab_toggle button p::before,
    .st-key-chat_fab_toggle button span::before {
        content: '' !important;
        display: inline-block !important;
        width: 9px !important;
        height: 9px !important;
        background-color: #4ade80 !important;
        border-radius: 50% !important;
        margin-right: 6px !important;
        box-shadow: 0 0 8px #4ade80 !important;
        animation: pulse-dot 2s infinite !important;
    }

    @keyframes pulse-dot {
        0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(74, 222, 128, 0.7); }
        70% { transform: scale(1); box-shadow: 0 0 0 8px rgba(74, 222, 128, 0); }
        100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(74, 222, 128, 0); }
    }
    
    @media (max-width: 768px) {
        .st-key-chat_fab_toggle,
        div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stButton"] > button[key="chat_fab_toggle"]) {
            bottom: 18px !important;
            right: 18px !important;
        }
        .st-key-chat_fab_toggle button {
            padding: 10px 18px !important;
            font-size: 0.88rem !important;
            min-height: 46px !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Create the floating toggle button with dynamic label and help text
    chat_toggle_placeholder = st.empty()
    toggle_label = "✕ Close Chat" if st.session_state.chat_visible else "💬 Ask DermAI"
    toggle_help = "Close DermAI Assistant" if st.session_state.chat_visible else "Open DermAI Assistant"
    
    with chat_toggle_placeholder:
        if st.button(toggle_label, key="chat_fab_toggle", type="primary", help=toggle_help):
            st.session_state.chat_visible = not st.session_state.chat_visible
            if st.session_state.chat_visible:
                st.session_state.chat_first_open = True
            st.rerun()
    
    # Render chat panel if visible
    if st.session_state.chat_visible:
        # Create a container for the chat interface
        chat_container = st.container()
        
        with chat_container:
            # Add close button at the top
            col1, col2, col3 = st.columns([1, 1, 1])
            with col3:
                if st.button("Close", key="chat_close_btn", type="secondary"):
                    st.session_state.chat_visible = False
                    st.rerun()
            
            st.markdown("---")
            
            # Check if this is the first time opening chat
            if st.session_state.get("chat_first_open", False):
                # Show opening screen
                render_chatbot_opening_screen()
            else:
                # Show full chat interface
                render_chatbot_interface()


def render_chatbot_opening_screen():
    """Render the premium chatbot opening/toggle screen."""
    trans = st.session_state.translation_manager
    
    st.markdown("""
    <style>
    .chat-opening-container {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(25px);
        border-radius: 24px;
        border: 2px solid rgba(255, 255, 255, 0.8);
        box-shadow: 0 30px 60px rgba(0, 0, 0, 0.12), 0 15px 30px rgba(2, 148, 165, 0.08);
        padding: 40px;
        margin: 16px 0;
        text-align: center;
    }
    .chat-opening-icon {
        width: 80px;
        height: 80px;
        background: linear-gradient(135deg, #0294a5, #7d7bf2);
        border-radius: 50%;
        margin: 0 auto 24px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 12px 30px rgba(2, 148, 165, 0.3);
    }
    .chat-opening-container button:focus {
        outline: 3px solid #0294a5;
        outline-offset: 2px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="chat-opening-container" role="dialog" aria-labelledby="chatbot-title" aria-describedby="chatbot-desc">', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="chat-opening-icon" aria-hidden="true">
        <span style="font-size: 36px; color: white;">AI</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"<h2 id='chatbot-title' style='text-align: center; margin-bottom: 12px;'>{trans.t('chatbot.dermai_assistant')}</h2>", unsafe_allow_html=True)
    st.markdown(f"<p id='chatbot-desc' style='text-align: center; color: #64748b; margin-bottom: 24px;'>{trans.t('chatbot.ai_dermatology_expert')}</p>", unsafe_allow_html=True)
    
    st.markdown(f"<p style='text-align: center; color: #0f172a; margin-bottom: 32px;'>{trans.t('chatbot.ask_about_skin')}</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button(trans.t('chatbot.open_chat'), key="start_chat_btn", use_container_width=True):
            st.session_state.chat_first_open = False
            st.rerun()
    with col2:
        if st.button(trans.t('chatbot.close_chat'), key="close_opening_btn", use_container_width=True):
            st.session_state.chat_visible = False
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_chatbot_interface():
    """Render the full chatbot interface with premium styling."""
    trans = st.session_state.translation_manager
    
    # Custom CSS for premium glassmorphism effect
    st.markdown("""
    <style>
    .chat-container {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(25px);
        border-radius: 24px;
        border: 2px solid rgba(255, 255, 255, 0.8);
        box-shadow: 0 30px 60px rgba(0, 0, 0, 0.12), 0 15px 30px rgba(2, 148, 165, 0.08);
        padding: 24px;
        margin: 16px 0;
    }
    .chat-header {
        background: linear-gradient(135deg, #0294a5, #7d7bf2);
        border-radius: 18px;
        padding: 18px 24px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 8px 20px rgba(2, 148, 165, 0.2);
    }
    .chat-suggestions {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 20px;
    }
    .suggestion-chip {
        background: linear-gradient(135deg, rgba(2, 148, 165, 0.08), rgba(125, 123, 242, 0.08));
        border: 1.5px solid rgba(2, 148, 165, 0.25);
        border-radius: 24px;
        padding: 10px 18px;
        font-size: 13px;
        color: #0294a5;
        cursor: pointer;
        transition: all 0.25s ease;
        font-weight: 600;
        letter-spacing: 0.02em;
    }
    .suggestion-chip:hover {
        background: linear-gradient(135deg, rgba(2, 148, 165, 0.15), rgba(125, 123, 242, 0.15));
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(2, 148, 165, 0.15);
    }
    .chat-container button:focus {
        outline: 3px solid #0294a5;
        outline-offset: 2px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Chat container
    with st.container():
        st.markdown('<div class="chat-container" role="region" aria-label="Chatbot interface">', unsafe_allow_html=True)
        
        # Header
        col1, col2, col3 = st.columns([3, 2, 1])
        with col1:
            dermai_title = trans.t('chatbot.dermai_assistant')
            dermai_expert = trans.t('chatbot.ai_dermatology_expert')
            st.markdown(f"""
            <div class="chat-header">
                <h3 style="margin:0; font-size:18px; font-weight:700;">{dermai_title}</h3>
                <p style="margin:4px 0 0 0; font-size:13px; opacity:0.95; font-weight:500;">{dermai_expert}</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown('<div style="display:flex; align-items:center; gap:8px; margin-top:18px;">', unsafe_allow_html=True)
            st.markdown('<div style="width:10px; height:10px; border-radius:50%; background:#4ade80; box-shadow:0 0 8px rgba(74,222,128,0.5);"></div>', unsafe_allow_html=True)
            always_online_text = trans.t('chatbot.always_online')
            st.markdown(f"<span style='font-size:13px;opacity:0.85; font-weight:600;'>{always_online_text}</span>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with col3:
            if st.button(trans.t('chatbot.clear_chat'), key="clear_chat_btn", help=trans.t('chatbot.clear_chat')):
                chatbot.get_chatbot().clear_conversation(st.session_state.chat_session_id)
                st.session_state.chat_history = []
                st.rerun()
            if st.button(trans.t('chatbot.close_chat'), key="close_chat_btn", help=trans.t('chatbot.close_chat')):
                st.session_state.chat_visible = False
                st.rerun()
        
        # Suggestions
        st.markdown('<div class="chat-suggestions">', unsafe_allow_html=True)
        suggestions = [
            ("reduce_acne", trans.t('chatbot.suggestions.reduce_acne')),
            ("hair_fall", trans.t('chatbot.suggestions.hair_fall')),
            ("dark_spots", trans.t('chatbot.suggestions.dark_spots')),
            ("skin_routine", trans.t('chatbot.suggestions.skin_routine')),
            ("pigmentation", trans.t('chatbot.suggestions.pigmentation')),
            ("sun_tan", trans.t('chatbot.suggestions.sun_tan'))
        ]
        suggestion_cols = st.columns(3)
        for i, (key, text) in enumerate(suggestions):
            with suggestion_cols[i % 3]:
                if st.button(text, key=f"sugg_{key}", use_container_width=True):
                    st.session_state.chat_pending_message = text
                    st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Chat messages display
        if st.session_state.chat_history:
            for msg in st.session_state.chat_history:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
                    st.caption(msg.get("timestamp", ""))
        else:
            hi_im_dermai = trans.t('chatbot.hi_im_dermai')
            ask_about_skin = trans.t('chatbot.ask_about_skin')
            st.markdown(f"""
            <div style="text-align:center; padding:40px 20px; color:#64748b;">
                <div style="font-size:24px; margin-bottom:12px; font-weight:bold; color:#0294a5;">AI Assistant</div>
                <h4 style="margin:0 0 8px 0; color:#334155;">{hi_im_dermai}</h4>
                <p style="margin:0; font-size:13px;">{ask_about_skin}</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Chat input
    input_placeholder = trans.t('chatbot.input_placeholder')
    prompt = st.chat_input(input_placeholder, key="chat_input_main")
    
    # Process pending message from suggestions
    if "chat_pending_message" in st.session_state and st.session_state.chat_pending_message:
        prompt = st.session_state.chat_pending_message
        st.session_state.chat_pending_message = None
    
    if prompt:
        # Add user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now().strftime("%H:%M")
        })
        
        # Get AI response with better error handling
        try:
            user_profile = st.session_state.user_profile if st.session_state.get("user_profile") else None
            latest_scan = None
            if st.session_state.get("active_scan_id"):
                latest_scan = db.get_scan_details(st.session_state.active_scan_id)
            
            # Initialize chatbot if not already done
            if not hasattr(chatbot, '_chatbot_instance') or chatbot._chatbot_instance is None:
                chatbot._chatbot_instance = chatbot.get_chatbot()
                st.info("Chatbot initialized")
            
            reply = chatbot._chatbot_instance.chat(
                message=prompt,
                session_id=st.session_state.chat_session_id,
                user_profile=user_profile,
                latest_scan=latest_scan
            )
            
            # Ensure reply is not empty or error message
            if not reply or not reply.strip() or "encountered an unexpected error" in reply.lower():
                import chatbot_engine
                reply = chatbot_engine.get_response(prompt, user_profile=user_profile, latest_scan=latest_scan)
            
        except Exception as e:
            # Fallback seamlessly to local chatbot engine if any unexpected exception occurs
            import chatbot_engine
            user_profile = st.session_state.user_profile if st.session_state.get("user_profile") else None
            latest_scan = None
            if st.session_state.get("active_scan_id"):
                try:
                    latest_scan = db.get_scan_details(st.session_state.active_scan_id)
                except Exception:
                    pass
            reply = chatbot_engine.get_response(prompt, user_profile=user_profile, latest_scan=latest_scan)
        
        # Add assistant response to history
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": reply,
            "timestamp": datetime.now().strftime("%H:%M")
        })
        
        st.rerun()


def main():
    # Inject CSS with current dark mode setting (called on every rerun)
    st_styles.inject_custom_css(dark_mode=st.session_state.dark_mode)
    
    if not st.session_state.logged_in:
        render_auth_page()
        return
        
    render_sidebar()
    render_navigation_bar()
    render_chatbot_panel()

    routes = {
        "Dashboard": render_dashboard, "New Scan": render_new_scan, "Analysis": render_analysis,
        "Recommendations": render_recommendations, "Routine": render_routine, "Progress": render_progress,
        "Analytics": render_analytics, "Reports": render_reports, "Profile": render_profile, "Admin": render_admin,
    }
    routes.get(st.session_state.current_tab, render_dashboard)()


if __name__ == "__main__":
    main()
