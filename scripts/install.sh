#!/usr/bin/env sh
# NZey Local Agent setup for macOS and Linux.
# Uses Homebrew when available; otherwise prints the manual route.
set -eu

if command -v brew >/dev/null 2>&1; then
    brew install git python@3.12 llama.cpp
else
    echo "Homebrew was not found."
    echo "macOS: install Homebrew from https://brew.sh, then run this script again."
    echo "Linux: install git and python3 with your package manager, then get"
    echo "llama.cpp from https://github.com/ggml-org/llama.cpp/releases"
    echo "or use the official installer:"
    echo "  curl -LsSf https://llama.app/install.sh | sh"
    exit 1
fi

echo
echo "Done. Next:"
echo "  python3 -m nzey_agent doctor"
echo "  python3 -m nzey_agent serve"
echo "In a second terminal:"
echo "  python3 -m nzey_agent chat"
