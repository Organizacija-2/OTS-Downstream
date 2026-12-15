# OTS-Downstream
# XG-PON downstream: kapacitet, kašnjenje i raspodjela opsega

Projekat iz predmeta Optički telekomunikacioni sistemi (Grupa 1), Elektrotehnički fakultet u Sarajevu, Odsjek za telekomunikacije.

Cilj je analiza performansi downstream linka XG-PON mreže (ITU-T G.987) u simulatoru ns-3.49, korištenjem modula [xgpon4ns3-v3](https://github.com/ajerikko/xgpon4ns3-v3) i primjera autora `xgpon-dba-udp-example.cc`.

## Status

| Zadatak | Opis | Status |
|---|---|---|
| Z1 | Prilagođavanje modula za ns-3.49 i provjera | U toku |
| Z2 | Teorijski downstream kapacitet | Planirano |
| Z3 | Propusnost i gubitak u zavisnosti od opterećenja | Planirano |
| Z4 | Kašnjenje i jitter | Planirano |
| Z5 | Raspodjela opsega između ONU-a | Planirano |
| Z6 | Utjecaj broja ONU-a | Planirano |
| Z7 | Utjecaj veličine paketa | Planirano |

U okviru Z1 modul i primjer su kompajlirani za ns-3.49, a dodani su FlowMonitor i ispis brojača OLT i ONU uređaja. U toku je analiza odbačenih bajta koje brojači prijavljuju na ONU uređajima.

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
| `src/` | C++ kod simulacijskih scenarija |
| `patches/` | Izmjene originalnog XG-PON modula |
| `scripts/` | Skripte za pokretanje i obradu rezultata |
| `results/` | Izlazi simulacija i parametri scenarija |
| `figures/` | Grafikoni i dijagrami |
| `docs/` | Dokumentacija i izvještaj |

## Instalacija

Okruženje: Ubuntu Linux.

```bash
sudo apt update
sudo apt install git g++ python3 cmake ninja-build build-essential

git clone https://gitlab.com/nsnam/ns-3-dev.git -b ns-3.49 ns-3.49
cd ns-3.49
git clone https://github.com/ajerikko/xgpon4ns3-v3.git contrib/xgpon
```

Originalni modul pisan je za ns-3.35 i ne kompajlira se na ns-3.49 bez izmjena opisanih u nastavku.

## Prilagođavanje za ns-3.49

| Datoteke | Izmjena | Razlog |
|---|---|---|
| `contrib/xgpon/CMakeLists.txt` | Nova datoteka, generisana iz `wscript` | ns-3.49 koristi CMake umjesto Waf-a |
| `contrib/xgpon/examples/CMakeLists.txt` | Nova datoteka | Izgradnja primjera u CMake sistemu |
| `model/*.h`, `model/*.cc` | Uklonjene redefinicije `GetInstanceTypeId()` | Metoda je u osnovnoj klasi `Object` označena kao `final` |
| Izvorne datoteke modula | Poređenja `Ptr<T>` sa `0` zamijenjena sa `nullptr` | Operatori `==` i `!=` sa cijelim brojem više ne postoje |
| `model/xgpon-queue.cc` | `MakeEnumAccessor<XgponQueue::XgponQueueMode>(...)` | Potrebno je eksplicitno navesti enumeracijski tip |
| `examples/xgpon-dba-udp-example.cc` | `addr.SetTos(p)` zamijenjeno sa `onOff.SetAttribute("Tos", UintegerValue(p))` | `InetSocketAddress` više nema `SetTos()` |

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

Iz direktorija `ns-3.49`, nakon prilagođavanja:

```bash
./ns3 configure -d optimized --enable-examples
./ns3 build
./ns3 run "xgpon-dba-udp-example --PrintHelp"
./ns3 run "xgpon-dba-udp-example --traffic-direction=downstream --upstreamDBA=RoundRobin --app-rate=100Mbps" > z1_roundrobin.log 2>&1
./ns3 run "xgpon-dba-udp-example --traffic-direction=downstream --upstreamDBA=Xgiant --app-rate=100Mbps" > z1_xgiant.log 2>&1
```

| Parametar | Vrijednosti |
|---|---|
| `--traffic-direction` | `downstream`, `upstream` |
| `--upstreamDBA` | `RoundRobin`, `Giant`, `Ebu`, `Xgiant`, `XgiantDeficit`, `XgiantProp` |
| `--app-rate` | Brzina svakog toka, npr. `500Mbps` |

Konstante `nOnus`, `APP_STOP`, `PacketSize`, `assuredBwValue`, `nonAssuredBwValue` i `bestEffortBwValue` mijenjaju se u `.cc` datoteci, nakon čega je potreban ponovni build.

## Literatura

J. A. Arokkiam i dr., *Design, implementation, and evaluation of an XG-PON module for the ns-3 network simulator*, SIMULATION 93(5), 2017.
