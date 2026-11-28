#!/usr/bin/env python3
"""Generate Sileo/Zebra/APT repository metadata (Packages.*, Release, CydiaIcon.png)."""

from __future__ import annotations

import bz2
import email.utils
import gzip
import hashlib
import io
import lzma
import math
import struct
import tarfile
import zlib
from datetime import datetime, timezone
from pathlib import Path

REPO_URL = "https://conlongnhong.github.io/caelestia-ios"
ROOT = Path(__file__).resolve().parent.parent


def generate_icon(dest: Path, size: int = 128) -> None:
    """Create a clean 128x128 Caelestia dark Material You PNG icon with stdlib only."""
    rows = []
    cx, cy = (size - 1) / 2.0, (size - 1) / 2.0
    radius = size * 0.22

    def inside_rounded_rect(x: int, y: int) -> bool:
        dx = max(abs(x - cx) - (size / 2.0 - radius), 0.0)
        dy = max(abs(y - cy) - (size / 2.0 - radius), 0.0)
        return (dx * dx + dy * dy) <= (radius * radius)

    for y in range(size):
        row = bytearray([0])  # PNG filter type 0
        ny = y / (size - 1)
        for x in range(size):
            nx = x / (size - 1)
            if not inside_rounded_rect(x, y):
                row.extend((0, 0, 0, 0))
                continue

            # Dark indigo gradient background
            r = int(16 + 18 * (1.0 - ny))
            g = int(19 + 22 * (1.0 - ny))
            b = int(32 + 38 * (1.0 - ny))

            # Stylized Caelestia / Arch A-spire silhouette
            apex_y = 0.20
            base_y = 0.78
            if apex_y <= ny <= base_y:
                t = (ny - apex_y) / (base_y - apex_y)
                half_outer = 0.03 + 0.30 * t
                half_inner = max(0.0, 0.16 * (t - 0.36) / 0.64) if t > 0.36 else 0.0
                dist_x = abs(nx - 0.5)
                in_arch = dist_x <= half_outer and not (ny > 0.52 and dist_x < half_inner)
                # Cut a subtle crescent notch near lower middle
                notch_dy = ny - 0.80
                in_notch = (dist_x * dist_x + notch_dy * notch_dy) < (0.145 * 0.145)
                if in_arch and not in_notch:
                    mix = nx * 0.6 + (1.0 - ny) * 0.4
                    r = int(122 * (1.0 - mix * 0.35) + 187 * (mix * 0.35))
                    g = int(162 * (1.0 - mix * 0.35) + 154 * (mix * 0.35))
                    b = 247

            row.extend((r, g, b, 255))
        rows.append(bytes(row))

    raw = b"".join(rows)

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, level=9))
        + chunk(b"IEND", b"")
    )
    dest.write_bytes(png)


def extract_deb_control(deb_path: Path) -> str:
    """Read Debian ar archive and extract UTF-8 control text."""
    data = deb_path.read_bytes()
    if data[:8] != b"!<arch>\n":
        raise ValueError(f"{deb_path} is not a valid .deb archive")

    pos = 8
    while pos < len(data):
        hdr = data[pos : pos + 60]
        if len(hdr) < 60:
            break
        member_name = hdr[:16].decode("ascii", "replace").strip().rstrip("/")
        member_size = int(hdr[48:58].decode("ascii").strip())
        body = data[pos + 60 : pos + 60 + member_size]
        if member_name.startswith("control.tar"):
            with tarfile.open(fileobj=io.BytesIO(body), mode="r:*") as tf:
                for member in tf.getmembers():
                    if member.isfile() and Path(member.name).name == "control":
                        extracted = tf.extractfile(member)
                        if extracted is not None:
                            return extracted.read().decode("utf-8", "replace")
        pos += 60 + member_size + (member_size % 2)

    raise ValueError(f"No control file found inside {deb_path}")


