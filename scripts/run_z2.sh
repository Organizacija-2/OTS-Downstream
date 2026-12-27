#!/usr/bin/env bash

set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
NS3_DIR="${NS3_DIR:-$HOME/ns-3.49}"
OUT="$REPO/results/z2"

mkdir -p "$OUT"

cd "$NS3_DIR"

./ns3 build

./ns3 run --no-build "xgpon-dba-udp-example --traffic-direction=downstream --upstreamDBA=RoundRobin --app-rate=100Mbps --z2-capacity=1" \
    2>&1 | tee "$OUT/z2_capacity.log"

grep -q "Provjera proracuna: PASS" "$OUT/z2_capacity.log"

echo "Z2: Provjera teorijskog kapaciteta uspjesna."
