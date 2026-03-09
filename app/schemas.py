from pydantic import BaseModel
from datetime import datetime

from .models import RoleEnum

class UserCreate(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class OrganizationCreate(BaseModel):
    name: str

class OrganizationResponse(BaseModel):
    id: int
    name: str
    created_at: datetime

    model_config = {"from_attributes": True}

class MemberInvite(BaseModel):
    email: str
    role: RoleEnum

class ItemCreate(BaseModel):
    title: str
    description: str | None = None

class ItemResponse(ItemCreate):
    id: int
    created_at: datetime
    model_config = {"from_attributes": True}

class AuditLogResponse(BaseModel):
    id: int
    action: str
    user_id: int | None
    created_at: datetime

    model_config = {"from_attributes": True}

class ChatbotRequest(BaseModel):
    question: str
    stream: bool = False