from typing import Dict, List, Any
from app.services.currency_service import convert_price_dual_currency


def attach_dual_currency(product: Dict[str, Any]) -> Dict[str, Any]:
    """Preserves original product pricing and enriches with live INR/USD exchange conversion."""
    return convert_price_dual_currency(product)


def enrich_recommendation_products(products_obj: Any) -> Any:
    """Applies dynamic live-rate dual-currency conversion to all product recommendation records."""
    if isinstance(products_obj, list):
        return [
            convert_price_dual_currency(item) if isinstance(item, dict) else item
            for item in products_obj
        ]
    if not isinstance(products_obj, dict):
        return products_obj
    enriched = {}
    for tier, items in products_obj.items():
        if isinstance(items, list):
            enriched[tier] = [
                convert_price_dual_currency(item) if isinstance(item, dict) else item
                for item in items
            ]
        elif isinstance(items, dict):
            enriched[tier] = convert_price_dual_currency(items)
        else:
            enriched[tier] = items
    return enriched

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


def get_personalized_recommendation(problem_name: str, category: str, severity: str, age: int, skin_type: str, hair_type: str) -> Dict[str, Any]:
    """Generates causes, avoidance list, home remedies, ingredients, and tiered products."""
    rec = {
        "category": category,
        "problem": problem_name,
        "causes": [],
        "to_avoid": [],
        "home_remedies": [],
        "ingredients": [],
        "products": {"premium": [], "affordable": []}
    }

    if category == "skin":
        if problem_name in ["Acne", "Pimples"]:
            rec["causes"] = ["Excess sebum production", "Follicular hyperkeratinization", "C. acnes bacteria", "Hormonal fluctuations"]
            rec["to_avoid"] = ["Popping or picking at blemishes", "Comedogenic heavy oils", "Abrasive physical scrubs"]
            rec["home_remedies"] = ["Diluted tea tree spot treatment", "Green tea soothing rinse", "Pure aloe vera gel"]
            if skin_type == "Dry":
                rec["ingredients"] = ["Salicylic Acid (0.5-1% low strength)", "Niacinamide (soothing)", "Ceramides (repair barrier)"]
                rec["products"] = {
                    "premium": [
                        {"name": "CeraVe Hydrating Salicylic Acid Cleanser", "price": "$14 - $18", "rating": 4.8, "benefit": "Gentle barrier-safe acne clearing"},
                        {"name": "La Roche-Posay Toleriane Double Repair Treatment", "price": "$20 - $26", "rating": 4.7, "benefit": "Hydrating ceramide-rich acne gel"},
                        {"name": "EltaMD UV Clear Broad-Spectrum SPF 46", "price": "$38 - $45", "rating": 4.9, "benefit": "Non-comedogenic UV defense"}
                    ],
                    "affordable": [
                        {"name": "Neutrogena Acne Proofing Gel Cleanser", "price": "$8 - $12", "rating": 4.5, "benefit": "Salicylic acid cleanser"},
                        {"name": "The Ordinary Niacinamide 10% + Zinc 1%", "price": "$6 - $9", "rating": 4.6, "benefit": "Soothes skin barrier"},
                        {"name": "Cetaphil Daily Hydrating Sunscreen SPF 30", "price": "$10 - $14", "rating": 4.4, "benefit": "Lightweight UV shield"}
                    ]
                }
            else:
                rec["ingredients"] = ["Salicylic Acid (2%)", "Benzoyl Peroxide", "Adapalene / Retinol"]
                rec["products"] = {
                    "premium": [
                        {"name": "La Roche-Posay Effaclar Medicated Gel Cleanser", "price": "$22 - $28", "rating": 4.8, "benefit": "Clinically proven salicylic wash"},
                        {"name": "Paula's Choice Clear Oil-Free Niacinamide Moisturizer", "price": "$26 - $32", "rating": 4.6, "benefit": "Lightweight clarifying moisture"},
                        {"name": "Kate Somerville EradiKate Blemish Spot Gel", "price": "$28 - $34", "rating": 4.7, "benefit": "High strength blemish treatment"}
                    ],
                    "affordable": [
                        {"name": "Neutrogena Oil-Free Acne Wash", "price": "$7 - $10", "rating": 4.5, "benefit": "Salicylic foaming cleanser"},
                        {"name": "The Inkey List Niacinamide Moisturizer", "price": "$9 - $13", "rating": 4.5, "benefit": "Controls excess shine"},
                        {"name": "Clean & Clear Persa-Gel 10 Benzoyl Peroxide", "price": "$6 - $9", "rating": 4.4, "benefit": "Maximum strength spot treatment"}
                    ]
                }
        elif problem_name in ["Blackheads", "Whiteheads"]:
            rec["causes"] = ["Oxidized sebum in open pores", "Trapped keratin and dead cells", "Sluggish cellular turnover"]
            rec["to_avoid"] = ["Harsh pore strips that tear capillaries", "Sleeping with makeup on", "Heavy petrolatum balms on T-zone"]
            rec["home_remedies"] = ["Kaolin/bentonite clay mask 1-2x weekly", "Warm steam towel before cleansing"]
            rec["ingredients"] = ["Salicylic Acid (BHA)", "Glycolic Acid (AHA)", "Kaolin Clay"]
            rec["products"] = {
                "premium": [
                    {"name": "Paula's Choice 2% BHA Liquid Exfoliant", "price": "$32 - $38", "rating": 4.8, "benefit": "Gold-standard BHA pore clearing"},
                    {"name": "Glamglow Supermud Clearing Treatment", "price": "$55 - $68", "rating": 4.7, "benefit": "Premium clarifying mud mask"}
                ],
                "affordable": [
                    {"name": "The Ordinary Salicylic Acid 2% Solution", "price": "$6 - $9", "rating": 4.5, "benefit": "Targeted pore exfoliant"},
                    {"name": "Innisfree Super Volcanic Pore Clay Mask", "price": "$13 - $17", "rating": 4.6, "benefit": "Deep cleaning volcanic clay"}
                ]
            }
        elif problem_name in ["Pigmentation", "Dark Spots", "Tanning"]:
            rec["causes"] = ["UV sun-induced melanogenesis", "Post-inflammatory hyperpigmentation (PIH)", "Hormonal melasma triggers"]
            rec["to_avoid"] = ["Stepping outside without broad-spectrum SPF", "Picking at blemishes", "Direct midday sun"]
            rec["home_remedies"] = ["Licorice root extract serum", "Cold milk compress for post-sun tanning"]
            rec["ingredients"] = ["Vitamin C (L-Ascorbic Acid)", "Alpha Arbutin", "Tranexamic Acid", "Azelaic Acid"]
            rec["products"] = {
                "premium": [
                    {"name": "SkinCeuticals C E Ferulic", "price": "$175 - $190", "rating": 4.9, "benefit": "Clinical gold-standard antioxidant serum"},
                    {"name": "Murad Rapid Dark Spot Correcting Serum", "price": "$78 - $88", "rating": 4.7, "benefit": "Rapid depigmenting clinical serum"},
                    {"name": "Supergoop! Unseen Sunscreen SPF 40", "price": "$36 - $42", "rating": 4.8, "benefit": "Invisible weightless UV shield"}
                ],
                "affordable": [
                    {"name": "The Ordinary Vitamin C Suspension 23%", "price": "$7 - $10", "rating": 4.4, "benefit": "Budget brightening antioxidant"},
                    {"name": "Minimalist Alpha Arbutin 2% + HA", "price": "$9 - $13", "rating": 4.5, "benefit": "Effective dark spot fading serum"},
                    {"name": "Neutrogena Ultra Sheer Dry-Touch SPF 50", "price": "$8 - $12", "rating": 4.5, "benefit": "High protection broad-spectrum sunblock"}
                ]
            }
        elif problem_name in ["Wrinkles", "Open Pores"]:
            rec["causes"] = ["Collagen & elastin degradation", "Cumulative UV photoaging", "Dehydration & intrinsic senescence"]
            rec["to_avoid"] = ["Skipping daily broad-spectrum sunscreen", "Excessive refined sugars (glycation)", "Smoking"]
            rec["home_remedies"] = ["Gentle upward lymphatic facial massage", "Ensuring 2+ liters of daily hydration"]
            if age < 30:
                rec["ingredients"] = ["Hyaluronic Acid", "Vitamin C", "Peptides", "Bakuchiol"]
                rec["products"] = {
                    "premium": [
                        {"name": "Sunday Riley C.E.O. Glow Vitamin C Oil", "price": "$38 - $44", "rating": 4.7, "benefit": "Antioxidant facial glow"},
                        {"name": "Youth To The People Superfood Moisture Cream", "price": "$44 - $52", "rating": 4.8, "benefit": "Nutrient-rich barrier cream"}
                    ],
                    "affordable": [
                        {"name": "The Ordinary Hyaluronic Acid 2% + B5", "price": "$7 - $10", "rating": 4.5, "benefit": "Multi-depth hydration support"},
                        {"name": "The Inkey List Bakuchiol Moisturizer", "price": "$11 - $14", "rating": 4.4, "benefit": "Gentle plant-derived retinol alternative"}
                    ]
                }
            else:
                rec["ingredients"] = ["Retinol / Encapsulated Retinoid", "Copper Peptides", "Ceramide NP"]
                rec["products"] = {
                    "premium": [
                        {"name": "Drunk Elephant A-Passioni Retinol Cream", "price": "$74 - $82", "rating": 4.8, "benefit": "Potent 1.0% vegan retinol formula"},
                        {"name": "Estée Lauder Advanced Night Repair Synchronized Multi-Recovery", "price": "$80 - $95", "rating": 4.9, "benefit": "Overnight repair complex"}
                    ],
                    "affordable": [
                        {"name": "CeraVe Resurfacing Retinol Serum", "price": "$16 - $20", "rating": 4.6, "benefit": "Encapsulated gentle retinol"},
                        {"name": "The Ordinary Granactive Retinoid 2% Emulsion", "price": "$10 - $14", "rating": 4.5, "benefit": "Next-generation retinoid without irritation"}
                    ]
                }
        else:  # Redness / Uneven Skin Tone
            rec["causes"] = ["Compromised skin lipid barrier", "Vascular hyper-reactivity", "Harsh cleansers or allergens"]
            rec["to_avoid"] = ["Hot water washing", "High-percentage alcohol toners", "Synthetic fragrances"]
            rec["home_remedies"] = ["Chilled cucumber face compress", "Colloidal oatmeal soak/mask"]
            rec["ingredients"] = ["Centella Asiatica (Cica)", "Panthenol (Vitamin B5)", "Azelaic Acid 10%"]
            rec["products"] = {
                "premium": [
                    {"name": "Dr. Jart+ Cicapair Tiger Grass Calming Gel", "price": "$45 - $54", "rating": 4.8, "benefit": "Instantly soothes irritation & calms redness"},
                    {"name": "SkinCeuticals Phyto Corrective Gel", "price": "$65 - $75", "rating": 4.8, "benefit": "Botanical calming complex"}
                ],
                "affordable": [
                    {"name": "The Ordinary Azelaic Acid Suspension 10%", "price": "$10 - $13", "rating": 4.5, "benefit": "Calms redness and evens tone"},
                    {"name": "COSRX Centella Aqua Soothing Ampoule", "price": "$16 - $20", "rating": 4.6, "benefit": "Deep calming hydration"}
                ]
            }

    else:  # Hair category
        if problem_name in ["Dandruff", "Oily Scalp"]:
            rec["causes"] = ["Malassezia globosa yeast overgrowth", "Excessive scalp sebum oxidation", "Irregular hair washing"]
            rec["to_avoid"] = ["Heavy pomades or coconut oil on inflamed scalp", "Very hot water showers", "Scratching scalp flakes"]
            rec["home_remedies"] = ["Diluted apple cider vinegar scalp rinse", "Tea tree oil drops mixed into gentle shampoo"]
            rec["ingredients"] = ["Ketoconazole (2%)", "Zinc Pyrithione", "Selenium Sulfide", "Salicylic Acid Scalp Scrub"]
            rec["products"] = {
                "premium": [
                    {"name": "Oribe Serene Scalp Anti-Dandruff Shampoo", "price": "$52 - $60", "rating": 4.8, "benefit": "Salicylic acid luxurious scalp treatment"},
                    {"name": "Briogeo Scalp Revival Charcoal + Tea Tree Exfoliator", "price": "$42 - $48", "rating": 4.7, "benefit": "Detoxifying micro-exfoliating scalp scrub"}
                ],
                "affordable": [
                    {"name": "Nizoral Anti-Dandruff Ketoconazole Shampoo", "price": "$15 - $19", "rating": 4.8, "benefit": "Clinically proven ketoconazole antifungal care"},
                    {"name": "Head & Shoulders Clinical Strength Shampoo", "price": "$9 - $13", "rating": 4.5, "benefit": "Selenium sulfide flake defense"}
                ]
            }
        elif problem_name in ["Hair Thinning", "Hair Loss Indicators", "Receding Hairline"]:
            rec["causes"] = ["Androgenetic DHT follicular miniaturization", "Telogen effluvium (stress, illness)", "Nutritional deficiencies (Iron, Ferritin, Vitamin D)"]
            rec["to_avoid"] = ["Tight tension hairstyles (traction alopecia)", "High-heat blow drying", "Vigorous towel rubbing"]
            rec["home_remedies"] = ["Daily 4-minute scalp circulation massage", "Rosemary essential oil diluted in jojoba carrier oil"]
            rec["ingredients"] = ["Minoxidil (2% or 5%)", "Caffeine extract", "Rosemary Oil", "Biotin & Zinc"]
            rec["products"] = {
                "premium": [
                    {"name": "Vegamour GRO Hair Serum", "price": "$64 - $72", "rating": 4.6, "benefit": "Plant-based peptide hair density serum"},
                    {"name": "Nioxin System 2 Cleanser & Scalp Therapy Kit", "price": "$45 - $55", "rating": 4.7, "benefit": "Deep purifying thinning hair system"}
                ],
                "affordable": [
                    {"name": "Kirkland Minoxidil 5% Topical Solution", "price": "$25 - $35", "rating": 4.6, "benefit": "Clinically proven hair follicle regrowth"},
                    {"name": "The Ordinary Multi-Peptide Serum for Hair Density", "price": "$18 - $22", "rating": 4.5, "benefit": "Lightweight peptide follicle energizer"}
                ]
            }
        else:  # Dry Hair / Split Ends
            rec["causes"] = ["Cuticle moisture barrier damage", "Chemical processing/bleaching", "Environmental arid dryness"]
            rec["to_avoid"] = ["Sulfated clarifying shampoos daily", "Brushing wet tangled hair without conditioner", "Unprotected heat styling"]
            rec["home_remedies"] = ["Argan oil ends glaze", "Overnight avocado & honey hair mask"]
            rec["ingredients"] = ["Hydrolyzed Keratin", "Argan Oil", "Panthenol", "Dimethicone / Amodimethicone"]
            rec["products"] = {
                "premium": [
                    {"name": "Olaplex No. 3 Hair Perfector", "price": "$30 - $36", "rating": 4.8, "benefit": "Patented bis-aminopropyl bond builder"},
                    {"name": "Moroccanoil Treatment Original", "price": "$44 - $50", "rating": 4.9, "benefit": "Rich antioxidant argan hair elixir"}
                ],
                "affordable": [
                    {"name": "L'Oreal Paris Elvive Total Repair 5 Balm", "price": "$6 - $9", "rating": 4.6, "benefit": "Ceramide-infused restructuring treatment"},
                    {"name": "OGX Renewing Argan Oil of Morocco Hair Oil", "price": "$8 - $12", "rating": 4.5, "benefit": "Hydrating daily shine glaze"}
                ]
            }

    rec["products"] = enrich_recommendation_products(rec["products"])
    return rec


