# Duo-fy — PRD

## Original Problem Statement
Build a production-ready full-stack web application called "Duo-fy" — a real-time synchronized music streaming platform for couples and friends. Originally specced with Node.js + Express + Socket.io + Spotify Web API, adapted to Emergent's supported stack (FastAPI + python-socketio + MongoDB) per user approval ("as per your recommendation").

## Architecture
- **Frontend** React 19, React Router v7, Tailwind CSS, Framer Motion, socket.io-client, Sonner toasts, Lucide icons. Fonts: Outfit (display), Manrope (body), JetBrains Mono.
- **Backend** FastAPI 0.110 + python-socketio (ASGI), motor MongoDB driver, PyJWT, bcrypt, httpx for iTunes calls. All HTTP routes prefixed `/api`; Socket.IO mounted at `/api/socket.io`.
- **Database** Local managed MongoDB (production-grade) via `MONGO_URL`. Collections: `users`, `rooms` (with embedded `queue`, `messages`, `playback`).
- **Music source** iTunes Search API (free, no auth, real 30-second previews). Spotify Client-Credentials search optional — activates if `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` env vars are filled.

## User Personas
- **Couples in long-distance relationships** wanting shared listening sessions.
- **Close friends** who like to DJ for each other while on calls.
- **Roommates / small groups** building collaborative playlists in real time.

## Core Requirements (MVP — DONE)
- [x] JWT auth (register/login/me/logout, bcrypt hashing)
- [x] Room creation with auto-generated 6-char code
- [x] Join room by code; public-room discovery list
- [x] Real-time playback sync via Socket.IO (play/pause/resume/seek/next/prev)
- [x] Shared queue with add/remove
- [x] Live chat with typing indicators & history persistence
- [x] Online presence / connected users list
- [x] Music search (iTunes) with 30-sec previews
- [x] Favorites (save/remove) and recently-played history
- [x] Music visualizer animation, glassmorphism cards, dark "ruby & obsidian" theme
- [x] Pages: Landing, Login, Signup, Dashboard, Room, Profile, 404
- [x] Sidebar navigation, toast notifications, skeleton loaders

## What's been implemented (2026-02-07)
- Full backend (`/app/backend/`): `server.py`, `auth.py`, `models.py`, `socket_manager.py`, `routes_auth.py`, `routes_rooms.py`, `routes_music.py`, `routes_users.py`.
- Full frontend (`/app/frontend/src/`): contexts (Auth, Socket), components (Sidebar, MusicPlayer, QueuePanel, ChatPanel, UsersList, SearchBar, Visualizer, FloatingParticles, ProtectedRoute), pages (Landing, Login, Signup, Dashboard, Room, Profile, NotFound).
- Tested end-to-end by testing agent: 24/24 backend pytests pass, all critical frontend flows pass (signup → dashboard → create room → search & queue → play/sync → chat → favorites → profile).

## What's been implemented — Iteration 2 (2026-02-07)
- **Spotify Web Playback SDK** integration: `/app/backend/routes_spotify.py` (OAuth login URL, callback, status, refresh, disconnect); `/app/frontend/src/hooks/useSpotifyPlayer.js` (lazy-load SDK, drive playback for Premium users); MusicPlayer auto-switches to SDK when current song is Spotify and user is Premium-connected. Spotify keys are LIVE.
- **Deep-link invitations**: `/join/:code` route auto-joins; pending code stashed in sessionStorage when not authed and consumed after login/signup. Share button uses `navigator.share` with clipboard fallback.
- **Mobile sidebar drawer**: `MobileNav.jsx` using shadcn Sheet — visible only on viewports < 1024px.
- **Login rate limit**: 5 failed attempts per IP+email in 15 min → HTTP 429. `login_attempts` MongoDB collection.

## What's been implemented — Iteration 3 (2026-02-07)
- **YouTube Music** integration: `/app/backend/routes_youtube.py` (Data API v3 search, Music category, embeddable filter, ISO 8601 duration parser); `/app/frontend/src/services/youtubeService.js` (search + lazy-load IFrame API); `/app/frontend/src/components/YouTubePlayer.jsx` (slave-to-props sync); standalone `YouTubeSearch.jsx` widget; SearchBar gains a third toggle (iTunes / Spotify / YouTube).
- MusicPlayer now renders an embedded YouTube IFrame in place of the spinning vinyl when `current_song.source === 'youtube'`. All sync uses the existing Socket.IO events (`play_song`, `pause_song`, `seek_song`) since the song object carries the `source` and `video_id` fields. Two-client sync verified.
- Backend tests: 36/36 pass.

## P0/P1/P2 Backlog (post-MVP)
- **P1** Spotify Web Playback SDK (full track playback for Premium users) — currently search only.
- **P1** Reactions / emoji on songs in chat ("dancing-together" moments).
- **P1** Mobile sidebar drawer (currently hidden on small screens).
- **P2** Room invitation links with deep links (e.g., `/join/CODE`).
- **P2** Persistent room presence in MongoDB (currently in-memory).
- **P2** Rate limiting on `/api/auth/login` (brute-force protection).
- **P2** Couple "anniversary" / first-shared-song memory feature.
- **P2** Listening-time stats and weekly recap.

## Next tasks
1. Add Spotify Premium playback when keys provided.
2. Add a public landing testimonial/social-proof section using real beta users once available.
3. Add room invitation deep links + share modal.
