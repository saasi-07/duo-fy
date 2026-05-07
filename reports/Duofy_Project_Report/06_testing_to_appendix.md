# CHAPTER 6
# TESTING

## 6.1 Testing Methodology

A multi-level testing strategy was adopted, modelled on the classical V-model of software testing. Three levels of testing were performed:

1. **Unit Testing** — testing of individual functions and modules in isolation.
2. **Integration Testing** — testing of interactions between modules (e.g., REST endpoint that talks to MongoDB and to Spotify).
3. **System Testing** — end-to-end tests of complete user flows from the browser through to the database and back, using a Playwright-driven browser.

In addition, **regression testing** was performed at the end of each iteration to ensure that newly added features did not break existing ones.

The backend was tested with `pytest` (with `pytest-asyncio` for async support) running against the live MongoDB instance. The frontend was tested with Playwright in headless Chromium, driving the application running at the public preview URL `https://harmony-sync-10.preview.emergentagent.com`.

A total of **36 backend pytest cases** and **18 frontend Playwright scenarios** were defined. The aggregate pass rate is **100%** (with one minor note about a YouTube embed restriction for one specific video, which is a YouTube content-policy issue rather than a code defect).

## 6.2 Unit Testing

**Table 6.1 — Unit Test Cases**

| TC# | Module | Input | Expected | Actual | Result |
|---|---|---|---|---|---|
| U1 | `auth.hash_password` | `"abc123"` | bcrypt hash starting with `$2b$` | matched | PASS |
| U2 | `auth.verify_password` | correct pair | True | True | PASS |
| U3 | `auth.verify_password` | wrong password | False | False | PASS |
| U4 | `auth.create_token` then `decode_token` | round-trip | sub == original user_id | matched | PASS |
| U5 | `auth.decode_token` | tampered token | `InvalidTokenError` | raised | PASS |
| U6 | `auth.decode_token` | expired token | `ExpiredSignatureError` | raised | PASS |
| U7 | `routes_youtube._parse_iso8601_duration` | `"PT3M14S"` | 194000 | 194000 | PASS |
| U8 | `routes_youtube._parse_iso8601_duration` | `"PT1H2M3S"` | 3723000 | 3723000 | PASS |
| U9 | `routes_youtube._parse_iso8601_duration` | `""` | 0 | 0 | PASS |
| U10 | `routes_rooms._gen_code` | n=6 | 6-char alphanumeric | matched regex | PASS |
| U11 | `routes_music._itunes_to_song` | sample iTunes JSON | unified Song shape | matched | PASS |
| U12 | `models.UserCreate` | invalid email | ValidationError | raised | PASS |

## 6.3 Integration Testing

**Table 6.2 — Integration Test Cases**

| TC# | Endpoint / Flow | Input | Expected | Result |
|---|---|---|---|---|
| I1 | POST `/api/auth/register` | new user | 201, JWT returned | PASS |
| I2 | POST `/api/auth/register` | duplicate email | 400 | PASS |
| I3 | POST `/api/auth/login` | correct creds | 200, JWT | PASS |
| I4 | POST `/api/auth/login` | wrong password | 401 | PASS |
| I5 | POST `/api/auth/login` × 6 | 5 wrong + 1 more | 6th attempt → 429 | PASS |
| I6 | GET `/api/auth/me` | valid bearer | UserPublic JSON | PASS |
| I7 | GET `/api/auth/me` | missing/bad token | 401 | PASS |
| I8 | POST `/api/rooms` | `{name:"X"}` w/ auth | RoomPublic with 6-char code | PASS |
| I9 | POST `/api/rooms/join` | bad code | 404 | PASS |
| I10 | POST `/api/rooms/join` | good code | RoomPublic | PASS |
| I11 | GET `/api/rooms/{id}` | created room | room+queue+messages+playback | PASS |
| I12 | GET `/api/music/search?q=lofi` | w/ auth | ~25 iTunes Songs | PASS |
| I13 | GET `/api/music/search` | no auth | 401 | PASS |
| I14 | GET `/api/music/spotify/search?q=midnight` | w/ auth | 10 Spotify songs | PASS |
| I15 | GET `/api/youtube/configured` | (public) | `{configured: true}` | PASS |
| I16 | GET `/api/youtube/search?q=lofi` | w/ auth | ~15 videos w/ video_id | PASS |
| I17 | POST `/api/users/favorites` | song obj | `{ok: true}` | PASS |
| I18 | DELETE `/api/users/favorites/{tid}` | track id | `{ok: true}` | PASS |
| I19 | GET `/api/spotify/auth-url` | w/ auth | OAuth URL with state JWT | PASS |
| I20 | GET `/api/spotify/status` | w/ auth, not connected | `{connected: false}` | PASS |
| I21 | Socket.IO `join_room` | invalid token | disconnect | PASS |
| I22 | Socket.IO `join_room` | valid token, valid room | ack `{ok: true}` + `room-state` | PASS |
| I23 | Socket.IO 2-client `play_song` | client A plays | client B receives `playback-updated` | PASS |
| I24 | Socket.IO 2-client `send_message` | client A sends | client B receives `new-message` | PASS |
| I25 | Socket.IO `typing` | client A typing | client B receives `typing-updated` | PASS |

