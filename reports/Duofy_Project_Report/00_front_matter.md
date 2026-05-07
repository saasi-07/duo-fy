---
title: "Duo-fy — Real-Time Synchronized Music Streaming Platform"
subtitle: "A Project Report"
author: "[STUDENT NAME]"
date: "2025-26"
geometry: margin=1in
fontsize: 12pt
mainfont: "Times New Roman"
linestretch: 1.5
---

\newpage

\begin{center}

\Large \textbf{DUO-FY — REAL-TIME SYNCHRONIZED MUSIC STREAMING PLATFORM FOR COUPLES AND FRIENDS}

\vspace{1.5cm}

\large A Project Report submitted in partial fulfilment of the requirements
for the award of the degree of

\vspace{0.6cm}

\Large \textbf{BACHELOR OF COMPUTER APPLICATIONS}

\vspace{0.6cm}

\large by

\vspace{0.4cm}

\Large \textbf{[STUDENT NAME]}

\vspace{0.2cm}

\large Register Number: \textbf{[USN / REGISTRATION NUMBER]}

\vspace{1.2cm}

\large Under the guidance of

\vspace{0.3cm}

\Large \textbf{[GUIDE NAME, DESIGNATION]}

\Large \textbf{Department of Computer Application}

\vspace{1.5cm}

\includegraphics[width=3cm]{logo-placeholder}

\vspace{0.5cm}

\Large \textbf{[COLLEGE NAME]}

\large (Affiliated to Bengaluru North University)

\large [COLLEGE ADDRESS]

\vspace{0.8cm}

\Large \textbf{BENGALURU NORTH UNIVERSITY}

\large Tamaka, Kolar — 563103

\vspace{0.6cm}

\large \textbf{[ACADEMIC YEAR — e.g. 2025–2026]}

\end{center}

\newpage

# CERTIFICATE FROM THE COLLEGE

\vspace{1cm}

\begin{center}
\Large \textbf{[COLLEGE NAME]}\\
(Affiliated to Bengaluru North University)\\
Department of Computer Application\\
[COLLEGE ADDRESS]
\end{center}

\vspace{1.5cm}

\begin{center}
\Large \textbf{CERTIFICATE}
\end{center}

\vspace{1cm}

This is to certify that the project work entitled **"Duo-fy — Real-Time Synchronized Music Streaming Platform for Couples and Friends"** is a bonafide work carried out by **[STUDENT NAME]** (Register Number: **[USN]**) in partial fulfilment of the requirements for the award of the degree of **Bachelor of Computer Applications** of **Bengaluru North University**, Bengaluru during the academic year **[ACADEMIC YEAR]**.

The project has been carried out under my guidance and supervision. To the best of my knowledge, the work reported herein does not form any part of any other dissertation report on the basis of which a degree or award was conferred on an earlier occasion to any other candidate.

\vspace{2cm}

\begin{tabular}{p{5cm} p{2cm} p{5cm}}
\textbf{[GUIDE NAME]} & & \textbf{[HOD NAME]} \\
[GUIDE DESIGNATION] & & Head of the Department \\
Internal Guide & & Department of Computer Application \\[1cm]
\multicolumn{3}{c}{\textbf{[PRINCIPAL NAME]}}\\
\multicolumn{3}{c}{Principal}\\
\multicolumn{3}{c}{[COLLEGE NAME]}
\end{tabular}

\vspace{2cm}

\noindent \textbf{Examiners:}

\vspace{0.5cm}

1. \underline{\hspace{6cm}} \hspace{2cm} 2. \underline{\hspace{6cm}}

\vspace{0.5cm}

\noindent \textbf{Date:} \underline{\hspace{4cm}} \qquad \textbf{Place:} Bengaluru

\newpage

# DECLARATION

\vspace{1cm}

\begin{center}
\Large \textbf{DECLARATION}
\end{center}

\vspace{1.5cm}

I, **[STUDENT NAME]**, bearing Register Number **[USN]**, a student of the VI Semester Bachelor of Computer Applications, **[COLLEGE NAME]**, affiliated to Bengaluru North University, hereby declare that the project entitled **"Duo-fy — Real-Time Synchronized Music Streaming Platform for Couples and Friends"** has been independently carried out by me under the guidance of **[GUIDE NAME, DESIGNATION]**, Department of Computer Application, [COLLEGE NAME], in partial fulfilment of the requirements for the award of the degree of **Bachelor of Computer Applications** by Bengaluru North University, Bengaluru.

