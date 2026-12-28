#!/usr/bin/env bash
# DataMeter Light uninstaller — removes everything it installed.
set -euo pipefail

BIN_DIR="${HOME}/.local/bin"

pkill -f "datameter-light" 2>/dev/null || true
pkill -f "net-speed-overlay.py" 2>/dev/null || true

rm -f "${BIN_DIR}/datameter-light" "${BIN_DIR}/net-speed-overlay.py"
rm -f "${HOME}/.config/autostart/datameter-light.desktop"
rm -rf "${HOME}/.config/datameter-light" "${HOME}/.config/net-speed-overlay"

echo "DataMeter Light uninstalled (binary, autostart entry and saved position removed)."