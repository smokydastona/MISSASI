"""Outbound URL policy for notifications and other server-side requests.

Notification sinks are configured by an operator but still originate from the
service host. Without a policy they can be pointed at loopback, private, or
link-local services (SSRF), including cloud metadata endpoints. This module
rejects URLs whose host resolves to any non-public address and makes the HTTP
send path connect to the validated address instead of re-resolving it.
"""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlparse

_ALLOWED_SCHEMES = frozenset({"http", "https"})
_DEFAULT_PORTS = {"http": 80, "https": 443}


def validate_outbound_url(url: str, *, allow_private: bool = False) -> str:
    """Return *url* when it may be contacted from this host.

    Rejects non-HTTP(S) URLs, embedded credentials, invalid ports, and hosts
    that resolve to loopback, private, link-local, reserved, multicast, or
    unspecified addresses. With ``allow_private`` the destination policy is
    disabled; this exists only for explicitly opted-in deployments and tests.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty string")
    try:
        parsed = urlparse(url)
        port = parsed.port
    except ValueError as exc:
        raise ValueError("URL has an invalid port") from exc
    if parsed.scheme not in _ALLOWED_SCHEMES or not parsed.hostname:
        raise ValueError("URL must be http(s) with a host")
    if parsed.username or parsed.password:
        raise ValueError("URL must not embed credentials")
    if port is not None and not 1 <= port <= 65535:
        raise ValueError("URL port must be between 1 and 65535")
    if allow_private:
        return url

    host = parsed.hostname
    try:
        infos = socket.getaddrinfo(
            host,
            port or _DEFAULT_PORTS[parsed.scheme],
            type=socket.SOCK_STREAM,
        )
    except socket.gaierror as exc:
        raise ValueError(f"cannot resolve host: {host}") from exc
    if not infos:
        raise ValueError(f"host does not resolve: {host}")
    for info in infos:
        try:
            address = ipaddress.ip_address(info[4][0])
        except ValueError as exc:
            raise ValueError("host resolved to an invalid address") from exc
        if not address.is_global:
            raise ValueError(f"refusing to contact non-public address {address}")
    return url


def resolve_public_address(host: str, port: int) -> str:
    """Return one validated public IPv4/IPv6 address for *host*."""
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise OSError(f"cannot resolve host: {host}") from exc
    for info in infos:
        address = ipaddress.ip_address(info[4][0])
        if address.is_global:
            return str(address)
    raise OSError(f"no public address for {host}")
