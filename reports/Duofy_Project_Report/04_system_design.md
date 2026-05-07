# CHAPTER 4
# SYSTEM DESIGN

## 4.1 System Architecture

Duo-fy follows a classical **three-tier client-server architecture** augmented with a **real-time event distribution layer**. The three tiers are the *Presentation Tier*, the *Application Tier* and the *Data Tier*.

### 4.1.1 Presentation Tier

The presentation tier is a **React 19 Single-Page Application** delivered as a bundle of HTML, CSS and JavaScript over HTTPS. Once the bundle is loaded into the browser, all subsequent navigation is performed client-side via React Router, and all data exchanges happen over two channels: HTTPS for REST API calls and WSS (WebSocket Secure) for Socket.IO events. The presentation tier contains:

- **Routes** (`/`, `/login`, `/signup`, `/dashboard`, `/room/:roomId`, `/profile`, `/join/:code`, `/*`).
- **Pages** (Landing, Login, Signup, Dashboard, Room, Profile, JoinByCode, NotFound).
- **Reusable components** (Sidebar, MobileNav, MusicPlayer, YouTubePlayer, QueuePanel, ChatPanel, UsersList, SearchBar, Visualizer, FloatingParticles, ProtectedRoute).
- **Context providers** (AuthContext for the JWT and user object, SocketContext for the active Socket.IO connection).
- **Services** (api.js axios instance with interceptors, youtubeService.js for YouTube IFrame loading).
- **Hooks** (useSpotifyPlayer for the Web Playback SDK).

### 4.1.2 Application Tier

The application tier is a **FastAPI 0.110 + python-socketio** Python application running on Uvicorn. It exposes:

- **REST endpoints** under the `/api` prefix, organised into routers: `routes_auth.py`, `routes_rooms.py`, `routes_music.py`, `routes_users.py`, `routes_spotify.py`, `routes_youtube.py`.
- **A Socket.IO ASGI app** mounted at the path `/api/socket.io`, with all event handlers in `socket_manager.py`.
- **Authentication helpers** in `auth.py` (bcrypt hashing, JWT issuance, JWT decoding, FastAPI dependency `get_current_user`).
- **Data models** in `models.py` (Pydantic schemas for User, Room, Song, ChatMessage, PlaybackState, etc.).

The two — REST and Socket.IO — are wrapped together at the very bottom of `server.py` via:

```python
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app, socketio_path="/api/socket.io")
```

…so that Uvicorn can serve both protocols on the single port 8001.

### 4.1.3 Data Tier

The data tier is a **MongoDB** instance accessed asynchronously through the **Motor** driver. Three collections are used:

- `users` — one document per registered user.
- `rooms` — one document per music room, with embedded queue and chat messages.
- `login_attempts` — short-lived records of failed login attempts for brute-force protection.

Each collection has the indexes described in §4.8.

### 4.1.4 Real-Time Event Distribution Layer

Although strictly part of the application tier, the real-time layer deserves separate description because of its centrality to Duo-fy's value proposition. It is implemented as `socketio.AsyncServer` and supports the events listed in Table 5.2 (Chapter 5). Event distribution is **room-scoped** — every Socket.IO room corresponds to a Duo-fy room, identified by the room's `id`. When a user joins a Duo-fy room, the backend places their socket session in the corresponding Socket.IO room; broadcasts are then automatically restricted to that room's members.

### 4.1.5 Architecture Diagram (Figure 4.1)

