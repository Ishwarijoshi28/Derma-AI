"""Reusable HTML/UI components for DermaVision AI."""

import streamlit as st
import textwrap
import streamlit.components.v1 as components
from translations import get_translation_manager


def render_innovation_section():
    trans = get_translation_manager()
    features = [
        ("01", trans.t('ui.innovation.ai_multi_angle_detection'), trans.t('ui.innovation.eight_guided_capture')),
        ("02", trans.t('ui.innovation.skin_condition_insights'), trans.t('ui.innovation.checks_acne')),
        ("03", trans.t('ui.innovation.hair_health_analysis'), trans.t('ui.innovation.reviews_scalp')),
        ("04", trans.t('ui.innovation.personalized_care'), trans.t('ui.innovation.ingredients_remedies')),
        ("05", trans.t('ui.innovation.progress_tracking'), trans.t('ui.innovation.compare_images')),
        ("06", trans.t('ui.innovation.dermatology_guidance'), trans.t('ui.innovation.clear_causes')),
        ("07", trans.t('ui.innovation.health_id_system'), trans.t('ui.innovation.patient_style_ids')),
        ("08", trans.t('ui.innovation.trend_analytics'), trans.t('ui.innovation.colorful_charts')),
    ]
    cards = ""
    for icon, title, desc in features:
        cards += f"""<div class="innovation-card animate-fade-in">
<div class="innovation-icon">{icon}</div>
<h4 style="font-size:clamp(0.9rem, 1.4vw, 1rem) !important;margin-bottom:clamp(4px, 0.6vw, 6px) !important;word-break:break-word;">{title}</h4>
<p style="font-size:clamp(0.8rem, 1.2vw, 0.9rem);line-height:1.5;margin:0;">{desc}</p>
</div>
"""
    return f"""<div class="innovation-grid">
<div class="innovation-header">
<span class="badge badge-success">{trans.t('ui.project_innovation')}</span>
<h2 style="font-size:clamp(1.4rem, 2.5vw, 1.8rem) !important;">{trans.t('ui.dermavision_showcase')}</h2>
<p style="font-size:clamp(0.9rem, 1.4vw, 1rem);line-height:1.6;">{trans.t('ui.dermavision_description')}</p>
</div>
{cards}
</div>""".strip()


def render_loading_analysis():
    trans = get_translation_manager()
    return textwrap.dedent(f"""
    <div class="ai-loading-screen">
        <div class="ai-spinner"></div>
        <h3>{trans.t('ui.ai_processing_scan')}</h3>
        <p>{trans.t('ui.ai_processing_description')}</p>
        <div class="loading-bar"><div class="loading-bar-fill"></div></div>
    </div>""").strip()


def get_product_emoji(product_name, category=""):
    name_lower = (product_name or "").lower()
    cat_lower = (category or "").lower()
    
    if any(w in name_lower for w in ["cleanser", "wash", "soap", "foaming", "gel cleanser"]):
        return "🧼"
    elif any(w in name_lower for w in ["serum", "solution", "drops", "niacinamide", "salicylic", "acid", "liquid", "arbutin", "ferulic", "azelaic"]):
        return "🧪"
    elif any(w in name_lower for w in ["sunscreen", "spf", "sun", "uv", "shield", "broad-spectrum", "sheer"]):
        return "☀️"
    elif any(w in name_lower for w in ["moisturizer", "cream", "lotion", "balm", "indigo", "hydration", "pm facial"]):
        return "🧴"
    elif any(w in name_lower for w in ["mask", "mud", "clay", "volcanic", "supermud"]):
        return "🌋"
    elif any(w in name_lower for w in ["shampoo", "scalp wash", "ketoconazole"]):
        return "🫧"
    elif any(w in name_lower for w in ["oil", "tonic", "elixir", "rosemary", "scalp oil"]):
        return "🌿"
    elif any(w in name_lower for w in ["spot", "treatment", "eradikate", "persa-gel", "benzoyl", "blemish", "booster"]):
        return "🩹"
    elif any(w in name_lower for w in ["supplement", "biotin", "vitamin", "capsule", "pill"]):
        return "💊"
    elif "hair" in cat_lower or "hair" in name_lower or "scalp" in cat_lower:
        return "💇"
    elif "skin" in cat_lower or "skin" in name_lower:
        return "✨"
    return "🩺"


