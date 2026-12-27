import unittest

from MISSASI.tools import sbom


class SbomTests(unittest.TestCase):
    def test_sbom_is_valid_cyclonedx_with_native_components(self):
        data = sbom.sbom()
        self.assertEqual(data["bomFormat"], "CycloneDX")
        self.assertEqual(data["specVersion"], "1.5")
        names = {component["name"]: component for component in data["components"]}

        cryptography = names.get("cryptography")
        self.assertIsNotNone(cryptography, "cryptography must be a component")
        self.assertEqual(
            cryptography["license"]["expression"],
            "Apache-2.0 OR BSD-3-Clause",
        )
        self.assertTrue(cryptography["purl"].startswith("pkg:pypi/cryptography"))

        self.assertIn(
            "openssl (native, bundled in cryptography wheel)",
            names,
            "native OpenSSL must be recorded as a component",
        )
        self.assertIn(
            "rust (native, bundled in cryptography wheel)",
            names,
            "native Rust artifacts must be recorded as a component",
        )

    def test_native_components_have_descriptions(self):
        data = sbom.sbom()
        for component in data["components"]:
            if "native" in component["name"].lower():
                self.assertIn("description", component)
                self.assertTrue(component["description"])


if __name__ == "__main__":
    unittest.main()