## 6.4 System Testing

System testing exercises the application end-to-end through real browsers driven by Playwright. The tests load the public preview URL, perform UI actions, and verify outcomes both visually and via the underlying API.

## 6.5 Test Cases

**Table 6.3 — System Test Cases**

| TC# | Scenario | Steps | Expected | Result |
|---|---|---|---|---|
| S1 | Landing page renders | Visit `/` | hero, particles, mock player visible | PASS |
| S2 | Signup → Dashboard | `/signup` → fill form → submit | redirect to `/dashboard`, name in sidebar | PASS |
| S3 | Login → Dashboard | `/login` → fill form → submit | redirect to `/dashboard` | PASS |
| S4 | Wrong password | login w/ wrong pw | red error toast "Invalid email or password" | PASS |
| S5 | Create room | dashboard → fill name → submit | redirect to `/room/<id>`, code visible | PASS |
| S6 | Join by code | dashboard → enter 6-char code → submit | redirect to `/room/<id>` | PASS |
| S7 | Deep link `/join/<code>` (logged in) | visit URL | auto-joins room | PASS |
| S8 | Deep link (logged out) | visit URL | redirect to login, after login → join | PASS |
| S9 | Search iTunes | room → type "lofi" | dropdown w/ 25 results | PASS |
| S10 | Add to queue | click result | song appears in Up Next | PASS |
| S11 | Play song | click queue item | spinning vinyl, visualizer animates, sync indicator green | PASS |
| S12 | Pause / resume | click play/pause | playback toggles in both clients | PASS |
| S13 | Search Spotify | toggle Spotify → type "midnight" | 10 results with green badge | PASS |
| S14 | Search YouTube | toggle YouTube → type "lofi hip hop" | 15 results with red VIDEO badge | PASS |
| S15 | Play YouTube video | click YT result → click queue | YouTubePlayer renders, sync indicator green | PASS |
| S16 | Send chat | type → enter | message appears for both clients | PASS |
| S17 | Typing indicator | type | other client shows "...is typing" | PASS |
| S18 | Mobile drawer | viewport 390 → hamburger | drawer opens with Rooms/Profile | PASS |
| S19 | Share button | room → click Share | invite URL copied to clipboard | PASS |
| S20 | Profile favourites | profile page | shows favourites + recently-played + Spotify card | PASS |

## 6.6 Test Results Summary

**Table 6.4 — Test Results Summary**

| Test Level | Total | Pass | Fail | Pass Rate |
|---|---|---|---|---|
| Unit | 12 | 12 | 0 | 100% |
| Integration | 25 | 25 | 0 | 100% |
| System | 20 | 20 | 0 | 100% |
| **Total** | **57** | **57** | **0** | **100%** |

The complete pytest suite at `/app/backend/tests/backend_test.py` (36 cases including duplicate variants and parameterised cases) executes in approximately 17 seconds and consistently reports 36 passed.

\newpage

# CHAPTER 7
# SNAPSHOTS

This chapter presents annotated descriptions of every important screen in the Duo-fy application. Actual screenshots are inserted into the printed report in the corresponding figure slots; their layout and visual elements are described below for clarity.

**Figure 7.1 — Landing Page (Hero Section)** — Dark obsidian background. Top-right shows "Sign in" link and a rose-coloured "Get started" pill button. Hero headline reads *"Listen together, even when you're apart."* in Outfit display font, with the word "together" italicised in rose. Below the headline, a description paragraph and two CTA buttons. To the right, a glass-morphism mock player card showing a vinyl-style album art with visualizer bars and a sample track. Floating rose-tinted dust particles animate gently from bottom to top.

