"""Self-signed gateway TLS identity; clients pin the SHA-256 fingerprint from the QR code."""

from __future__ import annotations

import datetime
import hashlib
import ipaddress
import os
import ssl
from pathlib import Path


def _validate_existing_certificate(
    cert_path: Path, key_path: Path, addresses: list[str]
) -> None:
    """Validate an existing certificate/key pair: expiry, SANs, key match, permissions."""
    from cryptography import x509
    from cryptography.hazmat.primitives import serialization
    import ssl as _ssl

    now = datetime.datetime.now(datetime.timezone.utc)

    cert = x509.load_pem_x509_certificate(cert_path.read_bytes())
    # Expiry check: fail closed if the certificate is expired or expires within 7 days.
    if cert.not_valid_after_utc <= now + datetime.timedelta(days=7):
        raise ValueError(f"certificate at {cert_path} expires too soon or is expired")
    # SAN check: all configured addresses must be present.
    try:
        sans = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
    except x509.ExtensionNotFound:
        raise ValueError(f"certificate at {cert_path} has no SubjectAlternativeName")
    san_values = set()
    for name in sans.value:
        if isinstance(name, x509.IPAddress):
            san_values.add(str(name.value))
        elif isinstance(name, x509.DNSName):
            san_values.add(name.value)
    required = set(addresses)
    missing = required - san_values
    if missing:
        raise ValueError(
            f"certificate at {cert_path} is missing SANs for: {sorted(missing)}"
        )
    # Key match check: the private key must correspond to the certificate public key.
    key = serialization.load_pem_private_key(key_path.read_bytes(), password=None)
    if cert.public_key() != key.public_key():
        raise ValueError(
            f"private key at {key_path} does not match certificate at {cert_path}"
        )
    # Permission check: key must be 0o600, cert must be 0o644 or stricter.
    key_mode = key_path.stat().st_mode & 0o777
    cert_mode = cert_path.stat().st_mode & 0o777
    if key_mode != 0o600:
        raise ValueError(
            f"private key at {key_path} has unsafe permissions: {oct(key_mode)}"
        )
    if cert_mode & 0o022:
        raise ValueError(
            f"certificate at {cert_path} has unsafe permissions: {oct(cert_mode)}"
        )


def ensure_certificate(
    state_dir: str | Path, addresses: list[str]
) -> tuple[Path, Path, str]:
    """Create (once) an EC P-256 certificate; returns (cert, key, fingerprint hex)."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    directory = Path(state_dir) / "tls"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    cert_path, key_path = directory / "gateway.pem", directory / "gateway.key"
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
    return cert_path, key_path, certificate_fingerprint(cert_path)


def certificate_fingerprint(cert_path: Path) -> str:
    der = ssl.PEM_cert_to_DER_cert(cert_path.read_text())
    return hashlib.sha256(der).hexdigest()


def server_context(cert_path: Path, key_path: Path) -> ssl.SSLContext:
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(cert_path, key_path)
    return context
