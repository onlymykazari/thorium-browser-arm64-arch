# Maintainer: local build
# Upstream ARM64 release repackaged for Arch Linux ARM (aarch64).
# Thorium keeps Manifest V2 extension support, unlike stock Chrome/Chromium.
pkgname=thorium-browser-arm64-bin
_pkgname=thorium-browser
pkgver=159.0.8154.74
pkgrel=1
pkgdesc="Thorium Browser — Chromium fork with Manifest V2 support (ARM64 binary)"
arch=('aarch64')
url="https://github.com/gz83/thorium"
license=('BSD-3-Clause')
depends=(
  'alsa-lib'
  'at-spi2-core'
  'cairo'
  'dbus'
  'expat'
  'glib2'
  'gtk3'
  'hicolor-icon-theme'
  'libcups'
  'libdrm'
  'libgcc'
  'libnotify'
  'libx11'
  'libxcb'
  'libxcomposite'
  'libxdamage'
  'libxext'
  'libxfixes'
  'libxkbcommon'
  'libxrandr'
  'mesa'
  'nspr'
  'nss'
  'pango'
  'systemd-libs'
  'ttf-liberation'
  'xdg-utils'
)
makedepends=(
  'libarchive'
)
optdepends=(
  'gtk4: GTK4 UI support'
  'kdialog: native dialogs on Plasma'
  'libsecret: password storage client integration'
  'org.freedesktop.secrets: Secret Service backend for password storage'
  'pipewire: WebRTC desktop sharing under Wayland'
  'qt5-base: Qt5 UI support'
  'qt6-base: Qt6 UI support'
  'upower: Battery Status API support'
)
conflicts=('thorium-browser' 'thorium-browser-bin')
provides=('thorium-browser')
options=('!emptydirs' '!strip' '!debug')
noextract=("${_pkgname}_${pkgver}_arm64.deb")
source=(
  "${_pkgname}_${pkgver}_arm64.deb::https://github.com/gz83/thorium/releases/download/M${pkgver}/${_pkgname}_${pkgver}_arm64.deb"
  'LICENSE.md'
)
sha256sums=(
  '011450926e26a51b3565bd1e0993b7f3cb4cb25332dbfb5b1ea73059a273aa40'
  '1d43c681d483ed1bf2e88507be7368eea8d1dedc503d39b8e17e701d0be00fe2'
)

package() {
  cd "$srcdir"
  local deb="${_pkgname}_${pkgver}_arm64.deb"
  local appdir="$pkgdir/opt/thorium-browser"

  # Extract the Debian data archive into pkgdir, then move Thorium out of
  # /opt/chromium.org into a package-owned directory.
  rm -f data.tar.xz
  bsdtar -xf "$deb" data.tar.xz
  bsdtar -xf data.tar.xz -C "$pkgdir"
  rm -f data.tar.xz

  mv "$pkgdir/opt/chromium.org/thorium" "$appdir"
  rmdir "$pkgdir/opt/chromium.org"

  # Update paths left behind by the Debian packaging.
  sed -i 's|/opt/chromium.org/thorium/|/opt/thorium-browser/|g' \
    "$pkgdir/usr/bin/thorium-shell" \
    "$pkgdir/usr/share/gnome-control-center/default-apps/thorium-browser.xml" \
    "$appdir/default-app-block" \
    "$appdir/apparmor.d/thorium-browser"

  # Re-point the /usr/bin symlinks after the move.
  ln -sfn /opt/thorium-browser/thorium-browser "$pkgdir/usr/bin/thorium-browser"
  ln -sfn /opt/thorium-browser/pak "$pkgdir/usr/bin/pak"

  # Upstream wrapper: avoid a noisy find error on every launch when the crash
  # report directory does not exist yet.
  sed -i 's|^find "\$HOME/.config/thorium/Crash Reports/pending/" -mtime +30|[[ -d "$HOME/.config/thorium/Crash Reports/pending/" ]] \&\& find "$HOME/.config/thorium/Crash Reports/pending/" -mtime +30|' \
    "$appdir/thorium-browser"

  # Sandbox helper needs the setuid bit, as with Chromium/Chrome.
  chmod 4755 "$appdir/chrome-sandbox"

  # Use a proper icon name for the auxiliary Thorium Shell entry.
  sed -i 's|^Icon=.*|Icon=thorium-shell|' \
    "$pkgdir/usr/share/applications/thorium-shell.desktop"

  # Install icons into the hicolor theme.
  local size
  for size in 16 24 32 48 64 128 256; do
    install -Dm644 "$appdir/product_logo_${size}.png" \
      "$pkgdir/usr/share/icons/hicolor/${size}x${size}/apps/${_pkgname}.png"
  done
  install -Dm644 "$appdir/thorium.svg" \
    "$pkgdir/usr/share/icons/hicolor/scalable/apps/${_pkgname}.svg"
  install -Dm644 "$appdir/thorium_shell.png" \
    "$pkgdir/usr/share/icons/hicolor/256x256/apps/thorium-shell.png"

  # Move AppStream metadata to the current path and update its schema.
  local metainfo="$pkgdir/usr/share/metainfo/org.chromium.Thorium.metainfo.xml"
  install -Dm644 "$pkgdir/usr/share/appdata/thorium-browser.appdata.xml" "$metainfo"
  rm -f "$pkgdir/usr/share/appdata/thorium-browser.appdata.xml"
  rmdir --ignore-fail-on-non-empty "$pkgdir/usr/share/appdata"
  sed -E -i \
    -e 's@<id>thorium-browser[.]desktop</id>@<id>org.chromium.Thorium</id>@' \
    -e '/<translation\/>/d' \
    -e 's@<developer_name>([^<]+)</developer_name>@<developer id="io.github.alex313031"><name>\1</name></developer>@' \
    "$metainfo"
  if ! grep -q '<launchable type="desktop-id">' "$metainfo"; then
    sed -i '/<url type="bugtracker">/i\  <launchable type="desktop-id">thorium-browser.desktop</launchable>' \
      "$metainfo"
  fi

  # License.
  install -Dm644 "$srcdir/LICENSE.md" \
    "$pkgdir/usr/share/licenses/$pkgname/LICENSE.md"

  # Remove files already copied elsewhere.
  rm -f "$appdir"/product_logo_*.png "$appdir/thorium_shell.png"
}
