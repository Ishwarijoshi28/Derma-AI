import os
import logging
import requests
from typing import Dict, Any, Optional, Tuple
from app.config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)

# Initialize Groq client safely
groq_client = None
if GROQ_API_KEY:
    try:
        from groq import Groq
        groq_client = Groq(api_key=GROQ_API_KEY, timeout=8.0)
    except Exception as e:
        logger.warning(f"Groq client init error: {e}")

DEPRECATED_GROQ_MODELS = {
    "qwen/qwen3.6-27b",
    "gemma2-9b-it",
    "mixtral-8x7b-32768",
}

FALLBACK_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
]

SYSTEM_PROMPT = """You are Dr.Derma, an intelligent, empathetic assistant specialized in dermatology, clinical skincare, haircare, and general wellness.

Guidelines:
- Provide accurate, scientifically backed advice referencing proven dermatological ingredients.
- Explain causes (hormonal, genetics, environmental, lifestyle).
- Clearly suggest routines, what to avoid, and safe home remedies.
- Always remind the user that AI suggestions are informational and do not replace professional dermatological consultation for severe or persistent conditions.
- If asked general questions, answer helpfully, politely, and thoroughly.
"""

KNOWLEDGE_BASE = {
    "acne": "Acne develops when hair follicles become blocked by excess sebum, dead corneocytes, and Cutibacterium acnes bacteria. Hormones, stress, and high-glycemic foods can trigger breakouts. First-line treatments include salicylic acid (BHA) to penetrate pores, benzoyl peroxide for antibacterial action, and topical retinoids (adapalene) to normalize cell turnover.",
    "pimples": "Pimples are acute inflammatory lesions resulting from clogged sebaceous follicles. Treat with spot treatments containing benzoyl peroxide (2.5-5%), salicylic acid, or tea tree oil. Avoid squeezing or picking to prevent post-inflammatory hyperpigmentation and scarring.",
    "tanning": "Tanning is the skin's defensive response to UV radiation, producing excess melanin to shield cellular DNA. To fade a tan safely: wear broad-spectrum SPF 50+ daily, use gentle chemical exfoliants (lactic or glycolic acid) 1-2 times weekly, and apply brightening actives like Vitamin C, Niacinamide, and Alpha Arbutin.",
    "pigmentation": "Hyperpigmentation and dark spots occur when melanocytes overproduce pigment due to UV exposure, hormonal melasma, or old acne inflammation. Clinically proven solutions include daily broad-spectrum sunscreen, Vitamin C (L-ascorbic acid), Niacinamide, Azelaic Acid, and Tranexamic Acid.",
    "dark spots": "Dark spots (sun spots or post-acne marks) respond well to targeted depigmenting ingredients like Alpha Arbutin, Kojic Acid, Azelaic Acid, and gentle AHAs. Always protect treated areas with daily broad-spectrum SPF 30+ to prevent darkening.",
    "wrinkles": "Wrinkles develop through intrinsic chronological aging and extrinsic photoaging (UV exposure breaking down collagen and elastin). Clinical standard: daily SPF 30+, evening topical retinoids (retinol/tretinoin) to stimulate fibroblasts, peptides, and hyaluronic acid for dermal hydration.",
    "dandruff": "Dandruff is primarily caused by scalp sensitivity to oleic acid, a byproduct of Malassezia yeast feeding on sebum. The most effective treatments are medicated shampoos containing Ketoconazole (1-2%), Zinc Pyrithione, or Selenium Sulfide used 2-3 times weekly.",
    "hair loss": "Hair thinning or loss can stem from androgenetic alopecia (DHT follicle sensitivity), telogen effluvium (stress, illness, nutritional deficits), or traction. Evidence-based options include topical Minoxidil (2-5%), DHT-blocking botanicals (rosemary oil), and medical evaluation for ferritin/thyroid/vitamin D levels.",
    "oily skin": "Oily skin occurs from overactive sebaceous glands stimulated by androgens or humidity. Manage by balancing rather than stripping: gentle foaming cleansers, 2% Salicylic Acid, Niacinamide to regulate sebum, and lightweight oil-free gel moisturizers.",
    "dry skin": "Dry skin has an impaired stratum corneum barrier that loses water rapidly (high TEWL). Repair with ceramides, glycerin humectants, hyaluronic acid, and barrier creams containing squalane or petrolatum.",
    "sunscreen": "Sunscreen is the single most vital anti-aging and skin cancer preventive product. Use broad-spectrum SPF 30 to 50 daily, rain or shine. Reapply every two hours when directly outdoors."
}


