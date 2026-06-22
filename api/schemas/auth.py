"""
Pydantic schemas for authentication endpoints.
"""

from pydantic import BaseModel, EmailStr


class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str
    favorite_genre: str | None = None
    customer_id: int | None = None  # set if claiming an existing dataset user


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    customer_id: int | None = None
    is_new_user: bool


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    customer_id: int | None
    favorite_genre: str | None