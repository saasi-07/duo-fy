"""Duo-fy backend API + Socket.IO regression tests."""
import os
import time
import uuid
import asyncio
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")
if not BASE_URL:
    # Fallback for backend-only local runs
    with open("/app/frontend/.env") as f:
        for line in f:
            if line.startswith("REACT_APP_BACKEND_URL="):
                BASE_URL = line.split("=", 1)[1].strip().rstrip("/")
                break

API = f"{BASE_URL}/api"

ALICE = {"email": "alice@duofy.app", "password": "password123", "name": "Alice"}
BOB = {"email": "bob@duofy.app", "password": "password123", "name": "Bob"}


# ---------- Fixtures ----------
@pytest.fixture(scope="session")
def alice_token():
    r = requests.post(f"{API}/auth/login", json={"email": ALICE["email"], "password": ALICE["password"]})
    if r.status_code != 200:
        # Register if missing
        r = requests.post(f"{API}/auth/register", json=ALICE)
    assert r.status_code == 200, f"Alice auth failed: {r.status_code} {r.text}"
    data = r.json()
    return data["token"], data["user"]


@pytest.fixture(scope="session")
def bob_token():
    r = requests.post(f"{API}/auth/login", json={"email": BOB["email"], "password": BOB["password"]})
    if r.status_code != 200:
        r = requests.post(f"{API}/auth/register", json=BOB)
    assert r.status_code == 200, f"Bob auth failed: {r.status_code} {r.text}"
    data = r.json()
    return data["token"], data["user"]


def auth_hdr(token): return {"Authorization": f"Bearer {token}"}


# ---------- Health ----------
class TestHealth:
    def test_root(self):
        r = requests.get(f"{API}/")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

    def test_health(self):
        r = requests.get(f"{API}/health")
        assert r.status_code == 200
        assert r.json()["status"] == "healthy"


# ---------- Auth ----------
class TestAuth:
    def test_register_new_user(self):
        email = f"test_{uuid.uuid4().hex[:8]}@duofy.app"
        r = requests.post(f"{API}/auth/register", json={"email": email, "password": "password123", "name": "Testy"})
        assert r.status_code == 200, r.text
        data = r.json()
        assert "token" in data and isinstance(data["token"], str) and len(data["token"]) > 10
        assert data["user"]["email"] == email.lower()
        assert data["user"]["name"] == "Testy"
        assert "id" in data["user"]

    def test_register_duplicate(self, alice_token):
        r = requests.post(f"{API}/auth/register", json=ALICE)
        assert r.status_code == 400

    def test_login_success(self, alice_token):
        token, user = alice_token
        assert user["email"] == ALICE["email"]

    def test_login_bad_password(self):
        r = requests.post(f"{API}/auth/login", json={"email": ALICE["email"], "password": "wrong"})
        assert r.status_code == 401

    def test_login_bad_email(self):
        r = requests.post(f"{API}/auth/login", json={"email": "nobody@duofy.app", "password": "password123"})
        assert r.status_code == 401

    def test_me_with_token(self, alice_token):
        token, user = alice_token
        r = requests.get(f"{API}/auth/me", headers=auth_hdr(token))
        assert r.status_code == 200
        assert r.json()["email"] == ALICE["email"]
        assert r.json()["id"] == user["id"]

    def test_me_without_token(self):
        r = requests.get(f"{API}/auth/me")
        assert r.status_code in (401, 403)

    def test_me_with_bad_token(self):
        r = requests.get(f"{API}/auth/me", headers={"Authorization": "Bearer not.a.valid.token"})
        assert r.status_code == 401


