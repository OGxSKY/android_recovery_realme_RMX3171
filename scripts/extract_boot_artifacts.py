#!/usr/bin/env python3
"""Unpack Android boot/recovery images (header v0-v2) for RMX3171/moon."""

import argparse
import os
import shutil
import struct
import sys

BOOT_MAGIC = b"ANDROID!"


def align(size: int, page_size: int) -> int:
    return ((size + page_size - 1) // page_size) * page_size


def parse_boot_image(data: bytes) -> dict:
    if len(data) < 2048 or data[:8] != BOOT_MAGIC:
        raise ValueError("Not a valid ANDROID! boot/recovery image")

    (
        kernel_size,
        kernel_addr,
        ramdisk_size,
        ramdisk_addr,
        second_size,
        second_addr,
        tags_addr,
        page_size,
        header_version,
        os_version,
    ) = struct.unpack_from("<10I", data, 8)

    if page_size == 0 or (page_size & (page_size - 1)) != 0:
        raise ValueError(f"Invalid page size: {page_size}")

    name = data[48:64].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    cmdline = data[64:576].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    extra_cmdline = data[608:1632].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    full_cmdline = (cmdline + (" " + extra_cmdline if extra_cmdline else "")).strip()

    recovery_dtbo_size = 0
    recovery_dtbo_offset = 0
    dtb_size = 0
    dtb_addr = 0
    if header_version >= 1:
        recovery_dtbo_size, recovery_dtbo_offset = struct.unpack_from("<IQ", data, 1632)
    if header_version >= 2:
        dtb_size, dtb_addr = struct.unpack_from("<IQ", data, 1648)

    offset = page_size
    kernel = data[offset : offset + kernel_size]
    offset += align(kernel_size, page_size)

    ramdisk = data[offset : offset + ramdisk_size]
    offset += align(ramdisk_size, page_size)

    second = data[offset : offset + second_size]
    offset += align(second_size, page_size)

    recovery_dtbo = b""
    if header_version >= 1 and recovery_dtbo_size > 0:
        recovery_dtbo = data[offset : offset + recovery_dtbo_size]
        offset += align(recovery_dtbo_size, page_size)

    dtb = b""
    if header_version >= 2 and dtb_size > 0:
        dtb = data[offset : offset + dtb_size]
        offset += align(dtb_size, page_size)

    base = (kernel_addr - 0x00008000) & 0xFFFFFFFF
    return {
        "header_version": header_version,
        "page_size": page_size,
        "base": base,
        "kernel_offset": (kernel_addr - base) & 0xFFFFFFFF,
        "ramdisk_offset": (ramdisk_addr - base) & 0xFFFFFFFF,
        "second_offset": (second_addr - base) & 0xFFFFFFFF,
        "tags_offset": (tags_addr - base) & 0xFFFFFFFF,
        "dtb_offset": ((dtb_addr - base) & 0xFFFFFFFF) if dtb_addr else ((tags_addr - base) & 0xFFFFFFFF),
        "board_name": name,
        "cmdline": full_cmdline,
        "kernel": kernel,
        "ramdisk": ramdisk,
        "second": second,
        "recovery_dtbo": recovery_dtbo,
        "dtb": dtb,
    }


def extract_artifacts(boot_path: str, out_dir: str, dtbo_path: str | None = None, dtb_name: str = "mt6768.dtb") -> dict:
    with open(boot_path, "rb") as f:
        data = f.read()

    info = parse_boot_image(data)
    os.makedirs(out_dir, exist_ok=True)

    kernel_out = os.path.join(out_dir, "kernel")
    with open(kernel_out, "wb") as f:
        f.write(info["kernel"])

    if info["dtb"]:
        dtb_dir = os.path.join(out_dir, "dtb")
        os.makedirs(dtb_dir, exist_ok=True)
        with open(os.path.join(dtb_dir, dtb_name), "wb") as f:
            f.write(info["dtb"])

    if dtbo_path:
        shutil.copy2(dtbo_path, os.path.join(out_dir, "dtbo.img"))
    elif info["recovery_dtbo"]:
        with open(os.path.join(out_dir, "dtbo.img"), "wb") as f:
            f.write(info["recovery_dtbo"])

    return info


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract kernel/dtb/dtbo from RMX3171 boot or recovery image")
    parser.add_argument("--boot", required=True, help="Path to stock boot.img or recovery.img")
    parser.add_argument("--dtbo", help="Optional path to stock dtbo.img")
    parser.add_argument("--out", required=True, help="Output prebuilt directory")
    parser.add_argument("--dtb-name", default="mt6768.dtb", help="Filename for extracted DTB")
    args = parser.parse_args()

    info = extract_artifacts(args.boot, args.out, args.dtbo, args.dtb_name)
    print(f"BOARD_BOOT_HEADER_VERSION := {info['header_version']}")
    print(f"BOARD_KERNEL_PAGESIZE := {info['page_size']}")
    print(f"BOARD_KERNEL_BASE := 0x{info['base']:08x}")
    print(f"BOARD_KERNEL_OFFSET := 0x{info['kernel_offset']:08x}")
    print(f"BOARD_RAMDISK_OFFSET := 0x{info['ramdisk_offset']:08x}")
    print(f"BOARD_KERNEL_TAGS_OFFSET := 0x{info['tags_offset']:08x}")
    print(f"BOARD_DTB_OFFSET := 0x{info['dtb_offset']:08x}")
    print(f"BOARD_KERNEL_SECOND_OFFSET := 0x{info['second_offset']:08x}")
    print(f"BOARD_KERNEL_CMDLINE := {info['cmdline']}")
    print(f"Extracted kernel ({len(info['kernel'])} bytes), dtb ({len(info['dtb'])} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
