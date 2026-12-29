"""YouTube Music search and catalogue access.

YouTube Music exposes no official public playback or account API. This client
performs real searches and catalogue reads against the web client's internal
API using a user-supplied session (cookies) and API key, and returns explicit
unavailability for actions that require a licensed playback integration.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import httpx

from MISSASI.media.source import SearchResult, SourceKind, Track

WEB_CLIENT_CONTEXT = {
    "client": {
        "clientName": "WEB_REMOTE",
        "clientVersion": "1.20240101.01.00",
        "hl": "en",
        "gl": "US",
    }
}


class YouTubeMusicError(RuntimeError):
    pass


class YouTubeMusicUnavailable(RuntimeError):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(slots=True)
class YouTubeMusicSession:
    api_key: str
    cookies: dict[str, str]
    context: dict = field(
        default_factory=lambda: json.loads(json.dumps(WEB_CLIENT_CONTEXT))
    )

    def __post_init__(self) -> None:
        if not self.api_key:
            raise YouTubeMusicError("YouTube Music API key is required")
        if not self.cookies:
            raise YouTubeMusicError(
                "YouTube Music requires a signed-in session (cookies) to read the catalogue"
            )


def load_session(path: Path) -> YouTubeMusicSession:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise YouTubeMusicError("session file is unreadable") from exc
    except ValueError as exc:
        raise YouTubeMusicError("session file is not valid JSON") from exc
    if not isinstance(payload, dict):
        raise YouTubeMusicError("session file must contain an object")
    cookies = payload.get("cookies")
    if not isinstance(cookies, dict):
        raise YouTubeMusicError("session file must contain a cookies object")
    return YouTubeMusicSession(
        api_key=str(payload.get("api_key", "")),
        cookies={str(key): str(value) for key, value in cookies.items()},
    )


class YouTubeMusicClient:
    kind = SourceKind.YOUTUBE_MUSIC

    def __init__(
        self,
        session: YouTubeMusicSession,
        *,
        transport: httpx.BaseTransport | None = None,
        client: httpx.Client | None = None,
    ) -> None:
        self._session = session
        self._transport = transport
        self._client = client or httpx.Client(
            base_url="https://music.youtube.com",
            cookies=session.cookies,
            transport=transport,
            timeout=10.0,
        )

    @property
    def kind(self):
        from MISSASI.media.source import SourceKind

        return SourceKind.YOUTUBE_MUSIC

    def _headers(self) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self._session.api_key,
            "X-Goog-Visitor-Id": self._session.context["client"].get("visitorId", ""),
        }

    async def search(self, query: str, limit: int = 20) -> SearchResult:
        if not query.strip():
            raise ValueError("search query must not be empty")
        if not 1 <= limit <= 50:
            raise ValueError("limit must be between 1 and 50")
        body = {
            "context": self._session.context,
            "query": query,
            "pageType": "WEB_SEARCH",
        }
        response = await self._async_post("/youtubei/v1/search", body)
        tracks = self._parse_tracks(response.get("contents") or {})
        return SearchResult(
            query=query, source="youtube_music", tracks=tuple(tracks[:limit])
        )

    async def playlist(self, playlist_id: str) -> SearchResult:
        if not playlist_id.startswith(("RD", "PL", "OL")):
            raise ValueError("invalid YouTube Music playlist id")
        body = {
            "context": self._session.context,
            "playlistId": playlist_id,
        }
        response = await self._async_post("/youtubei/v1/playlist", body)
        tracks = self._parse_tracks(response.get("contents") or {})
        return SearchResult(
            query=playlist_id, source="youtube_music", tracks=tuple(tracks)
        )

    async def play(self, track: Track) -> None:
        raise YouTubeMusicUnavailable(
            "YouTube Music playback requires a licensed playback integration; "
            "no public playback API is available"
        )

    async def pause(self) -> None:
        raise YouTubeMusicUnavailable(
            "no public pause API is available for YouTube Music"
        )

    async def resume(self) -> None:
        raise YouTubeMusicUnavailable(
            "no public resume API is available for YouTube Music"
        )

    async def stop(self) -> None:
        raise YouTubeMusicUnavailable(
            "no public stop API is available for YouTube Music"
        )

    async def next(self) -> Track | None:
        raise YouTubeMusicUnavailable(
            "no public next API is available for YouTube Music"
        )

    async def previous(self) -> Track | None:
        raise YouTubeMusicUnavailable(
            "no public previous API is available for YouTube Music"
        )

    async def seek(self, position_seconds: float) -> None:
        raise YouTubeMusicUnavailable(
            "no public seek API is available for YouTube Music"
        )

    async def set_volume(self, percent: int) -> None:
        raise YouTubeMusicUnavailable(
            "no public volume API is available for YouTube Music"
        )

    async def _async_post(self, path: str, body: dict) -> dict:
        response = await self._client.post(path, json=body, headers=self._headers())
        if response.status_code >= 400:
            raise YouTubeMusicError(
                f"YouTube Music API {response.status_code}: {response.text[:300]}"
            )
        try:
            payload = response.json()
        except ValueError as exc:
            raise YouTubeMusicError("YouTube Music returned non-JSON data") from exc
        if isinstance(payload, dict) and payload.get("error"):
            raise YouTubeMusicError(str(payload["error"]))
        return payload

    def _parse_tracks(self, contents: object) -> list[Track]:
        tracks: list[Track] = []
        queue = [contents]
        seen: set[str] = set()
        while queue:
            node = queue.pop(0)
            if isinstance(node, list):
                queue.extend(node)
                continue
            if not isinstance(node, dict):
                continue
            if "musicRenderer" in node or "playlistRenderer" in node:
                renderer = node.get("musicRenderer") or node.get("playlistRenderer")
                if isinstance(renderer, dict):
                    track = self._renderer_track(renderer)
                    if track and track.track_id not in seen:
                        seen.add(track.track_id)
                        tracks.append(track)
            for key in (
                "contents",
                "musicSectionRenderer",
                "musicPlaylistShelfRenderer",
                "musicPlaylistRenderer",
                "gridRenderer",
                "twoColumnBrowseResultsRenderer",
            ):
                value = node.get(key)
                if isinstance(value, dict):
                    queue.append(value)
                elif isinstance(value, list):
                    queue.extend(value)
        return tracks

    def _renderer_track(self, renderer: dict) -> Track | None:
        if "musicPlaylistRenderer" in renderer or "playlistRenderer" in renderer:
            playlist = renderer.get("musicPlaylistRenderer") or renderer.get(
                "playlistRenderer"
            )
            if not isinstance(playlist, dict):
                return None
            header = playlist.get("header") or {}
            title = self._text(header.get("title"))
            if not title:
                return None
            return Track(
                source="youtube_music",
                track_id=str(playlist.get("playlistId") or ""),
                title=title,
                artist=self._text(playlist.get("subtitle")),
                duration_seconds=None,
                uri=f"youtubem://playlist/{playlist.get('playlistId')}",
            )
        video = renderer.get("musicVideoRenderer") or renderer.get(
            "musicVideoThumbnailRenderer"
        )
        if not isinstance(video, dict):
            return None
        video_id = video.get("videoId")
        title = self._text(video.get("title"))
        if not video_id or not title:
            return None
        duration = self._duration(video.get("duration"))
        return Track(
            source="youtube_music",
            track_id=str(video_id),
            title=title,
            artist=self._text(video.get("longBylineText") or video.get("ownerText")),
            album=None,
            duration_seconds=duration,
            uri=f"youtubem://video/{video_id}",
            artwork_url=self._thumbnail(video.get("thumbnail")),
        )

    @staticmethod
    def _thumbnail(node: object) -> str | None:
        if not isinstance(node, dict):
            return None
        thumbnails = node.get("thumbnails")
        if not isinstance(thumbnails, list) or not thumbnails:
            return None
        first = thumbnails[0]
        if isinstance(first, dict):
            url = first.get("url")
            return str(url) if url else None
        return None

    @staticmethod
    def _text(node: object) -> str | None:
        if isinstance(node, dict):
            runs = node.get("runs")
            if isinstance(runs, list):
                return (
                    "".join(
                        str(run.get("text", ""))
                        for run in runs
                        if isinstance(run, dict)
                    )
                    or None
                )
            simple = node.get("simpleText")
            return str(simple) if simple else None
        if isinstance(node, str):
            return node
        return None

    @staticmethod
    def _duration(node: object) -> float | None:
        text = YouTubeMusicClient._text(node)
        if not text:
            return None
        parts = [
            int(part)
            for part in str(text).replace(".", ":").split(":")
            if part.isdigit()
        ]
        if len(parts) == 3:
            hours, minutes, seconds = parts
            return hours * 3600 + minutes * 60 + seconds
        if len(parts) == 2:
            minutes, seconds = parts
            return minutes * 60 + seconds
        if parts and parts[-1] <= 59:
            return float(parts[-1])
        return None
