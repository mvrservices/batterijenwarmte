#!/usr/bin/env bash
# Zet video.mp4 en thumbnail.png uit een map tijdelijk op de branch video-upload,
# zodat de Composio-workbench ze kan ophalen. De branch wordt elke keer overschreven.
# Gebruik: video/upload_klaarzetten.sh /tmp/video-<slug>
set -euo pipefail
MAP="$1"
HIER="$(cd "$(dirname "$0")/.." && pwd)"
REMOTE="$(git -C "$HIER" remote get-url origin)"
T="$(mktemp -d)"
cp "$MAP/video.mp4" "$MAP/thumbnail.png" "$T"/
git -C "$T" init -q
git -C "$T" checkout -q -b video-upload
git -C "$T" add .
git -C "$T" -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "Tijdelijk: video voor YouTube-upload"
git -C "$T" -c push.negotiate=true push -q -f "$REMOTE" video-upload
rm -rf "$T"
BASE="https://raw.githubusercontent.com/mvrservices/batterijenwarmte/video-upload"
echo "$BASE/video.mp4"
echo "$BASE/thumbnail.png"