```
+---------------------------------------------------------------+
|                       PRESENTATION TIER                       |
|                                                               |
|  +------------+   +-------------+   +---------------------+   |
|  |  Browser   |   |  Browser    |   |  Mobile Browser     |   |
|  |  (Alice)   |   |  (Bob)      |   |  (Carol)            |   |
|  +------+-----+   +------+------+   +----------+----------+   |
|         |                |                     |              |
+---------|----------------|---------------------|--------------+
          |                |                     |
       HTTPS / WSS       HTTPS / WSS         HTTPS / WSS
          |                |                     |
          v                v                     v
+---------------------------------------------------------------+
|                       APPLICATION TIER                        |
|                                                               |
|   +----------------------+    +-------------------------+     |
|   |   FastAPI Routes     |    |   python-socketio       |     |
|   |   (REST /api/*)      |    |   AsyncServer           |     |
|   |                      |    |   path=/api/socket.io   |     |
|   |   - auth             |    |                         |     |
|   |   - rooms            |    |   Events:               |     |
|   |   - music            |    |   - join_room           |     |
|   |   - users            |    |   - play_song           |     |
|   |   - spotify          |    |   - pause_song          |     |
|   |   - youtube          |    |   - seek_song           |     |
|   +----------+-----------+    |   - send_message        |     |
|              |                |   - typing              |     |
|              |                +-----------+-------------+     |
|              v                            v                   |
|         +----+----------------------------+----+              |
|         |     Authentication & Models           |             |
|         |     (auth.py, models.py)              |             |
|         +-----------------+----------------------+            |
+---------------------------|-----------------------------------+
                            |
                         Motor (async MongoDB driver)
                            |
+---------------------------v-----------------------------------+
|                          DATA TIER                            |
|                                                               |
|     +---------+    +---------+    +-------------------+       |
|     |  users  |    |  rooms  |    |  login_attempts   |       |
|     +---------+    +---------+    +-------------------+       |
|                                                               |
|                       MongoDB                                 |
+---------------------------------------------------------------+
            |                              ^
            |                              |
            |         External APIs        |
            |                              |
   +--------+--------+  +-------+--------+ |
   | iTunes Search   |  | Spotify Web    | |
   | (no auth req'd) |  | API + SDK      | |
   +-----------------+  +----------------+ |
                                           |
                        +------------------+
                        | YouTube Data v3  |
                        | + IFrame Player  |
                        +------------------+
```

**Figure 4.1 — Three-tier architecture of Duo-fy.**

## 4.2 Use Case Diagram (Figure 4.2)

A use case diagram shows the high-level interactions between users (actors) and the system. Duo-fy has two principal actors: the **Authenticated User** (any registered user who is signed in) and the **External APIs** (iTunes, Spotify, YouTube). Although the External APIs are technically not human actors, modeling them in the use-case diagram helps clarify the system boundaries.

The use cases for the Authenticated User are:

- *Register* — create a new account with email and password.
- *Login* — authenticate and receive a JWT.
- *Logout* — discard the JWT.
- *Create Room* — make a new music room.
- *Join Room* — enter an existing room by code or deep link.
- *Search Music* — find songs in iTunes / Spotify / YouTube.
- *Add Song to Queue* — append a song to the room's shared queue.
- *Play / Pause / Seek* — control synchronized playback.
- *Send Chat Message* — chat with other room members.
- *View Profile* — see favourites and recently-played.
- *Connect Spotify* — link a Spotify Premium account via OAuth.
- *Mark Song as Favorite* — save to favourites list.

The Use Case Diagram is depicted symbolically as follows (rendered as labelled ovals connected to the Authenticated User stick figure):

- (Register) — solid line to User
- (Login) — solid line to User
- (Create Room) — solid line to User; «include» to (Login)
- (Join Room) — solid line to User
- (Search Music) — solid line to User; line to External APIs
- (Add to Queue) — «extend» from (Search Music)
- (Play Song) — «extend» from (Add to Queue)
- (Send Chat) — solid line to User
- (Connect Spotify) — solid line to User; line to Spotify
- (View Profile) — solid line to User

## 4.3 Class Diagram (Figure 4.3)

Although Duo-fy is built primarily in Python (which is multi-paradigm) and JavaScript (functional / object-prototype), several Pydantic and React-state classes structure the data flow. The principal classes are:

