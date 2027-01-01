#!/data/data/com.termux/files/usr/bin/sh
# NZey Local Agent setup for Android with Termux.
# Install Termux from F-Droid or its GitHub releases, not Google Play.
set -eu

pkg update
pkg upgrade -y
pkg install -y git python llama-cpp

echo
echo "Done. Keep Termux in the foreground while the model runs."
echo "Terminal 1:"
echo "  python -m nzey_agent serve --ctx 8192"
echo "Terminal 2 (swipe from the left edge for a new session):"
echo "  python -m nzey_agent chat"
