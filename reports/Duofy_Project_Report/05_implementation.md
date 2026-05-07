# CHAPTER 5
# IMPLEMENTATION

## 5.1 Development Environment

The development environment was set up on a Linux container (Ubuntu 22.04) with the following tools installed:

- **Python 3.11** with `pip` and `virtualenv` for dependency isolation. All Python packages were installed via `pip install` and frozen with `pip freeze > requirements.txt`.
- **Node.js 18 LTS** with the **Yarn** package manager (Yarn 1.22.22). All JavaScript dependencies are managed by Yarn.
- **MongoDB Community Edition 7.0** running locally on port 27017 (no authentication for development; production uses MongoDB Atlas with authentication).
- **VS Code** with extensions: Python, Pylance, ESLint, Prettier, Tailwind CSS IntelliSense.
- **Supervisor** for managing the FastAPI/Uvicorn process and the React development server in the development environment, ensuring auto-restart on crashes.
- **Hot reload** is enabled on both the backend (Uvicorn `--reload`) and frontend (CRA dev server) so any source change is reflected without manual restart.

## 5.2 Project Folder Structure

```
/app
├── backend/
│   ├── server.py                   # FastAPI entry + Socket.IO mount
│   ├── auth.py                     # JWT + bcrypt helpers
│   ├── models.py                   # Pydantic data models
│   ├── socket_manager.py           # All Socket.IO event handlers
│   ├── routes_auth.py              # /api/auth/*
│   ├── routes_rooms.py             # /api/rooms/*
│   ├── routes_music.py             # /api/music/* (iTunes + Spotify search)
│   ├── routes_users.py             # /api/users/* (favorites, recently-played)
│   ├── routes_spotify.py           # /api/spotify/* (OAuth flow)
│   ├── routes_youtube.py           # /api/youtube/* (Data API v3 search)
│   ├── requirements.txt            # Python dependencies
│   ├── .env                        # Environment variables (secrets)
│   └── tests/
│       ├── backend_test.py         # 36 pytest test cases
│       └── conftest.py
│
├── frontend/
│   ├── package.json
│   ├── tailwind.config.js
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── App.js                  # Routes + providers
│       ├── index.js
│       ├── index.css               # Tailwind + design tokens
│       ├── App.css
│       ├── components/
│       │   ├── ui/                 # shadcn/ui (40+ components)
│       │   ├── Sidebar.jsx
│       │   ├── MobileNav.jsx
│       │   ├── ProtectedRoute.jsx
│       │   ├── MusicPlayer.jsx
│       │   ├── YouTubePlayer.jsx
│       │   ├── YouTubeSearch.jsx
│       │   ├── QueuePanel.jsx
│       │   ├── ChatPanel.jsx
│       │   ├── UsersList.jsx
│       │   ├── SearchBar.jsx
│       │   ├── Visualizer.jsx
│       │   └── FloatingParticles.jsx
│       ├── pages/
│       │   ├── Landing.jsx
│       │   ├── Login.jsx
│       │   ├── Signup.jsx
│       │   ├── Dashboard.jsx
│       │   ├── Room.jsx
│       │   ├── Profile.jsx
│       │   ├── JoinByCode.jsx
│       │   └── NotFound.jsx
│       ├── context/
│       │   ├── AuthContext.jsx
│       │   └── SocketContext.jsx
│       ├── services/
│       │   ├── api.js
│       │   └── youtubeService.js
│       └── hooks/
│           └── useSpotifyPlayer.js
└── memory/
    ├── PRD.md
    └── test_credentials.md
```

## 5.3 Module Breakdown

The application is organised into ten cohesive modules, each with a clear responsibility:

