#!/usr/bin/env bash
set -e

echo "=== Uninstalling RegiisJoy Steam Deck Driver ==="

sudo systemctl disable --now regiisjoy.service 2>/dev/null || true
sudo rm -f /etc/systemd/system/regiisjoy.service
sudo systemctl daemon-reload

sudo rm -f /etc/udev/rules.d/99-regiisjoy.rules
sudo udevadm control --reload
sudo udevadm trigger

rm -f "$HOME/.local/bin/regiisjoy_x360.py"

echo "Uninstallation complete! Unplug and re-plug your 2.4G USB dongle."
