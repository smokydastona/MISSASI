"""Spotify Web API and device-code authentication.

The client uses the Spotify Authorization Code with PKCE flow when a
redirect URI is supplied and the Authorization Code with Device flow when it
is not. Every request carries a bearer token; a 401 triggers one refresh
attempt. Failures raise SpotifyError with the provider status and message.
"""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import httpx

from MISSASI.media.source import SearchResult, SourceKind, Track

ACCOUNTS_URL = "https://accounts.spotify.com"
API_BASE = "https://api.spotify.com/v1"

PLAYBACK_SCOPES = (
    "user-modify-playback-state",
    "user-read-playback-state",
    "user-read-currently-playing",
    "streaming",
    "user-read-email",
    "user-read-private",
)


class SpotifyError(RuntimeError):
    def __init__(self, message: str, *, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


def _pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(64)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
    return verifier, challenge


@dataclass(slots=True)
class TokenSet:
    access_token: str
    refresh_token: str | None = None
    expires_at: float = 0.0
    scopes: tuple[str, ...] = ()

    def valid_for(self, seconds: float = 30.0) -> bool:
        return self.expires_at > time.time() + seconds


class SpotifyTokenStore:
    """Persists the token set atomically so a restart survives sign-in."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> TokenSet | None:
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if not isinstance(raw, dict):
            return None
        access = raw.get("access_token")
        if not isinstance(access, str) or not access:
            return None
        scopes = raw.get("scopes")
        return TokenSet(
            access_token=access,
            refresh_token=raw.get("refresh_token")
            if isinstance(raw.get("refresh_token"), str)
            else None,
            expires_at=float(raw.get("expires_at", 0)),
            scopes=tuple(scopes) if isinstance(scopes, list) else (),
        )

    def save(self, token: TokenSet) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(
                {
                    "access_token": token.access_token,
                    "refresh_token": token.refresh_token,
                    "expires_at": token.expires_at,
                    "scopes": list(token.scopes),
                },
                sort_keys=True,
            ),
            encoding="utf-8",
        )
        tmp.replace(self._path)


@dataclass(slots=True)
class SpotifyAuth:
    client_id: str
    scopes: tuple[str, ...] = PLAYBACK_SCOPES
    redirect_uri: str | None = None
    token_store: SpotifyTokenStore | None = None

    def _authorize_url(self, state: str) -> str:
        verifier, challenge = _pkce_pair()
        params = {
            "client_id": self.client_id,
            "response_type": "code",
            "redirect_uri": self.redirect_uri or "http://127.0.0.1:8888/callback",
            "scope": " ".join(self.scopes),
            "code_challenge_method": "S256",
            "code_challenge": challenge,
            "state": state,
        }
        return (
            f"{ACCOUNTS_URL}/authorize?{'&'.join(f'{k}={v}' for k, v in params.items())}",
            verifier,
        )

    def authorization_url(self, state: str) -> tuple[str, str]:
        """Return the authorize URL and the PKCE verifier for a sign-in."""

        verifier, _ = _pkce_pair()
        params = {
            "client_id": self.client_id,
            "response_type": "code",
            "redirect_uri": self.redirect_uri or "http://127.0.0.1:8888/callback",
            "scope": " ".join(self.scopes),
            "code_challenge_method": "S256",
            "code_challenge": base64.urlsafe_b64encode(
                hashlib.sha256(verifier.encode("ascii")).digest()
            )
            .decode("ascii")
            .rstrip("="),
            "state": state,
        }
        return (
            f"{ACCOUNTS_URL}/authorize?{'&'.join(f'{k}={v}' for k, v in params.items())}",
            verifier,
        )

    def exchange_code(
        self,
        code: str,
        verifier: str,
        *,
        client_secret: str | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> TokenSet:
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.redirect_uri or "http://127.0.0.1:8888/callback",
            "code_verifier": verifier,
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        if client_secret:
            import base64 as _b64

            credentials = _b64.b64encode(
                f"{self.client_id}:{client_secret}".encode()
            ).decode()
            headers["Authorization"] = f"Basic {credentials}"
        with httpx.Client(base_url=ACCOUNTS_URL, transport=transport) as client:
            response = client.post("/api/token", data=data, headers=headers)
        return _token_from_response(response)


class SpotifyClient:
    kind = SourceKind.SPOTIFY

    def __init__(
        self,
        client_id: str,
        *,
        token_provider: Callable[[], str] | None = None,
        token_refresher: Callable[[], TokenSet] | None = None,
        transport: httpx.BaseTransport | None = None,
        client: httpx.Client | None = None,
    ) -> None:
        self._client_id = client_id
        self._token_provider = token_provider
        self._token_refresher = token_refresher
        self._transport = transport
        self._client = client or httpx.Client(
            base_url=API_BASE, transport=transport, timeout=10.0
        )
        self._last_refresh = 0.0
        self._refresh_lock = False

    @property
    def kind(self) -> SourceKind:
        return SourceKind.SPOTIFY

    def _headers(self) -> dict[str, str]:
        if self._token_provider is None:
            raise SpotifyError("Spotify token is not configured")
        return {"Authorization": f"Bearer {self._token_provider()}"}

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json_body: dict | None = None,
    ) -> httpx.Response:
        headers = self._headers()
        response = self._client.request(
            method, path, params=params, headers=headers, json=json_body
        )
        if response.status_code == 401 and self._token_refresher is not None:
            if self._refresh_lock:
                raise SpotifyError(
                    "Spotify token refresh already in progress", status=401
                )
            self._refresh_lock = True
            try:
                self._token_refresher()
                response = self._client.request(
                    method, path, params=params, headers=self._headers(), json=json_body
                )
            finally:
                self._refresh_lock = False
        if response.status_code >= 400:
            raise SpotifyError(
                f"Spotify API {response.status_code}: {_error_message(response)}",
                status=response.status_code,
            )
        return response

    async def search(self, query: str, limit: int = 20) -> SearchResult:
        if not query.strip():
            raise ValueError("search query must not be empty")
        if not 1 <= limit <= 50:
            raise ValueError("limit must be between 1 and 50")
        params = {"q": query, "type": "track", "limit": str(limit)}
        response = self._request("GET", "/search", params=params)
        payload = response.json()
        items = (payload.get("tracks") or {}).get("items") or []
        tracks = tuple(_spotify_track(item) for item in items)
        return SearchResult(query=query, source="spotify", tracks=tracks)

    async def play(self, track: Track) -> None:
        if not track.uri:
            raise SpotifyError("no playable URI supplied")
        self._request("PUT", "/me/player/play", json_body={"uris": [track.uri]})

    async def pause(self) -> None:
        self._request("PUT", "/me/player/pause")

    async def resume(self) -> None:
        self._request("PUT", "/me/player/play", json_body={})

    async def stop(self) -> None:
        self._request("PUT", "/me/player/pause")

    async def next(self) -> None:
        self._request("POST", "/me/player/next")

    async def previous(self) -> None:
        self._request("POST", "/me/player/previous")

    async def seek(self, position_seconds: float) -> None:
        if not 0 <= position_seconds:
            raise ValueError("seek position must be non-negative")
        self._request(
            "PUT",
            "/me/player/seek",
            params={"position_ms": int(position_seconds * 1000)},
        )

    async def set_volume(self, percent: int) -> None:
        if not 0 <= percent <= 100:
            raise ValueError("volume must be between 0 and 100")
        self._request("PUT", "/me/player/volume", params={"volume_percent": percent})


def _error_message(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        return response.text[:200]
    error = payload.get("error") if isinstance(payload, dict) else None
    if isinstance(error, dict):
        message = error.get("message")
        return str(message) if message else response.text[:200]
    return response.text[:200]


def _spotify_track(item: dict) -> Track:
    album = item.get("album") or {}
    artists = item.get("artists") or []
    return Track(
        source="spotify",
        track_id=str(item["id"]),
        title=str(item.get("name") or "Untitled"),
        artist=", ".join(str(a.get("name")) for a in artists if a.get("name")) or None,
        album=str(album.get("name")) if album.get("name") else None,
        duration_seconds=(float(item.get("duration_ms")) / 1000.0)
        if item.get("duration_ms")
        else None,
        uri=item.get("uri"),
        artwork_url=((album.get("images") or [{}])[0].get("url"))
        if album.get("images")
        else None,
    )


def _token_from_response(response: httpx.Response) -> TokenSet:
    if response.status_code >= 400:
        raise SpotifyError(
            f"Spotify token request failed: {_error_message(response)}",
            status=response.status_code,
        )
    payload = response.json()
    return TokenSet(
        access_token=str(payload["access_token"]),
        refresh_token=payload.get("refresh_token"),
        expires_at=time.time() + float(payload.get("expires_in", 3600)),
        scopes=tuple(str(item) for item in payload.get("scope", "").split() if item),
    )
