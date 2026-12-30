# XG-PON downstream: kapacitet, kašnjenje i raspodjela opsega

Projekat iz predmeta Optički telekomunikacioni sistemi (Grupa 1), Elektrotehnički fakultet u Sarajevu, Odsjek za telekomunikacije.

Cilj je analiza performansi downstream linka XG-PON mreže (ITU-T G.987) u simulatoru ns-3.49, korištenjem modula [xgpon4ns3-v3](https://github.com/ajerikko/xgpon4ns3-v3) i primjera autora `xgpon-dba-udp-example.cc`.

## Status

| Zadatak | Opis | Status |
|---|---|---|
| Z1 | Prilagođavanje modula za ns-3.49 i provjera | Završen |
| Z2 | Teorijski downstream kapacitet | Završen |
| Z3 | Propusnost i gubitak u zavisnosti od opterećenja | Završen |
| Z4 | Kašnjenje i jitter | Planirano |
| Z5 | Raspodjela opsega između ONU-a | Planirano |
| Z6 | Utjecaj broja ONU-a | Planirano |
| Z7 | Utjecaj veličine paketa | Planirano |

Zahtjevi i kriteriji realizacije definisani su u [postavci projekta](docs/postavka.pdf).

## Simulacijski model

```text
serveri ── router ── OLT ══ XG-PON ══ ONU i ── korisnik i      (i = 1..5)
```

- Downstream: linijska brzina 9,95328 Gbit/s i trajanje okvira 125 µs.
- Point-to-point linkovi: kašnjenje 1 ms i kapacitet 49,5 Gbit/s u downstream scenariju (5 × referentna vrijednost 9,9 Gbit/s u primjeru), tako da je XG-PON usko grlo.
- Saobraćaj: UDP konstantne brzine (`OnOffApplication`), payload 1447 B (1475 B na IP sloju).
- Generisanje saobraćaja: od 0,005 s do 2 s (`APP_STOP = 2`); simulacija se zaustavlja pri 2,2 s.
- RoundRobin konfiguracija: jedan tok po ONU-u (T4). Ostale DBA konfiguracije: tri toka po ONU-u (T2, T3, T4).
- Parametar `--upstreamDBA` bira upstream DBA konfiguraciju i u primjeru određuje broj generisanih tokova; downstream raspoređivanje koristi RoundRobin planer.

## Struktura repozitorija

| Direktorij / datoteka | Sadržaj |
|---|---|
| [`src/xgpon/`](src/xgpon/) | Prilagođeni XG-PON modul i simulacijski primjer |
| [`patches/ns349.patch`](patches/ns349.patch) | Izmjene originalnog modula nastale u okviru Z1 |
| [`scripts/`](scripts/) | Instalacija, pokretanje simulacija, obrada i vizualizacija rezultata |
| [`results/z1/`](results/z1/) | Logovi kompajliranja i simulacija, CSV datoteke |
| [`results/z2/`](results/z2/) | Proračun i provjera teorijskog kapaciteta |
| [`results/z3/`](results/z3/) | Logovi svih scenarija opterećenja i zbirni CSV rezultati |
| [`figures/z1/`](figures/z1/) | Grafikoni referentnih simulacija |
| [`figures/z3/`](figures/z3/) | Grafikoni propusnosti i gubitka u zavisnosti od opterećenja |
| [`docs/`](docs/) | Postavka i projektna dokumentacija |

Aktuelni izvorni kod nalazi se u `src/xgpon/`; patch iz Z1 ne obuhvata naknadno proširenje primjera za Z2.

## Instalacija

Okruženje: Ubuntu Linux.

```bash
sudo apt update
sudo apt install git g++ python3 python3-matplotlib cmake ninja-build build-essential

git clone https://github.com/Organizacija-2/OTS-Downstream.git
cd OTS-Downstream
bash scripts/setup.sh
```

Skripta preuzima ns-3.49 u `~/ns-3.49` (ili u direktorij definisan varijablom `NS3_DIR`), kopira modul u `contrib/xgpon` i kompajlira simulator u optimiziranom režimu s omogućenim primjerima.

Osnova modula je [xgpon4ns3-v3](https://github.com/ajerikko/xgpon4ns3-v3), commit `e6ddfeafafe61e8f50586bbd53a59d88a00b9f2d`.

### Ažuriranje postojeće instalacije

Ako je modul već instaliran, `setup.sh` neće prepisati postojeći `contrib/xgpon`. Nakon preuzimanja najnovijih izmjena u lokalni repozitorij potrebno je ažurirati i kopiju modula unutar ns-3.49.

Iz korijena repozitorija, na grani `main` i bez lokalnih izmjena koje treba sačuvati:

```bash
git pull --ff-only origin main
export NS3_DIR="${NS3_DIR:-$HOME/ns-3.49}"

# Sačuvaj postojeći modul prije ažuriranja.
cp -a "$NS3_DIR/contrib/xgpon" "$HOME/xgpon-backup-$(date +%Y%m%d-%H%M%S)"
cp -a src/xgpon/. "$NS3_DIR/contrib/xgpon/"

# Kompajliraj ažurirani modul.
(cd "$NS3_DIR" && ./ns3 build)
```

Kopiranje prepisuje odgovarajuće datoteke prethodno instaliranog modula. Vlastite izmjene treba prethodno sačuvati. Ako se koristi nestandardni direktorij simulatora, istu vrijednost `NS3_DIR` treba koristiti i prilikom pokretanja skripti.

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
- percentili kašnjenja p95 i p99, procijenjeni iz histograma sa širinom klase 0,1 ms.

**Brojači XG-PON uređaja**, za OLT i svaki ONU preko `GetStatistics()`:

| Brojač | Značenje |
|---|---|
| `m_rxFromUpperLayerBytes` | Bajti uspješno prihvaćeni od višeg sloja u red (u ispisu `Offered bytes`) |
| `m_overallQueueDropBytes` | Bajti odbačeni u XG-PON redovima |
| `m_passToXgponBytes` | Bajti proslijeđeni u XG-PON |

Ukupna ponuđena količina na OLT-u dobija se sabiranjem prihvaćenih i odbačenih bajtova. Statistika `PacketSink` obuhvata samo primljene aplikacijske podatke.

**Proračun teorijskog kapaciteta (Z2)**: opcijom `--z2-capacity=1` očitavaju se parametri fizičkog sloja iz objekta `XgponPhy`, računa veličina XGTC okvira i korisni kapacitet na IP i aplikacijskom sloju. Izračunata veličina okvira poredi se s vrijednošću `GetXgtcDsFrameSize()`. Opcija samo dodaje ispis prije simulacije i ne mijenja postojeći scenarij.

## Pokretanje

Sve naredne skripte pokreću se iz korijena repozitorija. Prije pokretanja potrebno je instalirati ili ažurirati modul u ns-3.49. Skripte ponovo generišu rezultate u postojećim direktorijima `results/` i `figures/`.

### Z1 – Prilagođavanje i provjera

```bash
bash scripts/run_z1.sh
python3 scripts/obrada_z1.py
python3 scripts/grafici_z1.py
```

`run_z1.sh` pokreće RoundRobin i Xgiant scenarije po dva puta i pomoću `cmp` provjerava identičnost logova.

### Z2 – Teorijski downstream kapacitet

```bash
bash scripts/run_z2.sh
```

Skripta izvršava referentni RoundRobin scenarij sa `--z2-capacity=1`, sprema izlaz u [`results/z2/z2_capacity.log`](results/z2/z2_capacity.log) i provjerava ispis `Provjera proracuna: PASS`.

### Z3 – Propusnost i gubitak u zavisnosti od opterećenja

```bash
bash scripts/run_z3.sh
python3 scripts/obrada_z3.py
python3 scripts/grafici_z3.py
```

`run_z3.sh` pokreće sedam downstream simulacija s različitim brzinama po toku. `obrada_z3.py` iz logova izdvaja statistiku i generiše zbirni CSV, a `grafici_z3.py` generiše dva grafikona iz CSV datoteke.

### Parametri simulacije

| Parametar | Vrijednosti / značenje |
|---|---|
| `--traffic-direction` | `downstream`, `upstream` |
| `--upstreamDBA` | `RoundRobin`, `Giant`, `Ebu`, `Xgiant`, `XgiantDeficit`, `XgiantProp` |
| `--app-rate` | Brzina UDP payload-a svakog toka, npr. `500Mbps` |
| `--z2-capacity` | `0` (podrazumijevano) ili `1` (ispis i provjera teorijskog kapaciteta) |

Vrijednosti `nOnus`, `APP_STOP`, `PacketSize` (atribut aplikacije), `assuredBwValue`, `nonAssuredBwValue` i `bestEffortBwValue` mijenjaju se u datoteci [`src/xgpon/examples/xgpon-dba-udp-example.cc`](src/xgpon/examples/xgpon-dba-udp-example.cc). Nakon izmjena potrebno je ažurirati kopiju modula unutar ns-3.49 i izvršiti ponovni build.

## Rezultati Z1

Referentni scenariji: 5 ONU uređaja, downstream, 100 Mbps po toku, `APP_STOP = 2 s`.

| Parametar | RoundRobin | Xgiant |
|---|---:|---:|
| Broj tokova | 5 | 15 |
| Ukupno ponuđeno opterećenje (aplikacijski sloj) | 500 Mbps | 1500 Mbps |
| Poslani i primljeni paketi po toku | 17 233 | 17 233 |
| Propusnost po toku (IP, FlowMonitor) | 101,762 Mbps | 101,762 Mbps |
| Srednje kašnjenje po toku | oko 3,46 ms | oko 3,46–3,47 ms |
| p95 i p99 kašnjenja referentnog T4 toka | 3,6 ms | 3,6 ms |
| Gubitak | 0 % | 0 % |
| Ukupni primljeni IP bajti | 127 093 375 B | 381 280 125 B |
| Ukupno primljeno na aplikacijskom sloju | 124 680 755 B | 374 042 265 B |

Za aktivno generisanje saobraćaja u trajanju od 1,995 s očekuje se `floor(100 × 10⁶ × 1,995 / (1447 × 8)) = 17 233` paketa po toku. To odgovara količini od 25 418 675 B na IP sloju i 24 936 151 B na aplikacijskom sloju po toku. Sačuvani rezultati potvrđuju očekivane vrijednosti.

U Xgiant konfiguraciji ostvarena je trostruko veća ukupna količina prenesenih podataka jer svaki ONU ima tri toka (T2, T3, T4), a u RoundRobin konfiguraciji jedan (T4). Razlika ne predstavlja povećanje fizičkog downstream kapaciteta. Opterećenje je u oba slučaja znatno ispod raspoloživog kapaciteta, pa su propusnost i kašnjenje po toku praktično jednaki.

Ponovljenim izvršavanjem oba scenarija potvrđena je identičnost sačuvanih logova.

![Ukupna downstream propusnost](figures/z1/ukupna_propustnost.png)

Rezultati: [`results/z1/`](results/z1/). Grafikoni: [`figures/z1/`](figures/z1/).

## Rezultati Z2

Teorijski downstream kapacitet određen je na osnovu linijske brzine, trajanja okvira, fizičkog sinhronizacijskog bloka (PSBd), FEC zaštite i XGEM zaglavlja.

| Parametar | Vrijednost | Izvor u kodu |
|---|---:|---|
| Linijska brzina | 9,953280 Gbit/s | [`xgpon-phy.h`](src/xgpon/model/xgpon-phy.h) |
| Trajanje okvira | 125 µs | `xgpon-phy.h` |
| PSBd | 24 B | `xgpon-phy.h` |
| FEC kod | RS(248,216) | `xgpon-phy.h` |
| FEC efikasnost | 87,096774 % | 216 / 248 |
| XGEM zaglavlje | 8 B | [`xgpon-xgem-header.h`](src/xgpon/model/xgpon-xgem-header.h) |

Proračun:

- Bajti po fizičkom okviru: `9,95328 × 10⁹ × 125 × 10⁻⁶ / 8 = 155 520 B`.
- Bajti XGTC okvira nakon PSBd-a i FEC-a: `(155 520 − 24) × 216 / 248 = 135 432 B`.
- XGTC kapacitet: `135 432 × 8 / (125 × 10⁻⁶)`.
- IP kapacitet: `C_XGTC × 1475 / 1483`.
- Aplikacijski kapacitet: `C_XGTC × 1447 / 1483`.

| Nivo | Kapacitet [Gbit/s] |
|---|---:|
| Linijska brzina | 9,953280 |
| XGTC | 8,667648 |
| IP sloj | 8,620891 |
| Aplikacijski sloj (UDP payload) | 8,457240 |

Automatska provjera sa `--z2-capacity=1` potvrđuje da izračunata veličina XGTC okvira odgovara vrijednosti funkcije `CalculateXgtcDsFrameSize()` iz [`xgpon-phy.cc`](src/xgpon/model/xgpon-phy.cc): **135 432 B (PASS)**.

Proračun prema postavci ne obuhvata dodatno downstream XGTC zaglavlje, poravnanje XGEM payload-a na 4 B niti dodatni overhead pri fragmentaciji paketa. Kada se uračuna samo poravnanje (1475 B IP paketa zauzima 1476 B XGEM payload-a, odnosno 1484 B sa zaglavljem), procijenjena gornja granica IP propusnosti iznosi oko **8,6151 Gbit/s**.

Rezultat: [`z2_capacity.log`](results/z2/z2_capacity.log).

## Rezultati Z3

Scenarij: 5 ONU uređaja, downstream, RoundRobin konfiguracija, jedan T4 tok po ONU-u. Brzina svakog toka mijenja se od 200 do 2000 Mbps, uz `APP_STOP = 2 s` i UDP payload od 1447 B.

Ukupno teorijski ponuđeno IP opterećenje: `R_IP = 5 × R_app × 1475 / 1447`.

Propusnost je izračunata iz razlike kumulativnih primljenih bajtova u intervalima od 100 ms i usrednjena na intervalu od 200 do 2000 ms (bez početnog prijelaznog perioda i pražnjenja redova nakon prestanka generisanja saobraćaja).

Gubitak se računa na dva načina:

- FlowMonitor: `100 × (Σ Tx − Σ Rx) / Σ Tx`.
- OLT: `100 × m_overallQueueDropBytes / (m_rxFromUpperLayerBytes + m_overallQueueDropBytes)`.

| Brzina po toku [Mbps] | Ukupno ponuđeno IP [Mbps] | Ostvarena IP propusnost [Mbps] | Gubitak – FlowMonitor [%] | Gubitak – OLT [%] |
|---:|---:|---:|---:|---:|
| 200 | 1019,35 | 1019,36 | 0,00 | 0,00 |
| 500 | 2548,38 | 2548,41 | 0,00 | 0,00 |
| 1000 | 5096,75 | 5096,78 | 0,00 | 0,00 |
| 1500 | 7645,13 | 7645,46 | 0,00 | 0,00 |
| 1700 | 8664,48 | 8604,15 | 0,00 | 0,00 |
| 1800 | 9174,15 | 8604,14 | 4,05 | 4,05 |
| 2000 | 10193,50 | 8604,14 | 13,64 | 13,64 |

![Propusnost u zavisnosti od ukupnog ponuđenog IP opterećenja](figures/z3/z3_throughput.png)

![Gubitak u zavisnosti od ukupnog ponuđenog IP opterećenja](figures/z3/z3_gubitak.png)

### Analiza rezultata

- Propusnost linearno prati ponuđeno opterećenje do 1500 Mbps po toku. Zasićenje je između 1500 i 1700 Mbps po toku (približno 1,69 Gbit/s po toku), pri ukupnoj ostvarenoj IP propusnosti od oko **8,604 Gbit/s**.
- Pri 1700 Mbps po toku link je zasićen, ali nema gubitka: višak saobraćaja privremeno se akumulira u redu i isporučuje nakon prestanka generisanja. Pri većim opterećenjima red se puni i pojavljuje se odbacivanje paketa. Rezultat zavisi i od trajanja generisanja saobraćaja.
- Gubici iz FlowMonitor-a i OLT brojača potpuno se podudaraju za svih sedam scenarija. Statistika pokazuje da su evidentirani gubici koncentrisani u redu OLT-a.
- Pri preopterećenju gubitak nije ravnomjerno raspoređen između ONU uređaja. Pri 2000 Mbps po toku četiri toka nemaju gubitaka, dok jedan tok gubi oko 68,22 % paketa. Detaljna analiza kašnjenja i raspodjele opsega predmet je Z4 i Z5.

### Poređenje kapaciteta Z2 i Z3

| Vrijednost | IP kapacitet [Mbps] | Odstupanje simulacije |
|---|---:|---:|
| Teorijski kapacitet (Z2) | 8620,89 | −0,19 % |
| Teorijski kapacitet uz poravnanje na 4 B | 8615,08 | −0,13 % |
| Simulirana propusnost u zasićenju (Z3) | 8604,14 | — |

Ostvarena propusnost u zasićenju dobro se slaže sa teorijskom procjenom iz Z2. Preostalo odstupanje je u skladu s dodatnim režijskim podacima XGTC/XGEM okvira koji nisu uključeni u pojednostavljeni proračun. Simulirana IP propusnost u zasićenju odgovara približno 8,441 Gbit/s aplikacijske propusnosti.

Rezultati: [`results/z3/`](results/z3/), [`z3_rezultati.csv`](results/z3/z3_rezultati.csv).

## Ograničenja modela

Simulacija ne obuhvata detaljno modeliranje optičkog sloja, greške prenosa niti različite udaljenosti ONU uređaja. Saobraćaj je konstantne brzine i jednak za sve korisnike unutar istog scenarija. U Z3 svaki scenarij izvršen je jednom; trajanje generisanja od približno 2 s može utjecati na pojavu gubitaka pri blagom preopterećenju.

## Literatura

- J. A. Arokkiam i dr., *Design, implementation, and evaluation of an XG-PON module for the ns-3 network simulator*, SIMULATION 93(5), str. 409–426, 2017. DOI: [10.1177/0037549716682093](https://doi.org/10.1177/0037549716682093).
- ITU-T Recommendation [G.987.3](https://www.itu.int/rec/T-REC-G.987.3/en), *10-Gigabit-capable passive optical networks (XG-PON): Transmission convergence (TC) layer specification*, 10/2010.
- [Izvorni XG-PON modul](https://github.com/ajerikko/xgpon4ns3-v3) i [ns-3](https://www.nsnam.org/).