I further declare that this project work has not been submitted to this or any other University for the award of any other degree, diploma or similar title.

\vspace{2.5cm}

\begin{tabular}{p{8cm} r}
\textbf{Place:} Bengaluru & \textbf{[STUDENT NAME]} \\
\textbf{Date:} \underline{\hspace{3cm}} & Register No: [USN] \\
& Signature: \underline{\hspace{4cm}} \\
\end{tabular}

\newpage

# ACKNOWLEDGEMENT

\vspace{1cm}

The successful completion of any project depends upon the encouragement and guidance of many people. I take this opportunity to express my sincere gratitude to the people who have been instrumental in the successful completion of this project work.

I would like to express my deep sense of gratitude to **[PRINCIPAL NAME]**, Principal, [COLLEGE NAME], for providing the academic environment, infrastructure, and constant encouragement that made this work possible.

I extend my heartfelt thanks to **[HOD NAME]**, Head of the Department of Computer Application, for the unwavering support, valuable suggestions, and for facilitating every administrative requirement during the course of this project.

I am profoundly indebted to my internal guide, **[GUIDE NAME, DESIGNATION]**, Department of Computer Application, for the meticulous guidance, technical insights, patience, and constructive criticism that shaped this project at every stage. The guidance and inputs given have been a continual source of inspiration.

I express my sincere thanks to all the **faculty members of the Department of Computer Application** at [COLLEGE NAME] for their cooperation, valuable suggestions, and for cultivating in me the rigour required to complete this work.

I would also like to thank the staff of the **Computer Laboratory and Library** of [COLLEGE NAME], whose timely help in providing access to systems, books, journals, and online resources was indispensable.

I am grateful to **Bengaluru North University** for designing a curriculum that places strong emphasis on practical, industry-aligned project work, providing students with a platform to bridge classroom learning and real-world software engineering.

Finally, I owe an immeasurable debt of gratitude to my **parents and family** for their unconditional love, faith, sacrifices, and constant encouragement throughout the entire course of my undergraduate study. I also thank my **friends and classmates** for being a constant source of support, healthy competition, and motivation.

Above all, I bow before the **Almighty** for the blessings, strength, and clarity of mind that enabled me to bring this project to completion.

\vspace{2cm}

\begin{flushright}
\textbf{[STUDENT NAME]} \\
Register No: [USN]
\end{flushright}

\newpage

# ABSTRACT

\vspace{0.5cm}

In an era defined by digital intimacy and long-distance relationships, the act of *listening to music together* — a deeply personal experience — has been reduced to fragmented, asynchronous behaviours such as sharing playlists or screenshots. Existing music streaming platforms such as Spotify, Apple Music, and YouTube Music are designed for solitary consumption; even when two friends or partners listen to the same song, the absence of timing synchronization, shared queue control, and real-time conversation deprives the experience of its social heart. **Duo-fy** is a full-stack web application designed explicitly to solve this problem.

Duo-fy is a real-time, synchronized music streaming platform for couples and close friends, in which any user can create a private *room* with a unique code and invite another participant to join. Once inside, both listeners share an authoritative server-driven playback state — the same song, at the same position, at the same instant — augmented by an integrated chat panel with typing indicators, a shared queue, online presence, recently-played history, and song favourites. The platform integrates three musical sources for maximum reach: the **iTunes Search API** for license-free 30-second previews available to every user without authentication, the **Spotify Web API + Web Playback SDK** for full-track playback for Spotify Premium subscribers, and the **YouTube Data API v3 + IFrame Player API** for full-length music videos available to all users.

The application is implemented as a modern full-stack project. The frontend is built using **React 19** with **Tailwind CSS** for utility-first styling, **Framer Motion** for fluid animations, **shadcn/ui** components for consistent interaction primitives, and **Socket.IO Client** for real-time communication. The backend is built using **FastAPI (Python 3.11)** for high-performance REST endpoints, **python-socketio** mounted as an ASGI application for low-latency bidirectional events, **MongoDB** with the asynchronous **Motor** driver for persistence, and **JSON Web Tokens** with **bcrypt** password hashing for stateless authentication. Synchronization is achieved through a server-authoritative model: every play / pause / seek action is broadcast through the Socket.IO server which also stamps the event with epoch time, allowing each client to compensate for network drift and converge to within ≈ 600 milliseconds of the canonical position.