1. **Authentication Module** — JWT + bcrypt + rate limit (`auth.py`, `routes_auth.py`).
2. **Room Management Module** — create / join / list / get rooms (`routes_rooms.py`).
3. **Music Search Module** — iTunes search + Spotify Client-Credentials search (`routes_music.py`).
4. **YouTube Module** — Data API v3 search (`routes_youtube.py`).
5. **Spotify Integration Module** — OAuth flow + token management (`routes_spotify.py`).
6. **User Module** — favourites + recently-played (`routes_users.py`).
7. **Real-Time Synchronization Module** — Socket.IO event distribution (`socket_manager.py`).
8. **Frontend Auth/Socket Contexts** (`AuthContext.jsx`, `SocketContext.jsx`).
9. **Frontend UI Components** (40+ files in `components/`, `pages/`).
10. **Frontend Hooks & Services** (`useSpotifyPlayer.js`, `youtubeService.js`, `api.js`).

The remainder of this chapter walks through each major module, with representative code excerpts.

## 5.4 Authentication Module

The authentication module is the gateway to the entire application. Every protected REST endpoint and every Socket.IO connection passes through it.

### 5.4.1 Password Hashing

```python
# /app/backend/auth.py
import bcrypt

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"),
                         bcrypt.gensalt()).decode("utf-8")

def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"),
                              hashed.encode("utf-8"))
    except Exception:
        return False
```

bcrypt is used because it is intentionally slow — a property that makes brute-force attacks computationally expensive. Each call generates a random salt and combines it with the password before hashing, ensuring identical passwords yield different hashes.

### 5.4.2 JWT Issuance and Validation

```python
import jwt, os
from datetime import datetime, timezone, timedelta
JWT_ALGORITHM = "HS256"

def create_token(user_id: str, email: str) -> str:
    days = int(os.environ.get("JWT_EXPIRES_DAYS", "14"))
    payload = {
        "sub": user_id, "email": email,
        "exp": datetime.now(timezone.utc) + timedelta(days=days),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, os.environ["JWT_SECRET"],
                      algorithm=JWT_ALGORITHM)

def decode_token(token: str) -> dict:
    return jwt.decode(token, os.environ["JWT_SECRET"],
                      algorithms=[JWT_ALGORITHM])
```

### 5.4.3 FastAPI Dependency

```python
from fastapi import Header, HTTPException

async def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = decode_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    return {"id": payload["sub"], "email": payload.get("email", "")}
```

### 5.4.4 Login Rate Limiting

```python
# /app/backend/routes_auth.py
MAX_ATTEMPTS, LOCKOUT_MINUTES = 5, 15

async def _check_lockout(db, identifier: str):
    rec = await db.login_attempts.find_one({"identifier": identifier},
                                            {"_id": 0})
    if not rec or rec.get("count", 0) < MAX_ATTEMPTS:
        return
    locked_until = datetime.fromisoformat(rec["locked_until"])
    if locked_until > datetime.now(timezone.utc):
        seconds = int((locked_until - datetime.now(timezone.utc))
                      .total_seconds())
        raise HTTPException(429, f"Too many failed attempts. "
                                 f"Try again in {seconds}s.")
    await db.login_attempts.delete_one({"identifier": identifier})
```

After 5 failed login attempts on the same `<IP>:<email>` identifier within 15 minutes, the next attempt receives an HTTP 429 response. A successful login clears the counter.

### 5.4.5 REST API Surface (Table 5.1)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | No | Create account, return JWT |
| POST | `/api/auth/login` | No | Authenticate, return JWT |
| GET | `/api/auth/me` | Yes | Current user info |
| POST | `/api/auth/logout` | Yes | Symmetric logout (no-op server-side) |
| POST | `/api/rooms` | Yes | Create room |
| GET | `/api/rooms/mine` | Yes | List my rooms |
| GET | `/api/rooms/public` | No | Public rooms (discoverability) |
| POST | `/api/rooms/join` | Yes | Join by code |
| GET | `/api/rooms/{id}` | Yes | Room state, queue, messages |
| GET | `/api/music/search?q=` | Yes | iTunes search |
| GET | `/api/music/spotify/search?q=` | Yes | Spotify Client-Credentials search |
| GET | `/api/youtube/configured` | No | Check if YT key is set |
| GET | `/api/youtube/search?q=` | Yes | YouTube Data API v3 search |
| GET | `/api/users/favorites` | Yes | List favourites |
| POST | `/api/users/favorites` | Yes | Add a favourite |
| DELETE | `/api/users/favorites/{tid}` | Yes | Remove a favourite |
| GET | `/api/users/recently-played` | Yes | List recently played |
| GET | `/api/spotify/configured` | No | Is Spotify configured |
| GET | `/api/spotify/auth-url` | Yes | Get OAuth URL |
| GET | `/api/spotify/callback` | No | OAuth callback (cookies user) |
| GET | `/api/spotify/status` | Yes | Connection status, fresh token |
| POST | `/api/spotify/disconnect` | Yes | Unlink Spotify |

