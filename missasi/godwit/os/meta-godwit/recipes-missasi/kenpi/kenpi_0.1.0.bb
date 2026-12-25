SUMMARY = "MISSASI headless Kenpi camera gateway service"
DESCRIPTION = "Kenpi is a headless Linux service that provides status, camera \
control, TrailCurrent telemetry and local diagnostics for the MISSASI image. \
It runs as a systemd service and does not require a display, touch device or \
head unit."
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

# Kenpi is vendored as a Python package in the repository root. Yocto fetches
# it by commit from the MISSASI repository.
SRCREV = "4c3ab94e398bc13af4ac6130989c97d885cb471e"
PV = "0.1.0+git${SRCPV}"

SRC_URI = "git://github.com/smokydastona/Kenpi.git;branch=main \
           file://kenpi-status.service \
           file://status.toml"

S = "${WORKDIR}/git"

inherit setuptools3 systemd allarch python3native

# Kenpi needs Python and cryptography only. No camera transport is enabled by
# default; it stays headless and loopback-only.
RDEPENDS:${PN} = " \
    python3-core \
    python3-cryptography \
"

# Install the image-specific configuration and service. setuptools3 installs
# the Python package and packaged UI assets into the target Python site-packages.
do_install:append() {
    install -d ${D}${sysconfdir}/kenpi
    install -m 0644 ${UNPACKDIR}/status.toml ${D}${sysconfdir}/kenpi/status.toml
    install -Dm 0644 ${UNPACKDIR}/kenpi-status.service ${D}${systemd_system_unitdir}/kenpi-status.service
}

# Run as an unprivileged kenpi user, on loopback only, with strict sandboxing.
SYSTEMD_SERVICE:${PN} = "kenpi-status.service"
SYSTEMD_AUTO_ENABLE = "enable"

# Add the kenpi system user and group
USERADD_PACKAGES = "${PN}"
USERADD_PARAM:${PN} = "--system --group --no-create-home --home /var/lib/kenpi kenpi"

FILES:${PN} += "${libdir}/kenpi ${sysconfdir}/kenpi ${systemd_system_unitdir}/kenpi-status.service"

# Kenpi is all-arch Python code; no compiled binaries.
ARCH_INDEPENDENT = "1"