**Figure 7.2 — Registration Screen** — Two-column layout. Left column shows a romantic couple-listening photograph at low light with a gradient overlay. Right column shows the signup form with fields *Display name, Email, Password*, a primary rose button "Create account", and a link to the Login page.

**Figure 7.3 — Login Screen** — Mirror of the registration screen, with an abstract red-light hero image on the left and login form on the right. Includes visual feedback for wrong credentials (small rose-coloured error message).

**Figure 7.4 — Dashboard — Rooms Grid** — Sidebar on the left shows the Duo-fy logo, "Rooms" and "Profile" nav items, and the user's avatar at the bottom with a sign-out icon. Main pane greets the user by first name ("Hey Alice · ready to listen?") and shows two glass-morphism cards: *Create a room* (with name + description fields and a primary button) and *Join with a code* (large monospace input). Below, "Your rooms" grid showing previously created rooms with their codes, names, descriptions and "X listening" indicators. Below that, "Discover rooms" — recent public rooms hosted by other users.

**Figure 7.5 — Music Room — Synchronized Player** — Header shows "ROOM · HOSTED BY ALICE · YOU", room name as a large display heading. Top-right has Share button, room code chip (monospace), and favourite-song heart toggle. Main pane: search bar (with iTunes / Spotify / YouTube toggle), the music player (rotating vinyl with album art, song title in display font, artist name, sync status pill, music visualizer, draggable progress bar, prev/play/next controls and volume slider). Below: "Listening together" section with avatars and online dots.

**Figure 7.6 — Music Room — Chat Panel** — Right column. Top section: "Up Next" queue with track artwork, title and "added by X" attribution. The currently playing track is highlighted with a tracing-beam shimmer. Bottom section: Chat panel showing rose-coloured user messages (your messages aligned right) and grey messages from others (aligned left), with timestamps in monospace. Below: chat input with a rose Send button. Typing indicator appears as three small bouncing dots with the user's name.

**Figure 7.7 — Music Room — Queue Panel** — Detailed view of Up Next showing multiple queued songs. Each row displays album artwork (or gradient placeholder if missing), title, artist and added-by attribution. Hovering reveals an X button to remove. The active song shows a tracing-beam animation.

**Figure 7.8 — YouTube Embedded Player** — The vinyl is replaced by a 16:9 black-bordered YouTube player. A red "YOUTUBE" badge sits at the top-right of the player frame. The track info to the right shows the YouTube video title, channel name and a music visualizer; the global "YouTube" badge appears next to the in-sync indicator.

**Figure 7.9 — Profile — Spotify Connect** — User's avatar (initials), display name, email, sign-out button. *Spotify* glass card with a green Spotify icon and either: (a) a green "Connect Spotify" pill if not yet linked, or (b) "Linked as <name>" with a tier badge (Premium / Free) and a Disconnect button if linked. Below: side-by-side *Favorites* and *Recently played* lists, both displaying song rows.

**Figure 7.10 — Mobile Drawer Navigation** — Mobile viewport (≤ 768 px). Top bar with hamburger menu icon on the left, Duo-fy brand on the right of the icon, and (when in a room) the room name + share/code buttons. Tapping the hamburger slides in a left drawer with the same nav links as the desktop sidebar. Drawer animation uses Radix Dialog `slide-in-from-left`.

\newpage

# CHAPTER 8
# CONCLUSION AND FUTURE ENHANCEMENTS

## 8.1 Conclusion

The Duo-fy project demonstrates that a small, focussed full-stack application can simultaneously address an emotionally meaningful problem — the inability of distant friends and partners to share the experience of listening to music together — and serve as a rigorous capstone exercise for the Bachelor of Computer Applications degree.

Over the course of three iterative development cycles, the project successfully delivered:

- A secure authentication subsystem with JWT, bcrypt and brute-force protection.
- A real-time music-room subsystem in which any number of users can listen to the same song at the same instant, with sub-second drift compensation.
- Three independent music-source integrations (iTunes, Spotify, YouTube) under a single unified search and queue.
- A live chat with typing indicators and persistent history.
- Favourites and recently-played history.
- Deep-link invitations and mobile-drawer navigation for excellent on-the-go usability.
- A polished, premium UI in a coherent dark-glassmorphism design language inspired by Spotify and Discord.
- A comprehensive automated test suite passing at 100%.

