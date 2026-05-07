# CHAPTER 3
# SYSTEM ANALYSIS

## 3.1 Existing System

Although several platforms attempt to address shared music consumption, none of them does so adequately for the target audience of this project — couples, close friends and small groups who wish to listen to music together at no cost on whatever device and platform happens to be at hand. The existing systems can be grouped into four categories.

**Subscription-locked synchronized streaming** comprises platforms such as Spotify Group Session and Apple Music SharePlay. These platforms do achieve sub-second synchronization, but they require every participant to subscribe to the same paid tier. The two college students in different cities cannot use Spotify Group Session unless both happen to pay for Spotify Premium (in India, ₹119 per month per individual). In a price-sensitive student demographic, this is a hard blocker.

**Single-source web rooms** comprises platforms such as Watch2Gether and JQBX. These platforms are free in their basic form but are tied to a single catalogue (typically YouTube) or to a single subscription source (Spotify). Their UIs feel dated, they are heavily ad-supported, and discovery / search is poor.

**Manual coordination** is what most users actually do today. They send each other YouTube links over WhatsApp or Telegram, then count "1, 2, 3, play" and click. This works for a single track at low fidelity but breaks immediately when either party wants to skip, seek, or queue another song. There is no chat overlay, no presence indicator, and no shared queue.

**Desktop synchronization tools** such as Syncplay solve the technical problem rigorously but require both users to be on a desktop computer, install the software, configure firewall rules, and supply their own media files. They are unusable on smartphones (the dominant student device) and are completely inaccessible to non-technical users.

In summary, the existing systems collectively fail on at least one of the dimensions of *cost, accessibility, catalogue coverage, sociability or aesthetic polish*. None offers the combination Duo-fy aims for.

## 3.2 Proposed System

The proposed system, Duo-fy, addresses the shortcomings identified above by being:

- **Free** — there is no paid tier and no advertising. Spotify Premium playback is available to those who already subscribe, but the system is fully usable without any subscription via the iTunes and YouTube paths.
- **Browser-only** — no installation. Duo-fy works in any modern browser (Chrome, Firefox, Safari, Edge) on Windows, macOS, Linux, Android and iOS.
- **Cross-catalogue** — three independent music sources are supported (iTunes, Spotify, YouTube) under a unified search bar with a single shared queue.
- **Designed for sociability** — a music room is the central abstraction. Every user action (play, pause, seek, add-to-queue, chat, type) is a real-time event seen by everyone in the room.
- **Premium-aesthetic** — the UI follows a polished dark-glassmorphism design system with smooth animations, custom typography, floating particles and a music-visualizer animation, giving the application a finished, professional feel.

At its architectural core, Duo-fy is a **three-tier client-server application**. The presentation tier is a React Single-Page Application; the application tier is a FastAPI + python-socketio backend exposing both REST endpoints and Socket.IO events; and the data tier is a MongoDB database storing users, rooms and login attempts. The three tiers communicate via two transport channels: HTTPS for REST and WSS (WebSocket-over-TLS) for Socket.IO.

The proposed system improves upon the existing alternatives in measurable ways:

- **Time to first synchronized playback** reduced from minutes (manually coordinating "1, 2, 3, play") to seconds (one user creates a room and shares a 6-character code; the other joins and clicks Play once).
- **Drift between participants** reduced from multi-second drift (manual coordination) to under one second (server-authoritative time-stamped synchronization).
- **Catalogue size** expanded from a single source (~80 million songs on Spotify) to the union of three sources (~80 million Spotify + ~60 million iTunes + the entire YouTube music corpus).
- **Cost per user** reduced to zero for the core experience.

## 3.3 Feasibility Study

A feasibility study is a structured assessment of whether a proposed system is worth pursuing. It is conducted along four axes: technical, economic, operational and schedule feasibility.

### 3.3.1 Technical Feasibility

Technical feasibility asks: *is the system buildable with the technology available?* For Duo-fy the answer is unambiguously yes.

