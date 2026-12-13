import cv2
import numpy as np
import logging
from typing import Dict, List, Tuple, Any, Optional, Callable

logger = logging.getLogger(__name__)

# Check MediaPipe availability
try:
    import mediapipe as mp
    mp_face_mesh = mp.solutions.face_mesh
    HAS_MEDIAPIPE = True
except (ImportError, AttributeError):
    HAS_MEDIAPIPE = False
    logger.warning("MediaPipe FaceMesh not available; using geometric fallback.")


def enhance_image_quality(img: np.ndarray) -> np.ndarray:
    """Improve image quality before analysis with edge-preserving denoising and gentle CLAHE."""
    if img is None or img.size == 0:
        return img
    try:
        img_denoised = cv2.bilateralFilter(img, 7, 45, 45)
    except Exception:
        img_denoised = img

    try:
        lab = cv2.cvtColor(img_denoised, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8))
        l = clahe.apply(l)
        enhanced = cv2.merge([l, a, b])
        return cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
    except Exception:
        return img_denoised


def normalize_lighting(img: np.ndarray) -> np.ndarray:
    """Normalize uneven lighting gently using LAB CLAHE without amplifying background noise."""
    if img is None or img.size == 0:
        return img
    try:
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8))
        l_eq = clahe.apply(l)
        normalized = cv2.merge([l_eq, a, b])
        return cv2.cvtColor(normalized, cv2.COLOR_LAB2BGR)
    except Exception:
        return img


def get_adaptive_skin_mask(img_hsv: np.ndarray, img_bgr: Optional[np.ndarray] = None) -> np.ndarray:
    """Multi-colorspace skin tone detection (HSV + YCrCb + LAB) robust across Fitzpatrick phototypes."""
    v_mean = np.mean(img_hsv[:, :, 2])

    if v_mean < 100:  # Darker skin
        lower_skin = np.array([0, 15, 35], dtype=np.uint8)
        upper_skin = np.array([25, 175, 210], dtype=np.uint8)
        lower_skin2 = np.array([165, 15, 35], dtype=np.uint8)
        upper_skin2 = np.array([180, 175, 210], dtype=np.uint8)
    else:  # Medium / Lighter / Bright-highlight skin
        lower_skin = np.array([0, 8, 40], dtype=np.uint8)
        upper_skin = np.array([25, 195, 255], dtype=np.uint8)
        lower_skin2 = np.array([165, 8, 40], dtype=np.uint8)
        upper_skin2 = np.array([180, 195, 255], dtype=np.uint8)

    hsv_mask = cv2.bitwise_or(
        cv2.inRange(img_hsv, lower_skin, upper_skin),
        cv2.inRange(img_hsv, lower_skin2, upper_skin2),
    )

    if img_bgr is not None and img_bgr.size > 0:
        ycrcb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YCrCb)
        lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
        ycrcb_mask = cv2.inRange(ycrcb, np.array([30, 130, 74], dtype=np.uint8), np.array([255, 178, 132], dtype=np.uint8))
        lab_mask = cv2.inRange(lab, np.array([25, 126, 124], dtype=np.uint8), np.array([252, 168, 178], dtype=np.uint8))
        combined = cv2.bitwise_and(hsv_mask, cv2.bitwise_and(ycrcb_mask, lab_mask))
        # Preserve bright specular cheek highlights where YCrCb & LAB still indicate skin
        bright_skin = cv2.bitwise_and(
            cv2.inRange(img_hsv, np.array([0, 4, 185], dtype=np.uint8), np.array([30, 120, 255], dtype=np.uint8)),
            ycrcb_mask,
        )
        return cv2.bitwise_or(combined, bright_skin)

    return hsv_mask


def assess_image_quality(img: np.ndarray) -> float:
    """Calculates blur via Laplacian variance and brightness distribution score."""
    if img is None or img.size == 0:
        return 0.5
    try:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        blur_score = min(laplacian_var / 500.0, 1.0)
        brightness = np.mean(gray)
        brightness_score = 1.0 - abs(brightness - 128) / 128.0
        return float(np.clip(blur_score * 0.7 + brightness_score * 0.3, 0.0, 1.0))
    except Exception:
        return 0.5