def render_product_card(product, category=""):
    trans = get_translation_manager()
    name = product.get('name', trans.t('ui.product'))
    emoji = product.get('emoji') or get_product_emoji(name, category)
    image_url = product.get('image', '')
    
    # If a real valid external image URL is provided (not ui-avatars or fallback), display img tag with fallback to emoji badge
    has_real_image = image_url and not ("ui-avatars.com" in image_url or "placeholder" in image_url or "data:image/svg+xml" in image_url)
    
    if has_real_image:
        badge_html = f'<div class="product-img-container"><img src="{image_url}" alt="{name}" class="product-image" onerror="this.style.display=\'none\'; this.nextElementSibling.style.display=\'flex\';" loading="lazy"><div style="display:none; width:100%; height:100%; align-items:center; justify-content:center; font-size:1.65rem;">{emoji}</div></div>'
    else:
        badge_html = f'<div class="product-img-container"><span style="font-size:1.65rem; filter:drop-shadow(0 2px 5px rgba(2,148,165,0.25));">{emoji}</span></div>'
        
    price = product.get('price', 'N/A')
    rating = product.get('rating', 4.5)
    benefit = product.get('benefit', '')

    parts = [
        f'<div class="product-card animate-fade-in" role="article" aria-label="{name} - {category}">',
        f'{badge_html}',
        '<div class="product-info" style="flex:1;min-width:0;">',
        f'<span class="product-category" aria-label="Category: {category}">{category}</span>',
        f'<h4 style="margin:clamp(2px, 0.3vw, 4px) 0 !important;font-size:clamp(0.9rem, 1.5vw, 1rem) !important;word-break:break-word;">{name}</h4>',
        '<div class="product-meta">',
        f'<span class="product-price" aria-label="Price: {price}">{price}</span>',
        f'<span class="product-rating" aria-label="Rating: {rating} out of 5">★ {rating}</span>',
        '</div>',
        f'<p class="product-benefit" style="margin:0 !important;font-size:clamp(0.75rem, 1.2vw, 0.86rem);line-height:1.4;">{benefit}</p>',
        '</div>',
        '</div>'
    ]
    return "\n".join(line.strip() for line in parts)


def render_comparison_slider(before_b64, after_b64):
    """Interactive before/after image slider using an HTML component."""
    trans = get_translation_manager()
    html = textwrap.dedent(f"""
    <!DOCTYPE html>
    <html><head><style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    body {{ background: transparent; }}
    .compare-wrap {{ position:relative; width:100%; max-width:640px; margin:0 auto; border-radius:16px; overflow:hidden; box-shadow:0 12px 34px rgba(15,23,42,0.16); }}
    .compare-wrap img {{ display:block; width:100%; height:auto; }}
    .after-layer {{ position:absolute; top:0; left:0; width:50%; height:100%; overflow:hidden; }}
    .after-layer img {{ width:200%; max-width:none; height:100%; object-fit:cover; object-position:left; }}
    .slider-handle {{ position:absolute; top:0; bottom:0; left:50%; width:4px; background:#2d7a6e; cursor:ew-resize; z-index:10; }}
    .slider-handle::after {{ content:''; position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); width:38px; height:38px; background:linear-gradient(135deg,#2d7a6e,#7b85a3); border-radius:50%; border:3px solid white; box-shadow:0 4px 14px rgba(0,0,0,0.24); }}
    input[type=range] {{ position:absolute; inset:0; width:100%; height:100%; opacity:0; cursor:ew-resize; z-index:20; }}
    .labels {{ display:flex; justify-content:space-between; max-width:640px; margin:0 auto; padding:10px 4px; font-family:Outfit, sans-serif; font-size:0.82rem; color:#64748b; font-weight:700; }}
    </style></head><body>
    <div class="compare-wrap" id="wrap">
        <img src="{before_b64}" alt="Before">
        <div class="after-layer" id="after"><img src="{after_b64}" alt="After"></div>
        <div class="slider-handle" id="handle"></div>
        <input type="range" min="0" max="100" value="50" id="slider" aria-label="Before after comparison slider">
    </div>
    <div class="labels"><span>{trans.t('ui.before')}</span><span>{trans.t('ui.after')}</span></div>
    <script>
    const s=document.getElementById('slider'), a=document.getElementById('after'), h=document.getElementById('handle');
    s.oninput=()=>{{ a.style.width=s.value+'%'; h.style.left=s.value+'%'; }};
    </script></body></html>""").strip()
    components.html(html, height=420)