- **WebSocket** is supported by every modern browser. Latency on the public Internet between two devices in the same Indian metropolitan area is typically 30-80 ms, well within the budget for sub-second synchronization.
- **Socket.IO** is a mature, production-tested library. Its `python-socketio` implementation is used by major Python web stacks and is officially maintained.
- **FastAPI** is a stable web framework released in 2019 with extensive industry adoption. Its automatic OpenAPI documentation, async-first design and Pydantic data validation are mature.
- **MongoDB** is a stable NoSQL document database with mature drivers (pymongo, motor) for Python. The free-tier MongoDB Atlas cloud offering is sufficient for development and small-scale production.
- **React** is the dominant client-side UI library worldwide. React 19, released in 2024, is stable.
- **Spotify and YouTube APIs** are public, well-documented and production-grade. iTunes Search API has been stable for over a decade.
- The development team (the author) has prior coursework in Python, JavaScript, web programming, databases and operating systems — all the foundations required.

Technical feasibility is therefore confirmed.

### 3.3.2 Economic Feasibility

Economic feasibility asks: *can the system be built within the available budget, and will it deliver value commensurate with the cost?* For an academic project, the relevant budget is essentially zero (no purchase of paid services should be required).

Cost of development:
- All software used (Python, Node.js, React, MongoDB Community Edition, Socket.IO, Tailwind, shadcn/ui) is open-source and free.
- The development hardware (a laptop already owned by the student) imposes no incremental cost.
- The Spotify Developer account, YouTube Data API v3 key and MongoDB Atlas free tier are all available at no cost.
- The application is hosted on the institution's preview infrastructure during development; production hosting (Vercel for the frontend free tier, Render for the backend free tier, MongoDB Atlas free tier) is achievable at zero monthly cost for low-traffic use.

The total marginal cost of building Duo-fy is therefore zero. Even at modest commercial scale (e.g., 10,000 monthly active users), the system would cost less than ₹2,000 per month to operate, well within the means of a typical indie developer.

Economic feasibility is therefore confirmed.

### 3.3.3 Operational Feasibility

Operational feasibility asks: *will the intended users actually be able to use the system?* The target users of Duo-fy are college students, working young professionals, and couples in long-distance relationships. These groups are characterised by smartphone-first Internet usage, comfort with web applications, and a persistent need to maintain connections across distance.

Duo-fy's user interactions are deliberately simple:
- Sign up with email + password (3 fields).
- Click "Create Room" or paste a 6-character code.
- Search a song; tap "+" to queue it; press play.
- Type a chat message.

The interaction model is no more complex than typical messaging apps with which the target users are already fluent. The mobile-responsive design ensures the application works on the phones the target users already own.

Operational feasibility is therefore confirmed.

### 3.3.4 Schedule Feasibility

Schedule feasibility asks: *can the system be delivered within the allotted time?* The project is allocated approximately 12-16 weeks of part-time student effort. The development was structured into three iterations:

- **Iteration 1 (Weeks 1-6):** MVP — authentication, rooms, iTunes search, basic synchronized playback, chat, queue, profile, dashboard, landing page.
- **Iteration 2 (Weeks 7-10):** Spotify Web Playback SDK, deep-link `/join/<code>`, mobile drawer navigation, login rate-limiting.
- **Iteration 3 (Weeks 11-13):** YouTube Data API v3 integration, embedded YouTube IFrame player, source toggle in search bar.
- **Documentation and testing (Weeks 14-16):** Project report, comprehensive testing.

Each iteration was delivered on schedule. Schedule feasibility is therefore confirmed.

## 3.4 Functional Requirements

The functional requirements specify *what* the system must do. They are listed below in the IEEE 830 style, with each requirement assigned a unique identifier.

**Table 3.1 — Functional Requirement Specifications**