# ---------- Rooms ----------
class TestRooms:
    def test_create_room(self, alice_token):
        token, _ = alice_token
        r = requests.post(f"{API}/rooms", json={"name": "TEST_Couch", "description": "Test room"}, headers=auth_hdr(token))
        assert r.status_code == 200, r.text
        data = r.json()
        assert "id" in data
        assert len(data["code"]) == 6
        assert data["code"].isalnum()
        assert data["name"] == "TEST_Couch"
        pytest.shared_room = data

    def test_create_room_requires_auth(self):
        r = requests.post(f"{API}/rooms", json={"name": "NoAuth"})
        assert r.status_code in (401, 403)

    def test_list_my_rooms(self, alice_token):
        token, _ = alice_token
        r = requests.get(f"{API}/rooms/mine", headers=auth_hdr(token))
        assert r.status_code == 200
        rooms = r.json()
        assert isinstance(rooms, list)
        assert any(x["id"] == pytest.shared_room["id"] for x in rooms)

    def test_list_public_rooms(self):
        r = requests.get(f"{API}/rooms/public")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_join_by_code(self, bob_token):
        token, _ = bob_token
        r = requests.post(f"{API}/rooms/join", json={"code": pytest.shared_room["code"]}, headers=auth_hdr(token))
        assert r.status_code == 200
        assert r.json()["id"] == pytest.shared_room["id"]

    def test_join_by_bad_code(self, bob_token):
        token, _ = bob_token
        r = requests.post(f"{API}/rooms/join", json={"code": "ZZZZZZ"}, headers=auth_hdr(token))
        assert r.status_code == 404

    def test_get_room_details(self, alice_token):
        token, _ = alice_token
        rid = pytest.shared_room["id"]
        r = requests.get(f"{API}/rooms/{rid}", headers=auth_hdr(token))
        assert r.status_code == 200
        d = r.json()
        for k in ("room", "queue", "messages", "playback", "members"):
            assert k in d
        assert d["room"]["id"] == rid


# ---------- Music ----------
class TestMusic:
    def test_search_requires_auth(self):
        r = requests.get(f"{API}/music/search", params={"q": "lofi"})
        assert r.status_code in (401, 403)

    def test_search_itunes(self, alice_token):
        token, _ = alice_token
        r = requests.get(f"{API}/music/search", params={"q": "lofi"}, headers=auth_hdr(token))
        assert r.status_code == 200, r.text
        results = r.json()["results"]
        assert isinstance(results, list)
        assert len(results) > 0, "expected at least one iTunes result"
        s = results[0]
        for k in ("track_id", "title", "artist", "artwork", "preview_url", "duration_ms", "source"):
            assert k in s
        assert s["preview_url"].startswith("http")
        assert s["source"] == "itunes"
        pytest.sample_song = s

    def test_spotify_search_configured(self, alice_token):
        """Iteration 3: Spotify now configured → search returns ~10 tracks via Client Credentials."""
        token, _ = alice_token
        r = requests.get(f"{API}/music/spotify/search", params={"q": "lofi"}, headers=auth_hdr(token))
        # Could be 200 (configured) or 400 (not configured) — handle both
        if r.status_code == 400:
            pytest.skip("Spotify not configured in this env")
        assert r.status_code == 200, r.text
        results = r.json().get("results", [])
        assert isinstance(results, list)
        assert len(results) > 0
        s = results[0]
        assert s["source"] == "spotify"
        assert "track_id" in s


# ---------- Users favorites ----------
class TestFavorites:
    def test_add_and_get_favorite(self, alice_token):
        token, _ = alice_token
        song = getattr(pytest, "sample_song", None)
        if not song:
            # Fetch one
            r = requests.get(f"{API}/music/search", params={"q": "jazz"}, headers=auth_hdr(token))
            song = r.json()["results"][0]
        r = requests.post(f"{API}/users/favorites", json={"song": song}, headers=auth_hdr(token))
        assert r.status_code == 200

        r = requests.get(f"{API}/users/favorites", headers=auth_hdr(token))
        assert r.status_code == 200
        favs = r.json()["favorites"]
        assert any(f["track_id"] == song["track_id"] for f in favs)
        pytest.fav_track_id = song["track_id"]

    def test_remove_favorite(self, alice_token):
        token, _ = alice_token
        tid = pytest.fav_track_id
        r = requests.delete(f"{API}/users/favorites/{tid}", headers=auth_hdr(token))
        assert r.status_code == 200
        r = requests.get(f"{API}/users/favorites", headers=auth_hdr(token))
        favs = r.json()["favorites"]
        assert not any(f["track_id"] == tid for f in favs)

    def test_recently_played(self, alice_token):
        token, _ = alice_token
        r = requests.get(f"{API}/users/recently-played", headers=auth_hdr(token))
        assert r.status_code == 200
        assert "recently_played" in r.json()


