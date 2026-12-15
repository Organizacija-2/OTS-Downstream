from pathlib import Path
import csv

folder = Path(__file__).resolve().parents[1] / "results" / "z1"

# Obrada rezultata jedne simulacije
def obradi(naziv):

    ulaz = folder / f"z1_{naziv}_final.log"
    izlaz = folder / f"propusnost_{naziv}.csv"

    prethodni_bajti = {}
    prethodno_vrijeme = {}

    with ulaz.open() as f, izlaz.open("w", newline="") as out:

        writer = csv.writer(out)

        writer.writerow([
            "Vrijeme_ms",
            "Uredjaj",
            "Kumulativni_bajti",
            "Propusnost_Mbps"
        ])

        for linija in f:

            dijelovi = linija.strip().split(",")

            # Ukupna propusnost svih ONU uredjaja
            if len(dijelovi) == 4 and dijelovi[2] == "total-downstream-allOnus":

                vrijeme = float(dijelovi[0])
                uredjaj = "TOTAL"
                bajti = int(dijelovi[3])

            # Propusnost pojedinacnog ONU uredjaja
            elif len(dijelovi) == 7 and dijelovi[4] == "total-downstream-thisOnu":

                vrijeme = float(dijelovi[0])
                uredjaj = "ONU_" + dijelovi[3]
                bajti = int(dijelovi[5])

            else:
                continue

            stari_bajti = prethodni_bajti.get(uredjaj, 0)
            staro_vrijeme = prethodno_vrijeme.get(uredjaj, 0)

            dt = (vrijeme - staro_vrijeme) / 1000

            if dt > 0:

                propusnost = 8 * (bajti - stari_bajti) / (dt * 1e6)

                writer.writerow([
                    vrijeme,
                    uredjaj,
                    bajti,
                    round(propusnost, 6)
                ])

            prethodni_bajti[uredjaj] = bajti
            prethodno_vrijeme[uredjaj] = vrijeme

    print("Generisana datoteka:", izlaz)


obradi("roundrobin")
obradi("xgiant")
