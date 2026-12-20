#!/usr/bin/env bash
# Builds the OpenSprig browser lab image into ./dist. GitHub Actions runs this and publishes dist/ to GitHub Pages.
# Needs: docker (linux/386), git, python3 with zstandard.
set -euo pipefail
cd "$(dirname "$0")"
# The v86 tools and BIOS must match the v86 engine bundled in the learning portal (package.json "v86": 0.5.473 =
# commit 315b2b0). Change both together.
V86_REF="${V86_REF:-315b2b0}"
OUT="dist"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "==> Building the Alpine image"
docker build --platform linux/386 --tag opensprig-lab-alpine image
docker rm -f opensprig-lab-export >/dev/null 2>&1 || true
docker create --platform linux/386 --name opensprig-lab-export opensprig-lab-alpine /bin/true >/dev/null
docker export opensprig-lab-export -o "$WORK/rootfs.tar"
docker rm opensprig-lab-export >/dev/null
tar -f "$WORK/rootfs.tar" --delete ".dockerenv" 2>/dev/null || true
# Docker manages /etc/hostname and /etc/hosts inside containers, so the exported copies are empty: put ours back.
tar -f "$WORK/rootfs.tar" --delete "etc/hostname" "etc/hosts" 2>/dev/null || true
mkdir -p "$WORK/fix/etc"
echo "opensprig-lab" > "$WORK/fix/etc/hostname"
printf '127.0.0.1\topensprig-lab localhost\n::1\t\tlocalhost\n' > "$WORK/fix/etc/hosts"
tar -f "$WORK/rootfs.tar" -r -C "$WORK/fix" --owner=0 --group=0 etc/hostname etc/hosts

echo "==> Fetching the v86 tools and BIOS ($V86_REF)"
git clone --quiet https://github.com/copy/v86.git "$WORK/v86"
git -C "$WORK/v86" checkout --quiet "$V86_REF"

echo "==> Converting to a 9p filesystem"
rm -rf "$OUT" && mkdir -p "$OUT/rootfs-flat"
python3 "$WORK/v86/tools/fs2json.py" --zstd --out "$OUT/rootfs.json" "$WORK/rootfs.tar"
python3 "$WORK/v86/tools/copy-to-sha256.py" --zstd "$WORK/rootfs.tar" "$OUT/rootfs-flat"
cp "$WORK/v86/bios/seabios.bin" "$WORK/v86/bios/vgabios.bin" "$OUT/"

echo "==> Done: $(du -sh "$OUT" | cut -f1), $(ls "$OUT/rootfs-flat" | wc -l) files in $OUT/"
