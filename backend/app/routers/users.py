from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, PasswordReset
from app.schemas.user import UserResponse, UserUpdate, AccountDeleteRequest
from app.services.auth_service import get_current_user, verify_password
from app.services.storage_service import delete_uploaded_file, delete_scan_directory
from app.routers.scans import _collect_scan_file_urls

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.get("/profile", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)

@router.put("/profile", response_model=UserResponse)
def update_profile(updates: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    update_data = updates.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        if hasattr(current_user, field) and val is not None:
            setattr(current_user, field, val)
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)

@router.delete("/profile")
def delete_account(
    payload: AccountDeleteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Permanently deletes the authenticated user's account, scans, clinical records, and stored files."""
    if payload.confirm_text.strip().upper() != "DELETE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please type DELETE to confirm permanent account deletion.",
        )

    if not verify_password(payload.password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password. Account deletion aborted.",
        )

    user_obj = db.query(User).filter(User.id == current_user.id).first()
    if not user_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    patient_id = user_obj.patient_id
    user_id = user_obj.id
    user_email = user_obj.email
    file_urls = []
    if user_obj.profile_picture and user_obj.profile_picture.startswith("/uploads/"):
        file_urls.append(user_obj.profile_picture)
    for sc in user_obj.scans:
        file_urls.extend(_collect_scan_file_urls(sc))

    try:
        db.query(PasswordReset).filter(PasswordReset.email == user_email).delete(synchronize_session=False)
        db.delete(user_obj)
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Account deletion failed: {exc}") from exc

    for url in file_urls:
        delete_uploaded_file(url)
    delete_scan_directory(patient_id, fallback_user_id=user_id, scan_id=None)

    return {"message": "Account and all associated personal data have been permanently deleted."}