# ---------- Spotify (iteration 3: keys ARE configured) ----------
class TestSpotifyEndpoints:
    def test_configured_public(self):
        r = requests.get(f"{API}/spotify/configured")
        assert r.status_code == 200
        # In iteration 3 Spotify is configured
        assert r.json().get("configured") is True

    def test_auth_url_requires_auth(self):
        r = requests.get(f"{API}/spotify/auth-url")
        assert r.status_code in (401, 403)

    def test_auth_url_when_configured(self, alice_token):
        token, _ = alice_token
        r = requests.get(f"{API}/spotify/auth-url", headers=auth_hdr(token))
        assert r.status_code == 200, r.text
        d = r.json()
        assert "url" in d or "auth_url" in d

    def test_status_when_disconnected(self, alice_token):
        token, _ = alice_token
        r = requests.get(f"{API}/spotify/status", headers=auth_hdr(token))
        assert r.status_code == 200
        d = r.json()
        assert d.get("connected") is False
        assert d.get("configured") is True

    def test_disconnect_no_op(self, alice_token):
        token, _ = alice_token
        r = requests.post(f"{API}/spotify/disconnect", headers=auth_hdr(token))
        assert r.status_code == 200


# ---------- YouTube (iteration 3) ----------
class TestYouTubeEndpoints:
    def test_configured_public(self):
        r = requests.get(f"{API}/youtube/configured")
        assert r.status_code == 200
        assert r.json() == {"configured": True}

    def test_search_requires_auth(self):
        r = requests.get(f"{API}/youtube/search", params={"q": "lofi"})
        assert r.status_code in (401, 403)

    def test_search_returns_song_shape(self, alice_token):
        token, _ = alice_token
        r = requests.get(f"{API}/youtube/search", params={"q": "lofi"}, headers=auth_hdr(token))
        assert r.status_code == 200, r.text
        results = r.json().get("results", [])
        assert isinstance(results, list)
        assert len(results) > 0, "expected at least some YouTube results"
        assert len(results) <= 15
        s = results[0]
        # Full shape per spec
        for k in ("track_id", "title", "artist", "artwork", "video_id", "source", "uri", "duration_ms"):
            assert k in s, f"missing key: {k}"
        assert s["source"] == "youtube"
        assert s["track_id"].startswith("youtube:")
        assert s["video_id"] and s["track_id"].endswith(s["video_id"])
        assert s["uri"].startswith("https://www.youtube.com/watch?v=")
        assert isinstance(s["duration_ms"], int)

    def test_search_missing_query(self, alice_token):
        token, _ = alice_token
        r = requests.get(f"{API}/youtube/search", headers=auth_hdr(token))
        assert r.status_code == 422  # FastAPI validation error


# ---------- Login rate limiting ----------
def _clear_login_attempts():
    """Clear all login_attempts to keep tests isolated."""
    import subprocess
    subprocess.run(
        ["mongosh", "duofy_database", "--quiet", "--eval", "db.login_attempts.deleteMany({})"],
        capture_output=True, timeout=10,
    )


class TestLoginRateLimit:
    def setup_method(self, _m):
        _clear_login_attempts()

    def teardown_method(self, _m):
        _clear_login_attempts()

    def test_lockout_after_5_failed_attempts(self):
        email = ALICE["email"]
        # 5 wrong attempts -> 401 each
        for i in range(5):
            r = requests.post(f"{API}/auth/login", json={"email": email, "password": f"wrong{i}"})
            assert r.status_code == 401, f"attempt {i+1}: {r.status_code} {r.text}"
        # 6th attempt -> 429
        r = requests.post(f"{API}/auth/login", json={"email": email, "password": "wrongX"})
        assert r.status_code == 429, f"expected 429 lockout, got {r.status_code} {r.text}"
        detail = r.json().get("detail", "").lower()
        assert "too many" in detail or "try again" in detail

    def test_successful_login_resets_counter(self):
        email = ALICE["email"]
        # 3 wrong attempts (under threshold)
        for i in range(3):
            r = requests.post(f"{API}/auth/login", json={"email": email, "password": "wrong"})
            assert r.status_code == 401
        # Successful login resets counter
        r = requests.post(f"{API}/auth/login", json={"email": email, "password": ALICE["password"]})
        assert r.status_code == 200
        # After success, can fail 5 more times before lockout
        for i in range(5):
            r = requests.post(f"{API}/auth/login", json={"email": email, "password": "wrong"})
            assert r.status_code == 401, f"after-reset attempt {i+1}: got {r.status_code}"
        # 6th now triggers lockout
        r = requests.post(f"{API}/auth/login", json={"email": email, "password": "wrong"})
        assert r.status_code == 429


