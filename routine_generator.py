"""Personalized skincare and haircare routine generator."""

SKIN_PRODUCTS = {
    "cleanser": [
        {"name": "CeraVe Hydrating Cleanser", "price": "$14.99", "rating": 4.8, "benefit": "Gentle barrier-safe cleansing"},
        {"name": "La Roche-Posay Effaclar Gel", "price": "$19.99", "rating": 4.7, "benefit": "Oil-control for acne-prone skin"},
    ],
    "serum": [
        {"name": "The Ordinary Niacinamide 10%", "price": "$6.50", "rating": 4.6, "benefit": "Pore refinement & oil balance"},
        {"name": "SkinCeuticals C E Ferulic", "price": "$182.00", "rating": 4.9, "benefit": "Antioxidant brightening defense"},
    ],
    "moisturizer": [
        {"name": "Neutrogena Hydro Boost", "price": "$18.49", "rating": 4.5, "benefit": "Hyaluronic hydration boost"},
        {"name": "Cetaphil Daily Moisturizer", "price": "$16.99", "rating": 4.6, "benefit": "Sensitive-skin daily moisture"},
    ],
    "sunscreen": [
        {"name": "EltaMD UV Clear SPF 46", "price": "$39.00", "rating": 4.8, "benefit": "Dermatologist-favorite UV shield"},
        {"name": "La Roche-Posay Anthelios SPF 50", "price": "$34.99", "rating": 4.7, "benefit": "Broad-spectrum UVA/UVB protection"},
    ],
    "treatment": [
        {"name": "Paula's Choice 2% BHA", "price": "$34.00", "rating": 4.7, "benefit": "Salicylic acid pore clearing"},
        {"name": "Differin Adapalene Gel 0.1%", "price": "$14.99", "rating": 4.6, "benefit": "Retinoid acne treatment"},
    ],
    "exfoliant": [
        {"name": "The Ordinary AHA 30% + BHA 2%", "price": "$8.70", "rating": 4.5, "benefit": "Weekly resurfacing peel"},
    ],
    "hair": [
        {"name": "Nizoral Anti-Dandruff Shampoo", "price": "$15.88", "rating": 4.6, "benefit": "Ketoconazole scalp care"},
        {"name": "Rogaine Minoxidil 5%", "price": "$47.99", "rating": 4.4, "benefit": "Clinically proven hair regrowth"},
    ],
}


def _pick(problem_keys, skin_type, default_idx=0):
    if "Oily" in skin_type or any(k in problem_keys for k in ["Acne", "Blackheads", "Oily"]):
        return 1 if len(SKIN_PRODUCTS.get(problem_keys, [])) > 1 else default_idx
    return default_idx


def generate_routine(skin_metrics, hair_metrics, age, skin_type, hair_type):
    """Build morning, night, and weekly routines from analysis results."""
    top_skin = sorted(skin_metrics.items(), key=lambda x: x[1], reverse=True)[:3]
    top_problems = [p for p, c in top_skin if c > 0.25]

    has_acne = any(p in top_problems for p in ["Acne", "Pimples", "Blackheads"])
    has_pigment = any(p in top_problems for p in ["Pigmentation", "Dark Spots", "Tanning"])
    has_aging = age >= 28 or skin_metrics.get("Wrinkles", 0) > 0.35
    has_hair_issue = any(
        hair_metrics.get(k, {}).get("confidence", 0) > 0.35
        for k in ["Dandruff", "Hair Thinning", "Hair Loss Indicators", "Oily Scalp"]
    )

    cleanser_idx = _pick("cleanser", skin_type)
    serum_idx = 1 if has_pigment else 0
    treatment_idx = 1 if has_acne else 0

    morning = [
        {"step": 1, "time": "7:00 AM", "category": "Face Wash", "product": SKIN_PRODUCTS["cleanser"][cleanser_idx], "instruction": "Gently massage for 60 seconds, rinse with lukewarm water."},
        {"step": 2, "time": "7:02 AM", "category": "Serum", "product": SKIN_PRODUCTS["serum"][serum_idx], "instruction": "Apply 3-4 drops to damp skin, pat until absorbed."},
        {"step": 3, "time": "7:04 AM", "category": "Moisturizer", "product": SKIN_PRODUCTS["moisturizer"][0], "instruction": "Lock in hydration with a pea-sized amount."},
        {"step": 4, "time": "7:06 AM", "category": "Sunscreen", "product": SKIN_PRODUCTS["sunscreen"][0], "instruction": "Apply SPF 50 generously — reapply every 2 hours outdoors."},
    ]

    night = [
        {"step": 1, "time": "9:00 PM", "category": "Cleanser", "product": SKIN_PRODUCTS["cleanser"][cleanser_idx], "instruction": "Double cleanse if wearing makeup or sunscreen."},
        {"step": 2, "time": "9:03 PM", "category": "Treatment", "product": SKIN_PRODUCTS["treatment"][treatment_idx], "instruction": "Apply thin layer to affected zones; avoid eye area."},
        {"step": 3, "time": "9:06 PM", "category": "Moisturizer", "product": SKIN_PRODUCTS["moisturizer"][1 if skin_type == "Dry" else 0], "instruction": "Seal treatment with barrier-repair moisturizer."},
    ]
    if has_aging:
        night.insert(2, {
            "step": 3, "time": "9:05 PM", "category": "Retinol",
            "product": {"name": "CeraVe Resurfacing Retinol", "price": "$19.99", "rating": 4.6, "benefit": "Collagen support & fine line reduction"},
            "instruction": "Use 2-3x weekly initially; increase as tolerated.",
        })

    weekly = [
        {"step": 1, "day": "Sunday", "category": "Exfoliation", "product": SKIN_PRODUCTS["exfoliant"][0], "instruction": "Apply for 10 minutes max; follow with moisturizer."},
    ]
    if has_hair_issue:
        weekly.append({
            "step": 2, "day": "Wednesday", "category": "Hair Care",
            "product": SKIN_PRODUCTS["hair"][0 if hair_metrics.get("Dandruff", {}).get("confidence", 0) > 0.35 else 1],
            "instruction": "Massage into scalp, leave 3-5 minutes before rinsing.",
        })

    return {"morning": morning, "night": night, "weekly": weekly, "focus_areas": top_problems or ["General Maintenance"]}
