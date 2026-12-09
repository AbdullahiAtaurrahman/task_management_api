from pydantic import BaseModel, EmailStr


class UserProfileResponse(BaseModel):
    id: int
    username: str
    email: EmailStr


class UserProfileUpdate(BaseModel):
    username: str | None = None
    email: EmailStr | None = None
