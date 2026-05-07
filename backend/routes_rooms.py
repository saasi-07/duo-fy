"""Room routes."""
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timezone
import uuid
import secrets
import string

from models import RoomCreate, RoomJoin, RoomPublic
from auth import get_current_user

router = APIRouter(prefix="/rooms", tags=["rooms"])


def get_db():
    from server import db
    return db


def _gen_code(n: int = 6) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(n))


def _public(doc: dict, member_count: int = 0) -> RoomPublic:
    return RoomPublic(
        id=doc["id"],
        code=doc["code"],
        name=doc["name"],
        description=doc.get("description", ""),
        host_id=doc["host_id"],
        host_name=doc["host_name"],
        created_at=doc["created_at"],
        member_count=member_count,
    )


@router.post("", response_model=RoomPublic)
async def create_room(payload: RoomCreate, user: dict = Depends(get_current_user)):
    db = get_db()
    user_doc = await db.users.find_one({"id": user["id"]}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")

    # Generate unique code
    for _ in range(8):
        code = _gen_code()
        if not await db.rooms.find_one({"code": code}, {"_id": 0}):
            break

    doc = {
        "id": str(uuid.uuid4()),
        "code": code,
        "name": payload.name.strip(),
        "description": payload.description or "",
        "host_id": user_doc["id"],
        "host_name": user_doc["name"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "queue": [],
        "messages": [],
        "playback": {
            "current_song": None,
            "is_playing": False,
            "position_ms": 0,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
    }
    await db.rooms.insert_one(doc)
    return _public(doc, member_count=0)


@router.get("/mine")
async def list_my_rooms(user: dict = Depends(get_current_user)):
    db = get_db()
    cursor = db.rooms.find({"host_id": user["id"]}, {"_id": 0, "queue": 0, "messages": 0}).sort("created_at", -1)
    rooms = await cursor.to_list(length=100)
    from server import room_presence
    return [_public(r, member_count=len(room_presence.get(r["id"], set()))) for r in rooms]


@router.get("/public")
async def list_public_rooms():
    """Return recent rooms (public discovery)."""
    db = get_db()
    cursor = db.rooms.find({}, {"_id": 0, "queue": 0, "messages": 0}).sort("created_at", -1).limit(20)
    rooms = await cursor.to_list(length=20)
    from server import room_presence
    return [_public(r, member_count=len(room_presence.get(r["id"], set()))) for r in rooms]


@router.post("/join", response_model=RoomPublic)
async def join_room_by_code(payload: RoomJoin, user: dict = Depends(get_current_user)):
    db = get_db()
    code = payload.code.strip().upper()
    doc = await db.rooms.find_one({"code": code}, {"_id": 0, "queue": 0, "messages": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Room not found")
    from server import room_presence
    return _public(doc, member_count=len(room_presence.get(doc["id"], set())))


@router.get("/{room_id}")
async def get_room(room_id: str, user: dict = Depends(get_current_user)):
    db = get_db()
    doc = await db.rooms.find_one({"id": room_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Room not found")
    from server import room_presence
    members = list(room_presence.get(room_id, set()))
    # Trim chat history to last 100 messages for fast load
    messages = doc.get("messages", [])[-100:]
    return {
        "room": _public(doc, member_count=len(members)).model_dump(),
        "queue": doc.get("queue", []),
        "messages": messages,
        "playback": doc.get("playback", {}),
        "members": members,
    }