def hashes_for(data: bytes) -> dict[str, str]:
    return {
        "MD5sum": hashlib.md5(data).hexdigest(),
        "SHA1": hashlib.sha1(data).hexdigest(),
        "SHA256": hashlib.sha256(data).hexdigest(),
        "SHA512": hashlib.sha512(data).hexdigest(),
    }


def main() -> None:
    icon_path = ROOT / "CydiaIcon.png"
    if not icon_path.exists():
        generate_icon(icon_path)

    debs_dir = ROOT / "debs"
    deb_files = sorted(debs_dir.glob("*.deb"))
    if not deb_files:
        raise SystemExit("No .deb files found in debs/")

    stanzas: list[str] = []
    for deb in deb_files:
        raw = deb.read_bytes()
        control_raw = extract_deb_control(deb).replace("\r\n", "\n").strip()
        lines = [line for line in control_raw.split("\n") if line.strip()]

        pkg_id = ""
        existing_keys = set()
        for line in lines:
            if ":" in line and not line.startswith((" ", "\t")):
                key, val = line.split(":", 1)
                existing_keys.add(key.strip().lower())
                if key.strip().lower() == "package":
                    pkg_id = val.strip()

        rel_deb = deb.relative_to(ROOT).as_posix()
        digest = hashes_for(raw)
        lines.append(f"Filename: {rel_deb}")
        lines.append(f"Size: {len(raw)}")
        lines.append(f"MD5sum: {digest['MD5sum']}")
        lines.append(f"SHA1: {digest['SHA1']}")
        lines.append(f"SHA256: {digest['SHA256']}")
        lines.append(f"SHA512: {digest['SHA512']}")

        if "icon" not in existing_keys:
            lines.append(f"Icon: {REPO_URL}/CydiaIcon.png")

        sileo_depiction = ROOT / "depictions" / pkg_id / "sileo.json"
        if pkg_id and sileo_depiction.exists() and "sileodepiction" not in existing_keys:
            lines.append(f"SileoDepiction: {REPO_URL}/depictions/{pkg_id}/sileo.json")

        stanzas.append("\n".join(lines) + "\n")

    packages_bytes = ("\n".join(stanzas)).encode("utf-8")
    packages_gz = gzip.compress(packages_bytes, compresslevel=9, mtime=0)
    packages_bz2 = bz2.compress(packages_bytes, compresslevel=9)
    packages_xz = lzma.compress(packages_bytes)

    index_files = {
        "Packages": packages_bytes,
        "Packages.gz": packages_gz,
        "Packages.bz2": packages_bz2,
        "Packages.xz": packages_xz,
    }
    for filename, payload in index_files.items():
        (ROOT / filename).write_bytes(payload)

    now_rfc2822 = email.utils.format_datetime(datetime.now(timezone.utc))
    release_lines = [
        "Origin: Caelestia iOS",
        "Label: Caelestia iOS",
        "Suite: stable",
        "Version: 1.0",
        "Codename: ios",
        f"Date: {now_rfc2822}",
        "Architectures: iphoneos-arm64 iphoneos-arm64e",
        "Components: main",
        "Description: Caelestia Shell & Lock cho iOS Jailbreak (Rootless) - Viet hoa va toi uu boi conlongnhong",
    ]

    for algo_header, algo_key in (
        ("MD5Sum", "MD5sum"),
        ("SHA1", "SHA1"),
        ("SHA256", "SHA256"),
        ("SHA512", "SHA512"),
    ):
        release_lines.append(f"{algo_header}:")
        for filename, payload in index_files.items():
            d = hashes_for(payload)[algo_key]
            release_lines.append(f" {d} {len(payload)} {filename}")

    (ROOT / "Release").write_bytes(("\n".join(release_lines) + "\n").encode("utf-8"))
    print(f"Generated APT metadata for {len(deb_files)} package(s).")


if __name__ == "__main__":
    main()
