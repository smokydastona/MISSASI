"""Self-signed gateway TLS identity; clients pin the SHA-256 fingerprint from the QR code."""

from __future__ import annotations

import datetime
import hashlib
import ipaddress
import os
import ssl
import stat
from pathlib import Path


def _validate_existing_certificate(cert_path: Path, key_path: Path, addresses: list[str]) -> None:
    from cryptography import x509
    from cryptography.hazmat.primitives import serialization

    cert = x509.load_pem_x509_certificate(cert_path.read_bytes())
    key = serialization.load_pem_private_key(key_path.read_bytes(), password=None)
    now = datetime.datetime.now(datetime.timezone.utc)
    not_after = getattr(cert, "not_valid_after_utc", cert.not_valid_after.replace(tzinfo=datetime.timezone.utc))
    not_before = getattr(cert, "not_valid_before_utc", cert.not_valid_before.replace(tzinfo=datetime.timezone.utc))
    if not_before > now or not_after <= now:
        raise RuntimeError("gateway TLS certificate is outside its validity period")
    if not_after <= now + datetime.timedelta(days=30):
        raise RuntimeError("gateway TLS certificate expires within 30 days")
    cert_key = cert.public_key().public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    private_key = key.public_key().public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    if cert_key != private_key:
        raise RuntimeError("gateway TLS certificate and private key do not match")
    try:
        sans = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
        addresses_in_cert = {str(value) for value in sans if isinstance(value, ipaddress.IPv4Address | ipaddress.IPv6Address)}
    except x509.ExtensionNotFound as exc:
        raise RuntimeError("gateway TLS certificate has no subject alternative names") from exc
    requested = {str(ipaddress.ip_address(address)) for address in addresses}
    if not requested.issubset(addresses_in_cert):
        raise RuntimeError("gateway TLS certificate does not cover all configured addresses")
    if stat.S_IMODE(key_path.stat().st_mode) != 0o600:
        raise RuntimeError("gateway TLS private key must have mode 0600")
    if stat.S_IMODE(cert_path.stat().st_mode) & 0o022:
        raise RuntimeError("gateway TLS certificate must not be group/world writable")


def ensure_certificate(
    state_dir: str | Path, addresses: list[str]
) -> tuple[Path, Path, str]:
    """Create or validate an EC P-256 certificate; return paths and fingerprint."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    directory = Path(state_dir) / "tls"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    cert_path, key_path = directory / "gateway.pem", directory / "gateway.key"
    if cert_path.exists() != key_path.exists():
        raise RuntimeError("gateway TLS certificate and key must be created together")
    if cert_path.exists() and key_path.exists():
        _validate_existing_certificate(cert_path, key_path, addresses)
        return cert_path, key_path, certificate_fingerprint(cert_path)

    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "MISSASI-gateway")])
    now = datetime.datetime.now(datetime.timezone.utc)
    sans = [x509.IPAddress(ipaddress.ip_address(a)) for a in addresses]
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(days=3650))
        .add_extension(x509.SubjectAlternativeName(sans), critical=False)
        .sign(key, hashes.SHA256())
    )
    fd = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(
            key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            )
        )
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    os.chmod(cert_path, 0o644)
    return cert_path, key_path, certificate_fingerprint(cert_path)


def certificate_fingerprint(cert_path: Path) -> str:
    der = ssl.PEM_cert_to_DER_cert(cert_path.read_text())
    return hashlib.sha256(der).hexdigest()


def server_context(cert_path: Path, key_path: Path) -> ssl.SSLContext:
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(cert_path, key_path)
    return context