def generate_recommendations_for_scan(skin_metrics: Dict[str, float], hair_metrics: Dict[str, Any], age: int, skin_type: str, hair_type: str) -> List[Dict[str, Any]]:
    """Evaluates all biomarkers and returns personalized recommendation records."""
    recs = []
    
    # Check top skin concerns (conf > 0.20)
    skin_sorted = sorted(skin_metrics.items(), key=lambda x: x[1], reverse=True)
    detected_skin = [p for p, c in skin_sorted if c >= 0.20][:3]

    if not detected_skin:
        recs.append(get_personalized_recommendation("General Skin Maintenance", "skin", "Mild", age, skin_type, hair_type))
    else:
        for prob in detected_skin:
            sev = "Severe" if skin_metrics[prob] >= 0.75 else ("Moderate" if skin_metrics[prob] >= 0.45 else "Mild")
            recs.append(get_personalized_recommendation(prob, "skin", sev, age, skin_type, hair_type))

    # Check top hair concerns (conf > 0.20)
    hair_candidates = []
    for cond, val in hair_metrics.items():
        conf = val.get("confidence", 0.0) if isinstance(val, dict) else 0.0
        if conf >= 0.20:
            hair_candidates.append((cond, conf))
    
    hair_sorted = sorted(hair_candidates, key=lambda x: x[1], reverse=True)[:2]
    if hair_sorted:
        for cond, c in hair_sorted:
            sev = "Severe" if c >= 0.75 else ("Moderate" if c >= 0.45 else "Mild")
            recs.append(get_personalized_recommendation(cond, "hair", sev, age, skin_type, hair_type))

    return recs


