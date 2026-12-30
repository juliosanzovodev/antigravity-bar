#!/usr/bin/env bash
set -euo pipefail
umask 022

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
VERSION="${1:-1.0.0}"
PKG_NAME="antigravity-bar"
ARCH="all"
DIST_DIR="${ROOT_DIR}/dist"
WORK_DIR="$(mktemp -d)"
STAGE="${WORK_DIR}/${PKG_NAME}_${VERSION}_${ARCH}"

trap 'rm -rf "${WORK_DIR}"' EXIT

if ! command -v dpkg-deb >/dev/null 2>&1; then
  echo "Erro: dpkg-deb não encontrado. Instale o pacote dpkg." >&2
  exit 1
fi

mkdir -p \
  "${STAGE}/DEBIAN" \
  "${STAGE}/usr/bin" \
  "${STAGE}/usr/share/applications" \
  "${STAGE}/usr/share/${PKG_NAME}" \
  "${STAGE}/usr/share/doc/${PKG_NAME}" \
  "${DIST_DIR}"

install -m 0755 "${ROOT_DIR}/antigravity-bar" "${STAGE}/usr/bin/${PKG_NAME}"
install -m 0644 "${ROOT_DIR}/config.example.json" "${STAGE}/usr/share/${PKG_NAME}/config.example.json"
install -m 0644 "${ROOT_DIR}/LICENSE" "${STAGE}/usr/share/doc/${PKG_NAME}/copyright"

cat > "${STAGE}/usr/share/applications/${PKG_NAME}.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Antigravity Bar
Comment=Barra flutuante Dark Glass + Neon Glow para o Antigravity CLI
Exec=/usr/bin/antigravity-bar
Terminal=false
Categories=Development;Utility;
StartupNotify=false
DESKTOP
chmod 0644 "${STAGE}/usr/share/applications/${PKG_NAME}.desktop"

cat > "${STAGE}/DEBIAN/control" <<CONTROL
Package: ${PKG_NAME}
Version: ${VERSION}
Section: devel
Priority: optional
Architecture: ${ARCH}
Maintainer: Julio Sanzovo <juliosanzovodev@gmail.com>
Depends: python3, python3-gi, python3-pil, gir1.2-gtk-3.0, gir1.2-webkit2-4.1 | gir1.2-webkit2-4.0, git
Recommends: xdg-desktop-portal
Description: Barra flutuante para o Antigravity CLI no Linux
 Widget flutuante em estilo Dark Glass + Neon Glow 3D para conversar com o
 Antigravity CLI (agy) de qualquer tela, com capturador tematico multi-monitor,
 streaming de respostas, Markdown e seletor de projetos, chats, modelo e effort.
CONTROL
chmod 0644 "${STAGE}/DEBIAN/control"

OUT_DEB="${DIST_DIR}/${PKG_NAME}_${VERSION}_${ARCH}.deb"
dpkg-deb --root-owner-group --build "${STAGE}" "${OUT_DEB}"
echo "Pacote gerado em: ${OUT_DEB}"
