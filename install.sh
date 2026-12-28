#!/usr/bin/env bash
# DataMeter Light installer — user-level, no root needed.
#
#   ./install.sh              install to ~/.local/bin
#   ./install.sh --autostart  ... and auto-start on every login
set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
APP_NAME="datameter-light"
AUTOSTART="${HOME}/.config/autostart/datameter-light.desktop"

mkdir -p "${BIN_DIR}"
install -m 0755 "${SRC_DIR}/datameter_light.py" "${BIN_DIR}/${APP_NAME}"
echo "Installed: ${BIN_DIR}/${APP_NAME}"

# Migrate the saved window position from the old location, if present.
OLD_POS="${HOME}/.config/net-speed-overlay/position.txt"
NEW_POS="${HOME}/.config/datameter-light/position.txt"
if [[ -f "${OLD_POS}" && ! -f "${NEW_POS}" ]]; then
    mkdir -p "$(dirname "${NEW_POS}")"
    cp "${OLD_POS}" "${NEW_POS}"
    echo "Migrated saved position from ${OLD_POS}"
fi

# Remove the legacy script from the earlier setup, if present.
if [[ -e "${BIN_DIR}/net-speed-overlay.py" ]]; then
    rm -f "${BIN_DIR}/net-speed-overlay.py"
    echo "Removed legacy ${BIN_DIR}/net-speed-overlay.py"
fi

# Stop any old running instances (old name and new name).
pkill -f "net-speed-overlay.py" 2>/dev/null || true
pkill -f "${BIN_DIR}/${APP_NAME}" 2>/dev/null || true

if [[ "${1:-}" == "--autostart" ]]; then
    mkdir -p "$(dirname "${AUTOSTART}")"
    cat > "${AUTOSTART}" <<EOF
[Desktop Entry]
Type=Application
Name=DataMeter Light
Comment=Live network speed indicator at the top of the screen
Exec=${BIN_DIR}/${APP_NAME}
Icon=network-transmit-receive
Terminal=false
X-GNOME-Autostart-enabled=true
EOF
    echo "Autostart enabled: ${AUTOSTART}"
fi

echo
echo "Start now:    ${BIN_DIR}/${APP_NAME} &"
echo "Stop it:      pkill -f ${APP_NAME}"
[[ "${1:-}" == "--autostart" ]] || echo "Autostart:    re-run with --autostart to auto-start on login"