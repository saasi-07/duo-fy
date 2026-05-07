# CHAPTER 1
# INTRODUCTION

## 1.1 Overview

The exponential growth of the Internet has fundamentally reshaped the way human beings consume cultural content. Music — historically a medium experienced collectively in concert halls, neighbourhood gatherings or shared homes — has, in less than two decades, become a deeply individual activity. The advent of digital streaming platforms such as Spotify, Apple Music, Amazon Music and YouTube Music has placed an effectively infinite catalogue of audio in the pocket of every user, but it has also stripped the act of listening of one of its most important emotional dimensions: shared presence.

When two people who care about each other are physically apart — whether for hours, weeks or months at a time — and they wish to share a song, they are forced to use clumsy proxies. They send each other YouTube links over messaging apps. They share a Spotify playlist that one or both might never open. They schedule synchronized "1, 2, 3, play" attempts over a video call which inevitably drift seconds out of sync because of network latency, audio buffering and codec differences. The result is that what used to be one of the most natural acts of friendship and intimacy — *listening to a song together* — has become an awkward, technically broken experience in the digital age.

**Duo-fy** is a full-stack web application that aims to restore that experience. The name is a portmanteau of "duo" (two) and "fy" (the suffix made famous by Spotify). It is a real-time, synchronized music streaming platform built specifically for two-person and small-group listening sessions. Two people who wish to listen to music together open Duo-fy in their respective browsers, sign in with their email and password, and one of them creates a private *room*. The room is automatically assigned a six-character code (e.g., `T9G1IY`), which the host shares with the partner. The partner enters the code on their own device and is instantly placed inside the same room.

From that point on, every musical action is shared. When either user searches for a song and clicks the "+" icon, the song is added to a shared queue visible to everyone in the room. When the host (or any participant) presses Play, the music begins on every connected device at exactly the same moment, with sub-second drift compensation handled automatically by the application. Pause, seek, skip-forward and skip-backward are all synchronized. A built-in chat panel allows the participants to talk in real time as the music plays, complete with typing indicators that show when the other person is composing a message. A connected-users list shows online presence with green availability dots, and the chosen song's artwork appears as a slowly rotating vinyl-record visual on every device, accompanied by a music-visualizer animation pulsing to a server-authoritative `is_playing` state.

To make the experience accessible to as many users as possible regardless of subscription status, Duo-fy integrates three different music sources. The **iTunes Search API** provides license-free thirty-second preview clips of millions of songs and is the default source for any anonymous or unauthenticated catalogue search. The **Spotify Web API**, paired with the **Spotify Web Playback SDK**, allows users who have linked their Spotify Premium account to enjoy full-track playback inside the room. The **YouTube Data API v3**, combined with the **YouTube IFrame Player API**, provides access to YouTube's extensive music-video catalogue with full-length playback for everyone, no subscription required. The user can switch between these three sources via a unified search bar in the room interface; the rest of the application — queue, sync, chat, favourites, recently-played — works identically regardless of source.

Beyond the synchronized listening experience itself, Duo-fy is designed as a polished, modern web application. The user interface follows a "dark, intimate, premium" aesthetic — inspired by the Spotify and Discord design languages but restyled around a deep ruby-and-obsidian palette to reflect the emotional, romantic theme of "listening together." The landing page features a hero section with floating particle animations and a sample music-player mock; the dashboard offers room creation and join-by-code controls; the profile page shows favourites, recently-played history, and a Spotify-connection card. The application is fully responsive — on mobile devices, the desktop sidebar collapses into a slide-out drawer using the shadcn/ui Sheet component. Animated loading states, skeleton placeholders, glassmorphism cards, smooth page transitions and toast notifications combine to give the application a level of finish typical of commercial SaaS products.

This project, therefore, is at once an exercise in solving an identifiable real-world problem (synchronized listening across distance) and a demonstration of a non-trivial, production-quality, full-stack web engineering effort encompassing real-time communication, third-party API integration, secure authentication, NoSQL database modelling, premium UI design and rigorous testing.

## 1.2 Background and Motivation

The motivation for building Duo-fy emerged from a confluence of personal observation and academic interest.

On the personal side, the COVID-19 pandemic of 2020-2022 brought into sharp relief how much of human emotional life had begun to rely on digital tools. Couples in long-distance relationships, friends separated by university admissions to different cities, and family members travelling for work all turned to video calls, messaging applications and shared streaming services to maintain the texture of relationships that were no longer physically possible to nurture in person. Yet none of the available tools fully addressed shared *passive* media consumption. Apps such as Netflix Party (now Teleparty) and Disney+ GroupWatch attempted to solve the synchronized-video problem but were plagued by browser-extension bugs and only worked within their parent platform's catalogue. For music specifically, the situation was more dire — there was no widely available, free, intuitive tool for two people to listen to a song at the same instant on different devices without resorting to clumsy workarounds.