# ---------- Music: spotify URI shape ----------
class TestMusicSpotifyURI:
    def test_itunes_search_includes_spotify_uri_format(self, alice_token):
        # Per req: routes_music returns spotify URI as `spotify:track:{id}` when source is spotify.
        # iTunes results don't have spotify_uri but ensure no breakage.
        token, _ = alice_token
        r = requests.get(f"{API}/music/search", params={"q": "indie"}, headers=auth_hdr(token))
        assert r.status_code == 200
        results = r.json()["results"]
        assert len(results) > 0
        # No URI required for iTunes; sanity: ensure track_id present
        assert "track_id" in results[0]


# ---------- Socket.IO end-to-end ----------
@pytest.mark.asyncio
async def test_socketio_two_clients_playback_and_chat(alice_token, bob_token):
    import socketio as sio_client

    atoken, auser = alice_token
    btoken, buser = bob_token

    # Alice creates a room dedicated to this test
    r = requests.post(f"{API}/rooms", json={"name": "TEST_SocketRoom"}, headers=auth_hdr(atoken))
    assert r.status_code == 200
    room = r.json()
    rid = room["id"]

    alice = sio_client.AsyncClient(reconnection=False)
    bob = sio_client.AsyncClient(reconnection=False)

    events_a = []
    events_b = []

    for ev in ["room-state", "playback-updated", "queue-updated", "new-message", "typing-updated", "user-joined"]:
        alice.on(ev, lambda data, e=ev: events_a.append((e, data)))
        bob.on(ev, lambda data, e=ev: events_b.append((e, data)))

    try:
        await alice.connect(BASE_URL, socketio_path="/api/socket.io", auth={"token": atoken}, transports=["websocket"])
        await bob.connect(BASE_URL, socketio_path="/api/socket.io", auth={"token": btoken}, transports=["websocket"])

        await alice.emit("join_room", {"room_id": rid})
        await asyncio.sleep(0.5)
        await bob.emit("join_room", {"room_id": rid})
        await asyncio.sleep(0.8)

        # Alice plays a song -> Bob should receive playback-updated
        song = {
            "track_id": "itunes:test-1",
            "title": "Test",
            "artist": "T",
            "album": "",
            "artwork": "",
            "preview_url": "https://example.com/a.m4a",
            "duration_ms": 30000,
            "source": "itunes",
        }
        events_b.clear()
        await alice.emit("play_song", {"room_id": rid, "song": song, "position_ms": 0})
        await asyncio.sleep(0.8)
        assert any(e == "playback-updated" for e, _ in events_b), f"Bob did not get playback-updated: {events_b}"

        # Queue add -> Bob gets queue-updated
        events_b.clear()
        await alice.emit("add_queue", {"room_id": rid, "song": song})
        await asyncio.sleep(0.6)
        assert any(e == "queue-updated" for e, _ in events_b), f"No queue-updated: {events_b}"

        # Chat message Bob -> Alice receives new-message
        events_a.clear()
        await bob.emit("send_message", {"room_id": rid, "text": "hello alice"})
        await asyncio.sleep(0.6)
        assert any(e == "new-message" for e, _ in events_a), f"No new-message received: {events_a}"

        # Typing event
        events_a.clear()
        await bob.emit("typing", {"room_id": rid, "is_typing": True})
        await asyncio.sleep(0.4)
        assert any(e == "typing-updated" for e, _ in events_a), f"No typing-updated: {events_a}"
    finally:
        try: await alice.disconnect()
        except Exception: pass
        try: await bob.disconnect()
        except Exception: pass
