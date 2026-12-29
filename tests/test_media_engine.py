import asyncio
import tempfile
import unittest
from pathlib import Path

from MISSASI.media.engine import PlaybackEngine
from MISSASI.media.local_source import LocalSource
from MISSASI.media.source import PlaybackState, PlaybackStatus, SourceKind, Track


class _FakeSource:
    kind = SourceKind.SPOTIFY

    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []

    async def search(self, query: str, limit: int):
        return None

    async def play(self, track: Track) -> None:
        self.calls.append(("play", track))

    async def pause(self) -> None:
        self.calls.append(("pause", None))

    async def resume(self) -> None:
        self.calls.append(("resume", None))

    async def stop(self) -> None:
        self.calls.append(("stop", None))

    async def next(self) -> Track | None:
        self.calls.append(("next", None))
        return None

    async def previous(self) -> Track | None:
        self.calls.append(("previous", None))
        return None

    async def seek(self, position_seconds: float) -> None:
        self.calls.append(("seek", position_seconds))

    async def set_volume(self, percent: int) -> None:
        self.calls.append(("volume", percent))


class _FakeLocalPlayer:
    position_seconds = 0.0

    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []
        self.paused = False

    async def start(self, path: str, position_seconds: float = 0.0) -> None:
        self.calls.append(("start", path))
        self.position_seconds = position_seconds

    async def play(self, path: str) -> None:
        await self.start(path)

    async def pause(self) -> None:
        self.calls.append(("pause", None))
        self.paused = True

    async def resume(self) -> None:
        self.calls.append(("resume", None))
        self.paused = False

    async def stop(self) -> None:
        self.calls.append(("stop", None))

    async def seek(self, position: float) -> None:
        self.calls.append(("seek", position))
        self.position_seconds = position

    async def set_volume(self, percent: int) -> None:
        self.calls.append(("volume", percent))

    def is_paused(self) -> bool:
        return self.paused


class MediaEngineTests(unittest.IsolatedAsyncioTestCase):
    async def test_fake_source_control_and_persisted_volume(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            state_path = Path(directory) / "state.json"
            source = _FakeSource()
            engine = PlaybackEngine(
                {"spotify": source},
                local_player=_FakeLocalPlayer(),
                state_path=state_path,
            )
            await engine.start()
            track = Track(source="spotify", track_id="1", title="One")
            status = await engine.play_track("spotify", track)
            self.assertEqual(status.state, PlaybackState.PLAYING)
            self.assertEqual(source.calls[-1], ("play", track))

            status = await engine.set_volume(72)
            self.assertEqual(status.volume_percent, 72)
            self.assertEqual(source.calls[-1], ("volume", 72))
            status = await engine.toggle_pause()
            self.assertEqual(status.state, PlaybackState.PAUSED)
            self.assertEqual(source.calls[-1], ("pause", None))
            status = await engine.stop()
            self.assertEqual(status.state, PlaybackState.STOPPED)
            self.assertEqual(source.calls[-1], ("stop", None))

            restored = PlaybackEngine(
                {"spotify": source},
                local_player=_FakeLocalPlayer(),
                state_path=state_path,
            )
            await restored.start()
            self.assertEqual(restored.status().volume_percent, 72)

    async def test_local_source_uses_enum_kind_with_engine(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            media_path = root / "track.mp3"
            media_path.write_bytes(b"audio")
            player = _FakeLocalPlayer()
            local = LocalSource(root, player=player)
            tracks = await local.discover()
            self.assertEqual(local.kind, SourceKind.LOCAL)
            engine = PlaybackEngine({"local": local}, local_player=player)
            status = await engine.play_track("local", tracks[0])
            self.assertEqual(status.source, "local")
            self.assertEqual(status.state, PlaybackState.PLAYING)
            self.assertEqual(player.calls[-1], ("start", str(media_path)))

    async def test_local_source_rejects_paths_outside_root(self) -> None:
        from MISSASI.media.local import LocalPlayerError

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "media"
            root.mkdir()
            outside = Path(directory) / "outside.mp3"
            outside.write_bytes(b"not approved")
            local = LocalSource(root, player=_FakeLocalPlayer())
            with self.assertRaises(LocalPlayerError):
                await local.play(Track("local", "outside", "outside", local_path=str(outside)))

    async def test_local_source_rejects_symlink_escape(self) -> None:
        from MISSASI.media.local import LocalPlayerError

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "media"
            root.mkdir()
            outside = Path(directory) / "outside.mp3"
            outside.write_bytes(b"not approved")
            link = root / "link.mp3"
            link.symlink_to(outside)
            local = LocalSource(root, player=_FakeLocalPlayer())
            with self.assertRaises(LocalPlayerError):
                await local.play(Track("local", "link", "link", local_path=str(link)))

    async def test_youtube_music_module_imports_without_optional_playback_packages(self) -> None:
        from MISSASI.media.ytmusic import YouTubeMusicUnavailable

        self.assertTrue(YouTubeMusicUnavailable)


if __name__ == "__main__":
    unittest.main()