def generate_routine(skin_metrics: Dict[str, float], hair_metrics: Dict[str, Any], age: int, skin_type: str, hair_type: str) -> Dict[str, Any]:
    """Generates scheduled Morning, Night, and Weekly routines."""
    top_skin = [p for p, c in sorted(skin_metrics.items(), key=lambda x: x[1], reverse=True) if c > 0.25][:3]
    has_acne = any(p in top_skin for p in ["Acne", "Pimples", "Blackheads"])
    has_pigment = any(p in top_skin for p in ["Pigmentation", "Dark Spots", "Tanning"])
    has_aging = age >= 28 or skin_metrics.get("Wrinkles", 0.0) > 0.35
    has_dandruff = hair_metrics.get("Dandruff", {}).get("confidence", 0.0) > 0.30

    cleanser_idx = 1 if "Oily" in skin_type or has_acne else 0
    serum_idx = 1 if has_pigment else 0
    treatment_idx = 1 if has_acne else 0

    morning = [
        {"step": 1, "time": "7:00 AM", "category": "Face Wash", "product": attach_dual_currency(SKIN_PRODUCTS["cleanser"][cleanser_idx]), "instruction": "Gently cleanse for 60 seconds with lukewarm water."},
        {"step": 2, "time": "7:02 AM", "category": "Serum", "product": attach_dual_currency(SKIN_PRODUCTS["serum"][serum_idx]), "instruction": "Apply 3-4 drops to damp skin; gently pat until absorbed."},
        {"step": 3, "time": "7:04 AM", "category": "Moisturizer", "product": attach_dual_currency(SKIN_PRODUCTS["moisturizer"][0]), "instruction": "Seal hydration with a nickel-sized amount."},
        {"step": 4, "time": "7:06 AM", "category": "Sunscreen", "product": attach_dual_currency(SKIN_PRODUCTS["sunscreen"][0]), "instruction": "Apply broad-spectrum SPF 46+ generously before sun exposure."},
    ]

    night = [
        {"step": 1, "time": "9:00 PM", "category": "Cleanser", "product": attach_dual_currency(SKIN_PRODUCTS["cleanser"][cleanser_idx]), "instruction": "Thoroughly remove daily grime and sunscreen."},
        {"step": 2, "time": "9:03 PM", "category": "Treatment", "product": attach_dual_currency(SKIN_PRODUCTS["treatment"][treatment_idx]), "instruction": "Apply thin layer to active zones; avoid eyelids."},
        {"step": 3, "time": "9:06 PM", "category": "Moisturizer", "product": attach_dual_currency(SKIN_PRODUCTS["moisturizer"][1 if skin_type == "Dry" else 0]), "instruction": "Restore skin barrier overnight."},
    ]
    if has_aging:
        night.insert(2, {
            "step": 3, "time": "9:05 PM", "category": "Retinol",
            "product": attach_dual_currency({"name": "CeraVe Resurfacing Retinol", "price": "$19.99", "rating": 4.6, "benefit": "Collagen activation and fine line reduction"}),
            "instruction": "Introduce 2-3 nights per week, increasing frequency as tolerated."
        })

    weekly = [
        {"step": 1, "day": "Sunday", "category": "Exfoliation", "product": attach_dual_currency(SKIN_PRODUCTS["exfoliant"][0]), "instruction": "Apply peeling solution for 10 minutes max, rinse thoroughly."},
        {"step": 2, "day": "Wednesday", "category": "Hair Care", "product": attach_dual_currency(SKIN_PRODUCTS["hair"][0 if has_dandruff else 1]), "instruction": "Massage into scalp, leave 3-5 minutes before rinsing."}
    ]

    return {
        "morning": morning,
        "night": night,
        "weekly": weekly,
        "focus_areas": top_skin or ["General Skin & Hair Maintenance"]
    }