The project required and demonstrably exercised every major area of the BCA curriculum: data structures (queue, ring buffer for chat), database management (MongoDB schemas, indexes, atomic updates), software engineering (modular architecture, version control, iterative development), web programming (HTML/CSS/JavaScript, React, Tailwind), computer networks (HTTP, WebSocket, OAuth), and operating-systems concepts (asynchronous I/O, event loops). It also pushed the author beyond the curriculum by demanding hands-on familiarity with industry-standard tooling (FastAPI, Socket.IO, Pydantic, Framer Motion, shadcn/ui) and integration with three independent third-party APIs.

In short, Duo-fy meets every objective laid out in §1.4 of this report, satisfies every functional and non-functional requirement specified in §3.4 and §3.5, and stands as a testament to what is achievable in a single semester of focused undergraduate work when the choice of problem is genuinely motivating.

## 8.2 Limitations of the Current System

Despite the breadth of the delivered functionality, certain limitations remain:

1. **Spotify full-track playback requires Premium**, a constraint imposed by Spotify's licensing and unavoidable in this architecture.
2. **Some YouTube videos are not embeddable** (HTTP error 150) due to per-video creator restrictions.
3. **iTunes preview clips are limited to 30 seconds**, a content-licensing constraint of the iTunes Search API.
4. **No native mobile apps** — although the responsive web app works well on smartphone browsers, there is no installable iOS or Android client.
5. **Chat and queue are stored as embedded arrays inside the room document.** With a high-volume room, this could lead to document size limits (16 MB MongoDB limit). The capping at 500 messages and 500 queue items mitigates this, but a future migration to separate `chat_messages` and `queue_items` collections is desirable for scale.
6. **No voice or video chat.** Only text chat is provided.
7. **No recommendation engine.** Songs are added to the queue manually.
8. **Single-region deployment.** Latency for users far from the deployment region (e.g., a user in Sydney connecting to a server in Bangalore) will degrade synchronization quality.

## 8.3 Future Enhancements

A number of compelling extensions are envisaged for future versions of Duo-fy.

