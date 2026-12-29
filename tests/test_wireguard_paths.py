import base64
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from MISSASI.remote.wireguard import (
    RemoteAccess,
    RemoteState,
    render_config,
    validated_under,
)

KEY = base64.b64encode(b"0" * 32).decode()


class WireGuardPathTests(unittest.TestCase):
    def test_render_config_embeds_validated_key_path(self) -> None:
        text = render_config(
            "10.42.0.0/24",
            51820,
            "/var/lib/MISSASI/wg.key",
            {"dev1": (KEY, "10.42.0.2")},
        )
        self.assertIn("PostUp = wg set %i private-key /var/lib/MISSASI/wg.key", text)

    def test_render_config_rejects_injection_in_key_path(self) -> None:
        with self.assertRaises(ValueError):
            render_config(
                "10.42.0.0/24",
                51820,
                "/var/lib/MISSASI/wg.key\n[Interface]\nPostUp = id",
                {"dev1": (KEY, "10.42.0.2")},
            )
        with self.assertRaises(ValueError):
            render_config(
                "10.42.0.0/24",
                51820,
                "/var/lib/MISSASI/wg.key; id",
                {"dev1": (KEY, "10.42.0.2")},
            )

    def test_validated_under_rejects_paths_outside_roots(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            inside = root / "wg.key"
            inside.write_text("key")
            self.assertEqual(validated_under(inside, [root]), inside.resolve())
            with self.assertRaises(ValueError):
                validated_under("/etc/wireguard/wg.key", [root])

    def test_remote_access_rejects_key_outside_approved_roots(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = RemoteState(root / "state")
            with self.assertRaises(ValueError):
                RemoteAccess(
                    None,  # type: ignore[arg-type]
                    state,
                    "10.42.0.0/24",
                    51820,
                    root / "wg.key",
                    root / "wg.conf",
                )

    def test_remote_access_accepts_paths_inside_state_directory(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = RemoteState(root / "state")
            access = RemoteAccess(
                None,  # type: ignore[arg-type]
                state,
                "10.42.0.0/24",
                51820,
                root / "state" / "wg.key",
                root / "state" / "wg.conf",
            )
            self.assertTrue(str(access._key).endswith("wg.key"))


if __name__ == "__main__":
    unittest.main()
