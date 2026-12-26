#!/bin/bash -e
# Runs inside the target chroot (under qemu emulation for arm64). Builds the
# MISSASI package from the pinned source already copied in by 01-run.sh, with
# the same validation the host deployment script (deploy/install-status.sh)
# performs, and enables (but does not start) the read-only status service.
# No camera, GPIO, UART, or non-loopback network access is enabled here.

commit=$(cat /opt/MISSASI/MISSASI_COMMIT)
release="/opt/MISSASI/releases/$commit"

if ! getent group MISSASI >/dev/null; then
	groupadd --system MISSASI
fi
if ! getent passwd MISSASI >/dev/null; then
	useradd --system --gid MISSASI --home-dir /nonexistent \
		--shell /usr/sbin/nologin MISSASI
fi

python3 -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ required"'
python3 -c '
import pathlib, tomllib
data = tomllib.loads(pathlib.Path("'"$release"'/source/pyproject.toml").read_text())
assert data["project"]["name"] == "MISSASI"
assert data["build-system"]["requires"] == ["setuptools==78.1.1"]
assert data["project"]["dependencies"] == ["cryptography>=43"]
'

python3 -m venv "$release/venv"
"$release/venv/bin/python" -m pip install --no-cache-dir \
	--disable-pip-version-check 'setuptools==78.1.1'
"$release/venv/bin/python" -m pip install --no-cache-dir \
	--disable-pip-version-check --only-binary=:all: 'cryptography>=43'
"$release/venv/bin/python" -m pip install --no-cache-dir \
	--disable-pip-version-check --no-deps --no-build-isolation "$release/source"
"$release/venv/bin/python" -I -c \
	'import importlib.metadata; assert importlib.metadata.version("MISSASI")'

python3 -I -c '
import tomllib
with open("/etc/MISSASI/status.toml", "rb") as handle:
    data = tomllib.load(handle)
assert data == {"MISSASI": {
    "environment": "production", "api_host": "127.0.0.1", "api_port": 8080,
    "camera_enabled": False, "vehicle_uart_enabled": False,
}}, "image configuration must retain the safe production defaults"
'

rm -rf -- "$release/source"
chown -hR root:root "$release"
chmod -R go-w "$release/venv"
ln -sfn "releases/$commit" /opt/MISSASI/current

# Optional assistant: off by default. Users toggle it with `MISSASI-features enable|disable assistant`.
install -d -m 0755 /var/lib/MISSASI
ln -sfn /opt/MISSASI/current/venv/bin/MISSASI-features /usr/local/bin/MISSASI-features
ln -sfn /opt/MISSASI/current/venv/bin/MISSASI-assist /usr/local/bin/MISSASI-assist
ln -sfn /opt/MISSASI/current/venv/bin/MISSASI-models /usr/local/bin/MISSASI-models

systemd-analyze verify /etc/systemd/system/MISSASI-status.service
systemctl enable MISSASI-status.service
