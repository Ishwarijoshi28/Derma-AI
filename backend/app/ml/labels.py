"""
Dr. Derma AI - Machine Learning Labels & Taxonomy Specification
Defines the exact class names, severity thresholds, and schema mappings expected by the application.
"""

from typing import List, Dict, Tuple

# Exact 11 Skin Biomarker Class Names expected by frontend, database, and recommendations
SKIN_CLASSES: List[str] = [
    "Acne",
    "Pimples",
    "Blackheads",
    "Whiteheads",
    "Pigmentation",
    "Dark Spots",
    "Tanning",
    "Redness",
    "Open Pores",
    "Wrinkles",
    "Uneven Skin Tone"
]

# Exact 7 Hair & Scalp Condition Names
HAIR_CLASSES: List[str] = [
    "Dandruff",
    "Hair Thinning",
    "Hair Loss Indicators",
    "Dry Hair",
    "Oily Scalp",
    "Split Ends",
    "Receding Hairline"
]

# Supported Bounding Box Object Detection Classes
BBOX_CLASSES: List[str] = [
    "Acne",
    "Pimple",
    "Wrinkle",
    "Dark Spot",
    "Pigmentation"
]

# Severity Categorization Thresholds
SEVERITY_LEVELS: List[str] = ["None", "Mild", "Moderate", "Severe"]

SEVERITY_THRESHOLDS: Dict[str, Tuple[float, float]] = {
    "None": (0.0, 0.15),
    "Mild": (0.15, 0.45),
    "Moderate": (0.45, 0.75),
    "Severe": (0.75, 1.0)
}

def calculate_severity(conf: float) -> str:
    """Classifies a continuous confidence score [0.0, 1.0] into a clinical severity category."""
    if conf < 0.15:
        return "None"
    elif conf < 0.45:
        return "Mild"
    elif conf < 0.75:
        return "Moderate"
    return "Severe"

# Mapping from Internal Class Keys to Database Columns (SkinAnalysis model)
SKIN_TO_DB_MAP: Dict[str, str] = {
    "Acne": "acne_conf",
    "Pimples": "pimples_conf",
    "Blackheads": "blackheads_conf",
    "Whiteheads": "whiteheads_conf",
    "Pigmentation": "pigmentation_conf",
    "Dark Spots": "dark_spots_conf",
    "Tanning": "tanning_conf",
    "Redness": "redness_conf",
    "Open Pores": "pores_conf",
    "Wrinkles": "wrinkles_conf",
    "Uneven Skin Tone": "uneven_conf"
}

# Mapping from Internal Hair Condition Keys to Database Columns (HairAnalysis model)
HAIR_TO_DB_MAP: Dict[str, Dict[str, str]] = {
    "Dandruff": {"conf": "dandruff_conf", "severity": "dandruff_severity"},
    "Hair Thinning": {"conf": "thinning_conf", "severity": "thinning_severity"},
    "Hair Loss Indicators": {"conf": "loss_conf", "severity": "loss_severity"},
    "Dry Hair": {"conf": "dryness_conf", "severity": "dryness_severity"},
    "Oily Scalp": {"conf": "oily_scalp_conf", "severity": "oily_scalp_severity"},
    "Split Ends": {"conf": "split_ends_conf", "severity": "split_ends_severity"},
    "Receding Hairline": {"conf": "receding_conf", "severity": "receding_severity"}
}
