# thorium-browser-arm64-bin (Arch Linux ARM PKGBUILD)

Arch Linux ARM (`aarch64`) PKGBUILD for [Thorium Browser](https://github.com/gz83/thorium),
built from the official ARM64 Debian release published by the maintained
`gz83/thorium` fork.

Thorium is a Chromium fork that keeps **Manifest V2** extension support, unlike
stock Google Chrome and Chromium (which removed MV2 in 2026).

## Why this repository

- AUR `thorium-browser*-bin` packages are **x86_64-only**, and the stable AUR
  version is old (`M138`), while ARM64 Linux releases are published by the
  maintained `gz83/thorium` fork (`M159.0.8154.74` at time of writing).
- This PKGBUILD repackages the official ARM64 `.deb` into a native Arch Linux
  ARM package, including the sandbox helper permissions, desktop entries,
  icons, AppStream metadata and license.

## Package layout

| Item | Path |
| --- | --- |
| Package name | `thorium-browser-arm64-bin` (provides/conflicts `thorium-browser`, conflicts `thorium-browser-bin`) |
| Browser binary | `/opt/thorium-browser/thorium-browser` → `/usr/bin/thorium-browser` |
| Desktop entry | `/usr/share/applications/thorium-browser.desktop` |
| Profile directory | `~/.config/thorium/` |
| Flags file | `~/.config/thorium/thorium-flags.conf` |
| License | `/usr/share/licenses/thorium-browser-arm64-bin/LICENSE.md` |

The packaged ARM64 build includes ClearKey CDM (no Widevine CDM is shipped for
ARM64 Linux).

## Build / install locally

```sh
git clone https://github.com/onlymykazari/thorium-browser-arm64-arch.git
cd thorium-browser-arm64-arch

# Build and install with yay (recommended)
yay -Bi .

# Or build only
yay -B .

# Or use makepkg directly
makepkg -sif
```

The generated package is placed in the repository directory:
`thorium-browser-arm64-bin-<pkgver>-<pkgrel>-aarch64.pkg.tar.xz`.

Verify the installed browser:

```sh
thorium-browser --version
```

Then launch **Thorium Browser** from the application launcher or run
`thorium-browser`.

## MV2 extensions

Thorium retains the Manifest V2 patches from its upstream fork. Since the
Chrome Web Store removed MV2 listings on August 31, 2026:

- New Thorium profiles get classic uBlock Origin preinstalled by upstream.
- Other MV2 extensions can be installed as CRX/unpacked extensions from
  `thorium://extensions` (enable Developer mode; upstream also provides the
  `#allow-offstore-extension-downloads` flag).
- Firefox remains a good companion browser on Arch Linux ARM for AMO MV2
  extensions.

## Automatic updates and CI

- `.github/workflows/update.yml` runs daily (or manually) and executes
  `scripts/update-upstream.py`: it checks the latest `gz83/thorium` release,
  downloads the new ARM64 `.deb` to compute its SHA-256, updates `PKGBUILD` and
  `.SRCINFO`, commits, and triggers the build workflow.
- `.github/workflows/build.yml` builds the package in an Arch Linux ARM
  `aarch64` chroot on an `ubuntu-24.04-arm` runner, uploads the package and
  `SHA256SUMS` as artifacts, and publishes a GitHub Release on `v*` tags or
  manual `release=true` dispatch.

## Notes

- This repository is **ARM64 only**; it is intended for Arch Linux ARM /
  Omarchy ARM devices such as the Lenovo Legion Y900.
- The PKGBUILD downloads the upstream `.deb` during build; the repository only
  tracks packaging metadata and scripts.
- Upstream links:
  - Maintained source/releases: <https://github.com/gz83/thorium>
  - Original project: <https://github.com/Alex313031/Thorium>