The system was developed using an iterative development methodology: an MVP was first delivered with iTunes-only playback, then enhanced with Spotify and YouTube source switching, deep-link invitations, mobile drawer navigation, and login rate limiting. Comprehensive testing was performed at unit, integration and system levels — yielding a verified pass rate of **36/36 backend pytest cases** and **100% on critical end-to-end frontend flows**.

The result is a production-ready prototype that demonstrates a non-trivial end-to-end stack: real-time event distribution, third-party API integration, secure JWT authentication, premium-grade UI/UX (dark glassmorphism aesthetic), and responsive mobile compatibility. Beyond being an academic exercise, Duo-fy showcases how modern web technology can transform a routine activity into a shared emotional experience, and provides a foundation that can be extended toward video synchronization, group rooms, and AI-assisted music recommendation.

\vspace{0.5cm}

**Keywords:** Real-Time Web Applications, WebSockets, Socket.IO, React, FastAPI, MongoDB, JWT Authentication, Spotify Web API, YouTube IFrame Player API, Synchronized Streaming, Glassmorphism UI, Long-Distance Relationships, Full-Stack Development.

\newpage

# TABLE OF CONTENTS

\vspace{0.5cm}

| **Chapter** | **Title** | **Page No.** |
|---|---|---|
|   | Certificate | i |
|   | Declaration | ii |
|   | Acknowledgement | iii |
|   | Abstract | iv |
|   | Table of Contents | v |
|   | List of Figures | viii |
|   | List of Tables | ix |
|   | List of Abbreviations | x |
| **1** | **INTRODUCTION** | **1** |
| 1.1 | Overview | 1 |
| 1.2 | Background and Motivation | 3 |
| 1.3 | Problem Statement | 5 |
| 1.4 | Objectives of the Project | 6 |
| 1.5 | Scope of the Project | 7 |
| 1.6 | Limitations | 8 |
| 1.7 | Organization of the Report | 9 |
| **2** | **LITERATURE SURVEY** | **10** |
| 2.1 | Evolution of Music Streaming | 10 |
| 2.2 | Existing Systems and Their Limitations | 12 |
| 2.3 | Real-Time Web Communication | 15 |
| 2.4 | Synchronization Algorithms | 17 |
| 2.5 | Related Research Papers | 19 |
| 2.6 | Summary of Literature Survey | 20 |
| **3** | **SYSTEM ANALYSIS** | **21** |
| 3.1 | Existing System | 21 |
| 3.2 | Proposed System | 23 |
| 3.3 | Feasibility Study | 25 |
| 3.4 | Functional Requirements | 28 |
| 3.5 | Non-Functional Requirements | 31 |
| 3.6 | Hardware Requirements | 33 |
| 3.7 | Software Requirements | 34 |
| **4** | **SYSTEM DESIGN** | **36** |
| 4.1 | System Architecture | 36 |
| 4.2 | Use Case Diagram | 39 |
| 4.3 | Class Diagram | 41 |
| 4.4 | Activity Diagrams | 43 |
| 4.5 | Sequence Diagrams | 46 |
| 4.6 | Data Flow Diagrams | 49 |
| 4.7 | Entity Relationship Diagram | 52 |
| 4.8 | Database Schema (MongoDB Collections) | 54 |
| 4.9 | UI/UX Design Guidelines | 57 |
| **5** | **IMPLEMENTATION** | **60** |
| 5.1 | Development Environment | 60 |
| 5.2 | Project Folder Structure | 62 |
| 5.3 | Module Breakdown | 64 |
| 5.4 | Authentication Module | 65 |
| 5.5 | Room Management Module | 68 |
| 5.6 | Music Search Module | 71 |
| 5.7 | Real-Time Synchronization Module | 75 |
| 5.8 | Chat Module | 78 |
| 5.9 | Spotify and YouTube Integrations | 80 |
| 5.10 | Frontend Components | 84 |
| **6** | **TESTING** | **86** |
| 6.1 | Testing Methodology | 86 |
| 6.2 | Unit Testing | 87 |
| 6.3 | Integration Testing | 89 |
| 6.4 | System Testing | 90 |
| 6.5 | Test Cases | 91 |
| 6.6 | Test Results Summary | 93 |
| **7** | **SNAPSHOTS** | **94** |
| **8** | **CONCLUSION AND FUTURE ENHANCEMENTS** | **97** |
| 8.1 | Conclusion | 97 |
| 8.2 | Limitations of the Current System | 98 |
| 8.3 | Future Enhancements | 99 |
|   | **REFERENCES / BIBLIOGRAPHY** | **101** |
|   | **APPENDIX A — Sample Code Listings** | **103** |
|   | **APPENDIX B — Glossary** | **107** |