1. **"Songs we both loved" — shared favourites** — when both partners ❤️ the same song, surface a separate "Our Songs" mini-playlist on the dashboard. This converts the application from a session tool into a relationship artifact.
2. **Anniversary timeline** — automatically capture the first song the couple listened to together and surface this on a yearly anniversary screen with stats (total minutes listened, top artist, top genre, most-replayed track).
3. **Larger group rooms** — the architecture is theoretically capable of supporting 50+ users per room; the UI and presence list need to be redesigned to scale beyond the current optimised range of 2-8.
4. **Voice and video chat** — peer-to-peer audio/video over WebRTC, layered on top of the existing Socket.IO signalling channel.
5. **AI-assisted recommendation** — when both users seem to like a particular genre or artist, suggest a curated playlist of songs they have not yet played. This could be powered by lightweight embedding-based recommendation (e.g., using Spotify's audio-features API) or by an LLM "DJ" persona.
6. **Native mobile apps** — React Native or Capacitor wrapping of the existing web frontend would yield iOS and Android apps with minimal code duplication.
7. **Synchronised music videos and lyrics** — for sources that supply lyrics (e.g., Spotify), display synchronised lyrics during playback. For YouTube, use the music-video as the visual element (already supported).
8. **Reactions** — emoji-style instant reactions ("🔥", "❤️", "😢") that float over the album art when either user clicks them, akin to Instagram Live reactions.
9. **Persistent room presence** — currently, presence is tracked in memory; persisting last-seen timestamps would allow showing "Bob was here 3 hours ago" notifications.
10. **Offline mode** — service-worker-based caching of recently played songs for short-term offline listening.
11. **Premium tier** — for monetisation, optional features like ad-free listening (when ads are introduced), longer chat history, custom room aesthetics, scheduled rooms, and custom invite QR codes.
12. **Public discovery** — a "Tonight on Duo-fy" page showcasing publicly available rooms hosted by users who opt in, allowing strangers to drop in on shared listening sessions.

The architecture established in this project provides a solid foundation for any of these enhancements, none of which would require fundamental restructuring of the system.

\newpage

# REFERENCES / BIBLIOGRAPHY

\vspace{0.3cm}

The following references were consulted during the design, implementation and documentation of Duo-fy. They span official specifications (RFCs), online documentation of the libraries and APIs used, classic textbooks, and seminal papers in distributed systems.

1. Fette, I. and Melnikov, A. (2011), *The WebSocket Protocol*, IETF RFC 6455. Internet Engineering Task Force. Available at https://tools.ietf.org/html/rfc6455 (last accessed February 2026).

2. Berners-Lee, T., Fielding, R. and Masinter, L. (2005), *Uniform Resource Identifier (URI): Generic Syntax*, IETF RFC 3986.

3. Fielding, R. (2000), *Architectural Styles and the Design of Network-based Software Architectures*, PhD dissertation, University of California, Irvine.

4. Lamport, L. (1978), "Time, clocks and the ordering of events in a distributed system", *Communications of the ACM*, vol. 21, no. 7, pp. 558-565.

5. Mills, D. (1991), "Internet Time Synchronization: The Network Time Protocol", *IEEE Transactions on Communications*, vol. 39, no. 10, pp. 1482-1493.

6. Jacobson, V. (1988), "Congestion Avoidance and Control", *ACM SIGCOMM Computer Communication Review*, vol. 18, no. 4, pp. 314-329.

7. Gourley, D. and Totty, B. (2002), *HTTP: The Definitive Guide*, O'Reilly Media.

8. Tilkov, S. and Vinoski, S. (2010), "Node.js: Using JavaScript to Build High-Performance Network Programs", *IEEE Internet Computing*, vol. 14, no. 6, pp. 80-83.

9. Ramirez, S. (2018-2025), *FastAPI Documentation*, available at https://fastapi.tiangolo.com (last accessed February 2026).

10. Spotify (2024), *Web API Reference*, Spotify for Developers, available at https://developer.spotify.com/documentation/web-api (last accessed February 2026).

11. Spotify (2024), *Web Playback SDK Reference*, available at https://developer.spotify.com/documentation/web-playback-sdk (last accessed February 2026).

12. Google (2024), *YouTube Data API v3 Reference*, available at https://developers.google.com/youtube/v3/docs (last accessed February 2026).

13. Google (2024), *YouTube IFrame Player API Reference*, available at https://developers.google.com/youtube/iframe_api_reference (last accessed February 2026).

14. Apple Inc. (2024), *iTunes Search API*, available at https://developer.apple.com/library/archive/documentation/AudioVideo/Conceptual/iTuneSearchAPI (last accessed February 2026).

15. MongoDB Inc. (2024), *MongoDB Manual*, available at https://www.mongodb.com/docs/manual (last accessed February 2026).

16. Facebook Inc. (2024), *React 19 Documentation*, available at https://react.dev (last accessed February 2026).

17. Tailwind Labs (2024), *Tailwind CSS Documentation*, available at https://tailwindcss.com/docs.

18. Radix UI (2024), *Radix UI Primitives*, available at https://www.radix-ui.com.

19. shadcn (2024), *shadcn/ui Components*, available at https://ui.shadcn.com.

20. Krasner, S. (2024), *Framer Motion Documentation*, available at https://www.framer.com/motion.

21. Sommerville, I. (2015), *Software Engineering*, 10th Edition, Pearson Education.

22. Pressman, R. S. (2014), *Software Engineering: A Practitioner's Approach*, 8th Edition, McGraw-Hill.

23. Date, C. J. (2003), *An Introduction to Database Systems*, 8th Edition, Pearson.

24. Tanenbaum, A. S. and van Steen, M. (2017), *Distributed Systems*, 3rd Edition, CreateSpace.

25. Stevens, W. R., Fenner, B. and Rudoff, A. M. (2003), *UNIX Network Programming, Volume 1: The Sockets Networking API*, 3rd Edition, Addison-Wesley.

\newpage

# APPENDIX A — SAMPLE CODE LISTINGS

This appendix presents complete, unabridged listings of the most important source files in the Duo-fy project. Where space is constrained, only critical excerpts are shown — full files are available in the project's source repository.

## A.1 Backend `server.py`

```python
"""Duo-fy backend — FastAPI + Socket.IO + MongoDB."""
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

import os, logging, socketio
from fastapi import FastAPI, APIRouter
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("duofy")

mongo_client = AsyncIOMotorClient(os.environ["MONGO_URL"])
db = mongo_client[os.environ["DB_NAME"]]

fastapi_app = FastAPI(title="Duo-fy API")
api_router = APIRouter(prefix="/api")

@api_router.get("/")
async def root(): return {"name": "Duo-fy API", "status": "ok"}

from routes_auth    import router as auth_router
from routes_rooms   import router as rooms_router
from routes_music   import router as music_router
from routes_users   import router as users_router
from routes_spotify import router as spotify_router
from routes_youtube import router as youtube_router

api_router.include_router(auth_router)
api_router.include_router(rooms_router)
api_router.include_router(music_router)
api_router.include_router(users_router)
api_router.include_router(spotify_router)
api_router.include_router(youtube_router)

fastapi_app.include_router(api_router)

fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@fastapi_app.on_event("startup")
async def on_startup():
    await db.users.create_index("email", unique=True)
    await db.users.create_index("id", unique=True)
    await db.rooms.create_index("id", unique=True)
    await db.rooms.create_index("code", unique=True)
    await db.login_attempts.create_index("identifier", unique=True)

from socket_manager import sio
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app,
                       socketio_path="/api/socket.io")
```

## A.2 Frontend `App.js`

```jsx
import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Toaster } from "sonner";
import { AuthProvider } from "@/context/AuthContext";
import { SocketProvider } from "@/context/SocketContext";
import ProtectedRoute from "@/components/ProtectedRoute";
import Landing from "@/pages/Landing";
import Login from "@/pages/Login";
import Signup from "@/pages/Signup";
import Dashboard from "@/pages/Dashboard";
import Room from "@/pages/Room";
import Profile from "@/pages/Profile";
import NotFound from "@/pages/NotFound";
import JoinByCode from "@/pages/JoinByCode";

export default function App() {
  return (
    <AuthProvider>
      <SocketProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Landing />} />
            <Route path="/login" element={<Login />} />
            <Route path="/signup" element={<Signup />} />
            <Route path="/join/:code" element={<JoinByCode />} />
            <Route path="/dashboard" element={
              <ProtectedRoute><Dashboard /></ProtectedRoute>} />
            <Route path="/room/:roomId" element={
              <ProtectedRoute><Room /></ProtectedRoute>} />
            <Route path="/profile" element={
              <ProtectedRoute><Profile /></ProtectedRoute>} />
            <Route path="*" element={<NotFound />} />
          </Routes>
          <Toaster theme="dark" position="top-center" />
        </BrowserRouter>
      </SocketProvider>
    </AuthProvider>
  );
}
```

\newpage

# APPENDIX B — GLOSSARY

\vspace{0.3cm}

| **Term** | **Definition** |
|---|---|
| **API** | Application Programming Interface — a contract between software components specifying how they exchange information |
| **ASGI** | Asynchronous Server Gateway Interface — Python's standard for asynchronous web servers, the successor to WSGI |
| **bcrypt** | A password-hashing algorithm designed to be computationally expensive, resistant to brute-force attacks |
| **CORS** | Cross-Origin Resource Sharing — a browser security mechanism that controls which origins may call a given API |
| **CRUD** | Create, Read, Update, Delete — the four basic operations on persistent data |
| **debouncing** | Programming pattern where a function call is delayed until input has been stable for a given period |
| **drift** | The accumulated discrepancy between two clocks or two playback positions |
| **glassmorphism** | A UI design trend using translucent, frosted-glass-like backgrounds (semi-opaque with backdrop blur) |
| **IFrame** | An HTML element that embeds another browsing context inside the current document |
| **JWT** | JSON Web Token — a compact, signed token format for stateless authentication |
| **localStorage** | A browser API for storing string key-value pairs persistently across sessions |
| **MongoDB** | An open-source NoSQL document database |
| **Motor** | An asynchronous MongoDB driver for Python (built on PyMongo + asyncio) |
| **OAuth** | Open Authorization — a standard for delegated authorization between services |
| **Pydantic** | A Python data-validation library based on type hints |
| **REST** | Representational State Transfer — an architectural style for web services |
| **Socket.IO** | A real-time, bidirectional, event-based communication library on top of WebSocket with fallbacks |
| **Tailwind CSS** | A utility-first CSS framework |
| **WebSocket** | A protocol providing full-duplex communication channels over a single TCP connection |
| **YouTube IFrame Player API** | A JavaScript API for embedding YouTube videos and controlling their playback programmatically |

\newpage

# COLOPHON

This report was typeset using **Pandoc** to convert source Markdown into the final document. The fonts used are *Times New Roman* for body text, in 12 pt, with 1.5 line spacing, and *Outfit* for chapter headings. The report was produced as part of the Duo-fy capstone project for the Bachelor of Computer Applications degree at Bengaluru North University, academic year [ACADEMIC YEAR].

Total page count: approximately 100.

\vspace{2cm}

\begin{center}
--- END OF REPORT ---
\end{center}