def render_stat_card(title, value, subtitle, color="#2d7a6e", icon="Metric"):
    trans = get_translation_manager()
    bg_color = "rgba(45,122,110,0.08)" if color == "#2d7a6e" else "rgba(123,133,163,0.08)" if color == "#7b85a3" else "rgba(59,154,124,0.08)" if color == "#3b9a7c" else "rgba(2,148,165,0.08)"
    icon_text = icon if icon != 'Metric' else trans.t('ui.metric')
    parts = [
        f'<div class="stat-card animate-fade-in" style="border-left:4px solid {color};">',
        '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:clamp(8px, 1.5vw, 12px);">',
        '<div style="min-width:0;flex:1;">',
        f'<div style="font-size:clamp(0.65rem, 1.2vw, 0.74rem);text-transform:uppercase;color:#64748b;font-weight:800;letter-spacing:0.02em;margin-bottom:clamp(4px, 0.5vw, 6px);">{title}</div>',
        f'<div style="font-size:clamp(1.4rem, 2.5vw, 1.8rem);font-weight:800;color:#0f172a;margin:clamp(4px, 0.5vw, 6px) 0;line-height:1.1;word-break:break-word;">{value}</div>',
        f'<div style="font-size:clamp(0.75rem, 1.2vw, 0.86rem);color:#64748b;line-height:1.4;">{subtitle}</div>',
        '</div>',
        f'<span style="font-size:clamp(0.7rem, 1.2vw, 0.78rem);font-weight:800;color:{color};background:{bg_color};border-radius:999px;padding:clamp(5px, 0.8vw, 7px) clamp(7px, 1.2vw, 10px);white-space:nowrap;flex-shrink:0;">{icon_text}</span>',
        '</div>',
        '</div>'
    ]
    return "\n".join(line.strip() for line in parts)


def render_timeline_step(step_data, phase_color="#2d7a6e"):
    product = step_data.get("product", {})
    category = step_data.get('category', '')
    time_str = step_data.get('time', step_data.get('day', ''))
    p_name = product.get('name', 'Product')
    instruction = step_data.get('instruction', '')
    parts = [
        '<div class="timeline-step animate-fade-in">',
        f'<div class="timeline-dot" style="background:{phase_color};"></div>',
        '<div class="timeline-content">',
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:clamp(8px, 1.2vw, 12px);flex-wrap:wrap;">',
        f'<strong style="color:{phase_color};font-size:clamp(0.85rem, 1.2vw, 0.95rem);">{category}</strong>',
        f'<span style="font-size:clamp(0.75rem, 1.1vw, 0.85rem);color:#64748b;">{time_str}</span>',
        '</div>',
        f'<h4 style="margin:clamp(3px, 0.5vw, 5px) 0;font-size:clamp(0.95rem, 1.4vw, 1.1rem);word-break:break-word;">{p_name}</h4>',
        f'<p style="font-size:clamp(0.8rem, 1.2vw, 0.9rem);color:#64748b;margin:0;line-height:1.5;">{instruction}</p>',
        '</div>',
        '</div>'
    ]
    return "\n".join(line.strip() for line in parts)


def inject_floating_chat_button():
    """Inject floating chat toggle button in bottom left corner."""
    css_data = """
    <style>
    .chat-toggle-button {
        position: fixed;
        bottom: 24px;
        left: 24px;
        z-index: 999;
        background: linear-gradient(135deg, #0294a5, #7d7bf2);
        color: white;
        padding: 14px 20px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.9rem;
        box-shadow: 0 14px 32px rgba(2,148,165,0.3);
        cursor: pointer;
        border: none;
        display: flex;
        align-items: center;
        gap: 8px;
        transition: all 0.3s ease;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    .chat-toggle-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 18px 40px rgba(2,148,165,0.4);
    }
    .chat-toggle-button:active {
        transform: translateY(0);
    }
    .chat-toggle-icon {
        font-size: 1.2rem;
    }
    </style>
    """
    clean_css = "".join(line.strip() for line in css_data.splitlines() if line.strip())
    st.markdown(clean_css, unsafe_allow_html=True)
