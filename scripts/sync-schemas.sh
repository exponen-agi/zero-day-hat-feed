#!/usr/bin/env bash
# Sync JSON Schemas from the main repo (exponen-agi/zero-day-hat, schemas/) into ./schemas.
# Schemas are never edited in this repo.
#
# Usage:
#   scripts/sync-schemas.sh --from PATH   copy from a local checkout of the main repo
#   scripts/sync-schemas.sh --tag TAG     download from a pinned tag of the main repo
set -euo pipefail

REPO="exponen-agi/zero-day-hat"
DEST="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/schemas"

usage() {
  sed -n '2,8p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
  exit 2
}

[ $# -eq 2 ] || usage

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

case "$1" in
  --from)
    src="$2/schemas"
    [ -d "$src" ] || { echo "error: $src is not a directory" >&2; exit 1; }
    origin="local checkout $2"
    ;;
  --tag)
    curl -fsSL "https://codeload.github.com/$REPO/tar.gz/refs/tags/$2" -o "$work/src.tar.gz"
    tar -xzf "$work/src.tar.gz" -C "$work"
    src="$(find "$work" -mindepth 2 -maxdepth 2 -type d -name schemas | head -n 1)"
    [ -n "$src" ] && [ -d "$src" ] || { echo "error: no schemas/ in tag $2" >&2; exit 1; }
    origin="$REPO tag $2"
    ;;
  *) usage ;;
esac

# Replace synced files but keep this repo's own schemas/README.md.
find "$DEST" -mindepth 1 ! -name README.md -delete
(cd "$src" && find . -type f ! -name README.md -print0 | while IFS= read -r -d '' f; do
  mkdir -p "$DEST/$(dirname "$f")"
  cp "$f" "$DEST/$f"
done)
echo "Synced schemas from $origin into $DEST"
