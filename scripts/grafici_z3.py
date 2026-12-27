from pathlib import Path
import csv
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
csv_path = root / "results" / "z3" / "z3_rezultati.csv"
figures = root / "figures" / "z3"
figures.mkdir(parents=True, exist_ok=True)

offered_ip = []
throughput = []
loss_fm = []
loss_olt = []

with csv_path.open() as f:
    for row in csv.DictReader(f):
        offered_ip.append(float(row["Ponudjeno_IP_teor_Mbps"]))
        throughput.append(float(row["Throughput_Mbps"]))
        loss_fm.append(float(row["Gubitak_FM_proc"]))
        loss_olt.append(float(row["Gubitak_OLT_proc"]))

# Teorijski downstream IP kapacitet (iz Z2: 8667.648 * 1475 / 1483 Mbps)
THEORETICAL_IP_CAP_MBPS = 8667.648 * (1475.0 / 1483.0)

# GRAFIKON 1: Ukupni throughput u funkciji ponudjenog opterecenja
plt.figure(figsize=(10, 6))
plt.plot(offered_ip, throughput, marker="o", linewidth=2, label="Simulirani throughput (IP sloj)")
plt.axhline(
    THEORETICAL_IP_CAP_MBPS,
    color="red",
    linestyle="--",
    linewidth=1.5,
    label=f"Teorijski kapacitet Z2 ({THEORETICAL_IP_CAP_MBPS:.1f} Mbps)",
)
plt.plot(
    offered_ip,
    offered_ip,
    color="gray",
    linestyle=":",
    linewidth=1.2,
    label="Idealna linija (y = x)",
)

plt.xlabel("Ukupno ponudjeno opterecenje na IP sloju [Mbps]")
plt.ylabel("Ostvareni ukupni throughput [Mbps]")
plt.title("Downstream throughput u zavisnosti od ukupnog ponudjenog opterecenja")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(figures / "z3_throughput.png", dpi=300)
plt.close()

# GRAFIKON 2: Gubitak paketa u funkciji ponudjenog opterecenja (FlowMonitor vs OLT brojac)
plt.figure(figsize=(10, 6))
plt.plot(offered_ip, loss_fm, marker="o", linewidth=2.5, label="FlowMonitor: (Tx - Rx) / Tx")
plt.plot(
    offered_ip,
    loss_olt,
    marker="x",
    markersize=9,
    linestyle="--",
    linewidth=2,
    label="OLT brojac: m_overallQueueDropBytes / Ponudjeno",
)

plt.xlabel("Ukupno ponudjeno opterecenje na IP sloju [Mbps]")
plt.ylabel("Gubitak [%]")
plt.title("Gubitak saobracaja u zavisnosti od ukupnog ponudjenog opterecenja")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(figures / "z3_gubitak.png", dpi=300)
plt.close()

print("Grafikoni su generisani u:", figures)
