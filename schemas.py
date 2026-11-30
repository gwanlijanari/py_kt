from pydantic import BaseModel, Field, EmailStr, ConfigDict

from models import UserRole


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class UserRoleUpdate(BaseModel):
    role: UserRole


class PostCreate(BaseModel):
    content: str


class PostResponse(BaseModel):
    id: int
    content: str
    user_id: int
    task_id: str | None = None
    model_config = ConfigDict(from_attributes=True)