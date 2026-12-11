#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$HOME/.local/bin"

echo "=== Installing RegiisJoy Steam Deck Driver ==="

if [ ! -f "$SCRIPT_DIR/regiisjoy_x360.py" ]; then
    echo "Error: regiisjoy_x360.py not found in $SCRIPT_DIR"
    exit 1
fi

if ! python3 -c "import evdev" 2>/dev/null; then
    echo "Installing python-evdev into user space..."
    pip install --user evdev
fi

mkdir -p "$INSTALL_DIR"
cp "$SCRIPT_DIR/regiisjoy_x360.py" "$INSTALL_DIR/regiisjoy_x360.py"
chmod +x "$INSTALL_DIR/regiisjoy_x360.py"

echo "Installing udev rules (requires sudo password)..."
sudo cp "$SCRIPT_DIR/99-regiisjoy.rules" /etc/udev/rules.d/99-regiisjoy.rules
sudo udevadm control --reload
sudo udevadm trigger

echo "Installing and starting systemd background service..."
sed "s|/home/deck/.local/bin|$INSTALL_DIR|g" "$SCRIPT_DIR/regiisjoy.service" | sudo tee /etc/systemd/system/regiisjoy.service > /dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now regiisjoy.service

echo ""
echo "Installation complete!"
echo "Please unplug and re-plug your 2.4G USB dongle, then switch to Gaming Mode."
