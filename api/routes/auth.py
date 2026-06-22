"""
Authentication routes: register and login.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.auth import create_access_token, hash_password, verify_password
from api.database import User, get_db
from api.schemas.auth import TokenResponse, UserLogin, UserRegister

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == payload.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already taken")

    existing_email = db.query(User).filter(User.email == payload.email).first()
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already registered")

    if payload.customer_id is not None:
        existing_claim = db.query(User).filter(User.customer_id == payload.customer_id).first()
        if existing_claim:
            raise HTTPException(status_code=400, detail="This dataset user has already been claimed")

    new_user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
        favorite_genre=payload.favorite_genre,
        customer_id=payload.customer_id,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token({"sub": new_user.username, "user_id": new_user.id})

    return TokenResponse(
        access_token=token,
        username=new_user.username,
        customer_id=new_user.customer_id,
        is_new_user=new_user.customer_id is None,
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"sub": user.username, "user_id": user.id})

    return TokenResponse(
        access_token=token,
        username=user.username,
        customer_id=user.customer_id,
        is_new_user=user.customer_id is None,
    )