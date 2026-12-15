#!/usr/bin/env bash
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
NS3_DIR="${NS3_DIR:-$HOME/ns-3.49}"

[ -d "$NS3_DIR" ] || git clone https://gitlab.com/nsnam/ns-3-dev.git -b ns-3.49 "$NS3_DIR"

if [ -e "$NS3_DIR/contrib/xgpon" ]; then
    echo "$NS3_DIR/contrib/xgpon vec postoji." >&2
    exit 1
fi

cp -a "$REPO/src/xgpon" "$NS3_DIR/contrib/xgpon"

cd "$NS3_DIR"
./ns3 configure -d optimized --enable-examples
./ns3 build
