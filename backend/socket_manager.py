"""Socket.IO server for real-time room sync, chat & playback."""
import socketio
import time
from datetime import datetime, timezone
import uuid

from auth import user_from_token

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins="*",
    logger=False,
    engineio_logger=False,
    ping_timeout=30,
    ping_interval=20,
)

# In-memory presence:
#   sid -> { user_id, user_name, room_id }
sid_index: dict[str, dict] = {}
#   room_id -> set[user_id]
room_presence: dict[str, set] = {}
#   room_id -> dict[user_id -> user_name] (for member list display)
room_users: dict[str, dict] = {}
#   room_id -> set of typing user_ids
room_typing: dict[str, set] = {}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


async def _members_payload(room_id: str) -> list:
    users = room_users.get(room_id, {})
    return [{"id": uid, "name": uname} for uid, uname in users.items()]


def get_db():
    from server import db
    return db


@sio.event
async def connect(sid, environ, auth):
    """Authenticate the socket via JWT in `auth.token`."""
    token = (auth or {}).get("token") if isinstance(auth, dict) else None
    if not token:
        await sio.disconnect(sid)
        return False
    user = user_from_token(token)
    if not user:
        await sio.disconnect(sid)
        return False
    db = get_db()
    doc = await db.users.find_one({"id": user["id"]}, {"_id": 0, "name": 1, "id": 1})
    if not doc:
        await sio.disconnect(sid)
        return False
    sid_index[sid] = {"user_id": doc["id"], "user_name": doc["name"], "room_id": None}
    return True


@sio.event
async def disconnect(sid):
    info = sid_index.pop(sid, None)
    if not info:
        return
    room_id = info.get("room_id")
    if room_id:
        await _leave(sid, room_id, info["user_id"], info["user_name"], notify=True)


async def _leave(sid, room_id: str, user_id: str, user_name: str, notify: bool):
    presence = room_presence.get(room_id)
    if presence and user_id in presence:
        presence.discard(user_id)
    users = room_users.get(room_id)
    if users and user_id in users:
        users.pop(user_id, None)
    typing = room_typing.get(room_id)
    if typing:
        typing.discard(user_id)
    try:
        await sio.leave_room(sid, room_id)
    except Exception:
        pass
    if notify:
        await sio.emit("user-left", {"user_id": user_id, "user_name": user_name,
                                     "members": await _members_payload(room_id)}, room=room_id)


@sio.event
async def join_room(sid, data):
    info = sid_index.get(sid)
    if not info:
        return {"error": "Not authenticated"}
    room_id = (data or {}).get("room_id")
    if not room_id:
        return {"error": "room_id required"}
    db = get_db()
    doc = await db.rooms.find_one({"id": room_id}, {"_id": 0})
    if not doc:
        return {"error": "Room not found"}

    # Leave previous room if any
    if info.get("room_id") and info["room_id"] != room_id:
        await _leave(sid, info["room_id"], info["user_id"], info["user_name"], notify=True)

    info["room_id"] = room_id
    room_presence.setdefault(room_id, set()).add(info["user_id"])
    room_users.setdefault(room_id, {})[info["user_id"]] = info["user_name"]
    await sio.enter_room(sid, room_id)

    members = await _members_payload(room_id)
    await sio.emit("user-joined", {"user_id": info["user_id"], "user_name": info["user_name"],
                                   "members": members}, room=room_id)
    # Send initial state to the joining socket only
    await sio.emit("room-state", {
        "playback": doc.get("playback", {}),
        "queue": doc.get("queue", []),
        "messages": doc.get("messages", [])[-100:],
        "members": members,
    }, to=sid)
    return {"ok": True}