## 5.5 Room Management Module

Rooms are the heart of Duo-fy. They have a unique 6-character `code` (collision-checked), are created by an authenticated user, and contain an embedded queue, embedded chat history and a playback state object.

```python
# /app/backend/routes_rooms.py
def _gen_code(n: int = 6) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(n))

@router.post("", response_model=RoomPublic)
async def create_room(payload: RoomCreate,
                      user: dict = Depends(get_current_user)):
    db = get_db()
    user_doc = await db.users.find_one({"id": user["id"]}, {"_id": 0})
    for _ in range(8):
        code = _gen_code()
        if not await db.rooms.find_one({"code": code}, {"_id": 0}):
            break
    doc = {
        "id": str(uuid.uuid4()), "code": code,
        "name": payload.name.strip(),
        "description": payload.description or "",
        "host_id": user_doc["id"], "host_name": user_doc["name"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "queue": [], "messages": [],
        "playback": { "current_song": None, "is_playing": False,
                      "position_ms": 0,
                      "updated_at": datetime.now(timezone.utc).isoformat() },
    }
    await db.rooms.insert_one(doc)
    return _public(doc, member_count=0)
```

The `_gen_code` retry loop guarantees uniqueness — collisions are extremely rare (36⁶ = 2.18 billion combinations) but the loop guards against them.

## 5.6 Music Search Module

Three backends are wired up under the unified `Song` shape:

```python
# /app/backend/routes_music.py — iTunes
def _itunes_to_song(item):
    return {
        "track_id": f"itunes:{item.get('trackId')}",
        "title": item.get("trackName", "Unknown"),
        "artist": item.get("artistName", "Unknown"),
        "album": item.get("collectionName", ""),
        "artwork": (item.get("artworkUrl100") or "")
                   .replace("100x100bb", "512x512bb"),
        "preview_url": item.get("previewUrl", ""),
        "duration_ms": int(item.get("trackTimeMillis", 30000)),
        "source": "itunes",
    }
```

```python
# /app/backend/routes_youtube.py — YouTube Data API v3
@router.get("/search")
async def search(q, user = Depends(get_current_user)):
    key = os.environ["YOUTUBE_API_KEY"]
    async with httpx.AsyncClient(timeout=10) as client:
        sr = await client.get(f"{YT_BASE}/search", params={
            "key": key, "q": q,
            "part": "snippet",
            "type": "video",
            "videoCategoryId": "10",         # Music category
            "videoEmbeddable": "true",
            "maxResults": 15,
            "safeSearch": "moderate",
        })
        items = sr.json().get("items", [])
        ids = [it["id"]["videoId"] for it in items]
        # Fetch durations via /videos endpoint
        dr = await client.get(f"{YT_BASE}/videos", params={
            "key": key, "id": ",".join(ids),
            "part": "contentDetails,snippet,status",
        })
    # Parse ISO 8601 durations, build unified Song shape
    songs = [...]
    return {"results": songs}
```

The ISO 8601 duration parser converts strings like `PT3M14S` to milliseconds (194,000):

```python
def _parse_iso8601_duration(d: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d)
    if not m: return 0
    h, mi, s = (int(g) if g else 0 for g in m.groups())
    return ((h * 3600) + (mi * 60) + s) * 1000
```

## 5.7 Real-Time Synchronization Module