On the academic side, the project was motivated by the desire to apply the theoretical concepts learned over the three years of the BCA programme to a single integrated application. The curriculum at Bengaluru North University covers the Web Programming, Data Structures, Database Management, Operating Systems, Computer Networks and Software Engineering papers required for a holistic understanding of computer science. A capstone project that simultaneously exercises real-time communication (Networks), client-server architecture (Software Engineering), data modelling (DBMS), responsive UI (Web Programming), and asynchronous I/O (OS-level concurrency) provides a rare opportunity to weave these strands together. Duo-fy is therefore not an arbitrarily chosen problem; it is one that demands the application of nearly every subject taught in the BCA curriculum.

A further motivating factor was the desire to gain hands-on experience with technology genuinely used by industry. The chosen stack — React 19 for the frontend, FastAPI (a modern Python web framework released in 2019 and now used by Microsoft, Netflix and Uber for ML serving), MongoDB Atlas for managed NoSQL storage, Socket.IO for real-time events, JWT for stateless authentication and Tailwind CSS / Framer Motion for design — represents the *current* landscape of full-stack web engineering. A graduating BCA student equipped with practical, production-grade exposure to this stack is well-positioned for a career in modern software development, whether in startup environments, product companies, or full-time freelance work.

Finally, there was a creative motivation. The author wished to design a product whose visual and emotional vocabulary was distinct from the typical academic project — to build something that *felt* like a finished product, not a homework assignment. The deliberate aesthetic choice of dark glassmorphism, the romantic ruby-on-obsidian colour palette, the floating-particles hero animation, the spinning-vinyl album art, the in-line music visualizer and the tasteful animations — all of these are an attempt to demonstrate that even a student project can aspire to the polish of a commercial application.

## 1.3 Problem Statement

The core problem addressed by this project can be stated as follows:

> **"Two or more users in different physical locations cannot, today, listen to the same piece of music at exactly the same instant on a free, easy-to-use platform that also lets them chat and share a queue in real time."**

This problem can be decomposed into the following sub-problems, each of which is addressed by a corresponding feature of Duo-fy:

1. **No shared playback session.** Existing music streaming services place each listener in an isolated session. There is no notion of a shared "room" with shared playback state.
2. **No timing synchronization.** Even if two users start the same song manually, network latency, audio buffer warm-up and codec differences cause drift of several seconds.
3. **No shared queue control.** When listening together, both users should be able to add songs and the queue should be visible to everyone — current platforms have no such concept.
4. **No in-context chat.** Talking about music while listening requires switching to a separate messaging app; reactions to a song are scattered across channels.
5. **No friction-free invitations.** Joining a friend's "session" on existing platforms typically requires both users to be on the same paid tier, mutual following, or sharing a complex link.
6. **Catalogue coverage is fragmented.** A track may be on Spotify but not Apple Music, on YouTube but not Spotify. Users should not have to commit to a single catalogue.

Duo-fy directly addresses each of these sub-problems through, respectively, its room system, server-authoritative time-stamped synchronization, shared queue feature, integrated chat, six-character room codes plus deep-link invitations, and tri-source search (iTunes / Spotify / YouTube).

## 1.4 Objectives of the Project

The overall goal of the Duo-fy project is to design, implement and test a production-quality web application that solves the synchronized-listening problem stated above. The specific, measurable objectives are listed below.

**O1.** To **design and develop** a full-stack web application following modern software-engineering practices including separation of concerns, modular architecture and reusable components.

**O2.** To **implement secure user authentication** using industry-standard JSON Web Tokens (JWT) and bcrypt password hashing, with brute-force protection through login-attempt rate limiting.

**O3.** To **implement a music-room subsystem** that allows any authenticated user to create a private room with a unique invitation code and to join an existing room either by entering the code on the dashboard or via a deep-link URL of the form `/join/<code>`.

**O4.** To **achieve real-time synchronized music playback** across multiple connected clients using WebSocket-based event distribution (Socket.IO), with server-authoritative state and client-side network-drift compensation.

**O5.** To **integrate three independent music sources** — iTunes Search API, Spotify Web API + Web Playback SDK, and YouTube Data API v3 + IFrame Player API — under a unified search interface and a single shared queue.

**O6.** To **provide a real-time chat experience** complete with typing indicators, message timestamps and persistent history, integrated within each music room.

**O7.** To **persist user data** in MongoDB including user profiles, password hashes, favourite songs and recently-played history, and to persist room data including playback state, queue and chat messages.

**O8.** To **design a premium, responsive user interface** following a coherent dark-mode glassmorphism design system with smooth animations, mobile drawer navigation and accessibility-aware components.

**O9.** To **test the application thoroughly** at the unit, integration and system levels, achieving a verifiable pass rate exceeding 95% across all defined test cases.

**O10.** To **document the application** with sufficient depth in both the codebase (inline comments, README) and the project report (architecture diagrams, data models, testing matrices) to enable any future developer to maintain and extend the system.

## 1.5 Scope of the Project

Duo-fy, as delivered in this version of the project, covers the following scope:

- **Authentication** — sign-up with email and password, login, logout, persistent sessions via JWT in the browser's `localStorage`, password hashing with bcrypt and brute-force protection (five failed attempts per IP+email per fifteen-minute window).
- **Room Management** — create a new room, list one's own rooms, list publicly discoverable rooms (most-recently-created), join a room by 6-character code or by `/join/<code>` deep link, leave a room and return to dashboard.
- **Music Search** — debounced text search against any one of three sources: iTunes (25 results, includes 30-sec preview URL), Spotify (10 results, full track via SDK if Premium-connected), YouTube (15 results, full video via IFrame Player API). Each search result is a uniform `Song` object regardless of source.
- **Synchronized Playback** — play, pause, resume, seek and next/previous controls broadcast through Socket.IO to all room members. Server stamps every event with epoch time so each client can compute drift and converge on the canonical position. Three different player engines are rendered conditionally based on the song's `source` field: HTML `<audio>` for iTunes preview, Spotify Web Playback SDK for Spotify-Premium users, YouTube IFrame for YouTube videos.
- **Shared Queue** — any room member can add songs to the queue, remove queued items, and click any queued song to immediately play it (which broadcasts to everyone).
- **Live Chat** — text messages broadcast in real time, typing indicators that auto-clear after 1.5 seconds of inactivity, persistent chat history (last 500 messages stored in the room document), user avatars and timestamps.
- **Profile** — user can view favourites, view recently-played, link/unlink their Spotify Premium account via OAuth, and sign out.
- **Responsive Design** — full functionality on screen widths from 320px (mobile portrait) to 1920px+ (desktop wide). Mobile drawer navigation; desktop sidebar.
- **Toast Notifications and Loading States** — every user action is acknowledged with a toast (success, error or informational); skeleton loaders smooth out data-fetching latency.

The following are explicitly **out of scope** for this version of Duo-fy and are listed here for transparency:

- **Native mobile apps** (iOS / Android). Only the web application is delivered; however, the responsive design ensures the web app is fully usable on any modern mobile browser.
- **Voice chat / video chat.** Only text chat is provided.
- **Group rooms larger than approximately 8 participants.** Although the architecture is theoretically capable of supporting more, the UI and the testing have been optimized for two-to-eight users per room.
- **Offline mode.** All functionality requires an active Internet connection.
- **Recommendation algorithm.** The system does not yet recommend songs based on listening history.
- **Public APIs for third-party integration.** The backend's REST endpoints exist but no developer-facing API documentation or rate-limiting for external use has been published.

## 1.6 Limitations

While every effort has been made to deliver a robust system, certain limitations are inherent in the technology choices and the development context:

1. **Spotify full-track playback requires Premium.** Spotify's Web Playback SDK is licensed only for Premium subscribers. Free-tier Spotify users will see Spotify search results but will not be able to play full tracks; they will fall back to the 30-second preview if Spotify provides one (which, for new applications, Spotify increasingly does not).
2. **YouTube embed restrictions.** A small fraction of YouTube videos disallow third-party embedding (HTTP error 150). Such videos appear in search results but fail silently when played; the user must choose a different result.
3. **30-second iTunes previews.** iTunes Search API returns only thirty-second audio previews, not full tracks. This is a content-licensing limitation that cannot be circumvented.
4. **Browser autoplay policies.** Modern browsers (Chrome, Safari, Firefox) require a user gesture before playing audio. The first play after page load may need a user click, although subsequent plays inside the same tab work automatically.
5. **WebSocket connectivity.** The synchronization quality depends on stable WebSocket connections. Users on networks that block WebSockets (some restrictive corporate firewalls) may experience frequent reconnection.
6. **Room-data scale.** The current implementation stores chat and queue inside the `rooms` document with a 500-message and 500-queue-item ring buffer. This is suitable for personal use but would need to be split into separate collections for production-scale traffic.

## 1.7 Organization of the Report

This report is organized into eight chapters and supplementary sections.

**Chapter 1 — Introduction** (this chapter) sets the stage by presenting the project background, motivation, problem statement, objectives, scope and limitations.

**Chapter 2 — Literature Survey** reviews the evolution of music streaming, surveys existing systems, examines real-time web communication and synchronization algorithms, and summarises related research.

**Chapter 3 — System Analysis** describes the existing system, the proposed system, performs a feasibility study (technical, economic, operational, schedule), and enumerates the functional, non-functional, hardware and software requirements.

**Chapter 4 — System Design** presents the system architecture, UML diagrams (use case, class, activity, sequence), data flow diagrams, ER diagram, MongoDB schemas, and the UI/UX design guidelines.

**Chapter 5 — Implementation** is the largest chapter and covers the development environment, project folder structure, and detailed walkthroughs of the authentication, room, search, real-time-sync, chat, integration and frontend modules with representative code snippets.

**Chapter 6 — Testing** describes the testing methodology, unit/integration/system test cases, and reports the final test results.

**Chapter 7 — Snapshots** presents annotated screenshots of every important screen in the application.

**Chapter 8 — Conclusion and Future Enhancements** summarises the achievements of the project, acknowledges current limitations, and proposes future work.

The report concludes with the **References / Bibliography**, **Appendix A — Sample Code Listings**, and **Appendix B — Glossary**.

\newpage
