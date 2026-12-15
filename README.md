# XG-PON downstream: kapacitet, kašnjenje i raspodjela opsega

Projekat iz predmeta Optički telekomunikacioni sistemi (Grupa 1), Elektrotehnički fakultet u Sarajevu, Odsjek za telekomunikacije.

Cilj je analiza performansi downstream linka XG-PON mreže (ITU-T G.987) u simulatoru ns-3.49, korištenjem modula [xgpon4ns3-v3](https://github.com/ajerikko/xgpon4ns3-v3) i primjera autora `xgpon-dba-udp-example.cc`.

## Status

| Zadatak | Opis | Status |
|---|---|---|
| Z1 | Prilagođavanje modula za ns-3.49 i provjera | Završen |
| Z2 | Teorijski downstream kapacitet | Planirano |
| Z3 | Propusnost i gubitak u zavisnosti od opterećenja | Planirano |
| Z4 | Kašnjenje i jitter | Planirano |
| Z5 | Raspodjela opsega između ONU-a | Planirano |
| Z6 | Utjecaj broja ONU-a | Planirano |
| Z7 | Utjecaj veličine paketa | Planirano |

## Simulacijski model

```
serveri ── router ── OLT ══ XG-PON ══ ONU i ── korisnik i      (i = 1..5)
```

- Downstream: 9,953 Gbit/s, okvir svakih 125 µs.
- Point-to-point linkovi: kašnjenje 1 ms, kapacitet 5× veći od XG-PON-a, pa je XG-PON jedino usko grlo.
- Saobraćaj: UDP konstantne brzine (`OnOffApplication`), payload 1447 B (1475 B na IP sloju).
- RoundRobin: jedan tok po ONU-u (T4). Ostali DBA algoritmi: tri toka po ONU-u (T2, T3, T4).

## Struktura repozitorija

| Direktorij | Sadržaj |
|---|---|
| `src/xgpon/` | Prilagođeni XG-PON modul i primjer |
| `patches/ns349.patch` | Sve izmjene u odnosu na originalni modul |
| `scripts/` | Instalacija, pokretanje i obrada rezultata |
| `results/z1/` | Logovi i CSV datoteke |
| `figures/z1/` | Grafikoni |
| `docs/` | Postavka i dokumentacija |

## Instalacija

Okruženje: Ubuntu Linux.

```bash
sudo apt update
sudo apt install git g++ python3 python3-matplotlib cmake ninja-build build-essential

git clone https://github.com/Organizacija-2/OTS-Downstream.git
cd OTS-Downstream
bash scripts/setup.sh
```

Skripta preuzima ns-3.49 u `~/ns-3.49` (ili u `NS3_DIR`), kopira modul u `contrib/xgpon` i kompajlira simulator.

Osnova modula je [xgpon4ns3-v3](https://github.com/ajerikko/xgpon4ns3-v3), commit `e6ddfeafafe61e8f50586bbd53a59d88a00b9f2d`.

## Prilagođavanje za ns-3.49

| Datoteke | Izmjena | Razlog |
|---|---|---|
| `contrib/xgpon/CMakeLists.txt` | Nova datoteka, generisana iz `wscript` | ns-3.49 koristi CMake umjesto Waf-a |
| `contrib/xgpon/examples/CMakeLists.txt` | Nova datoteka | Izgradnja primjera u CMake sistemu |
| `model/*.h`, `model/*.cc` | Uklonjene redefinicije `GetInstanceTypeId()` | Metoda je u osnovnoj klasi `Object` označena kao `final` |
| Izvorne datoteke modula | Poređenja `Ptr<T>` sa `0` zamijenjena sa `nullptr` | Operatori `==` i `!=` sa cijelim brojem više ne postoje |
| `model/xgpon-queue.cc` | `MakeEnumAccessor<XgponQueue::XgponQueueMode>(...)` | Potrebno je eksplicitno navesti enumeracijski tip |
| `examples/xgpon-dba-udp-example.cc` | `addr.SetTos(p)` zamijenjeno sa `onOff.SetAttribute("Tos", UintegerValue(p))` | `InetSocketAddress` više nema `SetTos()` |

## Funkcionalne ispravke

Odvojene su od API prilagodbi jer mijenjaju ponašanje originalnog koda.

| Datoteka | Izmjena |
|---|---|
| `examples/xgpon-dba-udp-example.cc` | Downstream odredište je adresa korisnika, `GetAddress(1)` umjesto `GetAddress(0)` |
| `helper/xgpon-id-allocator-speed.cc` | Downstream XGEM port se određuje iz odredišne IP adrese |

U primjeru je `APP_STOP` postavljen na 2 s, a dodan je i ispis `PacketSink` statistike.

## Proširenja primjera

**FlowMonitor** (biblioteka `${libflow-monitor}`), za UDP tokove na portovima 9002–9004:

- propusnost, broj poslanih i primljenih paketa, gubitak;
- srednje kašnjenje i jitter;
- p95 i p99 kašnjenja, procijenjeni iz histograma sa širinom klase 0,1 ms.

**Brojači XG-PON uređaja**, za OLT i svaki ONU preko `GetStatistics()`:

| Brojač | Značenje |
|---|---|
| `m_rxFromUpperLayerBytes` | Bajti primljeni od IP sloja |
| `m_overallQueueDropBytes` | Bajti odbačeni pri slanju |
| `m_passToXgponBytes` | Bajti proslijeđeni u XG-PON |

## Pokretanje

```bash
bash scripts/run_z1.sh
python3 scripts/obrada_z1.py
python3 scripts/grafici_z1.py
```

`run_z1.sh` pokreće svaki scenarij dva puta i provjerava da su izlazi identični.

| Parametar | Vrijednosti |
|---|---|
| `--traffic-direction` | `downstream`, `upstream` |
| `--upstreamDBA` | `RoundRobin`, `Giant`, `Ebu`, `Xgiant`, `XgiantDeficit`, `XgiantProp` |
| `--app-rate` | Brzina svakog toka, npr. `500Mbps` |

Konstante `nOnus`, `APP_STOP`, `PacketSize`, `assuredBwValue`, `nonAssuredBwValue` i `bestEffortBwValue` mijenjaju se u `.cc` datoteci, nakon čega je potreban ponovni build.

## Rezultati Z1

5 ONU, downstream, 100 Mbps po toku, 2 s saobraćaja.

| | RoundRobin | Xgiant |
|---|---|---|
| Broj tokova | 5 | 15 |
| Propusnost po toku (IP) | 101,762 Mbps | 101,762 Mbps |
| Srednje kašnjenje | oko 3,46 ms | oko 3,47 ms |
| Gubitak | 0 % | 0 % |
| Primljeno na aplikacijskom sloju | 124 680 755 B | 374 042 265 B |

Xgiant prenosi tri puta više podataka jer svaki ONU ima tri toka (T2, T3, T4), a RoundRobin jedan (T4). Opterećenje je u oba slučaja daleko ispod kapaciteta, pa su propusnost i kašnjenje po toku praktično jednaki.

![Ukupna propusnost](figures/z1/ukupna_propustnost.png)

## Literatura

J. A. Arokkiam i dr., *Design, implementation, and evaluation of an XG-PON module for the ns-3 network simulator*, SIMULATION 93(5), 2017.
