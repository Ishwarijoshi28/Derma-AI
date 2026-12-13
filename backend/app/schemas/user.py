from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: Optional[int] = Field(default=25, ge=1, le=120)
    skin_type: Optional[str] = "Normal"
    hair_type: Optional[str] = "Straight"
    gender: Optional[str] = "Not specified"
    medical_history: Optional[str] = Field(default="", max_length=500)
    dark_mode: Optional[bool] = False
    language: Optional[str] = "en"

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=72)

class UserLogin(BaseModel):
    username_or_email: str
    password: str

class UserUpdate(BaseModel):
    age: Optional[int] = Field(default=None, ge=1, le=120)
    skin_type: Optional[str] = None
    hair_type: Optional[str] = None
    gender: Optional[str] = None
    medical_history: Optional[str] = Field(default=None, max_length=500)
    dark_mode: Optional[bool] = None
    language: Optional[str] = None

class UserResponse(UserBase):
    id: int
    patient_id: str
    profile_picture: Optional[str] = None
    email_verified: bool
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenData(BaseModel):
    user_id: Optional[int] = None

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetSubmit(BaseModel):
    token: str
    new_password: str


class AccountDeleteRequest(BaseModel):
    password: str = Field(..., min_length=1, max_length=128)
    confirm_text: str = Field(..., min_length=1, max_length=32)
