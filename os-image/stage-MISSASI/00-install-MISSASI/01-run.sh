#!/bin/bash -e
# Host-side (non-chroot) step: copy a trusted, pinned source snapshot and the
# existing committed deployment metadata into the target rootfs. No build or
# install happens here; that is done inside the chroot by 02-run-chroot.sh so
# that the MISSASI package is actually built for the target architecture.

if [[ -z ${MISSASI_REPO:-} ]]; then
	echo "MISSASI_REPO must point at a trusted MISSASI checkout (set by os-image/build.sh)" >&2
	exit 1
fi
if [[ -z ${MISSASI_COMMIT:-} ]]; then
	echo "MISSASI_COMMIT must be a full commit SHA (set by os-image/build.sh)" >&2
	exit 1
fi
if [[ ! $MISSASI_COMMIT =~ ^[0-9a-f]{40}$ ]]; then
	echo "MISSASI_COMMIT must be a full 40-character commit SHA" >&2
	exit 1
fi

release="${ROOTFS_DIR}/opt/MISSASI/releases/${MISSASI_COMMIT}"
install -d -m 0755 "${ROOTFS_DIR}/opt/MISSASI" "${ROOTFS_DIR}/opt/MISSASI/releases"
install -d -m 0755 "$release/source"

# Export exactly the pinned commit, not the working tree, so the image matches
# a reviewed, committed snapshot rather than uncommitted local changes.
git -c safe.directory="$MISSASI_REPO" -C "$MISSASI_REPO" archive "$MISSASI_COMMIT" | tar -x -C "$release/source"

install -d -m 0750 "${ROOTFS_DIR}/etc/MISSASI"
install -m 0640 "$release/source/deploy/status.toml" "${ROOTFS_DIR}/etc/MISSASI/status.toml"
install -d -m 0755 "${ROOTFS_DIR}/etc/systemd/system"
install -m 0644 "$release/source/deploy/MISSASI-status.service" \
	"${ROOTFS_DIR}/etc/systemd/system/MISSASI-status.service"
echo "$MISSASI_COMMIT" > "${ROOTFS_DIR}/opt/MISSASI/MISSASI_COMMIT"
install -d -m 0755 "${ROOTFS_DIR}/opt/MISSASI/manifests"
cat > "${ROOTFS_DIR}/opt/MISSASI/manifests/release-manifest.json" <<EOF
{
  "product": "MISSASI",
  "component": "MISSASI",
  "commit": "${MISSASI_COMMIT}",
  "architecture": "arm64",
  "image_pipeline": "RPi-Distro/pi-gen",
  "hardware_validation": "pending",
  "safe_defaults": {
    "camera_enabled": false,
    "vehicle_uart_enabled": false,
    "api_host": "127.0.0.1"
  }
}
EOF
