"""Restore TLS lifecycle validation (R-008)."""
from pathlib import Path

path = Path("MISSASI/security/tls.py")
text = path.read_text()

# Add validation function before ensure_certificate
old_ensure = """def ensure_certificate(
    state_dir: str | Path, addresses: list[str]
) -> tuple[Path, Path, str]:
    """Create (once) an EC P-256 certificate; returns (cert, key, fingerprint hex)."""
    from cryptography import x509"""

new_ensure = """def _validate_existing_certificate(
    cert_path: Path, key_path: Path, addresses: list[str]
) -> None:
    """Validate an existing certificate/key pair: expiry, SANs, key match, permissions."""
    from cryptography import x509
    from cryptography.hazmat.primitives import serialization
    from cryptography.x509.oid import NameOID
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
        raise ValueError(f"private key at {key_path} does not match certificate at {cert_path}")
    # Permission check: key must be 0o600, cert must be 0o644 or stricter.
    key_mode = key_path.stat().st_mode & 0o777
    cert_mode = cert_path.stat().st_mode & 0o777
    if key_mode != 0o600:
        raise ValueError(f"private key at {key_path} has unsafe permissions: {oct(key_mode)}")
    if cert_mode & 0o022:
        raise ValueError(f"certificate at {cert_path} has unsafe permissions: {oct(cert_mode)}")


def ensure_certificate(
    state_dir: str | Path, addresses: list[str]
) -> tuple[Path, Path, str]:
    """Create (once) an EC P-256 certificate; returns (cert, key, fingerprint hex)."""
    from cryptography import x509"""

assert old_ensure in text
text = text.replace(old_ensure, new_ensure, 1)

# Add validation call when certificate already exists
old_check = """    if not (cert_path.exists() and key_path.exists()):
        key = ec.generate_private_key(ec.SECP256R1())"""
new_check = """    if cert_path.exists() and key_path.exists():
        _validate_existing_certificate(cert_path, key_path, addresses)
        return cert_path, key_path, certificate_fingerprint(cert_path)
    key = ec.generate_private_key(ec.SECP256R1())"""
assert old_check in text
text = text.replace(old_check, new_check, 1)

path.write_text(text)
print("TLS lifecycle validation restored (R-008)")