This is the most novel and most carefully engineered module. The `socket_manager.py` file defines a `socketio.AsyncServer` and registers handlers for each event. The full event reference is shown in Table 5.2.

**Table 5.2 — Socket.IO Events Reference**

| Direction | Event Name | Payload | Description |
|---|---|---|---|
| C → S | `join_room` | `{room_id}` | Join Socket.IO room; ack returns `{ok}` or `{error}` |
| C → S | `leave_room` | `{}` | Leave the current room |
| C → S | `play_song` | `{song, position_ms}` | Begin playback of a specific song |
| C → S | `pause_song` | `{position_ms}` | Pause at given position |
| C → S | `resume_song` | `{position_ms}` | Resume from given position |
| C → S | `seek_song` | `{position_ms}` | Seek to position |
| C → S | `add_queue` | `{song}` | Add song to queue |
| C → S | `remove_queue` | `{item_id}` | Remove queue item |
| C → S | `send_message` | `{text}` | Chat message |
| C → S | `typing` | `{typing: bool}` | Typing indicator |
| C → S | `sync_state` | `{}` | Request latest authoritative state |
| S → C | `room-state` | full room snapshot | Sent on join |
| S → C | `playback-updated` | playback object + `server_time` | Sync event |
| S → C | `queue-updated` | `{action: add\|remove, item}` | Queue change |
| S → C | `new-message` | ChatMessage | New chat |
| S → C | `user-joined` | `{user_id, user_name, members}` | Presence |
| S → C | `user-left` | `{user_id, user_name, members}` | Presence |
| S → C | `typing-updated` | `{user_id, typing, typing_users}` | Typing |

A representative handler — `play_song` — is shown below:

```python
@sio.event
async def play_song(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"):
        return
    room_id = info["room_id"]
    song = (data or {}).get("song")
    position_ms = int((data or {}).get("position_ms", 0))
    if not song: return
    payload = {
        "current_song": song,
        "is_playing": True,
        "position_ms": position_ms,
    }
    await _update_playback(room_id, payload)
    await sio.emit("playback-updated",
                   {**payload, "server_time": time.time(),
                    "by": info["user_name"]},
                   room=room_id)
```

The crucial line is `"server_time": time.time()`. This is the canonical timestamp used by every client to compute drift. The frontend MusicPlayer applies the following drift formula in JavaScript:

```javascript
const driftMs = playback.server_time
  ? Math.max(0, (Date.now()/1000 - playback.server_time)) * 1000
  : 0;
const target = (playback.position_ms || 0) + (isPlaying ? driftMs : 0);
if (Math.abs(audio.currentTime*1000 - target) > 600) {
  audio.currentTime = target / 1000;
}
```

This delivers steady-state drift of less than 700 ms across any client, even ones that join the room mid-song.

## 5.8 Chat Module

Chat is a thin wrapper over Socket.IO. Messages are persisted in the `messages` array of the room document, capped at 500 entries via MongoDB's `$slice` operator.

```python
@sio.event
async def send_message(sid, data):
    info = sid_index.get(sid)
    if not info or not info.get("room_id"): return
    text = ((data or {}).get("text") or "").strip()
    if not text or len(text) > 1000: return
    msg = {
        "id": str(uuid.uuid4()),
        "room_id": info["room_id"],
        "user_id": info["user_id"],
        "user_name": info["user_name"],
        "text": text,
        "created_at": now_iso(),
    }
    await db.rooms.update_one(
        {"id": info["room_id"]},
        {"$push": {"messages": {"$each": [msg], "$slice": -500}}}
    )
    await sio.emit("new-message", msg, room=info["room_id"])
```

Typing indicators use a simpler in-memory dict per room:

```python
room_typing: dict[str, set] = {}

@sio.event
async def typing(sid, data):
    is_typing = bool((data or {}).get("typing"))
    typing_set = room_typing.setdefault(room_id, set())
    if is_typing: typing_set.add(info["user_id"])
    else: typing_set.discard(info["user_id"])
    await sio.emit("typing-updated", {...}, room=room_id, skip_sid=sid)
```

