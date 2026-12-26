import tempfile
import unittest
from pathlib import Path

from MISSASI.core.config import MISSASIConfig, load_config
from MISSASI.core.errors import ConfigurationError
from MISSASI.core.models import CapabilityState, EvidenceLevel, OperationResult
from MISSASI.core.capabilities import Capability, INITIAL_CAPABILITIES


class ConfigurationTests(unittest.TestCase):
    def test_production_binds_loopback_by_default(self) -> None:
        self.assertEqual(MISSASIConfig().api_host, "127.0.0.1")

    def test_production_rejects_public_bind(self) -> None:
        with self.assertRaises(ConfigurationError):
            MISSASIConfig(api_host="0.0.0.0")

    def test_all_environments_reject_non_loopback_bind(self) -> None:
        for environment in ("production", "development", "test"):
            with self.subTest(environment=environment):
                with self.assertRaises(ConfigurationError):
                    MISSASIConfig(environment=environment, api_host="192.168.1.2")

    def test_rejects_wrong_toml_value_type(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "MISSASI.toml"
            path.write_text("[MISSASI]\napi_port = true\n", encoding="utf-8")
            with self.assertRaises(ConfigurationError):
                load_config(path)

    def test_rejects_unknown_configuration_sections(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "MISSASI.toml"
            path.write_text("[camera]\nenabled = true\n", encoding="utf-8")
            with self.assertRaises(ConfigurationError):
                load_config(path)

    def test_rejects_unimplemented_hardware_transports(self) -> None:
        with self.assertRaises(ConfigurationError):
            MISSASIConfig(camera_enabled=True)

    def test_vehicle_uart_requires_explicit_device_and_baud(self) -> None:
        for kwargs in (
            {"vehicle_uart_enabled": True},
            {"vehicle_uart_enabled": True, "vehicle_uart_device": "/dev/ttyAMA0"},
            {
                "vehicle_uart_enabled": True,
                "vehicle_uart_device": "/etc/passwd",
                "vehicle_uart_baud": 115200,
            },
            {
                "vehicle_uart_enabled": True,
                "vehicle_uart_device": "/dev/ttyAMA0",
                "vehicle_uart_baud": 1234,
            },
            {"vehicle_uart_device": "/dev/ttyAMA0", "vehicle_uart_baud": 115200},
            {"vehicle_heartbeat_timeout_seconds": 0},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ConfigurationError):
                MISSASIConfig(**kwargs)
        config = MISSASIConfig(
            vehicle_uart_enabled=True,
            vehicle_uart_device="/dev/ttyAMA0",
            vehicle_uart_baud=115200,
        )
        self.assertTrue(config.vehicle_uart_enabled)

    def test_initial_device_capabilities_are_not_claimed_available(self) -> None:
        self.assertTrue(
            all(
                item.state is not CapabilityState.AVAILABLE
                for item in INITIAL_CAPABILITIES
            )
        )

    def test_available_capability_requires_reproduced_evidence(self) -> None:
        with self.assertRaises(ValueError):
            Capability(
                "camera", CapabilityState.AVAILABLE, EvidenceLevel.E3, "not reproduced"
            )


class OperationResultTests(unittest.TestCase):
    def test_rejects_response_without_transmission(self) -> None:
        with self.assertRaises(ValueError):
            OperationResult(request_created=True, response_received=True)

    def test_does_not_infer_acknowledgement_or_verification(self) -> None:
        result = OperationResult(
            request_created=True, transmitted=True, response_received=True
        )
        self.assertFalse(result.acknowledged)
        self.assertIsNone(result.state_verified)


if __name__ == "__main__":
    unittest.main()
