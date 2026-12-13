def get_product_image_url(product_name):
    """
    Returns product image URL if available, or empty string to use high-end category emoji badges.
    """
    return ""


def get_personalized_recommendation(problem_name, category, severity, age, skin_type, hair_type):
    """
    Returns a personalized recommendation dictionary with Causes, Avoid lists,
    Home Remedies, Dermatologist Ingredients, and Products.
    Personalizes based on category, severity, age, skin_type, and hair_type.
    """
    rec = {
        "causes": [],
        "to_avoid": [],
        "home_remedies": [],
        "ingredients": [],
        "products": {
            "premium": [],
            "affordable": []
        }
    }
    
    if category == "skin":
        if problem_name in ["Acne", "Pimples"]:
            rec["causes"] = ["Excess sebum (oil) production", "Clogged hair follicles with oil and dead cells", "Bacterial accumulation (C. acnes)", "Hormonal fluctuations"]
            rec["to_avoid"] = ["Popping or picking at pimples (causes scarring)", "Heavy oil-based comedogenic makeup", "Harsh physical face scrubs"]
            rec["home_remedies"] = ["Tea tree oil spot treatment", "Green tea rinse (anti-inflammatory)", "Aloe vera gel to soothe redness"]
            
            # Personalization by skin type
            if skin_type == "Dry":
                rec["ingredients"] = ["Salicylic Acid (0.5-1% low strength)", "Niacinamide (soothing)", "Ceramides (repair barrier)"]
                rec["products"] = {
                    "premium": [
                        {"name": "CeraVe Hydrating Salicylic Acid Cleanser", "price": "$14 - $18", "rating": 4.8, "benefit": "Gentle barrier-safe acne clearing", "image": get_product_image_url("CeraVe Hydrating Salicylic Acid Cleanser")},
                        {"name": "La Roche-Posay Toleriane Double Repair Acne Treatment", "price": "$20 - $26", "rating": 4.7, "benefit": "Hydrating ceramide-rich acne gel", "image": get_product_image_url("La Roche-Posay Toleriane Double Repair")},
                        {"name": "EltaMD UV Clear Broad-Spectrum SPF 46", "price": "$38 - $45", "rating": 4.9, "benefit": "High contrast sun defense for acne", "image": get_product_image_url("EltaMD UV Clear SPF 46")}
                    ],
                    "affordable": [
                        {"name": "Neutrogena Acne Proofing Gel Cleanser", "price": "$8 - $12", "rating": 4.5, "benefit": "Salicylic acid cleanser", "image": get_product_image_url("Neutrogena Acne Proofing Gel Cleanser")},
                        {"name": "The Ordinary Niacinamide 10% + Zinc 1%", "price": "$6 - $9", "rating": 4.6, "benefit": "Soothes skin barrier", "image": get_product_image_url("The Ordinary Niacinamide 10%")},
                        {"name": "Cetaphil Daily Hydrating Sunscreen SPF 30", "price": "$10 - $14", "rating": 4.4, "benefit": "Non-comedogenic UV protection", "image": get_product_image_url("Cetaphil Daily Hydrating Sunscreen")}
                    ]
                }
            else: # Oily/Combination/Normal
                rec["ingredients"] = ["Salicylic Acid (2%)", "Benzoyl Peroxide", "Retinol (for nighttime regeneration)"]
                rec["products"] = {
                    "premium": [
                        {"name": "La Roche-Posay Effaclar Medicated Gel Cleanser", "price": "$22 - $28", "rating": 4.8, "benefit": "Clinically proven salicylic cleanser", "image": get_product_image_url("La Roche-Posay Effaclar Medicated")},
                        {"name": "Paula's Choice Clear Oil-Free Niacinamide Moisturizer", "price": "$26 - $32", "rating": 4.6, "benefit": "Lightweight clarifying moisture", "image": get_product_image_url("Paula's Choice Niacinamide Moisturizer")},
                        {"name": "Kate Somerville EradiKate Benzoyl Peroxide Spot Gel", "price": "$28 - $34", "rating": 4.7, "benefit": "High strength blemish treatment", "image": get_product_image_url("Kate Somerville EradiKate Spot Gel")}
                    ],
                    "affordable": [
                        {"name": "Neutrogena Oil-Free Acne Wash", "price": "$7 - $10", "rating": 4.5, "benefit": "Salicylic acid foaming face wash", "image": get_product_image_url("Neutrogena Oil-Free Acne Wash")},
                        {"name": "The Inkey List Niacinamide Moisturizer", "price": "$9 - $13", "rating": 4.5, "benefit": "Controls excess oil and redness", "image": get_product_image_url("The Inkey List Niacinamide Moisturizer")},
                        {"name": "Clean & Clear Persa-Gel 10 Benzoyl Peroxide", "price": "$6 - $9", "rating": 4.4, "benefit": "Maximum strength spot treatment", "image": get_product_image_url("Clean & Clear Persa-Gel 10")}
                    ]
                }
                
        elif problem_name in ["Blackheads", "Whiteheads"]:
            rec["causes"] = ["Oxidized sebum in open pores (blackheads)", "Trapped sebum in closed pores (whiteheads)", "Accumulation of dead skin cells"]
            rec["to_avoid"] = ["Pore strips (can damage skin barrier)", "Thick heavy creams on the nose/t-zone", "Sleeping with makeup on"]
            rec["home_remedies"] = ["Clay masks once/twice a week", "Steam facial (to soften sebum before washing)"]
            
            if skin_type == "Sensitive":
                rec["ingredients"] = ["PHA (Gluconolactone - ultra gentle)", "Niacinamide", "Centella Asiatica"]
                rec["products"] = {
                    "premium": [
                        {"name": "Biologique Recherche Lotion P50T", "price": "$35 - $45", "rating": 4.8, "benefit": "Ultra gentle PHA exfoliating toner", "image": get_product_image_url("Biologique Recherche Lotion P50T")},
                        {"name": "Tatcha The Indigo Calming Cream", "price": "$80 - $95", "rating": 4.9, "benefit": "Soothing Japanese botanical cream", "image": get_product_image_url("Tatcha The Indigo Calming Cream")}
                    ],
                    "affordable": [
                        {"name": "The Ordinary Mandelic Acid 10% + HA", "price": "$7 - $10", "rating": 4.5, "benefit": "Mild chemical exfoliant for sensitive skin", "image": get_product_image_url("The Ordinary Mandelic Acid 10%")},
                        {"name": "COSRX Centella Blemish Cream", "price": "$14 - $18", "rating": 4.6, "benefit": "Spot treatment to calm and clear", "image": get_product_image_url("COSRX Centella Blemish Cream")}
                    ]
                }
            else:
                rec["ingredients"] = ["BHA (Salicylic Acid)", "AHA (Glycolic Acid)", "Clay (Kaolin/Bentonite)"]
                rec["products"] = {
                    "premium": [
                        {"name": "Paula's Choice 2% BHA Liquid Exfoliant", "price": "$32 - $38", "rating": 4.8, "benefit": "Global standard BHA pore clearing", "image": get_product_image_url("Paula's Choice 2% BHA")},
                        {"name": "Glamglow Supermud Clearing Treatment", "price": "$55 - $68", "rating": 4.7, "benefit": "Premium clarifying mud mask", "image": get_product_image_url("Glamglow Supermud Clearing")}
                    ],
                    "affordable": [
                        {"name": "The Ordinary Salicylic Acid 2% Solution", "price": "$6 - $9", "rating": 4.5, "benefit": "Inexpensive targeted pore exfoliant", "image": get_product_image_url("The Ordinary Salicylic Acid 2%")},
                        {"name": "Innisfree Super Volcanic Pore Clay Mask", "price": "$13 - $17", "rating": 4.6, "benefit": "Deep cleaning volcanic clay", "image": get_product_image_url("Innisfree Super Volcanic Pore Clay")}
                    ]
                }
                
        elif problem_name in ["Pigmentation", "Dark Spots"]:
            rec["causes"] = ["Melanin overproduction", "UV sun exposure", "Post-inflammatory hyperpigmentation (PIH) from old acne"]
            rec["to_avoid"] = ["Stepping outdoors without SPF", "Picking on healing skin", "Direct sun exposure during peak hours"]
            rec["home_remedies"] = ["Licorice root extract application", "Vitamin C rich rosehip oil (nighttime)"]
            
            rec["ingredients"] = ["Vitamin C (L-Ascorbic Acid)", "Alpha Arbutin", "Kojic Acid", "Tranexamic Acid"]
            rec["products"] = {
                "premium": [
                    {"name": "SkinCeuticals C E Ferulic", "price": "$175 - $190", "rating": 4.9, "benefit": "Industry-standard vitamin C antioxidant serum", "image": get_product_image_url("SkinCeuticals C E Ferulic")},
                    {"name": "Murad Rapid Dark Spot Correcting Serum", "price": "$78 - $88", "rating": 4.7, "benefit": "Rapid depigmenting clinical serum", "image": get_product_image_url("Murad Rapid Dark Spot Correcting")},
                    {"name": "Supergoop! Unseen Sunscreen SPF 40", "price": "$36 - $42", "rating": 4.8, "benefit": "Weightless invisible UV shield", "image": get_product_image_url("Supergoop Unseen Sunscreen SPF 40")}
                ],
                "affordable": [
                    {"name": "The Ordinary Vitamin C Suspension 23% + HA", "price": "$7 - $10", "rating": 4.4, "benefit": "Budget-friendly brightening suspension", "image": get_product_image_url("The Ordinary Vitamin C Suspension")},
                    {"name": "Minimalist Alpha Arbutin 2% + HA", "price": "$9 - $13", "rating": 4.5, "benefit": "Effective dark spot fade serum", "image": get_product_image_url("Minimalist Alpha Arbutin 2%")},
                    {"name": "Neutrogena Ultra Sheer Dry-Touch SPF 50", "price": "$8 - $12", "rating": 4.5, "benefit": "Affordable matte sunblock", "image": get_product_image_url("Neutrogena Ultra Sheer SPF 50")}
                ]
            }
            
        elif problem_name == "Redness":
            rec["causes"] = ["Dilated capillaries", "Skin barrier irritation", "Rosacea triggers", "Allergic reaction to harsh products"]
            rec["to_avoid"] = ["Alcohol-based toners", "Hot water face washes", "Spicy food, alcohol, and extreme temperatures"]
            rec["home_remedies"] = ["Chilled cucumber face mask", "Cold compress", "Oatmeal face paste rinse"]
            
            rec["ingredients"] = ["Centella Asiatica (Cica)", "Allantoin", "Panthenol (Vitamin B5)", "Azelaic Acid"]
            rec["products"] = {
                "premium": [
                    {"name": "Dr. Jart+ Cicapair Tiger Grass Calming Gel", "price": "$45 - $54", "rating": 4.8, "benefit": "Instantly reduces redness & strengthens barrier", "image": get_product_image_url("Dr. Jart+ Cicapair Tiger Grass")},
                    {"name": "Paula's Choice Clinical 10% Azelaic Acid Booster", "price": "$36 - $42", "rating": 4.7, "benefit": "Clinical skin-calming booster", "image": get_product_image_url("Paula's Choice Azelaic Acid Booster")},
                    {"name": "SkinCeuticals Phyto Corrective Gel", "price": "$65 - $75", "rating": 4.8, "benefit": "Botanical soothing gel", "image": get_product_image_url("SkinCeuticals Phyto Corrective Gel")}
                ],
                "affordable": [
                    {"name": "COSRX Centella Aqua Soothing Ampoule", "price": "$16 - $20", "rating": 4.6, "benefit": "Hydrating cica ampoule", "image": get_product_image_url("COSRX Centella Aqua Soothing")},
                    {"name": "The Ordinary Azelaic Acid Suspension 10%", "price": "$10 - $13", "rating": 4.5, "benefit": "Budget redness-reducing cream", "image": get_product_image_url("The Ordinary Azelaic Acid 10%")},
                    {"name": "Cetaphil Redness Relieving Night Moisturizer", "price": "$12 - $16", "rating": 4.5, "benefit": "Gentle daily recovery moisture", "image": get_product_image_url("Cetaphil Redness Relieving Moisturizer")}
                ]
            }
            
        elif problem_name == "Wrinkles":
            rec["causes"] = ["Loss of collagen and elastin", "Natural aging process", "Dehydration", "Repetitive facial expressions"]
            rec["to_avoid"] = ["Dehydrating environments", "Smoking and excessive sugar intake", "Skipping daily moisturizer"]
            rec["home_remedies"] = ["Facial massage with face oil", "Staying highly hydrated (8+ glasses of water)"]
            
            # Age-based personalization
            if age < 30:
                rec["ingredients"] = ["Hyaluronic Acid", "Vitamin C (antioxidant defense)", "Bakuchiol (gentle retinol alternative)"]
                rec["products"] = {
                    "premium": [
                        {"name": "Sunday Riley C.E.O. Glow Vitamin C + Turmeric Oil", "price": "$38 - $44", "rating": 4.7, "benefit": "Glowing antioxidant face oil", "image": get_product_image_url("Sunday Riley C.E.O. Glow")},
                        {"name": "Youth To The People Superfood Moisture Cream", "price": "$44 - $52", "rating": 4.8, "benefit": "Phytomedicine nutrient moisture", "image": get_product_image_url("Youth To The People Superfood")}
                    ],
                    "affordable": [
                        {"name": "The Ordinary Hyaluronic Acid 2% + B5", "price": "$7 - $10", "rating": 4.5, "benefit": "Multi-depth hydration support", "image": get_product_image_url("The Ordinary Hyaluronic Acid 2%")},
                        {"name": "The Inkey List Bakuchiol Moisturizer", "price": "$11 - $14", "rating": 4.4, "benefit": "Gentle plant-derived anti-aging cream", "image": get_product_image_url("The Inkey List Bakuchiol Moisturizer")}
                    ]
                }
            else: # 30+
                rec["ingredients"] = ["Retinol / Retinoids (collagen boosting)", "Peptides (matrix repair)", "Ceramides"]
                rec["products"] = {
                    "premium": [
                        {"name": "Drunk Elephant A-Passioni Retinol Cream", "price": "$70 - $78", "rating": 4.8, "benefit": "Clinical strength 1% vegan retinol", "image": get_product_image_url("Drunk Elephant A-Passioni Retinol")},
                        {"name": "Estee Lauder Advanced Night Repair", "price": "$72 - $82", "rating": 4.9, "benefit": "Luxury skin synchronization serum", "image": get_product_image_url("Estee Lauder Advanced Night Repair")},
                        {"name": "RoC Retinol Correxion Deep Wrinkle Serum", "price": "$28 - $34", "rating": 4.7, "benefit": "High effectiveness night serum", "image": get_product_image_url("RoC Retinol Correxion Serum")}
                    ],
                    "affordable": [
                        {"name": "The Ordinary Retinol 0.5% in Squalane", "price": "$8 - $11", "rating": 4.4, "benefit": "Stabilized retinol in squalane", "image": get_product_image_url("The Ordinary Retinol 0.5%")},
                        {"name": "The Inkey List Peptide Moisturizer", "price": "$13 - $17", "rating": 4.5, "benefit": "Dual-peptide anti-wrinkle moisturizer", "image": get_product_image_url("The Inkey List Peptide Moisturizer")},
                        {"name": "CeraVe PM Facial Moisturizing Lotion", "price": "$14 - $18", "rating": 4.6, "benefit": "Ceramides & niacinamide repair", "image": get_product_image_url("CeraVe PM Facial Moisturizer")}
                    ]
                }
                
        elif problem_name == "Open Pores":
            rec["causes"] = ["Loss of skin elasticity", "High oil secretion stretching pore walls", "Sun damage weakening pore support"]
            rec["to_avoid"] = ["Harsh stripping cleansers (stimulates more oil)", "Heavy wax-based cosmetics"]
            rec["home_remedies"] = ["Washing with cool water", "Ice compress wrapping (temporary shrinkage)"]
            
            rec["ingredients"] = ["Niacinamide (pore tightening)", "Zinc PCA (sebum regulator)", "Salicylic Acid"]
            rec["products"] = {
                "premium": [
                    {"name": "Paula's Choice Niacinamide 20% Treatment", "price": "$48 - $56", "rating": 4.8, "benefit": "High-concentration pore refiner", "image": get_product_image_url("Paula's Choice Niacinamide 20%")},
                    {"name": "Murad Nutrient-Charged Water Gel", "price": "$60 - $70", "rating": 4.7, "benefit": "Pore-minimizing oil-free hydration", "image": get_product_image_url("Murad Nutrient-Charged Water Gel")}
                ],
                "affordable": [
                    {"name": "The Ordinary Niacinamide 10% + Zinc 1%", "price": "$6 - $9", "rating": 4.6, "benefit": "Highly effective oil & pore control", "image": get_product_image_url("The Ordinary Niacinamide 10%")},
                    {"name": "The Inkey List Zinc PCA Moisturizer", "price": "$10 - $13", "rating": 4.4, "benefit": "Affordable mattifying moisturizer", "image": get_product_image_url("The Inkey List Zinc PCA Moisturizer")}
                ]
            }
            
        else: # Uneven Skin Tone / Tanning
            rec["causes"] = ["UV sun damage causing localized tanning", "Irregular melanin distribution", "Lack of regular exfoliation"]
            rec["to_avoid"] = ["Sunbathing", "Harsh mechanical scrubs"]
            rec["home_remedies"] = ["Yogurt and honey mask (mild lactic acid)", "Sandalwood paste cooling mask"]
            
            rec["ingredients"] = ["Glycolic Acid (AHA)", "Lactic Acid", "Licorice Extract", "Vitamin C"]
            rec["products"] = {
                "premium": [
                    {"name": "Sunday Riley Good Genes Glycolic Acid Treatment", "price": "$80 - $90", "rating": 4.8, "benefit": "Instant chemical exfoliation and radiance", "image": get_product_image_url("Sunday Riley Good Genes")},
                    {"name": "Dr. Dennis Gross Alpha Beta Daily Peel", "price": "$84 - $92", "rating": 4.9, "benefit": "Two-step anti-dullness daily pads", "image": get_product_image_url("Dr. Dennis Gross Alpha Beta")},
                    {"name": "La Roche-Posay Anthelios Mineral Sunscreen SPF 50", "price": "$32 - $38", "rating": 4.7, "benefit": "Premium physical UV filter", "image": get_product_image_url("La Roche-Posay Anthelios Mineral")}
                ],
                "affordable": [
                    {"name": "The Ordinary Lactic Acid 10% + HA", "price": "$8 - $11", "rating": 4.5, "benefit": "Gentle exfoliating surface peel", "image": get_product_image_url("The Ordinary Lactic Acid 10%")},
                    {"name": "The Inkey List Glycolic Acid Exfoliating Toner", "price": "$11 - $14", "rating": 4.4, "benefit": "Brightening liquid exfoliant", "image": get_product_image_url("The Inkey List Glycolic Acid Toner")},
                    {"name": "Neutrogena Hydro Boost Sunscreen SPF 50", "price": "$10 - $14", "rating": 4.4, "benefit": "Water-light daily UV lotion", "image": get_product_image_url("Neutrogena Hydro Boost Sunscreen")}
                ]
            }

    elif category == "hair":
        if problem_name == "Dandruff":
            rec["causes"] = ["Overgrowth of Malassezia yeast", "Dry scalp irritation", "Sensitivity to hair products"]
            rec["to_avoid"] = ["Applying heavy heavy hair oils directly to scalp", "Scratching scalp with fingernails", "Washing hair with hot water"]
            rec["home_remedies"] = ["Apple cider vinegar scalp rinse", "Aloe vera gel + tea tree oil hair pack"]
            
            rec["ingredients"] = ["Ketoconazole (antifungal)", "Zinc Pyrithione", "Salicylic Acid (scalp exfoliant)", "Selenium Sulfide"]
            rec["products"] = {
                "premium": [
                    {"name": "Nizoral Anti-Dandruff Shampoo", "price": "$14 - $18", "rating": 4.7, "benefit": "Medicated 1% ketoconazole antifungal wash", "image": get_product_image_url("Nizoral Anti-Dandruff Shampoo")},
                    {"name": "Oribe Serene Scalp Balancing Conditioner", "price": "$44 - $52", "rating": 4.8, "benefit": "Luxury calming scalp hydration", "image": get_product_image_url("Oribe Serene Scalp Balancing")}
                ],
                "affordable": [
                    {"name": "Head & Shoulders Clinical Strength Shampoo", "price": "$8 - $11", "rating": 4.5, "benefit": "Maximum strength selenium sulfide shampoo", "image": get_product_image_url("Head & Shoulders Clinical Strength")},
                    {"name": "Selsun Blue Medicated Dandruff Shampoo", "price": "$7 - $10", "rating": 4.5, "benefit": "Budget cooling menthol medicated wash", "image": get_product_image_url("Selsun Blue Medicated Dandruff")}
                ]
            }
            
        elif problem_name in ["Hair Thinning", "Hair Loss Indicators", "Receding Hairline"]:
            rec["causes"] = ["Genetic predisposition (DHT sensitivity)", "Nutritional deficiencies (Iron, Vitamin D, Biotin)", "Stress (Telogen Effluvium)", "Tight hairstyles pulling roots"]
            rec["to_avoid"] = ["Tight ponytails/braids", "High heat hair dryers/straighteners", "Chemical bleaching/perm treatments"]
            rec["home_remedies"] = ["Rosemary essential oil diluted in carrier oil massage", "Onion juice scalp mask (high sulfur)"]
            
            if hair_type in ["Curly", "Coily"]:
                rec["ingredients"] = ["Minoxidil (consult dermatologist)", "Rosemary Oil", "Biotin", "Castor Oil (for moisture)"]
                rec["products"] = {
                    "premium": [
                        {"name": "Briogeo Destined for Density Peptide Serum", "price": "$54 - $62", "rating": 4.8, "benefit": "Luxury density peptide treatment", "image": get_product_image_url("Briogeo Destined for Density")},
                        {"name": "Nioxin System 3 Scalp Therapy Conditioner", "price": "$30 - $36", "rating": 4.6, "benefit": "Thickens curly hair shafts", "image": get_product_image_url("Nioxin System 3 Scalp Therapy")}
                    ],
                    "affordable": [
                        {"name": "SheaMoisture Rosemary & Vegan Biotin Shampoo", "price": "$9 - $12", "rating": 4.5, "benefit": "Strengthening moisture wash", "image": get_product_image_url("SheaMoisture Rosemary Biotin")},
                        {"name": "Mielle Organics Rosemary Mint Scalp & Hair Oil", "price": "$9 - $12", "rating": 4.6, "benefit": "Famous budget hair growth oil", "image": get_product_image_url("Mielle Organics Rosemary Mint")}
                    ]
                }
            else: # Straight/Wavy
                rec["ingredients"] = ["Minoxidil", "Caffeine (stimulates blood flow)", "Peptides (Redensyl/Procapil)"]
                rec["products"] = {
                    "premium": [
                        {"name": "Kérastase Genesis Fortifying Hair Serum", "price": "$55 - $64", "rating": 4.8, "benefit": "Premium anti-hair-fall scalp serum", "image": get_product_image_url("Kérastase Genesis Fortifying")},
                        {"name": "Vegamour GRO Hair Serum", "price": "$60 - $70", "rating": 4.7, "benefit": "Vegan botanical growth serum", "image": get_product_image_url("Vegamour GRO Hair Serum")}
                    ],
                    "affordable": [
                        {"name": "The Ordinary Multi-Peptide Serum for Hair Density", "price": "$16 - $20", "rating": 4.5, "benefit": "Budget multi-peptide hair thickener", "image": get_product_image_url("The Ordinary Multi-Peptide Hair")},
                        {"name": "L'Oreal Paris EverPure Sulfate-Free Shampoo", "price": "$8 - $11", "rating": 4.4, "benefit": "Gentle color-safe volumizing shampoo", "image": get_product_image_url("L'Oreal EverPure Sulfate-Free")}
                    ]
                }
                
        elif problem_name == "Dry Hair":
            rec["causes"] = ["Lack of natural sebum traveling down hair shaft", "Frequent washing", "Heat damage", "Environmental dryness"]
            rec["to_avoid"] = ["Sulfate-containing shampoos", "Daily hair washing", "Chlorine pools without a cap"]
            rec["home_remedies"] = ["Coconut oil or argan oil pre-shampoo treatment", "Avocado + honey moisturizing hair mask"]
            
            if hair_type in ["Curly", "Coily"]:
                rec["ingredients"] = ["Shea Butter", "Argan Oil", "Glycerin (humectant)", "Hydrolyzed Keratin"]
                rec["products"] = {
                    "premium": [
                        {"name": "Olaplex No. 6 Bond Smoother", "price": "$28 - $34", "rating": 4.8, "benefit": "Repairs broken disulfide bonds in curls", "image": get_product_image_url("Olaplex No. 6 Bond Smoother")},
                        {"name": "Moroccanoil Hydrating Styling Cream", "price": "$32 - $38", "rating": 4.7, "benefit": "Premium argan-infused curl hydration", "image": get_product_image_url("Moroccanoil Hydrating Styling")}
                    ],
                    "affordable": [
                        {"name": "Cantu Shea Butter Leave-In Conditioning Cream", "price": "$6 - $9", "rating": 4.5, "benefit": "Deep moisture leave-in conditioning", "image": get_product_image_url("Cantu Shea Butter Leave-In")},
                        {"name": "Maui Moisture Heal & Hydrate + Shea Shampoo", "price": "$8 - $11", "rating": 4.4, "benefit": "Sulfate-free hydrating shampoo", "image": get_product_image_url("Maui Moisture Heal Hydrate")}
                    ]
                }
            else:
                rec["ingredients"] = ["Panthenol", "Jojoba Oil", "Silk Proteins"]
                rec["products"] = {
                    "premium": [
                        {"name": "Briogeo Don't Despair, Repair! Deep Mask", "price": "$36 - $42", "rating": 4.8, "benefit": "Clinical strength hair recovery mask", "image": get_product_image_url("Briogeo Don't Despair Repair")},
                        {"name": "Verb Ghost Oil", "price": "$18 - $22", "rating": 4.7, "benefit": "Weightless nourishing moringa oil", "image": get_product_image_url("Verb Ghost Oil")}
                    ],
                    "affordable": [
                        {"name": "L'Oreal Paris Elvive Extraordinary Oil", "price": "$7 - $10", "rating": 4.5, "benefit": "Budget nourishing argan hair oil serum", "image": get_product_image_url("L'Oreal Elvive Extraordinary Oil")},
                        {"name": "Garnier Fructis 1-Minute Hydrating Hair Mask", "price": "$5 - $8", "rating": 4.4, "benefit": "Quick moisturizing hair treatment", "image": get_product_image_url("Garnier Fructis 1-Minute Mask")}
                    ]
                }
                
        elif problem_name == "Oily Scalp":
            rec["causes"] = ["Overactive sebaceous glands on scalp", "Infrequency of washing", "Build-up of styling products"]
            rec["to_avoid"] = ["Applying conditioner to the scalp (apply on mid-lengths to ends only)", "Touching hair frequently"]
            rec["home_remedies"] = ["Lemon juice rinse", "Baking soda scalp scrub (once a month)"]
            
            rec["ingredients"] = ["Tea Tree Oil", "Salicylic Acid", "Clay (de-greasing)"]
            rec["products"] = {
                "premium": [
                    {"name": "Christophe Robin Purifying Scrub with Sea Salt", "price": "$48 - $56", "rating": 4.8, "benefit": "Detoxifying luxury scalp scrub", "image": get_product_image_url("Christophe Robin Purifying Scrub")},
                    {"name": "Aveda Rosemary Mint Purifying Shampoo", "price": "$24 - $30", "rating": 4.7, "benefit": "Deep cleaning clarifying shampoo", "image": get_product_image_url("Aveda Rosemary Mint Purifying")}
                ],
                "affordable": [
                    {"name": "Neutrogena Anti-Residue Shampoo", "price": "$8 - $11", "rating": 4.5, "benefit": "Highly effective weekly buildup remover", "image": get_product_image_url("Neutrogena Anti-Residue")},
                    {"name": "L'Oreal Paris EverPure Scalp Care Scrub", "price": "$9 - $12", "rating": 4.4, "benefit": "Affordable exfoliating apricot scrub", "image": get_product_image_url("L'Oreal EverPure Scalp Care")}
                ]
            }
            
        else: # Split Ends
            rec["causes"] = ["Friction and mechanical damage", "Lack of conditioning", "Heat styling without protectants"]
            rec["to_avoid"] = ["Towel-rubbing wet hair aggressively", "Brushing hair when wet", "Heat styling without serum"]
            rec["home_remedies"] = ["Applying split end sealing oils (argan/almond) to tips", "Trimming split ends every 6-8 weeks"]
            
            rec["ingredients"] = ["Hydrolyzed Wheat Protein", "Coconut Oil", "Silicones (dimethicone for protection)"]
            rec["products"] = {
                "premium": [
                    {"name": "Moroccanoil Mending Infusion", "price": "$28 - $34", "rating": 4.7, "benefit": "Instantly binds and repairs split ends", "image": get_product_image_url("Moroccanoil Mending Infusion")},
                    {"name": "Olaplex No. 7 Bonding Oil", "price": "$28 - $34", "rating": 4.8, "benefit": "Luxury heat protectant & shine oil", "image": get_product_image_url("Olaplex No. 7 Bonding Oil")}
                ],
                "affordable": [
                    {"name": "L'Oreal Paris Elvive Dream Lengths Serum", "price": "$7 - $10", "rating": 4.5, "benefit": "Protects tips from breakage", "image": get_product_image_url("L'Oreal Elvive Dream Lengths")},
                    {"name": "OGX Nourishing Coconut Milk Split Ends Serum", "price": "$8 - $11", "rating": 4.4, "benefit": "Softening coconut oil hair serum", "image": get_product_image_url("OGX Coconut Milk Split Ends")}
                ]
            }

    # Severity level personalization (for severe issues, always append clinical recommendation)
    if severity == "Severe":
        rec["to_avoid"].append("Self-treating with high-strength cosmetic acids without professional guidance.")
        rec["home_remedies"] = ["Schedule an appointment with a board-certified dermatologist for professional assessment."] + rec["home_remedies"]
        rec["ingredients"] = ["Prescription-grade compounds (Retinoic Acid, Finisteride, etc.) as advised by doctor"] + rec["ingredients"]
        
        if isinstance(rec["products"], dict):
            rec["products"]["premium"] = [
                {"name": "Dermatologist-prescribed targeted treatments", "price": "Prescription", "rating": 4.9, "benefit": "Medical grade solution", "image": get_product_image_url("Dermatologist Prescribed")}
            ] + rec["products"].get("premium", [])

    return rec


