#!/usr/bin/env python3
"""Unit tests for MISSASI/tools/a810_probe.py signing logic (no network)."""

import hashlib
import unittest

# Import the module under test by path to avoid side effects of importing
# other MISSASI modules that may require configuration.
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "a810_probe", Path(__file__).resolve().parents[1] / "MISSASI" / "tools" / "a810_probe.py"
)
a810_probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a810_probe)


class TestSigningLogic(unittest.TestCase):
    """Verify MD5 signing helpers match documented algorithm."""

    def test_md5_hex_lowercase(self):
        self.assertEqual(
            a810_probe.md5_hex("abc"),
            hashlib.md5(b"abc").hexdigest(),
        )

    def test_signkey_for_bind_matches_magic(self):
        # From Alu Blog: key1 = md5(userId + "73VpsAfdety8FDd0")
        expected = hashlib.md5(b"193513273VpsAfdety8FDd0").hexdigest()
        self.assertEqual(a810_probe.signkey_for_bind("1935132"), expected)

    def test_signkey_for_confirm_matches_magic(self):
        # From Alu Blog: key2 = md5(timestamp + "73VpsAfdety8FDd0")
        expected = hashlib.md5(b"160943058773VpsAfdety8FDd0").hexdigest()
        self.assertEqual(a810_probe.signkey_for_confirm("1609430587"), expected)

    def test_signkey_for_cgipart(self):
        # signkey = md5(cgi_part + token)
        cgi_part = "getdeviceattr.cgi?-timestamp=1609430587"
        token = "abcd1234efgh5678"
        expected = hashlib.md5((cgi_part + token).encode("utf-8")).hexdigest()
        self.assertEqual(
            a810_probe.signkey_for_cgipart(cgi_part, token), expected
        )

    def test_port_open_returns_bool(self):
        self.assertIsInstance(a810_probe.port_open("127.0.0.1", 1), bool)


if __name__ == "__main__":
    unittest.main()