| ID | Requirement | Priority |
|---|---|---|
| FR-1.1 | The system shall allow a new user to register with an email, name and password | High |
| FR-1.2 | The system shall reject duplicate email registrations with a 400 error | High |
| FR-1.3 | The system shall hash the password using bcrypt before storage | High |
| FR-1.4 | The system shall issue a JWT access token (14-day expiry) upon successful registration or login | High |
| FR-1.5 | The system shall validate JWTs on every protected route via the `Authorization: Bearer <token>` header | High |
| FR-1.6 | The system shall implement login rate limiting: ≥ 5 wrong attempts per IP+email in 15 minutes locks out the user with HTTP 429 | High |
| FR-2.1 | An authenticated user shall be able to create a music room with a name and optional description | High |
| FR-2.2 | The system shall generate a unique 6-character alphanumeric room code for each room | High |
| FR-2.3 | An authenticated user shall be able to join a room by entering its 6-character code | High |
| FR-2.4 | The system shall support deep-link invitations of the form `/join/<code>` | High |
| FR-2.5 | A user joining a room while not logged in shall be redirected to login and resume the join after authentication | High |
| FR-2.6 | The system shall list (a) the user's own rooms, (b) recent public rooms on the dashboard | Medium |
| FR-3.1 | The system shall provide a search bar with debounced (320 ms) text input | High |
| FR-3.2 | The system shall search the iTunes Search API and return up to 25 song results | High |
| FR-3.3 | When configured, the system shall search the Spotify Web API and return up to 10 results | Medium |
| FR-3.4 | When configured, the system shall search the YouTube Data API v3 and return up to 15 music-category results | Medium |
| FR-3.5 | The user shall be able to switch search sources via a toggle in the search bar | Medium |
| FR-4.1 | A clicked search result shall be added to the room's shared queue | High |
| FR-4.2 | All users in the room shall see queue updates in real time via Socket.IO | High |
| FR-4.3 | Any user shall be able to remove an item from the queue or click an item to immediately play it | High |
| FR-5.1 | The system shall maintain a server-authoritative playback state per room: `current_song`, `is_playing`, `position_ms`, `server_time` | High |
| FR-5.2 | Play, pause, resume, seek, next and previous actions shall be broadcast via Socket.IO and applied by all clients | High |
| FR-5.3 | Clients shall compensate for network drift using `server_time` and seek their local player when drift exceeds tolerance | High |
| FR-5.4 | When the current song is from Spotify and the user has connected Premium, playback shall use the Spotify Web Playback SDK | Medium |
| FR-5.5 | When the current song is from YouTube, playback shall use the YouTube IFrame Player API | Medium |
| FR-5.6 | When the current song is from iTunes (or fallback), playback shall use the HTML `<audio>` element | High |
| FR-6.1 | The system shall provide a real-time chat panel within each room | High |
| FR-6.2 | The system shall broadcast typing indicators with a 1.5-second auto-clear | Medium |
| FR-6.3 | The system shall persist the last 500 chat messages per room | Medium |
| FR-7.1 | A user shall be able to mark a song as a favourite | Medium |
| FR-7.2 | The system shall maintain a per-user "recently played" list of up to 30 songs | Medium |
| FR-7.3 | The user shall be able to view favourites and recently-played on the profile page | Medium |
| FR-8.1 | A user shall be able to link their Spotify Premium account via OAuth 2.0 Authorization Code flow | Medium |
| FR-8.2 | The system shall refresh the Spotify access token automatically when it expires | Medium |
| FR-8.3 | The user shall be able to disconnect their Spotify account | Low |
| FR-9.1 | The system shall display real-time online presence (connected users) per room | Medium |
| FR-9.2 | The system shall toast every important user action (success, error, info) | Medium |
| FR-9.3 | The system shall display skeleton loaders while data is being fetched | Low |

## 3.5 Non-Functional Requirements

Non-functional requirements specify *how well* the system must perform. They include performance, security, usability, reliability and maintainability constraints.

**Table 3.2 — Non-Functional Requirement Specifications**

