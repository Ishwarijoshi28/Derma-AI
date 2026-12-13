import json
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.scan import Scan
from app.services.auth_service import get_current_user
from app.services.report_service import generate_clinical_report_html, generate_scans_csv
from app.services.storage_service import load_scan_metadata
from app.services.ai_service import build_legacy_multi_angle_metadata
from app.ml import ModelLoader

router = APIRouter(prefix="/api/reports", tags=["Reports & Export"])

@router.get("/{scan_id}/html", response_class=HTMLResponse)
def get_report_html(scan_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if scan.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")

    scan_owner = scan.user or current_user
    user_dict = {
        "username": scan_owner.username,
        "patient_id": scan_owner.patient_id,
        "age": scan_owner.age,
        "skin_type": scan_owner.skin_type
    }

    recs_list = []
    for r in scan.recommendations:
        recs_list.append({
            "category": r.category,
            "problem": r.problem,
            "causes": json.loads(r.causes) if r.causes else [],
            "to_avoid": json.loads(r.to_avoid) if r.to_avoid else [],
            "home_remedies": json.loads(r.home_remedies) if r.home_remedies else [],
            "ingredients": json.loads(r.ingredients) if r.ingredients else []
        })

    sa = scan.skin_analysis
    ha = scan.hair_analysis
    model_status = ModelLoader.get_model_status()
    is_trained_ml = len(model_status.get("artifacts_present", [])) > 0

    images_urls = {
        "front": scan.image_front,
        "left": scan.image_left,
        "right": scan.image_right,
        "hairline": scan.image_hairline,
        "top_scalp": scan.image_top_scalp,
    }
    multi_angle_meta = (
        load_scan_metadata(
            scan.image_front
            or scan.image_left
            or scan.image_right
            or scan.image_hairline
            or scan.image_top_scalp
        )
        or build_legacy_multi_angle_metadata(images_urls)
    )

    scan_dict = {
        "created_at": scan.created_at,
        "skin_health_score": scan.skin_health_score,
        "hair_health_score": scan.hair_health_score,
        "is_trained_ml": is_trained_ml,
        "skin_model_backend": model_status.get("skin_model", "heuristic_cv_baseline"),
        "hair_model_backend": model_status.get("hair_model", "heuristic_cv_baseline"),
        "multi_angle_analysis": multi_angle_meta,
        "skin_analysis": {
            "acne_conf": sa.acne_conf or 0.0 if sa else 0.0,
            "pimples_conf": sa.pimples_conf or 0.0 if sa else 0.0,
            "blackheads_conf": sa.blackheads_conf or 0.0 if sa else 0.0,
            "whiteheads_conf": sa.whiteheads_conf or 0.0 if sa else 0.0,
            "pigmentation_conf": sa.pigmentation_conf or 0.0 if sa else 0.0,
            "dark_spots_conf": sa.dark_spots_conf or 0.0 if sa else 0.0,
            "tanning_conf": sa.tanning_conf or 0.0 if sa else 0.0,
            "redness_conf": sa.redness_conf or 0.0 if sa else 0.0,
            "pores_conf": sa.pores_conf or 0.0 if sa else 0.0,
            "wrinkles_conf": sa.wrinkles_conf or 0.0 if sa else 0.0,
            "uneven_conf": sa.uneven_conf or 0.0 if sa else 0.0,
        },
        "hair_analysis": {
            "dandruff_conf": ha.dandruff_conf or 0.0 if ha else 0.0,
            "thinning_conf": ha.thinning_conf or 0.0 if ha else 0.0,
            "loss_conf": ha.loss_conf or 0.0 if ha else 0.0,
            "dryness_conf": ha.dryness_conf or 0.0 if ha else 0.0,
            "oily_scalp_conf": ha.oily_scalp_conf or 0.0 if ha else 0.0,
            "split_ends_conf": ha.split_ends_conf or 0.0 if ha else 0.0,
            "receding_conf": ha.receding_conf or 0.0 if ha else 0.0,
        },
        "recommendations": recs_list
    }

    return generate_clinical_report_html(user_dict, scan_dict)

@router.get("/export/csv")
def export_csv(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    scans = db.query(Scan).filter(Scan.user_id == current_user.id).order_by(Scan.created_at.desc()).all()
    scans_data = [{
        "id": s.id, "created_at": str(s.created_at),
        "skin_health_score": s.skin_health_score, "hair_health_score": s.hair_health_score,
        "image_front": s.image_front, "image_top_scalp": s.image_top_scalp
    } for s in scans]

    csv_content = generate_scans_csv(scans_data)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=dermavision_{current_user.patient_id}.csv"}
    )
