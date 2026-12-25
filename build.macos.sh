#!/usr/bin/env bash
set -euo pipefail

# Build The Caverns.app for macOS using PyInstaller.
# Generates build/TheCaverns.icns from assets/logo.jpeg when macOS tools exist.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

mkdir -p build dist

if command -v sips >/dev/null 2>&1 && command -v iconutil >/dev/null 2>&1 && [[ -f assets/logo.jpeg ]]; then
    ICONSET_DIR="build/TheCaverns.iconset"
    rm -rf "$ICONSET_DIR"
    mkdir -p "$ICONSET_DIR"
    for size in 16 32 128 256 512; do
        sips -z "$size" "$size" assets/logo.jpeg --out "$ICONSET_DIR/icon_${size}x${size}.png" >/dev/null
        double=$((size * 2))
        sips -z "$double" "$double" assets/logo.jpeg --out "$ICONSET_DIR/icon_${size}x${size}@2x.png" >/dev/null
    done
    iconutil -c icns "$ICONSET_DIR" -o build/TheCaverns.icns
    rm -rf "$ICONSET_DIR"
fi

uv run pyinstaller "The Caverns.spec" --noconfirm

if [[ -d "dist/The Caverns.app" ]]; then
    rm -f dist/The-Caverns-macOS.zip
    (cd dist && ditto -c -k --sequesterRsrc --keepParent "The Caverns.app" "The-Caverns-macOS.zip")
    echo "Built dist/The Caverns.app and dist/The-Caverns-macOS.zip"
fi