@sio.event
async def leave_room(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return {"ok": True}
    room_id = info["room_id"]
    await _leave(sid, room_id, info["user_id"], info["user_name"], notify=True)
    info["room_id"] = None
    return {"ok": True}


# ---- Playback sync ----
async def _update_playback(room_id: str, patch: dict):
    db = get_db()
    patch["updated_at"] = now_iso()
    await db.rooms.update_one({"id": room_id}, {"$set": {f"playback.{k}": v for k, v in patch.items()}})


@sio.event
async def play_song(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    song = (data or {}).get("song")
    position_ms = int((data or {}).get("position_ms", 0))
    if not song:
        return
    payload = {
        "current_song": song,
        "is_playing": True,
        "position_ms": position_ms,
    }
    await _update_playback(room_id, payload)
    # Track recently played for the host
    db = get_db()
    await db.users.update_one(
        {"id": info["user_id"]},
        {"$pull": {"recently_played": {"track_id": song.get("track_id")}}},
    )
    await db.users.update_one(
        {"id": info["user_id"]},
        {"$push": {"recently_played": {"$each": [song], "$position": 0, "$slice": 30}}},
    )
    await sio.emit("playback-updated", {**payload, "server_time": time.time(),
                                        "by": info["user_name"]}, room=room_id)


@sio.event
async def pause_song(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    position_ms = int((data or {}).get("position_ms", 0))
    payload = {"is_playing": False, "position_ms": position_ms}
    await _update_playback(room_id, payload)
    await sio.emit("playback-updated", {**payload, "server_time": time.time(),
                                        "by": info["user_name"]}, room=room_id)


@sio.event
async def resume_song(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    position_ms = int((data or {}).get("position_ms", 0))
    payload = {"is_playing": True, "position_ms": position_ms}
    await _update_playback(room_id, payload)
    await sio.emit("playback-updated", {**payload, "server_time": time.time(),
                                        "by": info["user_name"]}, room=room_id)


@sio.event
async def seek_song(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    position_ms = int((data or {}).get("position_ms", 0))
    payload = {"position_ms": position_ms}
    await _update_playback(room_id, payload)
    await sio.emit("playback-updated", {**payload, "server_time": time.time(),
                                        "by": info["user_name"]}, room=room_id)


@sio.event
async def sync_state(sid, data):
    """Client requests latest server-authoritative state."""
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    db = get_db()
    doc = await db.rooms.find_one({"id": info["room_id"]}, {"_id": 0, "playback": 1})
    if doc:
        await sio.emit("playback-updated", {**doc.get("playback", {}),
                                            "server_time": time.time()}, to=sid)


# ---- Queue ----
@sio.event
async def add_queue(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    song = (data or {}).get("song")
    if not song:
        return
    item = {
        "id": str(uuid.uuid4()),
        "added_by": info["user_id"],
        "added_by_name": info["user_name"],
        "added_at": now_iso(),
        **song,
    }
    db = get_db()
    await db.rooms.update_one({"id": room_id}, {"$push": {"queue": item}})
    await sio.emit("queue-updated", {"action": "add", "item": item}, room=room_id)


@sio.event
async def remove_queue(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    item_id = (data or {}).get("item_id")
    if not item_id:
        return
    db = get_db()
    await db.rooms.update_one({"id": room_id}, {"$pull": {"queue": {"id": item_id}}})
    await sio.emit("queue-updated", {"action": "remove", "item_id": item_id}, room=room_id)


# ---- Chat ----
@sio.event
async def send_message(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    text = ((data or {}).get("text") or "").strip()
    if not text or len(text) > 1000:
        return
    msg = {
        "id": str(uuid.uuid4()),
        "room_id": room_id,
        "user_id": info["user_id"],
        "user_name": info["user_name"],
        "text": text,
        "created_at": now_iso(),
    }
    db = get_db()
    await db.rooms.update_one(
        {"id": room_id},
        {"$push": {"messages": {"$each": [msg], "$slice": -500}}},
    )
    await sio.emit("new-message", msg, room=room_id)


@sio.event
async def typing(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    is_typing = bool((data or {}).get("typing"))
    typing_set = room_typing.setdefault(room_id, set())
    if is_typing:
        typing_set.add(info["user_id"])
    else:
        typing_set.discard(info["user_id"])
    users = room_users.get(room_id, {})
    typing_users = [{"id": uid, "name": users.get(uid, "Someone")} for uid in typing_set if uid != info["user_id"]]
    # Broadcast typing to others
    await sio.emit("typing-updated", {
        "user_id": info["user_id"],
        "user_name": info["user_name"],
        "typing": is_typing,
        "typing_users": typing_users,
    }, room=room_id, skip_sid=sid)