```
+-----------------------+        +-----------------------+
|       UserCreate      |        |       UserLogin       |
+-----------------------+        +-----------------------+
| - email: EmailStr     |        | - email: EmailStr     |
| - password: str       |        | - password: str       |
| - name: str           |        +-----------------------+
+-----------------------+

+-----------------------+        +-----------------------+
|      UserPublic       |        |     AuthResponse      |
+-----------------------+        +-----------------------+
| - id: str             |        | - token: str          |
| - email: EmailStr     |        | - user: UserPublic    |
| - name: str           |        +-----------------------+
| - avatar: str?        |
| - created_at: str     |
+-----------------------+

+-----------------------+        +-----------------------+
|      RoomCreate       |        |       RoomPublic      |
+-----------------------+        +-----------------------+
| - name: str           |        | - id: str             |
| - description: str?   |        | - code: str           |
+-----------------------+        | - name: str           |
                                 | - description: str    |
+-----------------------+        | - host_id: str        |
|        Song           |        | - host_name: str      |
+-----------------------+        | - created_at: str     |
| - track_id: str       |        | - member_count: int   |
| - title: str          |        +-----------------------+
| - artist: str         |
| - album: str          |        +-----------------------+
| - artwork: str        |        |      QueueItem        |
| - preview_url: str    |        +-----------------------+
| - duration_ms: int    |        | + id: str             |
| - source: str         |  --->  | + added_by: str       |
| - uri: str            |        | + added_by_name: str  |
| - video_id: str       |        | + added_at: str       |
+-----------------------+        +-----------------------+
                                 (extends Song)

+-----------------------+        +-----------------------+
|     ChatMessage       |        |    PlaybackState      |
+-----------------------+        +-----------------------+
| - id: str             |        | - room_id: str        |
| - room_id: str        |        | - current_song: Song? |
| - user_id: str        |        | - is_playing: bool    |
| - user_name: str      |        | - position_ms: int    |
| - text: str           |        | - updated_at: str     |
| - created_at: str     |        | - server_time: float  |
+-----------------------+        +-----------------------+
```

**Figure 4.3 — Class diagram of the core domain models.**

## 4.4 Activity Diagrams (Figures 4.4-4.6)

### Figure 4.4 — User Registration

```
   ( Start )
      |
      v
[ User opens /signup ]
      |
      v
[ User fills name, email, password ]
      |
      v
[ Frontend POSTs /api/auth/register ]
      |
      v
< Email already exists? > -- Yes --> [ Show error toast ] --> ( End )
      | No
      v
[ Backend hashes password (bcrypt) ]
      |
      v
[ Backend creates user document in MongoDB ]
      |
      v
[ Backend issues JWT, returns {token, user} ]
      |
      v
[ Frontend stores token in localStorage ]
      |
      v
[ Frontend updates AuthContext.user ]
      |
      v
[ Frontend navigates to /dashboard ]
      |
      v
   ( End )
```

### Figure 4.5 — Joining a Room (deep link)

```
   ( Start: user clicks /join/T9G1IY )
      |
      v
[ JoinByCode page loads ]
      |
      v
< user authenticated? > -- No --> [ Save code to sessionStorage ]
      | Yes                              |
      v                                  v
[ POST /api/rooms/join with code ]   [ Redirect to /login ]
      |                                  |
      v                                  v
< room found? > -- No --> [ toast error ]   ...after login...
      | Yes                                  |
      v                                      v
[ Navigate to /room/<id> ]      [ Read sessionStorage ]
      |                                      |
      v                                      v
[ SocketContext joins Socket.IO room ]  [ Navigate to /join/<code> ]
      |                                      |
      v                                      v
[ Server emits room-state ]               (loops back)
      |
      v
[ Player, queue, chat, members render ]
      |
      v
   ( End )
```

### Figure 4.6 — Synchronized Playback

```
   ( Start )
      |
      v
[ Alice clicks Play in MusicPlayer ]
      |
      v
[ Frontend emits play_song with {song, position_ms:0} ]
      |
      v
[ Server validates session, updates rooms.<id>.playback ]
      |
      v
[ Server stamps server_time = epoch_now ]
      |
      v
[ Server broadcasts playback-updated to room ]
      |
      v
+-----------+----------+
|                      |
v                      v
[ Alice client          [ Bob client
  receives event ]        receives event ]
      |                       |
      v                       v
[ Compute drift =        [ Compute drift =
  now - server_time ]      now - server_time ]
      |                       |
      v                       v
[ target_pos =           [ target_pos =
  position_ms+drift ]      position_ms+drift ]
      |                       |
      v                       v
[ if |current-target|    [ if |current-target|
  > 600ms: seek ]          > 600ms: seek ]
      |                       |
      v                       v
[ player.play() ]        [ player.play() ]
      |                       |
      v                       v
( End )                  ( End )
```

## 4.5 Sequence Diagrams