| ID | Category | Requirement |
|---|---|---|
| NFR-1 | Performance | Average HTTP response time for non-search endpoints ≤ 250 ms |
| NFR-2 | Performance | Search endpoint response time ≤ 1500 ms (subject to upstream API latency) |
| NFR-3 | Performance | Socket.IO event end-to-end latency between two clients in the same metro area ≤ 200 ms |
| NFR-4 | Performance | Synchronization drift between two clients in steady-state playback ≤ 700 ms |
| NFR-5 | Security | Passwords shall be stored only as bcrypt hashes — never in plain text |
| NFR-6 | Security | JWT secret shall be configurable via the `JWT_SECRET` environment variable |
| NFR-7 | Security | All third-party API keys (Spotify, YouTube) shall be stored only on the server, never sent to the client |
| NFR-8 | Security | Brute-force login protection shall be enforced (see FR-1.6) |
| NFR-9 | Security | All HTTP traffic in production shall be over HTTPS |
| NFR-10 | Usability | The application shall be fully responsive from 320 px to 1920 px viewport width |
| NFR-11 | Usability | Page transitions and interactions shall include subtle motion (Framer Motion) but never block user input |
| NFR-12 | Usability | Every interactive element shall have a `data-testid` attribute for automated testing |
| NFR-13 | Reliability | The Socket.IO client shall automatically reconnect after network interruptions |
| NFR-14 | Reliability | The system shall persist in-flight playback state to MongoDB so users joining mid-song get the current state |
| NFR-15 | Maintainability | The codebase shall be modular: each module ≤ 400 lines; each component ≤ 200 lines |
| NFR-16 | Maintainability | The code shall pass standard linters (ESLint for JS/JSX, Ruff for Python) without warnings |
| NFR-17 | Portability | The frontend shall run in Chrome, Firefox, Safari and Edge (last 2 major versions) |
| NFR-18 | Scalability | The architecture shall support horizontal scaling of the backend behind a sticky-session load balancer |

## 3.6 Hardware Requirements

**Table 3.3 — Hardware Requirements**

| Component | Development Machine (Recommended) | End-User Device (Minimum) |
|---|---|---|
| Processor | Intel Core i5 8th generation or AMD Ryzen 5 / Apple M-series | Any modern smartphone or laptop processor |
| RAM | 8 GB minimum, 16 GB recommended | 2 GB |
| Storage | 50 GB free for source code, dependencies, MongoDB data | Negligible (browser only) |
| Display | 1366 × 768 minimum, 1920 × 1080 recommended | 320 × 568 (iPhone SE) and up |
| Network | Stable broadband (≥ 5 Mbps for development) | ≥ 1 Mbps for stable WebSocket connection |
| Audio | Working speakers or headphones for testing | Required for the listening experience |

## 3.7 Software Requirements

**Table 3.4 — Software Requirements**

| Layer | Tool / Library | Version |
|---|---|---|
| Operating System (development) | Linux (Ubuntu 22.04) / macOS / Windows 10+ | latest |
| Operating System (deployment) | Linux (Ubuntu 22.04 LTS via Docker container) | 22.04 |
| Backend runtime | Python | 3.11.x |
| Backend framework | FastAPI | ≥ 0.110 |
| ASGI server | Uvicorn | ≥ 0.25 |
| WebSocket library | python-socketio | ≥ 5.x |
| MongoDB driver (async) | Motor | ≥ 3.3 |
| MongoDB driver (sync) | PyMongo | ≥ 4.5 |
| Password hashing | bcrypt | ≥ 4.1 |
| JSON Web Tokens | PyJWT | ≥ 2.10 |
| HTTP client | httpx | ≥ 0.27 |
| Validation | Pydantic | ≥ 2.6 |
| Database | MongoDB Community Edition | 6.x or 7.x |
| Frontend runtime | Node.js | ≥ 18 LTS |
| Frontend framework | React | 19.x |
| Build tool | Create React App / Craco | 5.x |
| Routing | React Router | 7.x |
| Real-time client | socket.io-client | ≥ 4.x |
| HTTP client (frontend) | Axios | ≥ 1.8 |
| Animation | Framer Motion | ≥ 11.x |
| Styling | Tailwind CSS | ≥ 3.4 |
| Components | shadcn/ui (Radix-based) | latest |
| Toast notifications | Sonner | ≥ 2.x |
| Icons | lucide-react | ≥ 0.5 |
| Editor | VS Code | latest |
| Browser (dev) | Chrome | last 2 versions |
| Version control | Git | ≥ 2.40 |
| Package manager (frontend) | Yarn | 1.22.x |
| Package manager (backend) | pip | ≥ 24 |

\newpage
