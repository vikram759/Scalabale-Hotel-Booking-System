from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.user import User
from app.utils.auth import get_current_user, hash_password, verify_password, create_access_token

# 🔥 Google imports
from google.oauth2 import id_token
from google.auth.transport import requests
import os
from dotenv import load_dotenv

load_dotenv()


router = APIRouter()
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
# GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;

from datetime import datetime, timedelta
from jose import jwt

REFRESH_SECRET = "refresh_secret"
ALGORITHM = "HS256"

def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=7)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, REFRESH_SECRET, algorithm=ALGORITHM)

# ✅ DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 🔐 REGISTER (Email/Password)
@router.post("/register")
def register(email: str, password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if user:
        raise HTTPException(400, "User already exists")

    new_user = User(
        email=email,
        password=hash_password(password),
        auth_provider="local"
    )
    db.add(new_user)
    db.commit()

    return {"msg": "User created"}


# 🔐 LOGIN (Email/Password)
@router.post("/login")
def login(email: str, password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.password):
        raise HTTPException(401, "Invalid credentials")

    token = create_access_token({"user_id": user.id})

    return {"access_token": token}


# 🔥 GOOGLE LOGIN
@router.post("/refresh")
def refresh_token(token: dict):
    try:
        payload = jwt.decode(token["refresh_token"], REFRESH_SECRET, algorithms=[ALGORITHM])
        user_id = payload["user_id"]

        new_access = create_access_token({"user_id": user_id})

        return {"access_token": new_access}

    except:
        raise HTTPException(401, "Invalid refresh token")
@router.post("/google-login")
def google_login(body: dict, db: Session = Depends(get_db)):
    try:
        # ✅ Verify token with Google
        idinfo = id_token.verify_oauth2_token(
            body["token"],
            requests.Request(),
            GOOGLE_CLIENT_ID
        )

        email = idinfo.get("email")

        if not email:
            raise HTTPException(400, "Email not available from Google")

        # ✅ Check if user exists
        user = db.query(User).filter(User.email == email).first()

        # ✅ If not → create new user
        if not user:
            user = User(
                email=email,
                password="GOOGLE_AUTH",
                auth_provider="google"
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        # ✅ Issue JWT (same as normal login)
        access_token = create_access_token({"user_id": user.id})
        refresh_token = create_refresh_token({"user_id": user.id})

        return {"access_token": access_token,
                "refresh_token": refresh_token,
                "email": email
                }

    except Exception as e:
        print("Google auth error:", e)
        raise HTTPException(401, "Invalid Google token")
@router.get("/me")
def get_me(user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    return {"email": user.email, "id": user.id}