### Figure 4.7 — Authentication Sequence

```
User       Browser           FastAPI            MongoDB
 |            |                 |                  |
 |--enters--->|                 |                  |
 | creds      |                 |                  |
 |            |---POST /login-->|                  |
 |            |                 |---find_one()---->|
 |            |                 |<---user doc------|
 |            |                 |                  |
 |            |                 |--bcrypt.checkpw->|
 |            |                 |                  |
 |            |                 |--create_token()->|
 |            |<--{token,user}--|                  |
 |            |--store JWT in   |                  |
 |            |  localStorage   |                  |
 |            |                 |                  |
 |            |---GET /me------>|                  |
 |            |   Bearer JWT    |---find_one()---->|
 |            |                 |<---user doc------|
 |            |<---user---------|                  |
```

### Figure 4.8 — Play Song Sync (Two-Client)

```
Alice      ServerSIO       MongoDB          Bob
 |            |               |              |
 |--play_song>|               |              |
 |            |--update------>|              |
 |            |  rooms.<id>   |              |
 |            |  .playback    |              |
 |            |<--ok----------|              |
 |            |                              |
 |            |---broadcast playback-updated->| (to Alice & Bob)
 |<-----------|                              |<-----------|
 |            |                              |
[seek+play]  [seek+play already in Alice]   [seek+play]
```

### Figure 4.9 — Chat Message

```
Alice      ServerSIO       MongoDB         Bob
 |            |               |              |
 |--send_msg->|               |              |
 |            |--$push------->|              |
 |            |  messages     |              |
 |            |<--ok----------|              |
 |            |                              |
 |            |---broadcast new-message------|
 |<-----------|                              |<-----|
 |            |                              |
[render]    [chat panel updates]            [render]
```

## 4.6 Data Flow Diagrams

### Figure 4.10 — DFD Level 0 (Context Diagram)

```
       +-------------+                   +------------------+
       |             |  HTTPS / WSS      |                  |
       |    User     | <===============> |     Duo-fy       |
       |             |                   |   (the system)   |
       +-------------+                   +------------------+
                                                ^
                                                |
                                           HTTPS/JSON
                                                |
                                                v
                              +-----------+-----+-----+----------+
                              | iTunes    | Spotify | YouTube   |
                              | Search    | Web API | Data API  |
                              +-----------+---------+-----------+
```

### Figure 4.11 — DFD Level 1

```
   +--------+      auth req       +-----------+
   |  User  |-------------------->|  Auth     |
   +--------+                     |  Service  |
       |                          +-----+-----+
       |  HTTP/Socket events            |
       v                                v
   +--------+   (validated)      +-------------+
   |  API   |<------------------>|  MongoDB    |
   |Gateway |                    |  (users,    |
   |        |                    |   rooms,    |
   +--+--+--+                    |   attempts) |
      |  |                       +-------------+
      |  |
      |  +---> Music Service ---> External APIs
      |
      +------> Realtime Service (Socket.IO room broadcasts)
```

### Figure 4.12 — DFD Level 2 (Room Module)

```
                     +--------------------+
       create_room   |    Room Service    |  emit room-state
   ---------------->-|                    |->---------------->
                     |   - validate auth  |
       join_room     |   - generate code  |
   ---------------->-|   - upsert in DB   |
                     |   - emit user-     |
       leave_room    |     joined         |
   ---------------->-|                    |
                     +---------+----------+
                               |
                               v
                     +---------+----------+
                     |     MongoDB        |
                     |     rooms          |
                     +--------------------+
```

## 4.7 Entity Relationship Diagram (Figure 4.13)

Although MongoDB is a document database (not a relational database), an ER diagram is still helpful for visualising the conceptual entities and their relationships.

```
   +---------+       creates    +--------+
   |  USER   |----------------->|  ROOM  |
   +----+----+                  +---+----+
        |                           |
        | favourites/             contains
        | recently-played            |
        |                           v
        |                       +-------+
        |                       | QUEUE |
        |                       | ITEM  |
        |                       +---+---+
        |                           |
        |                          is-a
        v                           v
   +---------+                  +-------+
   |  SONG   |<-----------------|  SONG |
   +---------+                  +-------+
        ^
        |
        | references
        |
   +----+----+
   | CHAT_MSG|--------> belongs-to ROOM
   +---------+
```

