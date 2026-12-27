#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NS3_DIR="${NS3_DIR:-$HOME/ns-3.49}"
OUT_DIR="$ROOT_DIR/results/z3"

mkdir -p "$OUT_DIR"

RATES=(200 500 1000 1500 1700 1800 2000)

cd "$NS3_DIR"

for rate in "${RATES[@]}"; do
    echo "Pokrecem Z3: --app-rate=${rate}Mbps ..."
    ./ns3 run "xgpon-dba-udp-example --traffic-direction=downstream --upstreamDBA=RoundRobin --app-rate=${rate}Mbps" \
        > "$OUT_DIR/z3_${rate}mbps.log" 2>&1
    echo "Sacuvano: $OUT_DIR/z3_${rate}mbps.log"
done

echo "Sve Z3 simulacije su zavrsene."