def _detect_face_box_from_skin(skin_mask: np.ndarray, img_gray: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
    """Locate the primary facial bounding box using center-surround skin density and facial luminance structure."""
    h, w = skin_mask.shape
    if h < 60 or w < 60:
        return None

    skin_f = (skin_mask > 0).astype(np.float32)
    gray_f = img_gray.astype(np.float32)
    skin_int = cv2.integral(skin_f)
    gray_int = cv2.integral(gray_f)

    sx = np.abs(cv2.Sobel(gray_f, cv2.CV_32F, 1, 0, ksize=3))
    sy = np.abs(cv2.Sobel(gray_f, cv2.CV_32F, 0, 1, ksize=3))
    sx_int = cv2.integral(sx)
    sy_int = cv2.integral(sy)

    def _box_mean(integ: np.ndarray, x1: float, y1: float, x2: float, y2: float) -> float:
        ix1, iy1 = max(0, int(x1)), max(0, int(y1))
        ix2, iy2 = min(w, int(x2)), min(h, int(y2))
        area = (ix2 - ix1) * (iy2 - iy1)
        if area <= 0:
            return 0.0
        s = integ[iy2, ix2] - integ[iy1, ix2] - integ[iy2, ix1] + integ[iy1, ix1]
        return float(s / area)

    best_score = -1.0
    best_box: Optional[Tuple[int, int, int, int]] = None

    for wf in (0.16, 0.20, 0.24, 0.28, 0.33):
        fw = int(w * wf)
        fh = int(fw * 1.25)
        if fh > h - 10 or fw > w - 10 or fw < 32:
            continue
        stride = max(10, fw // 12)
        for y in range(int(h * 0.08), h - fh - int(h * 0.05), stride):
            for x in range(int(w * 0.12), w - fw - int(w * 0.08), stride):
                skin_in = _box_mean(skin_int, x + fw * 0.12, y + fh * 0.10, x + fw * 0.88, y + fh * 0.90)
                if skin_in < 0.45:
                    continue

                # Center-surround check: hair/wall around top & sides must have lower skin density
                skin_top = _box_mean(skin_int, x + fw * 0.15, max(0, y - fh * 0.22), x + fw * 0.85, y)
                skin_left = _box_mean(skin_int, max(0, x - fw * 0.25), y + fh * 0.15, x, y + fh * 0.75)
                skin_right = _box_mean(skin_int, x + fw, y + fh * 0.15, min(w, x + fw * 1.25), y + fh * 0.75)
                surround = (skin_top + skin_left + skin_right) / 3.0
                if skin_in - surround < 0.12:
                    continue

                # Reject vertical stripe patterns such as curtains
                gx = _box_mean(sx_int, x + fw * 0.15, y + fh * 0.15, x + fw * 0.85, y + fh * 0.85)
                gy = _box_mean(sy_int, x + fw * 0.15, y + fh * 0.15, x + fw * 0.85, y + fh * 0.85)
                if gy < gx * 0.75:
                    continue

                # Vertical facial luminance signature: forehead & cheeks brighter than eye/brow & mouth bands
                l_forehead = _box_mean(gray_int, x + fw * 0.22, y + fh * 0.08, x + fw * 0.78, y + fh * 0.24)
                l_eyes = _box_mean(gray_int, x + fw * 0.18, y + fh * 0.28, x + fw * 0.82, y + fh * 0.46)
                l_cheeks = _box_mean(gray_int, x + fw * 0.18, y + fh * 0.48, x + fw * 0.82, y + fh * 0.68)
                l_mouth = _box_mean(gray_int, x + fw * 0.30, y + fh * 0.70, x + fw * 0.70, y + fh * 0.84)

                face_contrast = (l_forehead - l_eyes) + (l_cheeks - l_eyes) + 0.5 * (l_cheeks - l_mouth)
                if face_contrast < 12.0:
                    continue

                cx, cy = x + fw / 2.0, y + fh / 2.0
                center_w = max(0.5, 1.15 - float(np.hypot((cx - w * 0.5) / w, (cy - h * 0.48) / h)))
                score = (skin_in - surround) * face_contrast * (gy / (gx + 1.0)) * center_w * (fw / w)
                if score > best_score:
                    best_score = score
                    best_box = (int(x), int(y), int(fw), int(fh))

    return best_box


def _build_facial_region_masks(
    normalized: np.ndarray,
    img_gray: np.ndarray,
    raw_skin_mask: np.ndarray,
) -> Tuple[np.ndarray, Dict[str, np.ndarray], bool]:
    """Build 7 independent facial skin region masks using MediaPipe or OpenCV geometry fallback."""
    h, w = img_gray.shape
    region_names = (
        "forehead",
        "left_cheek",
        "right_cheek",
        "nose",
        "chin",
        "left_under_eye",
        "right_under_eye",
    )
    regions: Dict[str, np.ndarray] = {name: np.zeros((h, w), dtype=np.uint8) for name in region_names}
    face_oval_mask = np.zeros((h, w), dtype=np.uint8)
    exclude_mask = np.zeros((h, w), dtype=np.uint8)
    face_detected = False

    if HAS_MEDIAPIPE:
        try:
            with mp_face_mesh.FaceMesh(
                static_image_mode=True, max_num_faces=1, refine_landmarks=True, min_detection_confidence=0.5
            ) as face_mesh:
                rgb = cv2.cvtColor(normalized, cv2.COLOR_BGR2RGB)
                res = face_mesh.process(rgb)
                if res.multi_face_landmarks:
                    face_detected = True
                    lms = res.multi_face_landmarks[0].landmark

                    def pt(idx: int) -> Tuple[int, int]:
                        return int(np.clip(lms[idx].x * w, 0, w - 1)), int(np.clip(lms[idx].y * h, 0, h - 1))

                    oval_idx = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288,
                                397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
                                172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
                    cv2.fillPoly(face_oval_mask, [np.array([pt(i) for i in oval_idx], dtype=np.int32)], 255)

                    # Exclude eyes, eyebrows, and mouth from skin analysis
                    for poly_idx in (
                        [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7],
                        [362, 398, 384, 385, 386, 387, 388, 466, 263, 249, 390, 373, 374, 380, 381, 382],
                        [70, 63, 105, 66, 107, 55, 65, 52, 53, 46],
                        [300, 293, 334, 296, 336, 285, 295, 282, 283, 276],
                        [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146],
                    ):
                        cv2.fillPoly(exclude_mask, [np.array([pt(i) for i in poly_idx], dtype=np.int32)], 255)
                    exclude_mask = cv2.dilate(exclude_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=2)

                    region_polys = {
                        "forehead": [10, 338, 297, 332, 284, 251, 389, 356, 109, 67, 103, 54, 21, 162, 127],
                        "right_cheek": [123, 50, 117, 118, 147, 213, 192, 214, 207, 187],
                        "left_cheek": [352, 280, 346, 347, 376, 433, 416, 434, 427, 411],
                        "nose": [4, 5, 195, 197, 6, 122, 351, 168, 279, 49],
                        "chin": [152, 377, 400, 378, 379, 365, 397, 148, 176, 149, 150, 136, 172],
                        "right_under_eye": [33, 7, 163, 144, 145, 153, 154, 155, 133, 111, 117, 118, 119, 120, 121],
                        "left_under_eye": [362, 382, 381, 380, 374, 373, 390, 249, 263, 340, 346, 347, 348, 349, 350],
                    }
                    for rname, idxs in region_polys.items():
                        cv2.fillPoly(regions[rname], [np.array([pt(i) for i in idxs], dtype=np.int32)], 255)
        except Exception as e:
            logger.warning(f"Face mesh processing error: {e}")
            face_detected = False

    if not face_detected:
        box = _detect_face_box_from_skin(raw_skin_mask, img_gray)
        if box is None:
            # Fail safely: do not invent a face box or draw misleading background detections
            return np.zeros((h, w), dtype=np.uint8), regions, False

        fx, fy, fw, fh = box
        face_detected = True

        cx, cy = fx + fw // 2, fy + fh // 2
        cv2.ellipse(face_oval_mask, (cx, cy), (max(1, int(fw * 0.46)), max(1, int(fh * 0.49))), 0, 0, 360, 255, -1)

        # Exclude eye/brow bands, nostril base, and mouth band inside the detected face box
        cv2.ellipse(exclude_mask, (fx + int(fw * 0.30), fy + int(fh * 0.34)), (max(1, int(fw * 0.15)), max(1, int(fh * 0.10))), 0, 0, 360, 255, -1)
        cv2.ellipse(exclude_mask, (fx + int(fw * 0.70), fy + int(fh * 0.34)), (max(1, int(fw * 0.15)), max(1, int(fh * 0.10))), 0, 0, 360, 255, -1)
        cv2.ellipse(exclude_mask, (fx + int(fw * 0.50), fy + int(fh * 0.61)), (max(1, int(fw * 0.10)), max(1, int(fh * 0.05))), 0, 0, 360, 255, -1)
        cv2.ellipse(exclude_mask, (fx + int(fw * 0.50), fy + int(fh * 0.77)), (max(1, int(fw * 0.22)), max(1, int(fh * 0.08))), 0, 0, 360, 255, -1)

        def _box_region(rx1: float, ry1: float, rx2: float, ry2: float) -> np.ndarray:
            m = np.zeros((h, w), dtype=np.uint8)
            x1, y1 = max(0, fx + int(fw * rx1)), max(0, fy + int(fh * ry1))
            x2, y2 = min(w, fx + int(fw * rx2)), min(h, fy + int(fh * ry2))
            if x2 > x1 and y2 > y1:
                cv2.ellipse(m, ((x1 + x2) // 2, (y1 + y2) // 2), (max(1, (x2 - x1) // 2), max(1, (y2 - y1) // 2)), 0, 0, 360, 255, -1)
            return m

        regions["forehead"] = _box_region(0.22, 0.08, 0.78, 0.24)
        # Subject's perspective: viewer's left = subject's right; viewer's right = subject's left
        regions["right_under_eye"] = _box_region(0.18, 0.45, 0.40, 0.54)
        regions["left_under_eye"] = _box_region(0.60, 0.45, 0.82, 0.54)
        regions["right_cheek"] = _box_region(0.12, 0.55, 0.34, 0.74)
        regions["left_cheek"] = _box_region(0.66, 0.55, 0.88, 0.74)
        regions["nose"] = _box_region(0.42, 0.36, 0.58, 0.58)
        regions["chin"] = _box_region(0.34, 0.85, 0.66, 0.96)

    # Strictly restrict all regions to facial skin inside face_oval_mask, excluding eyes/mouth/dark hair
    non_hair = (img_gray > 50).astype(np.uint8) * 255
    face_skin_mask = cv2.bitwise_and(raw_skin_mask, face_oval_mask)
    face_skin_mask = cv2.bitwise_and(face_skin_mask, non_hair)
    face_skin_mask = cv2.bitwise_and(face_skin_mask, cv2.bitwise_not(exclude_mask))

    # If skin mask inside oval is sparse due to glare, fill small interior skin holes only
    k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    face_skin_mask = cv2.morphologyEx(face_skin_mask, cv2.MORPH_CLOSE, k5, iterations=1)
    face_skin_mask = cv2.bitwise_and(face_skin_mask, cv2.bitwise_not(exclude_mask))

    for rname in region_names:
        regions[rname] = cv2.bitwise_and(regions[rname], face_skin_mask)

    return face_skin_mask, regions, face_detected


def _build_smooth_display_regions(
    normalized: np.ndarray,
    img_gray: np.ndarray,
    fallback_regions: Dict[str, np.ndarray],
) -> Dict[str, np.ndarray]:
    """Build smooth, anatomically rounded 7-region masks for visual display only (clipped to face oval, excluding eyes/brows/mouth/hair)."""
    h, w = img_gray.shape
    region_names = (
        "forehead",
        "left_cheek",
        "right_cheek",
        "nose",
        "chin",
        "left_under_eye",
        "right_under_eye",
    )
    display: Dict[str, np.ndarray] = {name: np.zeros((h, w), dtype=np.uint8) for name in region_names}
    face_oval_mask = np.zeros((h, w), dtype=np.uint8)
    exclude_mask = np.zeros((h, w), dtype=np.uint8)
    used_mp = False

    if HAS_MEDIAPIPE:
        try:
            with mp_face_mesh.FaceMesh(
                static_image_mode=True, max_num_faces=1, refine_landmarks=True, min_detection_confidence=0.5
            ) as face_mesh:
                rgb = cv2.cvtColor(normalized, cv2.COLOR_BGR2RGB)
                res = face_mesh.process(rgb)
                if res.multi_face_landmarks:
                    used_mp = True
                    lms = res.multi_face_landmarks[0].landmark

                    def pt(idx: int) -> Tuple[int, int]:
                        return int(np.clip(lms[idx].x * w, 0, w - 1)), int(np.clip(lms[idx].y * h, 0, h - 1))

                    oval_idx = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288,
                                397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
                                172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
                    cv2.fillPoly(face_oval_mask, [np.array([pt(i) for i in oval_idx], dtype=np.int32)], 255)
                    # Erode oval slightly to stay safely inside hairline/jawline
                    face_oval_mask = cv2.erode(face_oval_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=1)

                    for poly_idx in (
                        [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7],
                        [362, 398, 384, 385, 386, 387, 388, 466, 263, 249, 390, 373, 374, 380, 381, 382],
                        [70, 63, 105, 66, 107, 55, 65, 52, 53, 46],
                        [300, 293, 334, 296, 336, 285, 295, 282, 283, 276],
                        [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146],
                    ):
                        cv2.fillPoly(exclude_mask, [np.array([pt(i) for i in poly_idx], dtype=np.int32)], 255)
                    exclude_mask = cv2.dilate(exclude_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)), iterations=2)

                    # Anatomical smooth display polygons (subject's perspective)
                    display_polys = {
                        "forehead": [10, 338, 297, 332, 284, 298, 333, 299, 337, 151, 108, 69, 104, 68, 54, 103, 67, 109],
                        "nose": [168, 417, 351, 419, 248, 281, 275, 440, 344, 278, 279, 49, 48, 115, 220, 45, 51, 196, 122, 193],
                        "right_under_eye": [33, 7, 163, 144, 145, 153, 154, 155, 133, 114, 121, 120, 119, 118, 117, 111, 228, 229, 230, 231, 232],
                        "left_under_eye": [362, 382, 381, 380, 374, 373, 390, 249, 263, 448, 449, 450, 451, 452, 350, 349, 348, 347, 346, 340, 343],
                        "right_cheek": [117, 118, 119, 100, 142, 203, 206, 216, 212, 214, 192, 213, 147, 123],
                        "left_cheek": [346, 347, 348, 329, 371, 423, 426, 436, 432, 434, 416, 433, 376, 352],
                        "chin": [18, 406, 424, 431, 394, 395, 369, 396, 175, 171, 140, 170, 211, 204, 194, 182],
                    }
                    for rname, idxs in display_polys.items():
                        cv2.fillPoly(display[rname], [np.array([pt(i) for i in idxs], dtype=np.int32)], 255)
        except Exception:
            used_mp = False

    if not used_mp:
        return fallback_regions

    non_hair = (img_gray > 45).astype(np.uint8) * 255
    valid_face = cv2.bitwise_and(face_oval_mask, non_hair)
    valid_face = cv2.bitwise_and(valid_face, cv2.bitwise_not(exclude_mask))

    # Smooth each region boundary cleanly and prevent cheek/under-eye overlap
    for rname in region_names:
        blurred = cv2.GaussianBlur(display[rname], (15, 15), 0)
        display[rname] = ((blurred > 110).astype(np.uint8) * 255)
        display[rname] = cv2.bitwise_and(display[rname], valid_face)

    under_eyes = cv2.bitwise_or(display["right_under_eye"], display["left_under_eye"])
    display["right_cheek"] = cv2.bitwise_and(display["right_cheek"], cv2.bitwise_not(under_eyes))
    display["left_cheek"] = cv2.bitwise_and(display["left_cheek"], cv2.bitwise_not(under_eyes))
    display["right_cheek"] = cv2.bitwise_and(display["right_cheek"], cv2.bitwise_not(display["nose"]))
    display["left_cheek"] = cv2.bitwise_and(display["left_cheek"], cv2.bitwise_not(display["nose"]))

    return display


def _filter_small_components(bool_mask: np.ndarray, min_area: int = 4) -> np.ndarray:
    """Keep connected components with area >= min_area while preserving fine 1-2px features."""
    raw = bool_mask.astype(np.uint8) * 255
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(raw)
    if num_labels <= 1:
        return np.zeros_like(raw)
    out = np.zeros_like(raw)
    for lbl in range(1, num_labels):
        if stats[lbl, cv2.CC_STAT_AREA] >= min_area:
            out[labels == lbl] = 255
    return out


def _analyze_region_biomarkers(
    l_chan: np.ndarray,
    a_chan: np.ndarray,
    l_diff: np.ndarray,
    tex_map: np.ndarray,
    region_mask: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Independently detect redness, texture/edges, and dark variations within a single facial region."""
    h, w = region_mask.shape
    empty = np.zeros((h, w), dtype=np.uint8)
    idx = region_mask > 0
    if int(np.count_nonzero(idx)) < 40:
        return empty, empty.copy(), empty.copy()

    # 1. Redness via LAB a* channel relative to this region's median baseline
    a_vals = a_chan[idx].astype(np.float32)
    med_a = float(np.median(a_vals))
    mad_a = float(np.median(np.abs(a_vals - med_a)))
    red_thresh = max(133.0, med_a + max(2.5, 2.0 * mad_a))
    red_bool = (a_chan.astype(np.float32) > red_thresh) & (l_chan > 45) & idx

    # 2. Texture & fine edge variations relative to region's local noise floor
    t_vals = tex_map[idx].astype(np.float32)
    med_t = float(np.median(t_vals))
    mad_t = float(np.median(np.abs(t_vals - med_t)))
    tex_thresh = max(4.5, med_t + max(2.5, 2.2 * mad_t))
    tex_bool = (tex_map.astype(np.float32) > tex_thresh) & (l_chan > 40) & idx

    # 3. Localized dark-area variations (illumination-invariant L_bg - L)
    d_vals = l_diff[idx].astype(np.float32)
    med_d = float(np.median(d_vals))
    mad_d = float(np.median(np.abs(d_vals - med_d)))
    dark_thresh = max(8.0, min(28.0, med_d + max(3.5, 2.2 * mad_d)))
    dark_bool = (l_diff.astype(np.float32) > dark_thresh) & (l_chan > 45) & idx

    red_mask = _filter_small_components(red_bool, min_area=4)
    tex_mask = _filter_small_components(tex_bool, min_area=4)
    dark_mask = _filter_small_components(dark_bool, min_area=4)

    return red_mask, tex_mask, dark_mask


def _render_facial_region_guides(
    base_img: np.ndarray,
    display_regions: Dict[str, np.ndarray],
    red_dilated: np.ndarray,
    edge_dilated: np.ndarray,
    dark_dilated: np.ndarray,
) -> np.ndarray:
    """Render subtle translucent 7-region fills, biomarker overlays on top, and fixed anatomical labels."""
    h, w, _ = base_img.shape
    # Target-inspired soft pastel BGR tints and border colors
    region_styles = {
        "forehead": ("Forehead", (220, 195, 200), (195, 170, 175)),
        "nose": ("Nose", (215, 210, 155), (180, 175, 125)),
        "right_under_eye": ("R. Under-Eye", (185, 220, 195), (150, 185, 160)),
        "left_under_eye": ("L. Under-Eye", (185, 220, 195), (150, 185, 160)),
        "right_cheek": ("R. Cheek", (165, 190, 235), (140, 165, 205)),
        "left_cheek": ("L. Cheek", (165, 190, 235), (140, 165, 205)),
        "chin": ("Chin", (155, 205, 235), (135, 180, 205)),
    }

    # 1. Subtle translucent fills for the 7 anatomical regions
    fill_layer = base_img.copy()
    for rname, (_, fill_color, _) in region_styles.items():
        rmask = display_regions.get(rname)
        if rmask is not None and cv2.countNonZero(rmask) >= 40:
            fill_layer[rmask > 0] = fill_color

    canvas = cv2.addWeighted(fill_layer, 0.28, base_img, 0.72, 0)

    # 2. Subtle smooth region borders
    border_layer = canvas.copy()
    label_positions: List[Tuple[str, int, int]] = []
    for rname, (label_text, _, border_color) in region_styles.items():
        rmask = display_regions.get(rname)
        if rmask is None or cv2.countNonZero(rmask) < 40:
            continue

        cnts, _ = cv2.findContours(rmask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cnts:
            continue

        cv2.drawContours(border_layer, cnts, -1, border_color, 1, cv2.LINE_AA)
        main_cnt = max(cnts, key=cv2.contourArea)
        m = cv2.moments(main_cnt)
        if m["m00"] > 0:
            cx = int(m["m10"] / m["m00"])
            cy = int(m["m01"] / m["m00"])
        else:
            bx, by, bw, bh = cv2.boundingRect(main_cnt)
            cx, cy = bx + bw // 2, by + bh // 2

        label_positions.append((label_text, cx, cy))

    canvas = cv2.addWeighted(border_layer, 0.55, canvas, 0.45, 0)

    # 3. Draw biomarker overlays ON TOP of the translucent fills so indicators stay clearly visible
    bio_layer = canvas.copy()
    bio_mask = cv2.bitwise_or(cv2.bitwise_or(edge_dilated, dark_dilated), red_dilated) > 0
    bio_layer[edge_dilated > 0] = [230, 200, 10]   # Cyan: texture/edge variations
    bio_layer[dark_dilated > 0] = [20, 210, 255]   # Orange: dark-area variations
    bio_layer[red_dilated > 0] = [120, 50, 240]    # Red / Magenta: redness indicators
    blended_bio = cv2.addWeighted(bio_layer, 0.65, canvas, 0.35, 0)
    canvas[bio_mask] = blended_bio[bio_mask]

    # 4. Fixed anatomical labels (never pushed across nose or onto opposite side)
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.34
    for text, cx, cy in label_positions:
        (tw, th), _ = cv2.getTextSize(text, font, font_scale, 1)
        tx = int(np.clip(cx - tw // 2, 4, max(4, w - tw - 4)))
        ty = int(np.clip(cy + th // 2, th + 4, h - 4))
        cv2.putText(canvas, text, (tx, ty), font, font_scale, (25, 28, 35), 2, cv2.LINE_AA)
        cv2.putText(canvas, text, (tx, ty), font, font_scale, (245, 248, 252), 1, cv2.LINE_AA)

    return canvas


def analyze_skin_cv(img: np.ndarray) -> Tuple[Dict[str, float], List[Dict[str, Any]], np.ndarray]:
    """
    Executes OpenCV & MediaPipe region-specific biomarker analysis on the facial image.
    Returns: (skin_metrics_dict, bounding_boxes_list, heatmap_image)
    """
    if img is None or img.size == 0:
        return {}, [], img

    h, w, _ = img.shape
    enhanced = enhance_image_quality(img)
    normalized = normalize_lighting(enhanced)
    quality = assess_image_quality(normalized)

    img_hsv = cv2.cvtColor(enhanced, cv2.COLOR_BGR2HSV)
    img_gray = cv2.cvtColor(normalized, cv2.COLOR_BGR2GRAY)
    raw_skin_mask = get_adaptive_skin_mask(img_hsv, enhanced)

    # Build 7 independent facial region masks clipped to facial skin
    face_skin_mask, region_masks, face_detected = _build_facial_region_masks(normalized, img_gray, raw_skin_mask)

    if not face_detected or cv2.countNonZero(face_skin_mask) < 100:
        empty_metrics = {
            "Acne": 0.0, "Pimples": 0.0, "Blackheads": 0.0, "Whiteheads": 0.0,
            "Pigmentation": 0.0, "Dark Spots": 0.0, "Tanning": 0.0,
            "Redness": 0.0, "Open Pores": 0.0, "Wrinkles": 0.0, "Uneven Skin Tone": 0.0,
        }
        return empty_metrics, [], img.copy()

    # Precompute LAB channels, illumination-invariant local darkness, and high-pass texture map
    lab = cv2.cvtColor(normalized, cv2.COLOR_BGR2LAB)
    l_chan, a_chan, _ = cv2.split(lab)
    l_bg = cv2.GaussianBlur(l_chan, (31, 31), 0)
    l_diff = cv2.subtract(l_bg, l_chan)
    l_smooth = cv2.medianBlur(l_chan, 9)
    tex_map = cv2.absdiff(l_chan, l_smooth)

    red_skin = np.zeros((h, w), dtype=np.uint8)
    edge_skin = np.zeros((h, w), dtype=np.uint8)
    dark_skin = np.zeros((h, w), dtype=np.uint8)

    # Analyze each of the 7 facial regions independently
    for rmask in region_masks.values():
        r_red, r_tex, r_dark = _analyze_region_biomarkers(l_chan, a_chan, l_diff, tex_map, rmask)
        red_skin = cv2.bitwise_or(red_skin, r_red)
        edge_skin = cv2.bitwise_or(edge_skin, r_tex)
        dark_skin = cv2.bitwise_or(dark_skin, r_dark)

    # Ensure detections are strictly inside facial skin
    red_skin = cv2.bitwise_and(red_skin, face_skin_mask)
    edge_skin = cv2.bitwise_and(edge_skin, face_skin_mask)
    dark_skin = cv2.bitwise_and(dark_skin, face_skin_mask)

    bounding_boxes: List[Dict[str, Any]] = []

    # A. Detect Acne & Pimples from redness in cheeks, chin, and forehead
    acne_zone = cv2.bitwise_or(
        cv2.bitwise_or(region_masks["left_cheek"], region_masks["right_cheek"]),
        cv2.bitwise_or(region_masks["chin"], region_masks["forehead"]),
    )
    target_acne = cv2.bitwise_and(red_skin, acne_zone)
    cnts_acne, _ = cv2.findContours(target_acne, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    acne_count = 0
    for cnt in sorted(cnts_acne, key=cv2.contourArea, reverse=True):
        area = cv2.contourArea(cnt)
        if 18 < area < 600:
            x, y, wb, hb = cv2.boundingRect(cnt)
            b_class = "Acne" if area > 85 else "Pimple"
            conf = float(np.clip(0.75 + (area / 550.0), 0.80, 0.95) * (0.7 + quality * 0.3))
            bounding_boxes.append({
                "x": int(max(0, x - 2)), "y": int(max(0, y - 2)),
                "w": int(min(w - x, wb + 4)), "h": int(min(h - y, hb + 4)),
                "class": b_class, "confidence": round(conf, 2)
            })
            acne_count += 1
            if acne_count >= 12:
                break

    # B. Detect Wrinkles / Fine Lines in forehead & under-eye regions
    wrinkle_zone = cv2.bitwise_or(
        region_masks["forehead"],
        cv2.bitwise_or(region_masks["left_under_eye"], region_masks["right_under_eye"]),
    )
    target_wrinkles = cv2.bitwise_and(edge_skin, wrinkle_zone)
    cnts_wrinkles, _ = cv2.findContours(target_wrinkles, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    wrinkle_count = 0
    for cnt in sorted(cnts_wrinkles, key=cv2.contourArea, reverse=True):
        x, y, wb, hb = cv2.boundingRect(cnt)
        if wb > 18 or hb > 18:
            conf = float(np.clip(0.70 + (max(wb, hb) / 110.0), 0.75, 0.92) * (0.7 + quality * 0.3))
            bounding_boxes.append({
                "x": int(x), "y": int(y), "w": int(wb), "h": int(hb),
                "class": "Wrinkle", "confidence": round(conf, 2)
            })
            wrinkle_count += 1
            if wrinkle_count >= 6:
                break

    # C. Detect Dark Spots & Pigmentation in cheeks, nose & under-eye regions
    spot_zone = cv2.bitwise_or(
        cv2.bitwise_or(region_masks["left_cheek"], region_masks["right_cheek"]),
        cv2.bitwise_or(
            region_masks["nose"],
            cv2.bitwise_or(region_masks["left_under_eye"], region_masks["right_under_eye"]),
        ),
    )
    target_spots = cv2.bitwise_and(dark_skin, spot_zone)
    cnts_spots, _ = cv2.findContours(target_spots, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    spot_count = 0
    for cnt in sorted(cnts_spots, key=cv2.contourArea, reverse=True):
        area = cv2.contourArea(cnt)
        if 20 < area < 500:
            x, y, wb, hb = cv2.boundingRect(cnt)
            b_class = "Dark Spot" if area < 90 else "Pigmentation"
            conf = float(np.clip(0.78 + (area / 450.0), 0.82, 0.94) * (0.7 + quality * 0.3))
            bounding_boxes.append({
                "x": int(x), "y": int(y), "w": int(wb), "h": int(hb),
                "class": b_class, "confidence": round(conf, 2)
            })
            spot_count += 1
            if spot_count >= 8:
                break

    # Calculate ratios and condition confidence scores over facial skin only
    total_skin = max(1, cv2.countNonZero(face_skin_mask))
    red_ratio = cv2.countNonZero(red_skin) / total_skin
    edge_ratio = cv2.countNonZero(edge_skin) / total_skin
    dark_ratio = cv2.countNonZero(dark_skin) / total_skin
    mean_val, std_dev = cv2.meanStdDev(img_gray, mask=face_skin_mask)
    uneven_score = float(np.clip(std_dev[0][0] / 45.0, 0.0, 0.95))

    has_acne = any(b['class'] in ['Acne', 'Pimple'] for b in bounding_boxes)
    has_wrinkles = any(b['class'] == 'Wrinkle' for b in bounding_boxes)
    has_spots = any(b['class'] in ['Dark Spot', 'Pigmentation'] for b in bounding_boxes)

    acne_base = float(np.clip(red_ratio * 8.0 * (1.15 if has_acne else 0.2), 0.0, 0.85))
    pimples_base = float(np.clip(red_ratio * 6.0 * (1.1 if has_acne else 0.2), 0.0, 0.80))
    wrinkles_base = float(np.clip(edge_ratio * 10.0 * (1.15 if has_wrinkles else 0.2), 0.0, 0.82))
    pigment_base = float(np.clip(dark_ratio * 8.0 * (1.15 if has_spots else 0.2), 0.0, 0.85))
    dark_base = float(np.clip(dark_ratio * 6.0 * (1.1 if has_spots else 0.2), 0.0, 0.80))

    skin_metrics = {
        "Acne": round(float(np.clip(acne_base, 0.0, 0.95)), 2),
        "Pimples": round(float(np.clip(pimples_base, 0.0, 0.92)), 2),
        "Blackheads": round(float(np.clip(dark_ratio * 6.0, 0.0, 0.65)), 2),
        "Whiteheads": round(float(np.clip(edge_ratio * 5.0, 0.0, 0.60)), 2),
        "Pigmentation": round(float(np.clip(pigment_base, 0.0, 0.94)), 2),
        "Dark Spots": round(float(np.clip(dark_base, 0.0, 0.92)), 2),
        "Tanning": round(float(np.clip((180 - mean_val[0][0]) / 160.0, 0.0, 0.70)), 2),
        "Redness": round(float(np.clip(red_ratio * 10.0, 0.0, 0.75)), 2),
        "Open Pores": round(float(np.clip(edge_ratio * 7.0, 0.0, 0.65)), 2),
        "Wrinkles": round(float(np.clip(wrinkles_base, 0.0, 0.93)), 2),
        "Uneven Skin Tone": round(float(np.clip(uneven_score * 0.5, 0.0, 0.70)), 2)
    }

    # Render smooth 7-region translucent style + biomarker overlays on top (no cluttered bounding boxes)
    red_dilated = cv2.bitwise_and(cv2.dilate(red_skin, np.ones((3, 3), np.uint8), iterations=1), face_skin_mask)
    edge_dilated = cv2.bitwise_and(cv2.dilate(edge_skin, np.ones((3, 3), np.uint8), iterations=1), face_skin_mask)
    dark_dilated = cv2.bitwise_and(cv2.dilate(dark_skin, np.ones((3, 3), np.uint8), iterations=1), face_skin_mask)

    display_regions = _build_smooth_display_regions(normalized, img_gray, region_masks)
    heatmap_img = _render_facial_region_guides(normalized, display_regions, red_dilated, edge_dilated, dark_dilated)

    return skin_metrics, bounding_boxes, heatmap_img


def get_severity_label(conf: float) -> str:
    if conf < 0.15:
        return "None"
    elif conf < 0.45:
        return "Mild"
    elif conf < 0.75:
        return "Moderate"
    return "Severe"


def analyze_hair_cv(img: np.ndarray) -> Dict[str, Dict[str, Any]]:
    """Analyzes hair and scalp image for dandruff, thinning, loss, oiliness, and dryness."""
    if img is None or img.size == 0:
        return {}

    h, w, _ = img.shape
    enhanced = enhance_image_quality(img)
    normalized = normalize_lighting(enhanced)
    quality = assess_image_quality(normalized)

    img_gray = cv2.cvtColor(normalized, cv2.COLOR_BGR2GRAY)
    img_hsv = cv2.cvtColor(normalized, cv2.COLOR_BGR2HSV)

    # 1. Scalp detection
    lower_scalp = np.array([0, 12, 130])
    upper_scalp = np.array([40, 60, 255])
    scalp_mask = cv2.inRange(img_hsv, lower_scalp, upper_scalp)
    kernel_scalp = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    scalp_mask = cv2.morphologyEx(scalp_mask, cv2.MORPH_OPEN, kernel_scalp, iterations=1)
    scalp_mask = cv2.morphologyEx(scalp_mask, cv2.MORPH_CLOSE, kernel_scalp, iterations=2)

    # 2. Dandruff flakes
    _, bright_spots = cv2.threshold(img_gray, 210, 255, cv2.THRESH_BINARY)
    bright_spots = cv2.morphologyEx(bright_spots, cv2.MORPH_OPEN, kernel_scalp, iterations=1)
    dandruff_mask = cv2.bitwise_and(bright_spots, scalp_mask)

    # 3. Oily scalp specular reflection
    lower_oil, upper_oil = np.array([0, 0, 225]), np.array([180, 30, 255])
    oil_mask = cv2.bitwise_and(cv2.inRange(img_hsv, lower_oil, upper_oil), scalp_mask)

    # 4. Dry hair cuticle roughness
    hair_mask = cv2.bitwise_not(scalp_mask)
    edges = np.uint8(np.absolute(cv2.Laplacian(img_gray, cv2.CV_64F)))
    _, edge_thresh = cv2.threshold(edges, 25, 255, cv2.THRESH_BINARY)
    hair_edges = cv2.bitwise_and(edge_thresh, hair_mask)

    total_px = h * w
    scalp_ratio = cv2.countNonZero(scalp_mask) / total_px
    dandruff_ratio = cv2.countNonZero(dandruff_mask) / total_px
    oil_ratio = cv2.countNonZero(oil_mask) / total_px
    hair_edge_ratio = cv2.countNonZero(hair_edges) / max(1, cv2.countNonZero(hair_mask))

    q_factor = 0.7 + quality * 0.3
    dandruff_conf = float(np.clip(dandruff_ratio * 20.0 * q_factor, 0.0, 0.80))
    thinning_conf = float(np.clip(scalp_ratio * 1.5 * q_factor, 0.0, 0.75))
    loss_conf = float(np.clip(scalp_ratio * 1.2 * q_factor, 0.0, 0.70))
    dryness_conf = float(np.clip(hair_edge_ratio * 0.4 * q_factor, 0.0, 0.65))
    oily_conf = float(np.clip(oil_ratio * 8.0 * q_factor, 0.0, 0.75))
    split_conf = float(np.clip(hair_edge_ratio * 0.3 * q_factor, 0.0, 0.55))
    receding_conf = float(np.clip(scalp_ratio * 1.0 * q_factor, 0.0, 0.65))

    return {
        "Dandruff": {"confidence": round(dandruff_conf, 2), "severity": get_severity_label(dandruff_conf)},
        "Hair Thinning": {"confidence": round(thinning_conf, 2), "severity": get_severity_label(thinning_conf)},
        "Hair Loss Indicators": {"confidence": round(loss_conf, 2), "severity": get_severity_label(loss_conf)},
        "Dry Hair": {"confidence": round(dryness_conf, 2), "severity": get_severity_label(dryness_conf)},
        "Oily Scalp": {"confidence": round(oily_conf, 2), "severity": get_severity_label(oily_conf)},
        "Split Ends": {"confidence": round(split_conf, 2), "severity": get_severity_label(split_conf)},
        "Receding Hairline": {"confidence": round(receding_conf, 2), "severity": get_severity_label(receding_conf)}
    }


def calculate_health_scores(skin_metrics: Dict[str, float], hair_metrics: Dict[str, Dict[str, Any]]) -> Tuple[int, int]:
    """Calculates weighted 0-100 Skin and Hair Health Scores."""
    skin_weights = {
        "Acne": 25, "Pimples": 20, "Blackheads": 10, "Whiteheads": 8, "Pigmentation": 15,
        "Dark Spots": 12, "Tanning": 10, "Redness": 15, "Open Pores": 8, "Wrinkles": 18, "Uneven Skin Tone": 12
    }
    skin_penalties = sum(skin_metrics.get(k, 0.0) * w for k, w in skin_weights.items())
    skin_score = int(np.clip(100 - (skin_penalties / sum(skin_weights.values()) * 100), 10, 100))

    hair_weights = {
        "Dandruff": 20, "Hair Thinning": 25, "Hair Loss Indicators": 30,
        "Dry Hair": 10, "Oily Scalp": 12, "Split Ends": 8, "Receding Hairline": 20
    }
    hair_penalties = sum(hair_metrics.get(k, {}).get("confidence", 0.0) * w for k, w in hair_weights.items())
    hair_score = int(np.clip(100 - (hair_penalties / sum(hair_weights.values()) * 100), 10, 100))

    return skin_score, hair_score


ANGLE_DEFINITIONS: List[Tuple[str, str]] = [
    ("front", "Front View"),
    ("left", "Left Profile"),
    ("right", "Right Profile"),
    ("hairline", "Hairline View"),
    ("top_scalp", "Top Scalp View"),
]

_SKIN_ANGLE_WEIGHTS: Dict[str, float] = {
    "front": 1.0,
    "left": 0.85,
    "right": 0.85,
    "hairline": 0.5,
}


def assess_angle_clarity(img: Optional[np.ndarray]) -> Tuple[bool, float, str]:
    """
    Evaluate whether an uploaded angle image is clear enough for reliable CV/ML analysis.
    Returns (is_clear, clarity_score_0_to_100, status_reason).
    """
    if img is None or not isinstance(img, np.ndarray) or img.size == 0:
        return False, 0.0, "Unreadable or empty image buffer."

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
    mean_brightness = float(np.mean(gray))
    std_dev = float(np.std(gray))
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    sharpness_norm = float(np.clip(lap_var / 150.0, 0.0, 1.0))
    contrast_norm = float(np.clip(std_dev / 25.0, 0.0, 1.0))
    exposure_norm = (
        0.0 if (mean_brightness < 20.0 or mean_brightness > 248.0)
        else float(np.clip(1.0 - abs(mean_brightness - 134.0) / 134.0, 0.25, 1.0))
    )
    clarity_score = round(float(np.clip((0.7 * sharpness_norm + 0.3 * contrast_norm) * exposure_norm * 100.0, 0.0, 100.0)), 1)

    if mean_brightness < 20.0:
        return False, min(clarity_score, 15.0), "Image is too dark / underexposed for reliable analysis."
    if mean_brightness > 248.0:
        return False, min(clarity_score, 15.0), "Image is overexposed / washed out for reliable analysis."
    if std_dev < 3.5:
        return False, min(clarity_score, 20.0), "Image lacks visible texture or detail (flat/blank frame)."
    if lap_var < 5.0:
        return False, min(clarity_score, 20.0), "Image is too blurry / out of focus for reliable analysis."

    return True, clarity_score, "Clear image suitable for analysis."


_MULTI_ANGLE_DETECTION_THRESHOLD = 0.15


def _classify_severity_local(conf: float) -> str:
    """Aligned with app.ml.labels.calculate_severity and get_severity_label thresholds."""
    if conf < 0.15:
        return "None"
    if conf < 0.45:
        return "Mild"
    if conf < 0.75:
        return "Moderate"
    return "Severe"


def _combine_condition_confidence(weighted_vals: List[Tuple[float, float]]) -> float:
    if not weighted_vals:
        return 0.0
    max_val = max(v for v, _ in weighted_vals)
    total_w = sum(w for _, w in weighted_vals)
    weighted_avg = (sum(v * w for v, w in weighted_vals) / total_w) if total_w > 0 else max_val
    return round(float(np.clip(0.6 * max_val + 0.4 * weighted_avg, 0.0, 0.99)), 2)


def analyze_multi_angle_scan(
    images_bundle: Dict[str, Optional[np.ndarray]],
    skin_fn: Optional[Callable[[np.ndarray], Tuple[Dict[str, float], List[Dict[str, Any]], np.ndarray]]] = None,
    hair_fn: Optional[Callable[[np.ndarray], Dict[str, Dict[str, Any]]]] = None,
) -> Dict[str, Any]:
    """
    Analyze all 5 canonical scan perspectives independently without inventing findings for
    missing or unclear images, then fuse & deduplicate findings with angle attribution.
    """
    skin_detector = skin_fn or analyze_skin_cv
    hair_detector = hair_fn or analyze_hair_cv

    normalized_images: Dict[str, Optional[np.ndarray]] = {
        "front": images_bundle.get("front"),
        "left": images_bundle.get("left") if images_bundle.get("left") is not None else images_bundle.get("left_profile"),
        "right": images_bundle.get("right") if images_bundle.get("right") is not None else images_bundle.get("right_profile"),
        "hairline": images_bundle.get("hairline"),
        "top_scalp": images_bundle.get("top_scalp"),
    }

    angles_report: Dict[str, Dict[str, Any]] = {}
    per_angle_skin: Dict[str, Dict[str, float]] = {}
    per_angle_hair: Dict[str, Dict[str, Dict[str, Any]]] = {}
    primary_boxes: List[Dict[str, Any]] = []
    primary_heatmap: Optional[np.ndarray] = None
    analyzed_skin_angles: List[str] = []
    analyzed_hair_angles: List[str] = []
    missing_angles: List[str] = []
    unclear_angles: List[Dict[str, str]] = []

    for angle_key, angle_label in ANGLE_DEFINITIONS:
        img = normalized_images.get(angle_key)
        if img is None:
            missing_angles.append(angle_label)
            angles_report[angle_key] = {
                "angle": angle_key,
                "label": angle_label,
                "status": "missing",
                "clarity_score": None,
                "clarity_reason": "No image uploaded for this angle.",
                "skin_findings": [],
                "hair_findings": [],
            }
            continue

        is_clear, clarity_score, clarity_reason = assess_angle_clarity(img)
        if not is_clear:
            unclear_angles.append({"angle": angle_key, "label": angle_label, "reason": clarity_reason})
            angles_report[angle_key] = {
                "angle": angle_key,
                "label": angle_label,
                "status": "unclear",
                "clarity_score": clarity_score,
                "clarity_reason": clarity_reason,
                "skin_findings": [],
                "hair_findings": [],
            }
            if angle_key == "front" and primary_heatmap is None:
                primary_heatmap = img.copy()
            continue

        s_metrics, s_boxes, s_heatmap = skin_detector(img)
        h_metrics = hair_detector(img)

        per_angle_hair[angle_key] = h_metrics
        analyzed_hair_angles.append(angle_key)

        if angle_key in _SKIN_ANGLE_WEIGHTS:
            per_angle_skin[angle_key] = s_metrics
            analyzed_skin_angles.append(angle_key)
            if angle_key == "front" or primary_heatmap is None:
                primary_boxes = s_boxes
                primary_heatmap = s_heatmap

        skin_findings = [
            {
                "condition": cond,
                "confidence": round(float(conf), 2),
                "severity": _classify_severity_local(float(conf)),
                "angle": angle_label,
            }
            for cond, conf in sorted(s_metrics.items(), key=lambda kv: kv[1], reverse=True)
            if float(conf) >= _MULTI_ANGLE_DETECTION_THRESHOLD and angle_key in _SKIN_ANGLE_WEIGHTS
        ]

        hair_findings = [
            {
                "condition": cond,
                "confidence": round(float(info.get("confidence", 0.0)), 2),
                "severity": info.get("severity") or _classify_severity_local(float(info.get("confidence", 0.0))),
                "angle": angle_label,
            }
            for cond, info in sorted(
                h_metrics.items(),
                key=lambda kv: float(kv[1].get("confidence", 0.0)),
                reverse=True,
            )
            if float(info.get("confidence", 0.0)) >= _MULTI_ANGLE_DETECTION_THRESHOLD
        ]

        angles_report[angle_key] = {
            "angle": angle_key,
            "label": angle_label,
            "status": "analyzed",
            "clarity_score": clarity_score,
            "clarity_reason": clarity_reason,
            "skin_findings": skin_findings,
            "hair_findings": hair_findings,
        }

    # Combine & deduplicate skin findings across clear facial angles
    skin_keys = [
        "Acne", "Pimples", "Blackheads", "Whiteheads", "Pigmentation",
        "Dark Spots", "Tanning", "Redness", "Open Pores", "Wrinkles", "Uneven Skin Tone",
    ]
    combined_skin_metrics: Dict[str, float] = {}
    combined_skin_findings: List[Dict[str, Any]] = []
    label_by_key = dict(ANGLE_DEFINITIONS)

    for cond in skin_keys:
        weighted_vals = [
            (float(per_angle_skin[k].get(cond, 0.0)), _SKIN_ANGLE_WEIGHTS[k])
            for k in analyzed_skin_angles
        ]
        combined_conf = _combine_condition_confidence(weighted_vals)
        combined_skin_metrics[cond] = combined_conf

        supporting = [
            label_by_key[k]
            for k in analyzed_skin_angles
            if float(per_angle_skin[k].get(cond, 0.0)) >= _MULTI_ANGLE_DETECTION_THRESHOLD
        ]
        if combined_conf >= _MULTI_ANGLE_DETECTION_THRESHOLD or supporting:
            scope = (
                "Multi-Angle Overlap" if len(supporting) >= 2
                else ("Angle-Specific" if len(supporting) == 1 else "Cross-Angle Aggregate")
            )
            combined_skin_findings.append({
                "condition": cond,
                "confidence": combined_conf,
                "severity": _classify_severity_local(combined_conf),
                "supporting_angles": supporting,
                "finding_scope": scope,
            })

    combined_skin_findings.sort(key=lambda item: item["confidence"], reverse=True)

    # Combine & deduplicate hair/scalp findings across all analyzed angles
    has_dedicated_scalp = ("top_scalp" in analyzed_hair_angles) or ("hairline" in analyzed_hair_angles)
    hair_weights: Dict[str, float] = {
        "top_scalp": 1.0,
        "hairline": 1.0,
        "left": 0.6,
        "right": 0.6,
        "front": 0.4 if has_dedicated_scalp else 1.0,
    }
    hair_keys = [
        "Dandruff", "Hair Thinning", "Hair Loss Indicators",
        "Dry Hair", "Oily Scalp", "Split Ends", "Receding Hairline",
    ]
    combined_hair_metrics: Dict[str, Dict[str, Any]] = {}
    combined_hair_findings: List[Dict[str, Any]] = []

    for cond in hair_keys:
        weighted_vals = [
            (float(per_angle_hair[k].get(cond, {}).get("confidence", 0.0)), hair_weights.get(k, 0.5))
            for k in analyzed_hair_angles
        ]
        combined_conf = _combine_condition_confidence(weighted_vals)
        best_type = "Normal"
        if analyzed_hair_angles:
            best_angle = max(
                analyzed_hair_angles,
                key=lambda k: float(per_angle_hair[k].get(cond, {}).get("confidence", 0.0)),
            )
            best_type = per_angle_hair[best_angle].get(cond, {}).get("type", "Normal")

        combined_hair_metrics[cond] = {
            "confidence": combined_conf,
            "severity": _classify_severity_local(combined_conf),
            "type": best_type,
        }

        supporting = [
            label_by_key[k]
            for k in analyzed_hair_angles
            if float(per_angle_hair[k].get(cond, {}).get("confidence", 0.0)) >= _MULTI_ANGLE_DETECTION_THRESHOLD
        ]
        if combined_conf >= _MULTI_ANGLE_DETECTION_THRESHOLD or supporting:
            scope = (
                "Multi-Angle Overlap" if len(supporting) >= 2
                else ("Angle-Specific" if len(supporting) == 1 else "Cross-Angle Aggregate")
            )
            combined_hair_findings.append({
                "condition": cond,
                "confidence": combined_conf,
                "severity": _classify_severity_local(combined_conf),
                "supporting_angles": supporting,
                "finding_scope": scope,
            })

    combined_hair_findings.sort(key=lambda item: item["confidence"], reverse=True)

    # Build concise, honest overall scalp/hair and skin assessments
    analyzed_labels = [label_by_key[k] for k in analyzed_hair_angles]
    unavailable_notes = []
    if missing_angles:
        unavailable_notes.append(f"Missing angles (not evaluated): {', '.join(missing_angles)}.")
    if unclear_angles:
        unclear_desc = ", ".join(f"{u['label']} ({u['reason']})" for u in unclear_angles)
        unavailable_notes.append(f"Unclear/low-quality angles excluded: {unclear_desc}.")

    if not analyzed_labels:
        overall_scalp_hair_assessment = (
            "No sufficiently clear images were available to evaluate scalp or hair conditions. "
            + " ".join(unavailable_notes)
        ).strip()
        overall_skin_assessment = (
            "No sufficiently clear images were available to evaluate facial skin conditions. "
            + " ".join(unavailable_notes)
        ).strip()
    else:
        if combined_hair_findings:
            top_hair_desc = "; ".join(
                f"{item['condition']} ({item['severity']}, {', '.join(item['supporting_angles'])})"
                for item in combined_hair_findings[:4]
            )
            scalp_note = (
                f"Evaluated across {len(analyzed_labels)} angle(s) ({', '.join(analyzed_labels)}). "
                f"Primary detected scalp/hair findings: {top_hair_desc}."
            )
        else:
            scalp_note = (
                f"Evaluated across {len(analyzed_labels)} angle(s) ({', '.join(analyzed_labels)}). "
                "No significant scalp or hair abnormalities exceeded detection thresholds in the clear views."
            )
        if not has_dedicated_scalp:
            scalp_note += " Note: Dedicated Hairline View and Top Scalp View were unavailable; crown and hairline coverage is limited."
        if unavailable_notes:
            scalp_note += " " + " ".join(unavailable_notes)
        overall_scalp_hair_assessment = scalp_note

        skin_labels = [label_by_key[k] for k in analyzed_skin_angles]
        if combined_skin_findings and skin_labels:
            top_skin_desc = "; ".join(
                f"{item['condition']} ({item['severity']}, {', '.join(item['supporting_angles'])})"
                for item in combined_skin_findings[:4]
            )
            skin_note = (
                f"Evaluated across {len(skin_labels)} facial/hairline angle(s) ({', '.join(skin_labels)}). "
                f"Primary detected skin findings: {top_skin_desc}."
            )
        elif skin_labels:
            skin_note = (
                f"Evaluated across {len(skin_labels)} facial/hairline angle(s) ({', '.join(skin_labels)}). "
                "No significant skin conditions exceeded detection thresholds in the clear views."
            )
        else:
            skin_note = "No clear facial angle was available for skin evaluation."
        if unavailable_notes:
            skin_note += " " + " ".join(unavailable_notes)
        overall_skin_assessment = skin_note

    if primary_heatmap is None:
        fallback_img = normalized_images.get("front")
        primary_heatmap = fallback_img.copy() if fallback_img is not None else np.zeros((200, 200, 3), dtype=np.uint8)

    return {
        "combined_skin_metrics": combined_skin_metrics,
        "combined_hair_metrics": combined_hair_metrics,
        "bounding_boxes": primary_boxes,
        "heatmap_img": primary_heatmap,
        "metadata": {
            "analyzed_angle_count": len(analyzed_labels),
            "analyzed_angles": analyzed_labels,
            "missing_angles": missing_angles,
            "unclear_angles": unclear_angles,
            "angles": angles_report,
            "combined_skin_findings": combined_skin_findings,
            "combined_hair_findings": combined_hair_findings,
            "overall_skin_assessment": overall_skin_assessment,
            "overall_scalp_hair_assessment": overall_scalp_hair_assessment,
            "regional_findings": analyze_regional_findings(normalized_images.get("front")),
        },
    }


def _classify_region_ratio_severity(ratio: float) -> Optional[str]:
    """Map region biomarker pixel ratio to Low, Mild, Moderate, or High (None if < 1.5%)."""
    if ratio < 0.015:
        return None
    if ratio < 0.04:
        return "Low"
    if ratio < 0.10:
        return "Mild"
    if ratio < 0.22:
        return "Moderate"
    return "High"


def analyze_regional_findings(img: Optional[np.ndarray]) -> List[Dict[str, Any]]:
    """
    Independently summarize biomarker variations across the 7 facial regions using
    existing region masks and thresholds without modifying heatmap or metric outputs.
    """
    region_order = [
        ("forehead", "Forehead"),
        ("left_under_eye", "Left Under-Eye"),
        ("right_under_eye", "Right Under-Eye"),
        ("left_cheek", "Left Cheek"),
        ("right_cheek", "Right Cheek"),
        ("nose", "Nose"),
        ("chin", "Chin"),
    ]

    if img is None or img.size == 0:
        return [
            {
                "region": key,
                "label": label,
                "status": "unable_to_assess",
                "findings": [],
                "summary": "Unable to assess",
            }
            for key, label in region_order
        ]

    enhanced = enhance_image_quality(img)
    normalized = normalize_lighting(enhanced)
    img_hsv = cv2.cvtColor(enhanced, cv2.COLOR_BGR2HSV)
    img_gray = cv2.cvtColor(normalized, cv2.COLOR_BGR2GRAY)
    raw_skin_mask = get_adaptive_skin_mask(img_hsv, enhanced)

    face_skin_mask, region_masks, face_detected = _build_facial_region_masks(normalized, img_gray, raw_skin_mask)
    if not face_detected or cv2.countNonZero(face_skin_mask) < 100:
        return [
            {
                "region": key,
                "label": label,
                "status": "unable_to_assess",
                "findings": [],
                "summary": "Unable to assess",
            }
            for key, label in region_order
        ]

    lab = cv2.cvtColor(normalized, cv2.COLOR_BGR2LAB)
    l_chan, a_chan, _ = cv2.split(lab)
    l_bg = cv2.GaussianBlur(l_chan, (31, 31), 0)
    l_diff = cv2.subtract(l_bg, l_chan)
    l_smooth = cv2.medianBlur(l_chan, 9)
    tex_map = cv2.absdiff(l_chan, l_smooth)

    results: List[Dict[str, Any]] = []
    for key, label in region_order:
        rmask = region_masks.get(key)
        region_px = int(cv2.countNonZero(rmask)) if rmask is not None else 0
        if region_px < 40:
            results.append({
                "region": key,
                "label": label,
                "status": "unable_to_assess",
                "findings": [],
                "summary": "Unable to assess",
            })
            continue

        r_red, r_tex, r_dark = _analyze_region_biomarkers(l_chan, a_chan, l_diff, tex_map, rmask)
        red_ratio = float(cv2.countNonZero(r_red)) / region_px
        tex_ratio = float(cv2.countNonZero(r_tex)) / region_px
        dark_ratio = float(cv2.countNonZero(r_dark)) / region_px

        findings: List[Dict[str, Any]] = []
        red_sev = _classify_region_ratio_severity(red_ratio)
        if red_sev:
            findings.append({
                "condition": "Redness Indicators",
                "severity": red_sev,
                "ratio": round(red_ratio, 3),
            })

        tex_sev = _classify_region_ratio_severity(tex_ratio)
        if tex_sev:
            tex_label = "Texture / Pore Indicators" if key in ("nose", "left_cheek", "right_cheek") else "Texture Variation"
            findings.append({
                "condition": tex_label,
                "severity": tex_sev,
                "ratio": round(tex_ratio, 3),
            })

        dark_sev = _classify_region_ratio_severity(dark_ratio)
        if dark_sev:
            dark_label = (
                "Dark Circles / Under-Eye Variation"
                if key in ("left_under_eye", "right_under_eye")
                else "Dark-Area Variation"
            )
            findings.append({
                "condition": dark_label,
                "severity": dark_sev,
                "ratio": round(dark_ratio, 3),
            })

        if findings:
            summary = "; ".join(f"{f['condition']} — {f['severity']}" for f in findings)
            status = "detected"
        else:
            summary = "No significant variation detected."
            status = "clear"

        results.append({
            "region": key,
            "label": label,
            "status": status,
            "region_pixels": region_px,
            "findings": findings,
            "summary": summary,
        })

    return results


def build_legacy_multi_angle_metadata(image_urls: Dict[str, Optional[str]]) -> Dict[str, Any]:
    """
    Constructs an honest multi-angle summary for historical scans created before
    per-angle breakdown persistence without inventing per-angle findings.
    """
    normalized_urls = {
        "front": image_urls.get("front"),
        "left": image_urls.get("left") or image_urls.get("left_profile"),
        "right": image_urls.get("right") or image_urls.get("right_profile"),
        "hairline": image_urls.get("hairline"),
        "top_scalp": image_urls.get("top_scalp"),
    }
    angles_report: Dict[str, Dict[str, Any]] = {}
    available_labels: List[str] = []
    missing_labels: List[str] = []

    for angle_key, angle_label in ANGLE_DEFINITIONS:
        has_img = bool(normalized_urls.get(angle_key))
        if has_img:
            available_labels.append(angle_label)
            angles_report[angle_key] = {
                "angle": angle_key,
                "label": angle_label,
                "status": "legacy_recorded",
                "clarity_score": None,
                "clarity_reason": "Historical scan recorded prior to per-angle breakdown tracking.",
                "skin_findings": [],
                "hair_findings": [],
            }
        else:
            missing_labels.append(angle_label)
            angles_report[angle_key] = {
                "angle": angle_key,
                "label": angle_label,
                "status": "missing",
                "clarity_score": None,
                "clarity_reason": "No image uploaded for this angle.",
                "skin_findings": [],
                "hair_findings": [],
            }

    return {
        "analyzed_angle_count": len(available_labels),
        "analyzed_angles": available_labels,
        "missing_angles": missing_labels,
        "unclear_angles": [],
        "angles": angles_report,
        "combined_skin_findings": [],
        "combined_hair_findings": [],
        "overall_skin_assessment": (
            f"Historical scan summary across {len(available_labels)} stored view(s): "
            f"{', '.join(available_labels) or 'None'}. Per-angle breakdown was not stored for this legacy scan."
        ),
        "overall_scalp_hair_assessment": (
            f"Historical scan summary across {len(available_labels)} stored view(s): "
            f"{', '.join(available_labels) or 'None'}. Per-angle scalp/hair breakdown was not stored for this legacy scan."
        ),
    }