## 4.8 Database Schema (MongoDB Collections)

### 4.8.1 `users` Collection

**Table 4.1 — `users` Collection Schema**

| Field | Type | Description |
|---|---|---|
| `_id` | ObjectId | MongoDB auto ID — never returned to clients |
| `id` | string (UUID4) | Stable application-level ID |
| `email` | string | Unique, indexed, lower-cased |
| `name` | string | Display name |
| `password_hash` | string | bcrypt hash (never returned) |
| `avatar` | string \| null | Profile picture URL |
| `favorites` | array of Song | Capped at 50 |
| `recently_played` | array of Song | Capped at 30 |
| `spotify` | object \| null | Linked Spotify account info |
| `created_at` | string (ISO 8601) | Account creation timestamp |

**Indexes:** unique on `email`, unique on `id`.

### 4.8.2 `rooms` Collection

**Table 4.2 — `rooms` Collection Schema**

| Field | Type | Description |
|---|---|---|
| `id` | string (UUID4) | Application-level ID |
| `code` | string | 6-character alphanumeric unique code |
| `name` | string | Room name |
| `description` | string | Optional description |
| `host_id` | string | UUID of the room creator |
| `host_name` | string | Display name of the host |
| `created_at` | string (ISO 8601) | Room creation timestamp |
| `queue` | array of QueueItem | Shared queue, capped at ~500 |
| `messages` | array of ChatMessage | Last 500 chat messages |
| `playback` | object | Current playback state — see below |

**Indexes:** unique on `id`, unique on `code`.

The embedded `playback` object has fields:

```json
{
  "current_song": { ...Song object... } | null,
  "is_playing": false,
  "position_ms": 0,
  "updated_at": "2026-02-07T12:34:56+00:00"
}
```

### 4.8.3 `login_attempts` Collection

**Table 4.3 — `login_attempts` Collection Schema**

| Field | Type | Description |
|---|---|---|
| `identifier` | string | Format: `<ip>:<email>` |
| `count` | int | Number of failed attempts in window |
| `locked_until` | string (ISO 8601) | UTC time when lockout expires |
| `updated_at` | string (ISO 8601) | Last update time |

**Indexes:** unique on `identifier`.

## 4.9 UI/UX Design Guidelines

The visual identity of Duo-fy follows a set of design principles consciously chosen to evoke an *intimate, premium, modern* feel — rather than the generic light-mode purple-gradient aesthetic typical of student web projects.

### 4.9.1 Color Palette (Figure 4.14)

| Role | Hex | Usage |
|---|---|---|
| Background primary | `#050505` | Page background |
| Background secondary | `#0A0A0A` | Sidebar, mobile nav |
| Background tertiary | `#121212` | Card backgrounds |
| Accent primary | `#E11D48` | Buttons, links, highlights (rose-600) |
| Accent hover | `#BE123C` | Hovered buttons |
| Text primary | `#FAFAFA` | Foreground text |
| Text secondary | `#A1A1AA` | Subdued text |
| Text muted | `#52525B` | Captions, hints |

### 4.9.2 Typography

- **Headings**: Outfit (Google Fonts), `font-medium`, `tracking-tighter`, sizes from `text-2xl` to `text-6xl`.
- **Body**: Manrope (Google Fonts), `text-base`, `leading-relaxed`.
- **Code/numbers**: JetBrains Mono.

### 4.9.3 Components

- **Glassmorphism cards**: `bg-white/[0.03]`, `backdrop-blur-xl`, `border border-white/10`, `rounded-2xl`.
- **Buttons**: Rose-600 primary, white-on-dark secondary, ghost text-only tertiary. Full pill shape. 300 ms transition.
- **Animations**: Framer Motion fade-and-slide-up on page load; CSS keyframe `pulse-ring`, `spin-slow`, `shimmer`, `float-up`, `vbar`.

### 4.9.4 Responsiveness

- Desktop (≥ 1024 px): persistent sidebar (260 px) + main pane.
- Tablet (768-1023 px): collapsed to single column with mobile nav top bar.
- Mobile (≤ 767 px): mobile nav drawer with hamburger trigger, full-width cards, single-column layout.

\newpage
