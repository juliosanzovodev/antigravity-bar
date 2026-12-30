#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
CFG_DIR="${HOME}/.config/antigravity-bar"
TARGET_BIN="${BIN_DIR}/antigravity-bar"
CFG_FILE="${CFG_DIR}/config.json"

mkdir -p "${BIN_DIR}" "${CFG_DIR}"
chmod 0700 "${CFG_DIR}"
install -m 0700 "${SCRIPT_DIR}/antigravity-bar" "${TARGET_BIN}"

if [ ! -f "${CFG_FILE}" ]; then
  cp "${SCRIPT_DIR}/config.example.json" "${CFG_FILE}"
  chmod 0600 "${CFG_FILE}"
  echo "Configuração inicial criada em: ${CFG_FILE}"
  echo "Edite esse arquivo para cadastrar os caminhos dos seus projetos."
else
  echo "Configuração existente preservada em: ${CFG_FILE}"
fi

echo "Binário instalado em: ${TARGET_BIN}"

BASE="org.gnome.settings-daemon.plugins.media-keys"
if command -v gsettings >/dev/null 2>&1 && gsettings list-schemas 2>/dev/null | grep -qx "${BASE}"; then
  read -r -p "Deseja registrar o atalho global Ctrl+Shift+Espaço no GNOME? [s/N] " REPLY || true
  if [[ "${REPLY:-}" =~ ^[sSyY]$ ]]; then
    SLOT="/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/antigravity-bar/"
    CURRENT="$(gsettings get "${BASE}" custom-keybindings)"
    if [[ "${CURRENT}" != *"${SLOT}"* ]]; then
      if [ "${CURRENT}" = "@as []" ] || [ "${CURRENT}" = "[]" ]; then
        NEW_LIST="['${SLOT}']"
      else
        NEW_LIST="${CURRENT%]}, '${SLOT}']"
      fi
      gsettings set "${BASE}" custom-keybindings "${NEW_LIST}"
    fi
    SCHEMA="org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:${SLOT}"
    gsettings set "${SCHEMA}" name "Antigravity Bar"
    gsettings set "${SCHEMA}" command "${TARGET_BIN}"
    gsettings set "${SCHEMA}" binding "<Control><Shift>space"
    echo "Atalho Ctrl+Shift+Espaço configurado no GNOME."
  fi
fi

echo "Instalação concluída. Execute '${TARGET_BIN}' ou pressione o atalho configurado."
