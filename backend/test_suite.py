"""
Comprehensive End-to-End Test Suite for Dr.Derma AI (FastAPI + React Decoupled Architecture)
Tests authentication, database operations, image storage, CV analysis, recommendations,
routine generation, chatbot (with fallback), and clinical reports.
"""

import os
import io
import json
import numpy as np
import cv2
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.models.user import User

client = TestClient(app)

def run_tests():
    print("=" * 60)
    print("STARTING DR.DERMA AI FULL-STACK COMPREHENSIVE TESTS")
    print("=" * 60)

    # 1. Health check
    res = client.get("/api/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    print("✓ 1. Backend Health Check OK:", res.json())

    # 2. Register New User
    unique_user = f"testuser_{os.urandom(3).hex()}"
    reg_payload = {
        "username": unique_user,
        "email": f"{unique_user}@example.com",
        "password": "Password123!",
        "age": 28,
        "skin_type": "Oily",
        "hair_type": "Wavy",
        "gender": "Female",
        "medical_history": "Mild acne history"
    }
    res = client.post("/api/auth/register", json=reg_payload)
    assert res.status_code == 201, f"Registration failed: {res.text}"
    auth_data = res.json()
    token = auth_data["access_token"]
    user_data = auth_data["user"]
    assert user_data["username"] == unique_user
    assert user_data["patient_id"].startswith("DRM-")
    print(f"✓ 2. User Registration OK: Patient ID {user_data['patient_id']}")

    headers = {"Authorization": f"Bearer {token}"}

    # 3. Login User
    res = client.post("/api/auth/login", json={
        "username_or_email": unique_user,
        "password": "Password123!"
    })
    assert res.status_code == 200, f"Login failed: {res.text}"
    print("✓ 3. Authentication & JWT Token Verification OK")

    # 4. Profile fetch and update
    res = client.get("/api/users/profile", headers=headers)
    assert res.status_code == 200
    res = client.put("/api/users/profile", headers=headers, json={"age": 29, "skin_type": "Combination"})
    assert res.status_code == 200 and res.json()["age"] == 29
    print("✓ 4. Profile Management & Database Update OK")

    # 5. Test Mock Scan Generation
    res = client.post("/api/scans/mock", headers=headers)
    assert res.status_code == 200, f"Mock scan failed: {res.text}"
    mock_scan = res.json()
    assert mock_scan["skin_health_score"] > 0
    assert mock_scan["hair_health_score"] > 0
    assert len(mock_scan["recommendations"]) > 0
    print(f"✓ 5. Mock Scan Generator OK: Scan #{mock_scan['id']} (Skin: {mock_scan['skin_health_score']}, Hair: {mock_scan['hair_health_score']})")

    # 6. Test Actual Image Upload & Computer Vision Analysis
    # Create synthetic test face image
    test_img = np.zeros((480, 640, 3), dtype=np.uint8)
    test_img[:] = (210, 225, 235)  # Light skin
    cv2.circle(test_img, (320, 240), 25, (0, 0, 255), -1)  # Synthetic red lesion
    cv2.line(test_img, (200, 120), (440, 120), (30, 20, 10), 3)  # Synthetic forehead line
    
    _, buffer = cv2.imencode(".jpg", test_img)
    img_bytes = buffer.tobytes()

    files = {
        "front": ("front.jpg", img_bytes, "image/jpeg"),
        "top_scalp": ("scalp.jpg", img_bytes, "image/jpeg")
    }

    res = client.post("/api/scans/analyze", headers=headers, files=files)
    assert res.status_code == 200, f"Image upload and CV analysis failed: {res.text}"
    scan_detail = res.json()
    assert scan_detail["skin_analysis"] is not None
    assert scan_detail["hair_analysis"] is not None
    assert scan_detail["skin_analysis"]["heatmap_data"] is not None
    print(f"✓ 6. CV Analysis Pipeline OK: Heatmap generated at {scan_detail['skin_analysis']['heatmap_data']}")

    # 7. Test Recommendations API
    res = client.get("/api/recommendations/latest", headers=headers)
    assert res.status_code == 200
    recs = res.json()
    assert len(recs) > 0
    assert "products" in recs[0]
    print(f"✓ 7. Personalized Recommendations OK: {len(recs)} clinical items generated")

    # 8. Test Routine Generator API
    res = client.get("/api/recommendations/routine", headers=headers)
    assert res.status_code == 200
    routine = res.json()
    assert len(routine["morning"]) > 0
    assert len(routine["night"]) > 0
    assert len(routine["weekly"]) > 0
    print(f"✓ 8. Routine Generator OK: Morning ({len(routine['morning'])} steps), Night ({len(routine['night'])} steps), Weekly ({len(routine['weekly'])} steps)")

    # 9. Test Chatbot API with offline fallback
    res = client.post("/api/chatbot/message", headers=headers, json={
        "message": "What is the best way to treat acne and pimples?",
        "scan_id": scan_detail["id"]
    })
    assert res.status_code == 200, f"Chatbot failed: {res.text}"
    chat_resp = res.json()
    assert len(chat_resp["reply"]) > 20
    print(f"✓ 9. Chatbot Engine OK ({chat_resp['source']}): Response preview: '{chat_resp['reply'][:65]}...'")

    # 10. Test Clinical HTML Report & CSV Export
    res = client.get(f"/api/reports/{scan_detail['id']}/html", headers=headers)
    assert res.status_code == 200
    assert "Dr.Derma" in res.text and "Clinical" in res.text
    print("✓ 10a. Printable Clinical HTML Report OK")

    res = client.get("/api/reports/export/csv", headers=headers)
    assert res.status_code == 200
    assert "Scan ID,Date,Skin Health Score" in res.text
    print("✓ 10b. Historical CSV Export OK")

    # 11. Test Admin Analytics RBAC Restriction & Feedback
    res = client.get("/api/admin/analytics", headers=headers)
    assert res.status_code == 403, f"Expected 403 Forbidden for non-admin, got {res.status_code}"
    print("✓ 11a. Admin Analytics RBAC Restriction OK (403 Forbidden for standard patient)")

    res = client.post("/api/admin/feedback", headers=headers, json={
        "rating": 5,
        "message": "Excellent biomarker accuracy and fast diagnosis!"
    })
    assert res.status_code == 200
    print("✓ 11b. Patient Feedback Submission OK")

    print("=" * 60)
    print("ALL 11 BACKEND API & DIAGNOSTIC TESTS PASSED CLEANLY!")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
