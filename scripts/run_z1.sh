#!/usr/bin/env bash
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
NS3_DIR="${NS3_DIR:-$HOME/ns-3.49}"
OUT="$REPO/results/z1"

mkdir -p "$OUT"
cd "$NS3_DIR"
./ns3 build

for dba in RoundRobin Xgiant; do
    name="z1_${dba,,}"
    for run in final verified; do
        ./ns3 run --no-build "xgpon-dba-udp-example --traffic-direction=downstream --upstreamDBA=$dba --app-rate=100Mbps" > "$OUT/${name}_${run}.log" 2>&1
    done
    cmp "$OUT/${name}_final.log" "$OUT/${name}_verified.log"
    echo "$dba: rezultati identicni"
done
