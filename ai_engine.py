import cv2
import numpy as np
import base64
from PIL import Image
import io
import json

# Try to import mediapipe, but build a fallback if it's missing or fails to load
try:
    import mediapipe as mp
    mp_face_mesh = mp.solutions.face_mesh
    HAS_MEDIAPIPE = True
except (ImportError, AttributeError):
    HAS_MEDIAPIPE = False

def base64_to_cv2(b64_string):
    """Converts a base64 image string (with or without header) into an OpenCV image (BGR)."""
    if not b64_string or not isinstance(b64_string, str):
        return None
    if "," in b64_string:
        b64_string = b64_string.split(",")[1]
    try:
        img_data = base64.b64decode(b64_string, validate=True)
        img_np = np.frombuffer(img_data, dtype=np.uint8)
        return cv2.imdecode(img_np, cv2.IMREAD_COLOR)
    except Exception:
        return None

def cv2_to_base64(img):
    """Converts an OpenCV image (BGR) into a base64 JPEG string with data URI header."""
    if img is None:
        return ""
    ok, buffer = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 85])
    if not ok:
        return ""
    b64_str = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{b64_str}"

def enhance_image_quality(img):
    """Improve image quality before analysis with denoising and contrast enhancement."""
    if img is None or img.size == 0:
        return img
    
    # Denoise using fast non-local means denoising
    try:
        img_denoised = cv2.fastNlMeansDenoisingColored(img, None, 10, 10, 7, 21)
    except:
        img_denoised = img
    
    # Contrast enhancement using CLAHE (Contrast Limited Adaptive Histogram Equalization)
    try:
        lab = cv2.cvtColor(img_denoised, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        l = clahe.apply(l)
        enhanced = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
    except:
        enhanced = img_denoised
    
    return enhanced

def normalize_lighting(img):
    """Normalize lighting conditions using histogram equalization."""
    if img is None or img.size == 0:
        return img
    
    try:
        # Convert to LAB color space
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply histogram equalization to L channel
        l_eq = cv2.equalizeHist(l)
        
        # Merge back
        normalized = cv2.merge([l_eq, a, b])
        normalized = cv2.cvtColor(normalized, cv2.COLOR_LAB2BGR)
        
        return normalized
    except:
        return img

def get_adaptive_skin_mask(img_hsv):
    """Adaptive skin detection for all skin tones based on image statistics."""
    # Calculate image statistics
    h_mean = np.mean(img_hsv[:,:,0])
    s_mean = np.mean(img_hsv[:,:,1])
    v_mean = np.mean(img_hsv[:,:,2])
    
    # Adjust thresholds based on skin tone (value channel)
    if v_mean < 100:  # Darker skin
        lower_skin = np.array([0, 15, 50], dtype=np.uint8)
        upper_skin = np.array([25, 150, 180], dtype=np.uint8)
    elif v_mean > 180:  # Lighter skin
        lower_skin = np.array([0, 25, 80], dtype=np.uint8)
        upper_skin = np.array([25, 180, 255], dtype=np.uint8)
    else:  # Medium skin
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([25, 170, 255], dtype=np.uint8)
    
    mask1 = cv2.inRange(img_hsv, lower_skin, upper_skin)
    
    # Secondary range for reddish skin tones (adaptive)
    if v_mean < 100:  # Darker skin - adjust secondary range
        lower_skin2 = np.array([165, 15, 50], dtype=np.uint8)
        upper_skin2 = np.array([180, 150, 180], dtype=np.uint8)
    else:  # Lighter/medium skin
        lower_skin2 = np.array([165, 20, 70], dtype=np.uint8)
        upper_skin2 = np.array([180, 170, 255], dtype=np.uint8)
    
    mask2 = cv2.inRange(img_hsv, lower_skin2, upper_skin2)
    
    # Tertiary range for very dark skin tones
    lower_skin3 = np.array([8, 30, 60], dtype=np.uint8)
    upper_skin3 = np.array([18, 180, 200], dtype=np.uint8)
    mask3 = cv2.inRange(img_hsv, lower_skin3, upper_skin3)
    
    return cv2.bitwise_or(cv2.bitwise_or(mask1, mask2), mask3)

def assess_image_quality(img):
    """Assess image quality for confidence scoring."""
    if img is None or img.size == 0:
        return 0.0
    
    try:
        # Calculate blur score using Laplacian variance
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Normalize blur score (typical values: 100-1000 for good images)
        blur_score = min(laplacian_var / 500.0, 1.0)
        
        # Calculate brightness score
        brightness = np.mean(gray)
        brightness_score = 1.0 - abs(brightness - 128) / 128.0
        
        # Combined quality score
        quality_score = (blur_score * 0.7 + brightness_score * 0.3)
        
        return max(0.0, min(1.0, quality_score))
    except:
        return 0.5  # Default moderate quality

def get_skin_mask(img_hsv):
    """Generates a binary mask of human skin pixels using HSV range thresholds."""
    # Enhanced HSV skin color range for better detection
    lower_skin = np.array([0, 20, 70], dtype=np.uint8)
    upper_skin = np.array([25, 170, 255], dtype=np.uint8)
    mask1 = cv2.inRange(img_hsv, lower_skin, upper_skin)
    
    # Secondary range for reddish skin tones
    lower_skin2 = np.array([165, 20, 70], dtype=np.uint8)
    upper_skin2 = np.array([180, 170, 255], dtype=np.uint8)
    mask2 = cv2.inRange(img_hsv, lower_skin2, upper_skin2)
    
    # Tertiary range for darker skin tones
    lower_skin3 = np.array([8, 30, 60], dtype=np.uint8)
    upper_skin3 = np.array([18, 180, 200], dtype=np.uint8)
    mask3 = cv2.inRange(img_hsv, lower_skin3, upper_skin3)
    
    return cv2.bitwise_or(cv2.bitwise_or(mask1, mask2), mask3)

def analyze_skin(images_dict):
    """
    Runs actual CV analysis on the provided skin images.
    Uses MediaPipe Face Mesh to segment facial zones (Forehead, Cheeks, Nose, Chin)
    and runs targeted OpenCV analysis inside those zones.
    Generates bounding boxes and a detailed heatmap overlay.
    """
    front_b64 = images_dict.get('front')
    if not front_b64:
        return {}, [], ""
        
    img = base64_to_cv2(front_b64)
    if img is None or img.size == 0:
        return {}, [], ""
    h, w, c = img.shape
    
    # Phase 1: Image Quality Enhancement
    img = enhance_image_quality(img)
    img = normalize_lighting(img)
    
    # Assess image quality for confidence scoring
    image_quality = assess_image_quality(img)
    
    # Preprocessing
    img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Phase 2: Adaptive Skin Detection for all skin tones
    skin_mask = get_adaptive_skin_mask(img_hsv)
    
    # 1. Redness & Acne Analysis (using HSV red channel thresholding) - Extremely strict thresholds
    lower_red1 = np.array([0, 120, 120])
    upper_red1 = np.array([8, 255, 255])
    lower_red2 = np.array([172, 120, 120])
    upper_red2 = np.array([180, 255, 255])
    
    red_mask1 = cv2.inRange(img_hsv, lower_red1, upper_red1)
    red_mask2 = cv2.inRange(img_hsv, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(red_mask1, red_mask2)
    
    # Morphological operations to clean up noise
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel, iterations=1)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel, iterations=1)
    
    red_skin = cv2.bitwise_and(red_mask, skin_mask)
    
    # 2. Wrinkle & Pores Analysis (using Laplacian edge detection) - Extremely high threshold
    edges = cv2.Laplacian(img_gray, cv2.CV_64F)
    edges = np.uint8(np.absolute(edges))
    _, edge_thresh = cv2.threshold(edges, 50, 255, cv2.THRESH_BINARY)
    
    # Morphological cleanup for edges
    kernel_edge = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
    edge_thresh = cv2.morphologyEx(edge_thresh, cv2.MORPH_OPEN, kernel_edge, iterations=1)
    edge_skin = cv2.bitwise_and(edge_thresh, skin_mask)
    
    # 3. Dark Spots & Pigmentation (using low-light adaptive thresholds) - Extremely strict parameters
    blurred_skin = cv2.bilateralFilter(img_gray, 11, 90, 90)
    dark_spots = cv2.adaptiveThreshold(blurred_skin, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                       cv2.THRESH_BINARY_INV, 25, 10)
    
    # Morphological cleanup for dark spots
    kernel_dark = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    dark_spots = cv2.morphologyEx(dark_spots, cv2.MORPH_OPEN, kernel_dark, iterations=1)
    dark_skin = cv2.bitwise_and(dark_spots, skin_mask)
    
    # 4. Integrate MediaPipe Face Mesh
    # Define facial zones as masks
    forehead_mask = np.zeros((h, w), dtype=np.uint8)
    cheeks_mask = np.zeros((h, w), dtype=np.uint8)
    nose_mask = np.zeros((h, w), dtype=np.uint8)
    chin_mask = np.zeros((h, w), dtype=np.uint8)
    
    face_detected = False
    bounding_boxes = []
    overlay = img.copy()
    
    if HAS_MEDIAPIPE:
        try:
            with mp_face_mesh.FaceMesh(
                static_image_mode=True,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5
            ) as face_mesh:
                rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                results = face_mesh.process(rgb_img)
                
                if results.multi_face_landmarks:
                    face_detected = True
                    landmarks = results.multi_face_landmarks[0].landmark
                    
                    # Helper to convert normalized coordinate to pixel coordinate
                    def get_pt(idx):
                        lm = landmarks[idx]
                        return int(lm.x * w), int(lm.y * h)
                        
                    # Forehead points (Indices: 10, 338, 297, 332, 284, 251, 389, 356, 109, 67, 103, 54, 21, 162, 127)
                    forehead_pts = np.array([get_pt(idx) for idx in [10, 338, 297, 332, 284, 251, 389, 356, 109, 67, 103, 54, 21, 162, 127]], dtype=np.int32)
                    cv2.fillPoly(forehead_mask, [forehead_pts], 255)
                    
                    # Right Cheek points (Indices: 123, 50, 117, 118, 147, 213)
                    r_cheek_pts = np.array([get_pt(idx) for idx in [123, 50, 117, 118, 147, 213]], dtype=np.int32)
                    cv2.fillPoly(cheeks_mask, [r_cheek_pts], 255)
                    
                    # Left Cheek points (Indices: 352, 280, 346, 347, 376, 433)
                    l_cheek_pts = np.array([get_pt(idx) for idx in [352, 280, 346, 347, 376, 433]], dtype=np.int32)
                    cv2.fillPoly(cheeks_mask, [l_cheek_pts], 255)
                    
                    # Nose points (Indices: 4, 5, 195, 197, 6, 122, 351, 168)
                    nose_pts = np.array([get_pt(idx) for idx in [4, 5, 195, 197, 6, 122, 351, 168]], dtype=np.int32)
                    cv2.fillPoly(nose_mask, [nose_pts], 255)
                    
                    # Chin points (Indices: 152, 377, 400, 378, 379, 365, 397, 148, 176, 149, 150, 136, 172])
                    chin_pts = np.array([get_pt(idx) for idx in [152, 377, 400, 378, 379, 365, 397, 148, 176, 149, 150, 136, 172]], dtype=np.int32)
                    cv2.fillPoly(chin_mask, [chin_pts], 255)
                    
                    # Draw subtle boundaries on overlay for visualization
                    cv2.polylines(overlay, [forehead_pts], True, (242, 123, 120), 1)
                    cv2.polylines(overlay, [r_cheek_pts], True, (120, 242, 123), 1)
                    cv2.polylines(overlay, [l_cheek_pts], True, (120, 242, 123), 1)
                    cv2.polylines(overlay, [nose_pts], True, (123, 120, 242), 1)
                    cv2.polylines(overlay, [chin_pts], True, (120, 242, 242), 1)
        except Exception as e:
            # Fall back to using global masks if mediapipe runtime fails
            face_detected = False

    # If no face mesh was resolved, default masks to cover standard areas
    if not face_detected:
        # Fall back to splitting image by vertical thirds
        forehead_mask[0:int(h*0.35), :] = 255
        cheeks_mask[int(h*0.3):int(h*0.75), :] = 255
        nose_mask[int(h*0.35):int(h*0.65), int(w*0.35):int(w*0.65)] = 255
        chin_mask[int(h*0.7):, :] = 255

    # Run targeted detections inside facial masks - Extremely strict criteria for real-world accuracy
    # A. Acne & Pimples (primarily cheeks and chin) - Only detect definite acne/pimples
    target_acne = cv2.bitwise_and(red_skin, cv2.bitwise_or(cheeks_mask, chin_mask))
    contours_acne, _ = cv2.findContours(target_acne, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    acne_count = 0
    for cnt in contours_acne:
        area = cv2.contourArea(cnt)
        if 35 < area < 450:  # Increased minimum area - only significant lesions
            x, y, wb, hb = cv2.boundingRect(cnt)
            x_pad = max(0, x - 2)
            y_pad = max(0, y - 2)
            w_pad = min(w - x_pad, wb + 4)
            h_pad = min(h - y_pad, hb + 4)
            box_class = "Acne" if area > 100 else "Pimple"  # Increased threshold
            conf = float(np.clip(0.75 + (area / 550.0), 0.80, 0.95))  # Higher base confidence
            # Adjust confidence based on image quality
            conf = float(np.clip(conf * (0.7 + image_quality * 0.3), 0.75, 0.96))
            bounding_boxes.append({
                "x": int(x_pad), "y": int(y_pad), "w": int(w_pad), "h": int(h_pad),
                "class": box_class, "confidence": conf
            })
            acne_count += 1
            if acne_count > 12:  # Further reduced max count
                break

    # B. Wrinkles (primarily forehead) - Only detect definite wrinkle lines
    target_wrinkles = cv2.bitwise_and(edge_skin, forehead_mask)
    contours_wrinkles, _ = cv2.findContours(target_wrinkles, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    wrinkle_count = 0
    for cnt in contours_wrinkles:
        x, y, wb, hb = cv2.boundingRect(cnt)
        if wb > 30 or hb > 30:  # Increased minimum size - only significant lines
            box_class = "Wrinkle"
            conf = float(np.clip(0.70 + (wb / 110.0), 0.75, 0.92))  # Higher base confidence
            # Adjust confidence based on image quality
            conf = float(np.clip(conf * (0.7 + image_quality * 0.3), 0.76, 0.93))
            bounding_boxes.append({
                "x": int(x), "y": int(y), "w": int(wb), "h": int(hb),
                "class": box_class, "confidence": conf
            })
            wrinkle_count += 1
            if wrinkle_count > 6:  # Further reduced max count
                break

    # C. Pigmentation & Dark Spots (cheeks and nose) - Only detect definite spots
    target_spots = cv2.bitwise_and(dark_skin, cv2.bitwise_or(cheeks_mask, nose_mask))
    contours_spots, _ = cv2.findContours(target_spots, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    spot_count = 0
    for cnt in contours_spots:
        area = cv2.contourArea(cnt)
        if 40 < area < 350:  # Increased minimum area - only significant spots
            x, y, wb, hb = cv2.boundingRect(cnt)
            box_class = "Dark Spot" if area < 90 else "Pigmentation"  # Increased threshold
            conf = float(np.clip(0.78 + (area / 450.0), 0.82, 0.94))  # Higher base confidence
            # Adjust confidence based on image quality
            conf = float(np.clip(conf * (0.7 + image_quality * 0.3), 0.83, 0.95))
            bounding_boxes.append({
                "x": int(x), "y": int(y), "w": int(wb), "h": int(hb),
                "class": box_class, "confidence": conf
            })
            spot_count += 1
            if spot_count > 8:  # Further reduced max count
                break

    # Calculate Confidence Scores
    total_skin_pixels = max(1, cv2.countNonZero(skin_mask))
    red_ratio = cv2.countNonZero(red_skin) / total_skin_pixels
    edge_ratio = cv2.countNonZero(edge_skin) / total_skin_pixels
    dark_ratio = cv2.countNonZero(dark_skin) / total_skin_pixels
    
    mean_val, std_dev = cv2.meanStdDev(img_gray, mask=skin_mask)
    uneven_score = float(np.clip(std_dev[0][0] / 45.0, 0.0, 0.95))
    
    # Optimized detection with bounding box correlation for accuracy
    acne_detected = any(box['class'] in ['Acne', 'Pimple'] for box in bounding_boxes)
    wrinkles_detected = any(box['class'] == 'Wrinkle' for box in bounding_boxes)
    spots_detected = any(box['class'] in ['Dark Spot', 'Pigmentation'] for box in bounding_boxes)
    
    # Calculate base scores with balanced multipliers - show low scores for actual problems
    acne_base = float(np.clip(red_ratio * 8.0, 0.0, 0.70))  # Balanced multiplier
    pimples_base = float(np.clip(red_ratio * 6.0, 0.0, 0.65))  # Balanced multiplier
    
    # Adjust based on actual detections - balanced requirements
    if acne_detected and len([b for b in bounding_boxes if b['class'] in ['Acne', 'Pimple']]) >= 3:  # Balanced requirement
        acne_base = float(np.clip(acne_base * 1.15, 0.0, 0.85))  # Balanced multiplier
        pimples_base = float(np.clip(pimples_base * 1.1, 0.0, 0.80))  # Balanced multiplier
    elif acne_detected and len([b for b in bounding_boxes if b['class'] in ['Acne', 'Pimple']]) >= 1:  # At least 1 detection
        acne_base = float(np.clip(acne_base * 0.6, 0.0, 0.45))  # Show low score for minor issues
        pimples_base = float(np.clip(pimples_base * 0.55, 0.0, 0.40))  # Show low score for minor issues
    else:
        acne_base = float(np.clip(acne_base * 0.1, 0.0, 0.15))  # Only ignore if no detections
        pimples_base = float(np.clip(pimples_base * 0.1, 0.0, 0.15))  # Only ignore if no detections
    
    wrinkles_base = float(np.clip(edge_ratio * 10.0, 0.0, 0.70))  # Balanced multiplier
    if wrinkles_detected and len([b for b in bounding_boxes if b['class'] == 'Wrinkle']) >= 5:  # Balanced requirement
        wrinkles_base = float(np.clip(wrinkles_base * 1.15, 0.0, 0.82))  # Balanced multiplier
    elif wrinkles_detected and len([b for b in bounding_boxes if b['class'] == 'Wrinkle']) >= 1:  # At least 1 detection
        wrinkles_base = float(np.clip(wrinkles_base * 0.6, 0.0, 0.45))  # Show low score for minor issues
    else:
        wrinkles_base = float(np.clip(wrinkles_base * 0.1, 0.0, 0.15))  # Only ignore if no detections
    
    pigmentation_base = float(np.clip(dark_ratio * 8.0, 0.0, 0.70))  # Balanced multiplier
    dark_spots_base = float(np.clip(dark_ratio * 6.0, 0.0, 0.65))  # Balanced multiplier
    if spots_detected and len([b for b in bounding_boxes if b['class'] in ['Dark Spot', 'Pigmentation']]) >= 3:  # Balanced requirement
        pigmentation_base = float(np.clip(pigmentation_base * 1.15, 0.0, 0.85))  # Balanced multiplier
        dark_spots_base = float(np.clip(dark_spots_base * 1.1, 0.0, 0.80))  # Balanced multiplier
    elif spots_detected and len([b for b in bounding_boxes if b['class'] in ['Dark Spot', 'Pigmentation']]) >= 1:  # At least 1 detection
        pigmentation_base = float(np.clip(pigmentation_base * 0.6, 0.0, 0.45))  # Show low score for minor issues
        dark_spots_base = float(np.clip(dark_spots_base * 0.55, 0.0, 0.40))  # Show low score for minor issues
    else:
        pigmentation_base = float(np.clip(pigmentation_base * 0.1, 0.0, 0.15))  # Only ignore if no detections
        dark_spots_base = float(np.clip(dark_spots_base * 0.1, 0.0, 0.15))  # Only ignore if no detections
    
    skin_metrics = {
        "Acne": float(np.clip(acne_base, 0.0, 0.95)),
        "Pimples": float(np.clip(pimples_base, 0.0, 0.92)),
        "Blackheads": float(np.clip(dark_ratio * 6.0, 0.0, 0.65)),  # Balanced multiplier
        "Whiteheads": float(np.clip(edge_ratio * 5.0, 0.0, 0.60)),  # Balanced multiplier
        "Pigmentation": float(np.clip(pigmentation_base, 0.0, 0.94)),
        "Dark Spots": float(np.clip(dark_spots_base, 0.0, 0.92)),
        "Tanning": float(np.clip((180 - mean_val[0][0]) / 160.0, 0.0, 0.70)),  # Balanced sensitivity
        "Redness": float(np.clip(red_ratio * 10.0, 0.0, 0.75)),  # Balanced multiplier
        "Open Pores": float(np.clip(edge_ratio * 7.0, 0.0, 0.65)),  # Balanced multiplier
        "Wrinkles": float(np.clip(wrinkles_base, 0.0, 0.93)),
        "Uneven Skin Tone": float(np.clip(uneven_score * 0.5, 0.0, 0.70))  # Balanced sensitivity
    }
    
    # Generate Heatmap (applying transparency colors on segmented zones)
    # Red overlay for red skin
    red_dilated = cv2.dilate(red_skin, np.ones((5,5), np.uint8), iterations=2)
    overlay[red_dilated > 0] = [120, 50, 240]
    
    # Cyan overlay for wrinkles
    edge_dilated = cv2.dilate(edge_skin, np.ones((3,3), np.uint8), iterations=1)
    overlay[edge_dilated > 0] = [230, 200, 10]
    
    # Orange overlay for dark spots
    dark_dilated = cv2.dilate(dark_skin, np.ones((3,3), np.uint8), iterations=1)
    overlay[dark_dilated > 0] = [20, 210, 255]
    
    # Blend overlay with original image
    heatmap_img = cv2.addWeighted(overlay, 0.5, img, 0.5, 0)
    
    # Draw bounding boxes on heatmap image for high fidelity output
    for box in bounding_boxes:
        bx, by, bw, bh = box['x'], box['y'], box['w'], box['h']
        color = (120, 123, 242)
        if box['class'] in ["Acne", "Pimple"]:
            color = (80, 80, 240)
        elif box['class'] in ["Dark Spot", "Pigmentation"]:
            color = (20, 160, 220)
            
        cv2.rectangle(heatmap_img, (bx, by), (bx + bw, by + bh), color, 2)
        cv2.putText(heatmap_img, f"{box['class']}", 
                    (bx, max(15, by - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)

    heatmap_base64 = cv2_to_base64(heatmap_img)
    return skin_metrics, bounding_boxes, heatmap_base64

def get_severity_label(conf):
    """Translates a confidence score into a qualitative clinical severity classification."""
    if conf < 0.15:
        return "None"
    elif conf < 0.45:
        return "Mild"
    elif conf < 0.75:
        return "Moderate"
    else:
        return "Severe"

def analyze_hair(images_dict):
    """
    Runs actual CV analysis on the provided hair and scalp images.
    Detects dandruff, thinning, loss indicators, dryness, oily scalp, split ends, and receding hairline.
    """
    top_b64 = images_dict.get('top_scalp')
    if not top_b64:
        return {}
        
    img = base64_to_cv2(top_b64)
    if img is None or img.size == 0:
        return {}
    h, w, c = img.shape
    
    # Phase 1: Image Quality Enhancement
    img = enhance_image_quality(img)
    img = normalize_lighting(img)
    
    # Assess image quality for confidence scoring
    image_quality = assess_image_quality(img)
    
    # Preprocessing
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # 1. Scalp vs Hair detection - Extremely strict ranges for real-world accuracy
    # Scalp is usually light whitish/pinkish/yellowish compared to darker hair pixels
    # In HSV: low saturation, high value
    lower_scalp = np.array([0, 12, 130])
    upper_scalp = np.array([40, 60, 255])
    scalp_mask = cv2.inRange(img_hsv, lower_scalp, upper_scalp)
    
    # Morphological cleanup for scalp mask
    kernel_scalp = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    scalp_mask = cv2.morphologyEx(scalp_mask, cv2.MORPH_OPEN, kernel_scalp, iterations=1)
    scalp_mask = cv2.morphologyEx(scalp_mask, cv2.MORPH_CLOSE, kernel_scalp, iterations=2)
    
    # 2. Dandruff Detection (small white bright spots on the scalp or hair) - Extremely strict threshold
    # Filter white particles using thresholding on high-value channels
    _, bright_spots = cv2.threshold(img_gray, 210, 255, cv2.THRESH_BINARY)
    
    # Morphological cleanup for dandruff
    kernel_dandruff = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
    bright_spots = cv2.morphologyEx(bright_spots, cv2.MORPH_OPEN, kernel_dandruff, iterations=1)
    dandruff_mask = cv2.bitwise_and(bright_spots, scalp_mask)
    
    # 3. Specular reflection for Oily Scalp (very bright shininess on scalp pixels) - Extremely strict
    # Bright highlights in HSV
    lower_oil = np.array([0, 0, 225])
    upper_oil = np.array([180, 30, 255])
    oil_mask = cv2.inRange(img_hsv, lower_oil, upper_oil)
    oil_scalp = cv2.bitwise_and(oil_mask, scalp_mask)
    
    # Calculate ratios
    total_pixels = h * w
    scalp_ratio = cv2.countNonZero(scalp_mask) / total_pixels
    dandruff_ratio = cv2.countNonZero(dandruff_mask) / total_pixels
    oil_ratio = cv2.countNonZero(oil_scalp) / total_pixels
    
    # Texture roughness for Dry Hair (using edge intensity on hair pixels) - Higher threshold
    hair_mask = cv2.bitwise_not(scalp_mask)
    edges = cv2.Laplacian(img_gray, cv2.CV_64F)
    edges = np.uint8(np.absolute(edges))
    _, edge_thresh = cv2.threshold(edges, 25, 255, cv2.THRESH_BINARY)  # Increased threshold
    hair_edges = cv2.bitwise_and(edge_thresh, hair_mask)
    hair_edge_ratio = cv2.countNonZero(hair_edges) / max(1, cv2.countNonZero(hair_mask))
    
    # Extremely conservative metrics for real-world accuracy
    # Only report high confidence when ratios are significantly elevated
    # Adjust confidence based on image quality
    quality_factor = 0.7 + image_quality * 0.3
    
    dandruff_conf = float(np.clip(dandruff_ratio * 20.0 * quality_factor, 0.0, 0.80))  # Reduced multiplier
    thinning_conf = float(np.clip(scalp_ratio * 1.5 * quality_factor, 0.0, 0.75))  # Reduced multiplier
    loss_conf = float(np.clip(scalp_ratio * 1.2 * quality_factor, 0.0, 0.70))  # Reduced multiplier
    dryness_conf = float(np.clip(hair_edge_ratio * 0.4 * quality_factor, 0.0, 0.65))  # Reduced multiplier
    oily_conf = float(np.clip(oil_ratio * 8.0 * quality_factor, 0.0, 0.75))  # Reduced multiplier
    split_conf = float(np.clip(hair_edge_ratio * 0.3 * quality_factor, 0.0, 0.55))  # Reduced multiplier
    receding_conf = float(np.clip(scalp_ratio * 1.0 * quality_factor, 0.0, 0.65))  # Reduced multiplier
    
    hair_metrics = {
        "Dandruff": {"confidence": dandruff_conf, "severity": get_severity_label(dandruff_conf)},
        "Hair Thinning": {"confidence": thinning_conf, "severity": get_severity_label(thinning_conf)},
        "Hair Loss Indicators": {"confidence": loss_conf, "severity": get_severity_label(loss_conf)},
        "Dry Hair": {"confidence": dryness_conf, "severity": get_severity_label(dryness_conf)},
        "Oily Scalp": {"confidence": oily_conf, "severity": get_severity_label(oily_conf)},
        "Split Ends": {"confidence": split_conf, "severity": get_severity_label(split_conf)},
        "Receding Hairline": {"confidence": receding_conf, "severity": get_severity_label(receding_conf)}
    }
    
    return hair_metrics

def calculate_health_scores(skin_metrics, hair_metrics):
    """
    Computes Skin Health Score and Hair Health Score from 0 to 100.
    100 means perfect health (0.0 confidence in all problems).
    """
    # Skin Score: Weighted penalty for each issue
    skin_penalties = {
        "Acne": 25,
        "Pimples": 20,
        "Blackheads": 10,
        "Whiteheads": 8,
        "Pigmentation": 15,
        "Dark Spots": 12,
        "Tanning": 10,
        "Redness": 15,
        "Open Pores": 8,
        "Wrinkles": 18,
        "Uneven Skin Tone": 12
    }
    
    skin_penalty_sum = 0
    total_skin_weights = sum(skin_penalties.values())
    for problem, confidence in skin_metrics.items():
        weight = skin_penalties.get(problem, 10)
        skin_penalty_sum += confidence * weight
        
    skin_score = int(100 - (skin_penalty_sum / total_skin_weights * 100))
    skin_score = int(np.clip(skin_score, 10, 100))
    
    # Hair Score: Weighted penalty for each issue
    hair_penalties = {
        "Dandruff": 20,
        "Hair Thinning": 25,
        "Hair Loss Indicators": 30,
        "Dry Hair": 10,
        "Oily Scalp": 12,
        "Split Ends": 8,
        "Receding Hairline": 20
    }
    
    hair_penalty_sum = 0
    total_hair_weights = sum(hair_penalties.values())
    for problem, data in hair_metrics.items():
        weight = hair_penalties.get(problem, 10)
        confidence = data.get('confidence', 0.0)
        hair_penalty_sum += confidence * weight
        
    hair_score = int(100 - (hair_penalty_sum / total_hair_weights * 100))
    hair_score = int(np.clip(hair_score, 10, 100))
    
    return skin_score, hair_score
