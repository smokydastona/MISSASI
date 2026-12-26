"""Errors shared across service boundaries."""


class MISSASIError(Exception):
    """Base class for expected service errors."""


class ConfigurationError(MISSASIError, ValueError):
    """Configuration is invalid or unsafe."""


class CapabilityUnavailable(MISSASIError):
    """An operation is not supported or lacks verified implementation."""


class CommandRejected(MISSASIError):
    """A command was rejected by the safety policy."""


class ProtocolError(MISSASIError):
    """A message is malformed, unsupported, or inconsistent."""
