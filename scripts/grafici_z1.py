from pathlib import Path
import csv
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
folder = root / "results" / "z1"
figures = root / "figures" / "z1"


# Ucitavanje podataka iz CSV datoteke
def ucitaj(naziv):

    podaci = {}

    with (folder / f"propusnost_{naziv}.csv").open() as f:

        for red in csv.DictReader(f):

            uredjaj = red["Uredjaj"]
            vrijeme = float(red["Vrijeme_ms"]) / 1000
            propusnost = float(red["Propusnost_Mbps"])

            if uredjaj not in podaci:
                podaci[uredjaj] = ([], [])

            podaci[uredjaj][0].append(vrijeme)
            podaci[uredjaj][1].append(propusnost)

    return podaci


rr = ucitaj("roundrobin")
xg = ucitaj("xgiant")


# GRAFIKON 1: Ukupna downstream propusnost

plt.figure(figsize=(10, 6))

plt.plot(*rr["TOTAL"], marker="o", label="RoundRobin")
plt.plot(*xg["TOTAL"], marker="s", label="Xgiant")

plt.xlabel("Vrijeme [s]")
plt.ylabel("Propusnost [Mbps]")
plt.title("Poredjenje ukupne downstream propusnosti")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(figures / "ukupna_propustnost.png", dpi=300)
plt.close()


# GRAFIKONI 2 i 3: Propusnost pojedinacnih ONU uredjaja

def graf_onu(podaci, naziv):

    plt.figure(figsize=(10, 6))

    markeri = ["o", "s", "^", "x", "+"]

    for i in range(5):

        uredjaj = f"ONU_{i}"

        plt.plot(
            *podaci[uredjaj],
            marker=markeri[i],
            label=f"ONU {i}",
            fillstyle="none"
        )

    plt.xlabel("Vrijeme [s]")
    plt.ylabel("Propusnost [Mbps]")
    plt.title(f"Downstream propusnost ONU uredjaja - {naziv}")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        figures / f"onu_propustnost_{naziv.lower()}.png",
        dpi=300
    )

    plt.close()


graf_onu(rr, "RoundRobin")
graf_onu(xg, "Xgiant")

print("Svi grafikoni su uspjesno generisani.")