def generate_recommendations_for_scan(skin_metrics, hair_metrics, age, skin_type, hair_type):
    """
    Scans through skin and hair metrics, filters issues above a threshold,
    and returns a structured list of personalized recommendations.
    """
    recommendations_list = []
    
    # 1. Process Skin conditions (threshold confidence > 0.40)
    for problem, conf in skin_metrics.items():
        if conf > 0.40:
            severity = "Severe" if conf >= 0.75 else ("Moderate" if conf >= 0.55 else "Mild")
            rec_details = get_personalized_recommendation(problem, "skin", severity, age, skin_type, hair_type)
            recommendations_list.append({
                "category": "skin",
                "problem": problem,
                "severity": severity,
                "confidence": conf,
                "causes": rec_details["causes"],
                "to_avoid": rec_details["to_avoid"],
                "home_remedies": rec_details["home_remedies"],
                "ingredients": rec_details["ingredients"],
                "products": rec_details["products"]
            })
            
    # 2. Process Hair conditions (threshold confidence > 0.40)
    for problem, data in hair_metrics.items():
        conf = data.get('confidence', 0.0)
        severity = data.get('severity', 'None')
        if conf > 0.40:
            rec_details = get_personalized_recommendation(problem, "hair", severity, age, skin_type, hair_type)
            recommendations_list.append({
                "category": "hair",
                "problem": problem,
                "severity": severity,
                "confidence": conf,
                "causes": rec_details["causes"],
                "to_avoid": rec_details["to_avoid"],
                "home_remedies": rec_details["home_remedies"],
                "ingredients": rec_details["ingredients"],
                "products": rec_details["products"]
            })
            
    # Fallback to general maintenance if no issue is detected
    if not recommendations_list:
        # Skin maintenance
        recommendations_list.append({
            "category": "skin",
            "problem": "General Skin Maintenance",
            "severity": "Mild",
            "confidence": 0.35,
            "causes": ["Daily exposure to environmental pollutants", "Natural skin cell turnover cycles"],
            "to_avoid": ["Skipping daily sun protection", "Using soap on the face"],
            "home_remedies": ["Maintaining consistent sleep schedule", "Balanced diet rich in antioxidants"],
            "ingredients": ["Hyaluronic Acid", "Vitamin C", "Niacinamide"],
            "products": {
                "premium": [
                    {"name": "CeraVe Hydrating Facial Cleanser", "price": "$15 - $25", "rating": 4.8, "benefit": "Gentle daily wash", "image": get_product_image_url("CeraVe Hydrating Facial Cleanser")},
                    {"name": "La Roche-Posay Toleriane Double Repair Face Moisturizer", "price": "$20 - $35", "rating": 4.7, "benefit": "Ceramide-rich daily moisture", "image": get_product_image_url("La Roche-Posay Toleriane Double Repair")},
                    {"name": "EltaMD UV Daily Broad-Spectrum SPF 40", "price": "$35 - $48", "rating": 4.8, "benefit": "High contrast daily UV defense", "image": get_product_image_url("EltaMD UV Daily SPF 40")}
                ],
                "affordable": [
                    {"name": "Cetaphil Gentle Skin Cleanser", "price": "$8 - $14", "rating": 4.6, "benefit": "Sensitive-skin daily wash", "image": get_product_image_url("Cetaphil Gentle Skin Cleanser")},
                    {"name": "Neutrogena Hydro Boost Water Gel", "price": "$12 - $20", "rating": 4.5, "benefit": "Lightweight hyaluronic boost", "image": get_product_image_url("Neutrogena Hydro Boost Water Gel")},
                    {"name": "Biore UV Aqua Rich SPF 50+", "price": "$10 - $16", "rating": 4.7, "benefit": "Ultra-light daily sunscreen", "image": get_product_image_url("Biore UV Aqua Rich SPF 50")}
                ]
            }
        })
        
    return recommendations_list
