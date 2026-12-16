#!/usr/bin/env bash
set -euo pipefail

# Copy Trustonic TEE, Keymaster 4.0, Gatekeeper 1.0, and Oplus Cryptoeng blobs
# needed for FBE /data decryption from a stock RMX3171 vendor dump directory.
if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <path-to-stock-vendor-or-dump-root>"
    exit 1
fi

SRC="${1%/}"
VENDOR_DIR="${SRC}/vendor"
if [[ ! -d "${VENDOR_DIR}" && -d "${SRC}/bin" ]]; then
    VENDOR_DIR="${SRC}"
fi

if [[ ! -d "${VENDOR_DIR}" ]]; then
    echo "Error: Could not find vendor directory under ${SRC}"
    exit 1
fi

MY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT_ROOT="${MY_DIR}/recovery/root"

BLOBS=(
    "bin/hw/android.hardware.keymaster@4.0-service.trustonic:system/bin/android.hardware.keymaster@4.0-service.trustonic"
    "bin/hw/vendor.oplus.hardware.cryptoeng@1.0-service:system/bin/hw/vendor.oplus.hardware.cryptoeng@1.0-service"
    "lib64/libMcClient.so:system/lib64/libMcClient.so"
    "lib64/libsoft_attestation_cert.so:system/lib64/libsoft_attestation_cert.so"
    "lib64/libtrustonic_keybox_ca.so:system/lib64/libtrustonic_keybox_ca.so"
    "lib64/vendor.oplus.hardware.cryptoeng@1.0.so:system/lib64/vendor.oplus.hardware.cryptoeng@1.0.so"
    "bin/mcDriverDaemon:vendor/bin/mcDriverDaemon"
    "bin/hw/android.hardware.gatekeeper@1.0-service:vendor/bin/hw/android.hardware.gatekeeper@1.0-service"
    "lib64/hw/android.hardware.gatekeeper@1.0-impl.so:vendor/lib64/hw/android.hardware.gatekeeper@1.0-impl.so"
    "lib64/hw/gatekeeper.mt6768.so:vendor/lib64/hw/gatekeeper.mt6768.so"
    "lib64/hw/libSoftGatekeeper.so:vendor/lib64/hw/libSoftGatekeeper.so"
)

copied=0
missing=0
for entry in "${BLOBS[@]}"; do
    rel_src="${entry%%:*}"
    rel_dst="${entry##*:}"
    if [[ -f "${VENDOR_DIR}/${rel_src}" ]]; then
        mkdir -p "$(dirname "${OUT_ROOT}/${rel_dst}")"
        cp -f "${VENDOR_DIR}/${rel_src}" "${OUT_ROOT}/${rel_dst}"
        copied=$((copied + 1))
    else
        echo "WARN: missing ${VENDOR_DIR}/${rel_src}"
        missing=$((missing + 1))
    fi
done

if [[ -d "${VENDOR_DIR}/app/mcRegistry" ]]; then
    mkdir -p "${OUT_ROOT}/vendor/app/mcRegistry"
    cp -f "${VENDOR_DIR}/app/mcRegistry/"*.{drbin,tlbin,tabin} "${OUT_ROOT}/vendor/app/mcRegistry/" 2>/dev/null || true
else
    echo "WARN: missing ${VENDOR_DIR}/app/mcRegistry"
    missing=$((missing + 1))
fi

echo "Done: copied ${copied} blobs (${missing} missing)."