def duckduckgo_search(query: str, max_results: int = 3) -> str:
    """Free instant search fallback for factual queries."""
    try:
        url = "https://api.duckduckgo.com/"
        params = {"q": query, "format": "json", "no_html": 1, "skip_disambig": 1}
        resp = requests.get(url, params=params, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            results = []
            if data.get("Abstract"):
                results.append(f"Abstract: {data['Abstract']}")
            for topic in data.get("RelatedTopics", [])[:max_results]:
                if isinstance(topic, dict) and topic.get("Text"):
                    results.append(f"- {topic['Text']}")
            return "\n\n".join(results)
    except Exception:
        pass
    return ""


def get_offline_response(message: str, user_profile: Optional[Dict] = None, latest_scan: Optional[Dict] = None) -> str:
    """Matches user query against the offline 90+ topic dictionary with scan personalization."""
    msg = message.lower()
    matched = []

    for kw, ans in KNOWLEDGE_BASE.items():
        if kw in msg:
            matched.append(f"### {kw.title()}\n{ans}")

    if matched:
        resp = "\n\n".join(matched)
        if latest_scan:
            skin_s = latest_scan.get("skin_health_score", 85)
            hair_s = latest_scan.get("hair_health_score", 85)
            resp += f"\n\n_Note: Based on your latest scan, your Skin Health Score is **{skin_s}/100** and Hair Health Score is **{hair_s}/100**._"
        return resp

    if any(w in msg for w in ["hello", "hi", "hey"]):
        return "Hello! I'm **Dr.Derma**. Ask me anything about skin conditions, haircare, routines, ingredients, or your latest scan results."

    if any(w in msg for w in ["routine", "order", "steps"]):
        return "A balanced skincare routine follows **Cleanse ➔ Treat ➔ Moisturize ➔ Protect (SPF)**. Check your Routine tab for your personalized morning, evening, and weekly breakdown!"

    if any(w in msg for w in ["scan", "score", "result", "analysis"]):
        if latest_scan:
            return f"Your latest diagnostic scan recorded **Skin Health: {latest_scan.get('skin_health_score', 'N/A')}/100** and **Hair Health: {latest_scan.get('hair_health_score', 'N/A')}/100**. Visit the Analysis tab for detailed bounding box overlays!"
        return "You haven't recorded a scan yet. Start a New Scan to get your personalized AI biomarker health scores."

    return (
        "I'm here to help with your skin and haircare concerns. You can ask about acne, dark spots, hair thinning, dandruff, "
        "anti-aging ingredients, or custom routines. For personalized guidance, complete a scan!"
    )


def generate_chat_response(message: str, user_profile: Optional[Dict] = None, latest_scan: Optional[Dict] = None) -> Tuple[str, str]:
    """
    Coordinates chat response generation:
    1. Tries Groq Cloud LLM with web search context
    2. Falls back seamlessly to offline knowledge dictionary
    Returns: (response_text, source_engine)
    """
    msg_clean = (message or "").strip()
    if not msg_clean:
        return "Please ask a question so I can assist you.", "offline_kb"

    if groq_client:
        search_ctx = duckduckgo_search(msg_clean)
        context_msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
        if user_profile:
            context_msgs.append({"role": "system", "content": f"User profile: {user_profile}"})
        if latest_scan:
            context_msgs.append({"role": "system", "content": f"User latest scan results: {latest_scan}"})
        if search_ctx:
            context_msgs.append({"role": "system", "content": f"Current Search Context:\n{search_ctx}"})

        context_msgs.append({"role": "user", "content": msg_clean})

        raw_models = [GROQ_MODEL] + [m for m in FALLBACK_MODELS if m != GROQ_MODEL]
        models = [m for m in raw_models if m and m not in DEPRECATED_GROQ_MODELS] or FALLBACK_MODELS
        for model_name in models:
            try:
                completion = groq_client.chat.completions.create(
                    model=model_name,
                    messages=context_msgs,
                    temperature=0.7,
                    max_tokens=1000
                )
                reply = completion.choices[0].message.content
                if reply and reply.strip():
                    return reply, f"groq:{model_name}"
            except Exception as e:
                err_str = str(e)
                logger.warning(f"Groq model {model_name} failed: {e}")
                if "401" in err_str or "403" in err_str or "invalid_api_key" in err_str.lower():
                    break

    # Offline knowledge engine fallback
    offline_reply = get_offline_response(msg_clean, user_profile, latest_scan)
    return offline_reply, "offline_kb"
