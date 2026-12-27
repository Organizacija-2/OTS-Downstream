from pathlib import Path
import csv
import re

root = Path(__file__).resolve().parents[1]
folder = root / "results" / "z3"

RATES = [200, 500, 1000, 1500, 1700, 1800, 2000]
TRAFFIC_DURATION_S = 1.995  # sourceApp: 0.005s -> 2.000s

def parse_log(path: Path, app_rate: int) -> dict:
    text = path.read_text()

    # 1) 100 ms kumulativni ispisi (total-downstream-allOnus)
    all_onus = {}
    for line in text.splitlines():
        parts = line.strip().split(",")
        if len(parts) == 4 and parts[2] == "total-downstream-allOnus":
            t_ms = float(parts[0])
            all_onus[t_ms] = int(parts[3])

    # Stacionarni throughput iz 100ms intervala [300 ms .. 2000 ms]
    times = sorted(t for t in all_onus if 200.0 <= t <= 2000.0)
    interval_rates = []
    for i in range(1, len(times)):
        t_prev, t_curr = times[i - 1], times[i]
        dt = (t_curr - t_prev) / 1000.0
        db = all_onus[t_curr] - all_onus[t_prev]
        interval_rates.append(8.0 * db / (dt * 1e6))
    throughput_steady = sum(interval_rates) / len(interval_rates)

    # 2) FlowMonitor statistika
    fm_section = text.split("========== FLOWMONITOR STATISTIKA ==========")[1]
    fm_section = fm_section.split("========== XG-PON DEVICE STATISTIKA ==========")[0]

    tx_list = [int(x) for x in re.findall(r"Tx packets:\s+(\d+)", fm_section)]
    rx_list = [int(x) for x in re.findall(r"Rx packets:\s+(\d+)", fm_section)]

    tx_total = sum(tx_list)
    rx_total = sum(rx_list)
    loss_fm = 100.0 * (tx_total - rx_total) / tx_total if tx_total > 0 else 0.0

    # 3) OLT statistika
    olt_match = re.search(
        r"OLT statistika:\s*"
        r"Offered bytes:\s+(\d+)\s*"
        r"Queue dropped bytes:\s+(\d+)\s*"
        r"Passed to XGPON bytes:\s+(\d+)",
        text,
    )
    olt_offered = int(olt_match.group(1))
    olt_dropped = int(olt_match.group(2))
    olt_passed = int(olt_match.group(3))

    total_offered_bytes = olt_offered + olt_dropped
    loss_olt = 100.0 * olt_dropped / total_offered_bytes if total_offered_bytes > 0 else 0.0

    offered_app_mbps = 5 * app_rate
    offered_ip_teor_mbps = offered_app_mbps * (1475.0 / 1447.0)
    offered_ip_meas_mbps = total_offered_bytes * 8.0 / TRAFFIC_DURATION_S / 1e6

    return {
        "App_rate_Mbps": app_rate,
        "Ponudjeno_app_Mbps": round(offered_app_mbps, 3),
        "Ponudjeno_IP_teor_Mbps": round(offered_ip_teor_mbps, 3),
        "Ponudjeno_IP_mjereno_Mbps": round(offered_ip_meas_mbps, 3),
        "Throughput_Mbps": round(throughput_steady, 3),
        "Tx_paketi": tx_total,
        "Rx_paketi": rx_total,
        "Izgubljeni_paketi_FM": tx_total - rx_total,
        "Gubitak_FM_proc": round(loss_fm, 6),
        "OLT_offered_B": olt_offered,
        "OLT_dropped_B": olt_dropped,
        "OLT_passed_B": olt_passed,
        "Gubitak_OLT_proc": round(loss_olt, 6),
    }

rows = [parse_log(folder / f"z3_{r}mbps.log", r) for r in RATES]

out_csv = folder / "z3_rezultati.csv"
with out_csv.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"Sacuvano: {out_csv}\n")
print(f"{'App/tok':>8} {'Ponudj.IP':>10} {'Throughput':>11} {'Gubitak FM':>11} {'Gubitak OLT':>12} {'Dropped [B]':>13}")
for r in rows:
    print(
        f"{r['App_rate_Mbps']:>8} "
        f"{r['Ponudjeno_IP_teor_Mbps']:>10.2f} "
        f"{r['Throughput_Mbps']:>11.2f} "
        f"{r['Gubitak_FM_proc']:>10.4f}% "
        f"{r['Gubitak_OLT_proc']:>11.4f}% "
        f"{r['OLT_dropped_B']:>13}"
    )