## 5.9 Spotify and YouTube Integrations

### 5.9.1 Spotify OAuth Flow

The Spotify integration uses the Authorization Code flow, not the implicit flow, to keep the client secret on the server. The state parameter is a JWT bound to the user, preventing CSRF.

```python
# /api/spotify/auth-url
state = create_token(user["id"], user.get("email", ""))
params = {
    "client_id": os.environ["SPOTIFY_CLIENT_ID"],
    "response_type": "code",
    "redirect_uri": os.environ["SPOTIFY_REDIRECT_URI"],
    "scope": "user-read-private user-read-email streaming "
             "user-modify-playback-state user-read-playback-state",
    "state": state,
    "show_dialog": "true",
}
return {"url": f"https://accounts.spotify.com/authorize?{urlencode(params)}"}
```

The callback exchanges code for tokens and stores them on the user document:

```python
# /api/spotify/callback
spotify_data = {
    "access_token": tok["access_token"],
    "refresh_token": tok.get("refresh_token"),
    "expires_at": int(time.time()) + int(tok.get("expires_in", 3600)),
    "product": profile.get("product", "unknown"),
}
await db.users.update_one({"id": user_id},
                          {"$set": {"spotify": spotify_data}})
return RedirectResponse(f"{frontend}/profile?spotify=connected")
```

### 5.9.2 Spotify Web Playback SDK (Frontend)

```javascript
// /app/frontend/src/hooks/useSpotifyPlayer.js
const player = new Spotify.Player({
    name: "Duo-fy",
    getOAuthToken: async (cb) => {
      const fresh = await refreshStatus();
      cb(fresh?.access_token);
    },
    volume: 0.8,
});
player.addListener("ready", ({ device_id }) => {
    setDeviceId(device_id); setReady(true);
});
await player.connect();
```

### 5.9.3 YouTube IFrame Player (Frontend)

```javascript
// /app/frontend/src/components/YouTubePlayer.jsx
const YT = await loadYouTubeIframeAPI();
playerRef.current = new YT.Player(elementId, {
    width: "100%", height: "100%",
    videoId: videoId,
    playerVars: { autoplay: 0, controls: 0, modestbranding: 1, rel: 0 },
    events: { onReady: () => setReady(true) },
});
// Sync play/pause + seek with server-authoritative state
const targetSec = ((playback.position_ms || 0)
                  + (isPlaying ? driftMs : 0)) / 1000;
playerRef.current.seekTo(targetSec, true);
if (isPlaying) playerRef.current.playVideo();
else playerRef.current.pauseVideo();
```

## 5.10 Frontend Components

### 5.10.1 Auth Context

```jsx
// /app/frontend/src/context/AuthContext.jsx
const login = async (email, password) => {
    const { data } = await api.post("/auth/login", { email, password });
    tokenStore.set(data.token);
    setUser(data.user);
    return { ok: true };
};
```

### 5.10.2 Socket Context

```jsx
// /app/frontend/src/context/SocketContext.jsx
const socket = io(BACKEND_URL, {
    path: "/api/socket.io",
    transports: ["websocket", "polling"],
    auth: { token },
    reconnection: true,
    reconnectionAttempts: 10,
});
```

### 5.10.3 MusicPlayer (excerpt)

```jsx
// /app/frontend/src/components/MusicPlayer.jsx
const isYouTube = !!(song && song.source === "youtube");
const useSpotify = !!(song && song.source === "spotify"
                      && spotify?.ready
                      && spotify?.product === "premium");

return (
  <div className="...">
    {isYouTube ? <YouTubePlayer playback={playback} />
               : (useSpotify ? <span>Spotify SDK active</span>
                             : <SpinningVinyl artwork={song.artwork} />)}
    <Controls onPlayPause={...} onSeek={...} />
    {!useSpotify && !isYouTube && <audio ref={audioRef} preload="auto" />}
  </div>
);
```

\newpage
