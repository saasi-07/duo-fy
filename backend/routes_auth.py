"""Auth routes: register, login, me, logout."""
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timezone
import uuid

from models import UserCreate, UserLogin, AuthResponse, UserPublic
from auth import hash_password, verify_password, create_token, get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


def _public_user(doc: dict) -> UserPublic:
    return UserPublic(
        id=doc["id"],
        email=doc["email"],
        name=doc["name"],
        avatar=doc.get("avatar"),
        created_at=doc["created_at"],
    )


def get_db():
    from server import db
    return db


@router.post("/register", response_model=AuthResponse)
async def register(payload: UserCreate):
    db = get_db()
    email = payload.email.lower().strip()
    existing = await db.users.find_one({"email": email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user_doc = {
        "id": str(uuid.uuid4()),
        "email": email,
        "name": payload.name.strip(),
        "password_hash": hash_password(payload.password),
        "avatar": None,
        "favorites": [],
        "recently_played": [],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.users.insert_one(user_doc)
    token = create_token(user_doc["id"], user_doc["email"])
    return AuthResponse(token=token, user=_public_user(user_doc))


@router.post("/login", response_model=AuthResponse)
async def login(payload: UserLogin):
    db = get_db()
    email = payload.email.lower().strip()
    doc = await db.users.find_one({"email": email}, {"_id": 0})
    if not doc or not verify_password(payload.password, doc["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token(doc["id"], doc["email"])
    return AuthResponse(token=token, user=_public_user(doc))


@router.get("/me", response_model=UserPublic)
async def me(user: dict = Depends(get_current_user)):
    db = get_db()
    doc = await db.users.find_one({"id": user["id"]}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="User not found")
    return _public_user(doc)


@router.post("/logout")
async def logout(user: dict = Depends(get_current_user)):
    # JWT logout is client-side (token discard). Endpoint kept for symmetry.
    return {"ok": True}
