#!/usr/bin/env bash
# Install Rahu Kaal Reminder as a user systemd service.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> Installing Python dependencies..."
pip3 install --user -r "$SCRIPT_DIR/requirements.txt"

echo "==> Installing systemd user service..."
SERVICE_DIR="$HOME/.config/systemd/user"
mkdir -p "$SERVICE_DIR"

# Patch the service file with the actual install path
sed "s|%h/Rahu-kaal-reminder|$SCRIPT_DIR|g" \
    "$SCRIPT_DIR/rahu-kaal-reminder.service" \
    > "$SERVICE_DIR/rahu-kaal-reminder.service"

systemctl --user daemon-reload
systemctl --user enable rahu-kaal-reminder.service
systemctl --user start  rahu-kaal-reminder.service

echo ""
echo "Done! Service status:"
systemctl --user status rahu-kaal-reminder.service --no-pager

echo ""
echo "Useful commands:"
echo "  python3 $SCRIPT_DIR/main.py            # show today's Rahu Kaal"
echo "  python3 $SCRIPT_DIR/main.py next 7     # next 7 days"
echo "  python3 $SCRIPT_DIR/main.py test       # send test notification"
echo "  systemctl --user status rahu-kaal-reminder"
echo "  systemctl --user stop   rahu-kaal-reminder"
echo "  journalctl --user -u rahu-kaal-reminder -f"