\newpage

# LIST OF FIGURES

\vspace{0.3cm}

| **Figure No.** | **Title** | **Page No.** |
|---|---|---|
| 4.1 | Three-tier architecture of Duo-fy | 37 |
| 4.2 | Use Case Diagram | 39 |
| 4.3 | Class Diagram | 42 |
| 4.4 | Activity Diagram – User Registration | 43 |
| 4.5 | Activity Diagram – Joining a Room | 44 |
| 4.6 | Activity Diagram – Synchronized Playback | 45 |
| 4.7 | Sequence Diagram – Authentication | 46 |
| 4.8 | Sequence Diagram – Play Song Sync | 47 |
| 4.9 | Sequence Diagram – Chat Message | 48 |
| 4.10 | DFD Level 0 (Context Diagram) | 49 |
| 4.11 | DFD Level 1 | 50 |
| 4.12 | DFD Level 2 – Room Module | 51 |
| 4.13 | Entity Relationship Diagram | 52 |
| 4.14 | UI Style Guide – Color Palette | 58 |
| 7.1 | Landing Page (Hero Section) | 94 |
| 7.2 | Registration Screen | 94 |
| 7.3 | Login Screen | 95 |
| 7.4 | Dashboard – Rooms Grid | 95 |
| 7.5 | Music Room – Synchronized Player | 95 |
| 7.6 | Music Room – Chat Panel | 96 |
| 7.7 | Music Room – Queue Panel | 96 |
| 7.8 | YouTube Embedded Player | 96 |
| 7.9 | Profile – Spotify Connect | 97 |
| 7.10 | Mobile Drawer Navigation | 97 |

\newpage

# LIST OF TABLES

\vspace{0.3cm}

| **Table No.** | **Title** | **Page No.** |
|---|---|---|
| 2.1 | Comparison of Existing Music Streaming Platforms | 14 |
| 3.1 | Functional Requirement Specifications | 30 |
| 3.2 | Non-Functional Requirement Specifications | 32 |
| 3.3 | Hardware Requirements | 33 |
| 3.4 | Software Requirements | 35 |
| 4.1 | `users` Collection Schema | 54 |
| 4.2 | `rooms` Collection Schema | 55 |
| 4.3 | `login_attempts` Collection Schema | 56 |
| 5.1 | REST API Endpoints | 66 |
| 5.2 | Socket.IO Events Reference | 76 |
| 6.1 | Unit Test Cases | 87 |
| 6.2 | Integration Test Cases | 89 |
| 6.3 | System Test Cases | 92 |
| 6.4 | Test Results Summary | 93 |

\newpage

# LIST OF ABBREVIATIONS

\vspace{0.3cm}

| **Abbreviation** | **Expansion** |
|---|---|
| API | Application Programming Interface |
| BCA | Bachelor of Computer Applications |
| BNU | Bengaluru North University |
| CRUD | Create, Read, Update, Delete |
| CSS | Cascading Style Sheets |
| DB | Database |
| DOM | Document Object Model |
| ER | Entity Relationship |
| HTML | HyperText Markup Language |
| HTTP | HyperText Transfer Protocol |
| HTTPS | HyperText Transfer Protocol Secure |
| IDE | Integrated Development Environment |
| JS | JavaScript |
| JSON | JavaScript Object Notation |
| JWT | JSON Web Token |
| ms | milliseconds |
| MVP | Minimum Viable Product |
| NoSQL | Not Only SQL |
| OAuth | Open Authorization |
| OS | Operating System |
| PWA | Progressive Web Application |
| REST | Representational State Transfer |
| SDK | Software Development Kit |
| SPA | Single Page Application |
| TCP | Transmission Control Protocol |
| UI | User Interface |
| URI | Uniform Resource Identifier |
| URL | Uniform Resource Locator |
| UX | User Experience |
| WebSocket | Full-duplex communication protocol over a single TCP connection |
| YT | YouTube |

\newpage
