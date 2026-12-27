#!/usr/bin/env python3
"""Check the latest gz83/thorium release and update PKGBUILD/.SRCINFO."""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

UPSTREAM = "gz83/thorium"
ROOT = Path(__file__).resolve().parents[1]
PKGBUILD = ROOT / "PKGBUILD"
SRCINFO = ROOT / ".SRCINFO"


def download_headers(url: str) -> dict[str, str]:
    headers = {"User-Agent": "thorium-browser-arm64-arch-updater", "Accept-Encoding": "identity"}
    if "api.github.com" in url:
        headers["Accept"] = "application/vnd.github+json"
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
    return headers


def retry_download(url: str, action, attempts: int = 5):
    for attempt in range(1, attempts + 1):
        try:
            req = urllib.request.Request(url, headers=download_headers(url))
            with urllib.request.urlopen(req, timeout=300) as resp:
                return action(resp)
        except Exception as exc:  # 网络抖动时重试整个下载
            if attempt == attempts:
                raise
            wait = attempt * 3
            print(f"下载失败 ({attempt}/{attempts}): {exc}，{wait}s 后重试", file=sys.stderr)
            time.sleep(wait)


def fetch_bytes(url: str) -> bytes:
    return retry_download(url, lambda resp: resp.read())


def sha256_url(url: str) -> str:
    def hash_stream(resp) -> str:
        expected = resp.headers.get("Content-Length")
        expected = int(expected) if expected and expected.isdigit() else None
        digest = hashlib.sha256()
        size = 0
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            digest.update(chunk)
        if expected is not None and size != expected:
            raise IOError(f"下载不完整: {size}/{expected} 字节")
        return digest.hexdigest()

    return retry_download(url, hash_stream)


def version_key(version: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", version)
    if not parts:
        raise ValueError(f"无效版本号: {version}")
    return tuple(int(p) for p in parts)


def main() -> int:
    pkgbuild = PKGBUILD.read_text(encoding="utf-8")
    match = re.search(r"^pkgver=(.+)$", pkgbuild, re.M)
    if not match:
        raise SystemExit("PKGBUILD 缺少 pkgver")
    current = match.group(1).strip()

    release = json.loads(fetch_bytes(f"https://api.github.com/repos/{UPSTREAM}/releases/latest"))
    tag = release["tag_name"].strip()
    match = re.fullmatch(r"M(\d+(?:\.\d+)*)", tag)
    if not match:
        raise SystemExit(f"上游标签格式不符合预期: {tag}")
    version = match.group(1)

    if version_key(version) <= version_key(current):
        print(f"已是最新版本: 当前 {current}，上游 {tag}")
        return 0

    asset_name = f"thorium-browser_{version}_arm64.deb"
    assets = {a["name"]: a for a in release.get("assets", [])}
    if asset_name not in assets:
        raise SystemExit(f"上游 release {tag} 缺少 ARM64 安装包: {asset_name}")

    asset_url = assets[asset_name].get("browser_download_url") or (
        f"https://github.com/{UPSTREAM}/releases/download/{tag}/{asset_name}"
    )
    print(f"发现新版本 {tag}: 下载 {asset_name} 计算 SHA-256 ...")
    deb_hash = sha256_url(asset_url)

    pkgbuild = re.sub(r"^pkgver=.*$", f"pkgver={version}", pkgbuild, count=1, flags=re.M)
    pkgbuild = re.sub(r"^pkgrel=.*$", "pkgrel=1", pkgbuild, count=1, flags=re.M)
    pkgbuild = re.sub(
        r"(sha256sums=\(\n  ')[0-9a-f]{64}(')",
        rf"\g<1>{deb_hash}\g<2>",
        pkgbuild,
        count=1,
    )
    PKGBUILD.write_text(pkgbuild, encoding="utf-8")

    srcinfo = SRCINFO.read_text(encoding="utf-8")
    srcinfo = re.sub(r"^(\tpkgver = ).*$", rf"\g<1>{version}", srcinfo, count=1, flags=re.M)
    srcinfo = re.sub(r"^(\tpkgrel = ).*$", r"\g<1>1", srcinfo, count=1, flags=re.M)
    srcinfo = re.sub(
        r"^\tsource = thorium-browser_.*$",
        f"\tsource = thorium-browser_{version}_arm64.deb::"
        f"https://github.com/{UPSTREAM}/releases/download/M{version}/"
        f"thorium-browser_{version}_arm64.deb",
        srcinfo,
        count=1,
        flags=re.M,
    )
    srcinfo = re.sub(
        r"^(\tsha256sums = )[0-9a-f]{64}$",
        rf"\g<1>{deb_hash}",
        srcinfo,
        count=1,
        flags=re.M,
    )
    SRCINFO.write_text(srcinfo, encoding="utf-8")

    print(f"已更新到 {version}: {deb_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
