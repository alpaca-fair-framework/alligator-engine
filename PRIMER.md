# Primer — alligator-engine

Arbeitsplan für die Portierung des Java-Werkzeugs `alligator` (Allen
Transformer) nach Python, als Teil des Alpaka-Frameworks aus Alligator und
Academic Meta Tool.

**Ort.** <https://github.com/alpaca-fair-framework/alligator-engine/blob/main/PRIMER.md>

**So wird es benutzt.** Es wird in jedem Chat vollständig hochgeladen (oder aus
dem öffentlichen Repo gelesen, siehe A5). Danach
genügt ein Satz: „Wir machen S2." Teil A gilt immer, Teil B ist die Übersicht,
Teil C beschreibt den einzelnen Schritt. Die Statusspalte in Teil B und die
Beschlusslage in A4 werden nach jedem Chat nachgeführt, damit spätere Chats den
aktuellen Stand sehen.

---

# Teil A — Immer gültig

## A1. Ausgangslage

**Vier Vorläufer-Repositorien, ein Werkzeug.**

| Repo | Sprache | Was daraus übernommen wird |
|---|---|---|
| `leiza-rse/alligator` | Java, MIT | der Algorithmus, der AGT-Parser, alle sechs Ausgabeformate, der AMT-Ontologieblock, `ontology/alligator.ttl` (Triceratops Edition) |
| `leiza-rse/alligator-app` | JS, MIT | die vis.js-Ansichten Timeline, Graph und Matrix — werden zur statischen GitHub-Pages-Seite |
| `alpaca-fair-framework/alligator-ca` (bis 2026-12-07 `leiza-rse` und `RGZM`) | R, Python, JavaScript | die Korrespondenzanalyse, die das AGT-File erzeugt; seit 2026-12-07 **Ableger für Schritt 1** (R-Paket, Python, JavaScript, gemeinsame Gold-Dateien, `v0.1.0`); die R-Skripte laufen als ADP auf <https://www4.leiza.de/adp/> |
| `leiza-rse/alligator-format` | — | die Formatbeschreibung, gespiegelt in `alligator-ca/data/_format/agt.md` |

**Das laufende Java-Werkzeug** steht unter <https://tools.leiza.de/alligator/>.
Es ist die Referenz, gegen die portiert wird, und die Quelle der Golden Files.
Sein Quelltext liegt seit dem 2026-08-28 unter `reference/alligator-java/` im
Repo; nachzuschlagen ist also nichts mehr hochzuladen.

**Der Ort.** alligator-engine liegt unter `alpaca-fair-framework`, also in derselben
Organisation wie `amt-engine`, `amt-runner` und die Landing Page
`alpaca-fair-framework.github.io` (umgezogen von `n4o-rse`, GitHub leitet die
alte Adresse um). Die Vorläufer `alligator`, `alligator-app` und `alligator-ca`
bleiben unter `leiza-rse`.

**Die AMT-Seite ist bereits Python.** Das ist die wichtigste Änderung der
Ausgangslage gegenüber der Zeit, in der der Java-Alligator entstand:

| Repo | Rolle |
|---|---|
| [`alpaca-fair-framework/amt-engine`](https://github.com/alpaca-fair-framework/amt-engine) | reiner Python-Reasoner für die AMT-Ontologie: SHACL-Vorvalidierung, n-äre RoleChain-Inferenz, sechs Fuzzy-Operatoren, Rollensubsumption, Export nach TTL/Cypher/CSV/HTML, Markdown-Report |
| [`alpaca-fair-framework/amt-runner`](https://github.com/alpaca-fair-framework/amt-runner) | schmales Wrapper-Skript `run_amt.py`, das die Engine holt und die Pipeline auf einer TTL-Datei laufen lässt |
| [`leiza-scit/CAA2026-amt`](https://github.com/leiza-scit/CAA2026-amt) | die JS-Visualisierung, die dasselbe TTL-Format liest |
| [`archaeolink/lado`](https://github.com/archaeolink/lado) | LADO, der gemeinsame Vokabularkern von Alpaka: `Location`, `DiscoverySite`, `Event` und die Terra-Sigillata-Begriffe. Alligator und TiGeR sind zwei Module darüber, siehe A9 |
| [`leiza-rse/tiger`](https://github.com/leiza-rse/tiger) | TiGeR, *Time Geospatial RDF*: der **räumliche** Zweig derselben CA. Nimmt CA-Koordinaten, normiert den x-Wert zu einem Farbwert und schreibt Fundorte als GeoSPARQL-Punkte — plus `time:intervalBefore` zwischen ihnen. Teilt sich mit uns den LADO-Namensraum, siehe A9 |

**Pins.** `amt-engine` hat keine Tags, gepinnt wird auf Commits. Der Pin steht
in `pyproject.toml` unter `[project.optional-dependencies] amt`.

| Stand | Commit | Version | eingeführt in |
|---|---|---|---|
| erster Pin | `968e80e` | 0.2.0 | S6 |
| aktuell | `a50822c` | 0.3.0 | S6c |

`amt-runner` steht bei `bab9ea8`. Wir benutzen es nicht — `alligator-engine` ruft
`python -m amt.runner` aus der Engine auf, nicht das gleichnamige Standalone-Skript
(die Begründung steht in S6).

Damit ist Alpaka zum ersten Mal durchgängig in einer Sprache erreichbar:
`Zähltabelle → CA → AGT → alligator-engine → AMT-TTL → amt-engine → Viewer`.

**Was der Java-Code tatsächlich ist.** 3 886 Zeilen in 19 Klassen, davon:

| Bereich | Zeilen | Charakter |
|---|---|---|
| `Alligator.java` | 322 | Kern: Parsing, Distanzen, Nachbarschaft, Allen-Zeichen |
| `AllenInttervalAlgebra.java` | 343 | 13 Relationen plus Freksas Semi-Intervalle (letztere nie aufgerufen) |
| `Timeline`, `Graph`, `MatrixAllen`, `MatrixDist`, `Cypher`, `RDFEvents` | 420 | Ausgabeschreiber, trivial |
| `AMTEvents.java` | 1 992 | **davon rund 980 Zeilen hartkodiertes Turtle** |
| REST, Tomcat, GZIP, CORS, POM, Logging | ~800 | entfällt vollständig |

Echte Logik sind rund 700 Zeilen.

**Der AMT-Block ist Daten, kein Code.** Gemessen an
`v1/alligator_re_results_amt.ttl`: 31 `amt:Role`, 28 `amt:InverseAxiom`, 126
`amt:RoleChainAxiom`, 31 `amt:SelfDisjointAxiom`, 6 `amt:DisjointAxiom` — die
Kompositionstafel der Allen-Algebra, für jede Eingabe identisch. Sie wird eine
statische `.ttl`-Datei.

**Testdaten.** `romanempire.agt`: 12 Ereignisse, elf davon fixiert, eines
(`DomitianConsulate2`) beidseitig floating, Gewichte `1.0|1.0|1.0`.
`alligator-ca/data/ca_3Dcoordinates_4_2.agt`: acht Ereignisse, Gewichte
`0.365|0.149|0.145`, darunter `NoordzeeKust` mit fixiertem Anfang und
floating Ende. Dazu die sechs Referenzausgaben in `v1/`.

## A2. Zielbild

**alligator-engine ist ein Dateiwerkzeug, kein Dienst.** Der Java-Alligator ist eine
Web-Anwendung: Eingabe per POST, Ausgabe im Antwortkörper, nichts bleibt liegen.
alligator-engine liest ein AGT-File und schreibt Dateien, die versioniert, zitiert
und wieder gelesen werden können.

- Eine Pipeline, ein Einstiegspunkt: `python py/main.py`.
- Erzeugte Ergebnisse werden **mitversioniert**. Das geht nur, weil A3 die
  Byte-Gleichheit erzwingt und A4 die zufälligen IDs abschafft.
- Die Timeline läuft ohne Server: GitHub Pages liest die erzeugte JSON-Datei,
  es gibt keine API mehr.
- Die Grenze zu AMT bleibt scharf. alligator-engine **schreibt** eine AMT-Datei und
  ruft optional `amt-engine` auf; es reimplementiert kein Reasoning.
- Was AMT.engine bereits leistet, wird nicht nachgebaut: die Vokabulardatei
  `ontology/amt.ttl` lädt die Engine selbst, unsere Ausgabe muss sie nicht
  mitschreiben.

**Verhältnis zu den Vorlagen.** `alligator` (Java) und `alligator-app` bleiben
stehen und werden nicht angefasst. `alligator-ca` wird durch die CA-Phase
abgelöst, bleibt aber als Referenzimplementierung erhalten, solange die ADP-Seite
darauf läuft.

## A3. Querschnittsregeln

- **Zweimal laufen lassen, `git status` muss sauber bleiben.** Identische
  Eingaben ergeben byte-identische Ausgaben. Tripel sortiert ausgeben, keine
  zufälligen Blank-Node-Labels, keine zufälligen IDs, feste Zahlenformate.
- **Keine Uhr im Output.** Kein Generator liest `datetime.now()`. Der Java-Code
  schreibt einen Zeitstempel auf die Konsole; im Ergebnis steht keiner, und das
  bleibt so.
- **Faithful port first.** Jede bewusste Abweichung vom Java-Verhalten bekommt
  eine Zeile in A8. Was dort nicht steht, ist ein Fehler und kein Feature.
- **Der Kern kennt keine Dateien.** Funktionen nehmen und liefern Objekte; nur
  die CLI schreibt. Das ist die Bedingung dafür, dass später eine FastAPI-Schicht
  ohne Umbau daraufpasst.
- Kopierter Code trägt seine Prüfungen mit.
- Ein Thema pro Chat, ein Schritt pro Chat.
- **Offene Entscheidungen werden als interaktives Formular gestellt**, nicht als
  Aufzählung im Fliesstext, und jedes Formular hat ein freies Kommentarfeld.
- Sprache: Konversation deutsch, Code, Kommentare, README und Ontologie
  englisch. Ausnahme: dieses `PRIMER.md` bleibt deutsch — internes
  Arbeitsdokument.

## A4. Beschlusslage

| Frage | Beschluss | seit |
|---|---|---|
| Repo-Name | `alligator-engine` (bis 2026-12-07 `alligator-py`; Python-Paket und Befehle heissen weiter `alligator`) | 2026-12-07 |
| Einstiegspunkt | ein einziger: `python py/main.py`, phasenbewusst | 2026-08-28 |
| Schritt 1 als Ableger | Die Korrespondenzanalyse hat ein eigenes Repository, [alligator-ca](https://github.com/alpaca-fair-framework/alligator-ca) (R, Python, JavaScript). Von hier aus wird nur **verlinkt** (README, Startseite, dieser Primer); die Rechnung der `ca`-Phase ist seit C3 die *goldene* `ca.py` aus alligator-ca (Kopie `py/alligator_ca/` mit `ORIGIN.json`, per `py/sync_alligator_ca.py`), `py/alligator/ca.py` ist nur noch die dünne Schicht darüber (lapack, preview, report, plot_data); hier gibt es keine abweichende Rechnung mehr (siehe Teil D, „Goldene ca.py“) | 2026-12-07 |
| Ort der portierten Logik | Paket `py/alligator/` | 2026-08-28 |
| Ort der Ergebnisse | `output/<dataset>/`, versioniert — nicht neben dem Code | 2026-08-28 |
| Schnittstelle v1 | nur Terminal. FastAPI ist Ausblick, kein Lieferbestandteil | 2026-08-28 |
| Ereignis-IDs | **deterministisch**, aus dem Inhalt der AGT-Zeile. `--random-ids` stellt das Java-Verhalten für A/B-Vergleiche wieder her | 2026-08-28 |
| RDF-Erzeugung | **`rdflib`**, keine String-Verkettung | 2026-08-28 |
| Basis-URI der Ontologie | `http://archaeology.link/ontology#` (Triceratops Edition). Die beiden abweichenden URIs im Java-Code werden aufgegeben | 2026-08-28 |
| Python-Version | ≥ 3.10 | 2026-08-28 |
| Abhängigkeiten | `rdflib`, `numpy`, `pandas`, `matplotlib`, `pillow` in `requirements.txt`; `pytest` und `ruff` in `requirements-dev.txt`; `pyshacl` nur im optionalen Extra `[amt]`. Ein reiner Pipelinelauf zieht keinen Testrunner nach. `pillow` ist eigens gepinnt: das SVG ist über Versionen hinweg byte-stabil, das JPEG nicht | 2026-08-28 |
| AMT-Ausgabe | zielt auf **AMT.engine**, nicht auf den Java-Block: Gewichte als `xsd:decimal`, Validierung gegen `amt-shapes.ttl` | 2026-08-28 |
| AMT-Vokabular in der Ausgabe | nein. Die Engine lädt `ontology/amt.ttl` selbst; wir schreiben nur die Allen-Rollen und -Axiome | 2026-08-28 |
| Ort der Allen-Axiome | statische Datei `py/alligator/vocab/amt_allen_axioms.ttl`, aus dem Java-Block extrahiert: 921 Tripel, 1 `amt:Concept`, 31 `amt:Role`, 28 `amt:InverseAxiom`, 126 `amt:RoleChainAxiom`, 31 `amt:SelfDisjointAxiom`, 6 `amt:DisjointAxiom`. Die Zahlen, die hier bis S3 standen, waren um eins bis zwei zu hoch: der Block steht **zweimal** in `AMTEvents.java` und wurde offenbar über beide Kopien gezählt. Beide sind identisch und stimmen tripelgenau mit dem Block in den Referenzdateien überein | 2026-08-28, korrigiert in S3 |
| Namensraum der Ereignisse | `http://data.archaeology.link/data/ae/` — was das laufende Werkzeug heute schreibt, belegt in `potterlimes.ttl`. `http://example.net/event#` aus dem Java-Quelltext wird aufgegeben | 2026-08-28 |
| Klasse eines Ereignisses | `alligator:Alligator_Event`, die einzige, die das Vokabular deklariert. `alligator:event` aus dem Java-String war nie erklärt — siehe A8/D-15 | 2026-08-28 |
| Ereignisse in der AMT-Datei | unter `ae:`, nicht unter `rgzm:`. `rgzm:` trägt danach nur noch Vokabular, und die beiden Turtle-Dateien eines Laufs beschreiben dieselben IRIs — siehe A8/D-17 | 2026-08-28 |
| Kanonisches Turtle | **eigener Schreiber**, `outputs/turtle.py`. Der Graph wird mit rdflib gebaut, das Byte-Layout kommt von uns: ein Tripel pro Zeile, Reihenfolge der AGT-Datei, deterministische Blank-Node-Labels. `rdflib.Graph.serialize` scheidet aus, gemessen — siehe S3 | 2026-08-28 |
| Timeline auf GitHub Pages | statisch, liest `docs/data/<dataset>/*.json`. Kein Upload-Formular, kein API-Aufruf | 2026-08-28 |
| Statische Abbildungen | **zusätzlich** zur interaktiven Seite, nicht statt ihrer: jede der vier Ansichten als SVG und als JPEG mit 300 dpi. Die Seite bleibt vis.js, die Bilder sind für Paper, Poster und Zenodo | 2026-08-28 |
| Ort der Abbildungen | `output/<dataset>/img/`, Dateinamen mit demselben Stamm wie die Datendatei: `<ds>_graph.json` und `<ds>_graph.svg` sind dieselbe Sache zweimal | 2026-08-28 |
| Erzeugt werden sie in | **S2**, nicht in S4. Sie lesen den `Result`, nicht die JSON-Dateien, und hängen damit nicht an der Pages-Phase | 2026-08-28 |
| Rendering | matplotlib. Kein networkx: das Graph-Layout ist ein fester Kreis, weil ein kraftbasiertes Layout mit festem Seed nur so aussieht, als wäre es reproduzierbar | 2026-08-28 |
| Farbpalette der Abbildungen | die aus `leiza-scit/CAA2026-alligator`, `py/viz/_prelude.py`: nach Relationsfamilie eingefärbt (blau sequenziell, orange überlappend, rot enthaltend, grün gleich), Abkürzungen wie dort. Eine Relation hat in der ganzen Familie dieselbe Farbe | 2026-08-28 |
| Byte-Reproduzierbarkeit von matplotlib | `py/wd_repro.py`, wortgleiche Kopie aus `CAA2026-alligator` samt Salt `wdttest`. Setzt `svg.hashsalt` auf `rcParamsDefault`, damit ein späteres `plt.rcdefaults()` es nicht wegwirft, und `SOURCE_DATE_EPOCH=0`. Änderungen gehören zuerst nach oben | 2026-08-28 |
| CA-Implementierung | numpy, Algorithmus im README ausgeschrieben — kein `prince` | 2026-08-28 |
| Zeilenenden | LF beim Schreiben, CRLF und LF beim Lesen. `.gitattributes` mit `eol=lf` | 2026-08-28 |
| Kodierung | UTF-8 ohne BOM (`RätischeLimes`, `fruehkaiserzeitlich`) | 2026-08-28 |
| Dezimaltrenner in den Matrizen | Punkt. Java schreibt Komma, weil `DecimalFormat` die Locale zieht — siehe A8/D-10 | 2026-08-28 |
| Selbstrelationen | **werden überall ausgeschlossen**, auch in Matrix, Graph und Cypher. Java schreibt sie dort — siehe A8/D-13 | 2026-08-28 |
| Ziel der CA-Phase | dem ADP-Ergebnis nahekommen, nicht es byte-genau nachbilden. Ein eigenständiges Skript mit Parametern auf der Kommandozeile | 2026-08-28 |
| Golden Files | `tests/reference/`, aus <https://tools.leiza.de/alligator/> gezogen. Vergleich **namensbasiert**, nicht ID-basiert | 2026-08-28 |
| Lizenz | MIT, Fortschreibung von Florian Thiery / LEIZA | 2026-08-28 |
| Grundlage der IDs | die **geparsten Zahlen** der AGT-Zeile, je in kanonischer Schreibweise (`repr(float(...))`), plus der Name. `0.0810`, `0.081` und ` 0.081 ` ergeben dieselbe ID, `0.0811` nicht. Damit überlebt eine ID das Neuschreiben der Datei mit anderer Nachkommastellenzahl. Spalte 7 und die Zeilennummer gehen nicht ein | 2026-08-28 |
| Datumsvergleich | **exakt**, wie Java. Ein nicht ganzzahliges Datum ist eine Warnung, kein Fehler | 2026-08-28 |
| Spalte 7 gegen den Floating-Wert | Widerspruch ist eine Warnung; unter `--strict` bricht der Lauf ab. Entschieden wird in jedem Fall nach dem Floating-Wert (A7) | 2026-08-28 |
| Umgedrehte Intervalle | `b < a` nach der Datierung wird **nicht** in den Zustand geschrieben. `a` und `b` bleiben stehen, `start`, `end` und `reversed` sind abgeleitete Eigenschaften — siehe A8/D-05 | 2026-08-28 |
| `--random-ids` | stellt die *Eigenschaft* des Java-Verhaltens wieder her (IDs, die zwischen zwei Läufen wechseln), nicht dessen Hashid-Algorithmus. Für A/B-Vergleiche reicht das, byte-gleich wird ein Zufallslauf ohnehin nie | 2026-08-28 |
| Engine-Ausgabe im Repo | die **vier Datendateien** je Datensatz (`reasoned.ttl`, `.cypher`, `.nodes.csv`, `.edges.csv`) werden versioniert, `*.report.md` (Zeitstempel, absoluter Eingabepfad) und `*.html` nicht. Seit AMT.engine 0.3.0 sind sie über Läufe und Hash-Seeds byte-gleich | 2026-12-07 |
| Der reasonierte Graph auf Pages | **ja**, die Seite rendert ihn selbst aus `nodes.csv` und `edges.csv`; die fertige Engine-`*.html` ist damit überflüssig und bleibt ignoriert | 2026-12-07 |
| Aufbau von `docs/` | `index.html`, `assets/`, `vendor/` und `.nojekyll` sind **geschrieben und committed**; `docs/data/` ist das Einzige, was `build_docs.py` anfasst, und spiegelt `output/<ds>/` Datei für Datei unter gleichen Namen (nur, was die Seite zeigt oder zum Download anbietet; keine JPEGs). Seit S4b rechnet die Seite hochgeladene AGT-Dateien per Pyodide im Browser; keine API | 2026-12-07 |
| Vendor-Dateien | nur, was die Seite benutzt: vis.js 4.21.0, CodeMirror 5.3.1, Roboto (seit S4b). jQuery, `jquery.csv`, Bootstrap und Font Awesome aus `alligator-app` entfallen, weil die Seite ohne sie geschrieben ist. Beim Öffnen kommt nichts von einem CDN; Pyodide erst beim Upload (S4b) | 2026-12-07 |
| Freksa-Vokabular | **eigene, erzeugte Datei** `vocab/freksa_axioms.ttl` aus `vocab/build_freksa.py`. Figure 7 wird abgetippt (beide Spalten) und gegeneinander geprüft, alles andere gerechnet. 31 Rollen, 31 Inverse, 24 `SelfDisjointAxiom`, 841 Ketten, 52 `SubsumptionAxiom` (46 Überdeckungspaare der 29 plus je drei für `pr` und `sd`). Seit S8b auch 149 `DisjointAxiom` | 2026-12-07 |
| Neubau nach geänderten Axiomen | `python py/main.py alligator --dataset <ds> --formats ttl,amt`, damit die vier SVGs, die zwischen Maschinen schwanken (Teil D), nicht mitwandern | 2026-12-07 |
| AMT.engine | **0.7.0**, festgenagelt auf den Commit, auf den `v0.7.0` zeigt (`dd076da`). Gegenüber 0.3.0 neu: Typ und Methode einer Aussage (Hextupel, `fw:hasType`, `fw:hasMethod`), dadurch die Spalten `type` und `method` in `edges.csv` und Properties im Cypher. Das Repository liegt jetzt bei `alpaca-fair-framework`, GitHub leitet die alte Adresse um | 2026-12-07 |
| AMT-Semantik der abgelegten Ergebnisse | **minimal** als Vorgabe (`--entailment` für die vollständige Hülle). Mit den Freksa-Axiomen sind es rund 100 statt rund 600 Kanten je Datensatz und rund 0,4 statt rund 1,4 MB je Datensatz an `output/<ds>/amt/` | 2026-12-07 |
| Freksa-Axiome in der AMT-Datei | `<ds>_amt.ttl` trägt hinter dem Allen-Block, was ihm fehlt: 714 Ketten, 52 Subsumptionen, 149 `DisjointAxiom` (`outputs/amt.semi_layer`). Rollen, Inverse und Selbstdisjunktheit sind die des Blocks | 2026-12-07 |
| Sichere Halbintervall-Relation | **neben** der Allen-Relation, nicht statt ihrer. Aus den Enden, die die Datei wirklich angibt; geschrieben nur, wenn sie gröber ist als eine einzelne Allen-Relation (also weder `?` noch eine feine) und beide Ereignisse echte Intervalle sind. Gewicht `0.99` | 2026-12-07 |
| Die 15 Nachbarschaften als OWL-Properties | `vocab/semi_intervals.ttl`, erzeugt von `build_freksa.py`, im Alligator-Namensraum, **ohne** `owl:Ontology`-Kopf: ein Fragment für den LADO-Kern (A9, S9). Namen `:olderThan`, `:survivedBy` usw., gegen `lado.ttl`, `TiGeR.ttl` und TiGeRs Daten geprüft | 2026-12-07 |
| Ausgabeformate mit Halbintervallen | Alligator-Turtle, AMT-Turtle und Cypher: eigene Kanten hinter den Allen-Kanten. Graph-JSON: Kanten mit `"kind": "semi"`, die Allen-Kanten behalten die Java-Form. Matrix: eigene Datei `_matrix_semi` statt eines zweiten Werts je Zelle | 2026-12-07 |

## A5. Wie der Stand in den Chat kommt

Die Zeile **Uploads** bei jedem Schritt in Teil C nennt, was zusätzlich gebraucht
wird. Für den Regelfall gilt: **gar nichts.**

**Das Repo ist öffentlich.** <https://github.com/alpaca-fair-framework/alligator-engine> lässt sich
im Chat direkt klonen; ein Upload ist nur nötig, wenn ungepushte Arbeit im Spiel
ist. Der Satz „Wir machen S1" genügt also, sofern der Stand auf `main` liegt.

Was das mitbringt und damit nie mehr hochgeladen werden muss: der Java-Quelltext
unter `reference/alligator-java/`, die Testdaten unter `data/`, die Golden Files
unter `tests/reference/` und dieser PRIMER.

**Wenn doch ein Bundle gebraucht wird** — ungepushte Änderungen, oder GitHub ist
gerade nicht erreichbar. Ein Befehl, **eine** Zeile; `&` statt `&&`, weil
robocopy bei Erfolg Exitcode 1 liefert und `&&` daran abbräche:

```cmd
cd /d C:\git & rmdir /s /q bundle 2>nul & robocopy alligator-engine bundle\alligator-engine /E /MAX:2000000 /NFL /NDL /XD .git .venv __pycache__ .pytest_cache vendor & powershell -NoProfile -Command "Compress-Archive -Path 'bundle\alligator-engine' -DestinationPath 'alligator-engine_bundle.zip' -Force"
```

Ergebnis: `C:\git\alligator-engine_bundle.zip`, derzeit rund 700 KB. `/XD vendor`
greift erst ab S4, wenn `docs/vendor/` mit vis.js und den Schriften dazukommt.

**Rückweg.** Änderungen aus dem Chat kommen als Patch-ZIP zurück: nur neue und
geänderte Dateien, in der Ordnerstruktur des Repos, mit einer `PATCH-README.md`
an der Wurzel. Über dem Repo-Wurzelverzeichnis entpacken, die dort genannten
Befehle laufen lassen, `git status` prüfen, committen. Erzeugte Dateien reisen
nicht mit — sie werden vor Ort neu gebaut.

## A6. IRI-Landkarte

| Präfix | Namensraum | Rolle | Status |
|---|---|---|---|
| `lado` | `http://archaeology.link/ontology#` | **der geteilte Term-Namensraum** von Kern und beiden Modulen, siehe A9 | beschlossen |
| `alligator` | dasselbe wie `lado` | unser Präfix auf denselben Namensraum, Triceratops Edition | beschlossen |
| `ae` | `http://data.archaeology.link/data/ae/` | Instanzdaten: die Ereignisse, in beiden Turtle-Dateien | beschlossen in S3 |
| `time` | `http://www.w3.org/2006/time#` | die 13 Allen-Relationen | aktiv |
| `amt` | `http://academic-meta-tool.xyz/vocab#` | AMT-Vokabular | aktiv, extern |
| `allen` | `http://archaeology.link/ontology/allen#` | AMT-Rollen und -Axiome der Allen- und Freksa-Algebra, der Begriff `allen:Event`, **nur Vokabular** | beschlossen in S9a, vorher `rgzm:` (D-28) |
| `rdf`, `rdfs`, `dc`, `xsd` | Standard | | aktiv |

**Geklärt in S3.** Der `rgzm:`-Namensraum trug in der Java-AMT-Ausgabe zwei
verschiedene Dinge: die Ereignisknoten (`rgzm:jNEOv3`) und die Allen-Rollen
(`rgzm:di`, `rgzm:mi`). Instanzdaten und Vokabular flach in einem Namensraum ist
genau das Muster, das anderswo als Fehler geführt wird. Umgesetzt wie
vorgeschlagen: Rollen und Axiome bleiben unter `rgzm:`, die Ereignisse ziehen
nach `ae:` (D-17). Die Kompatibilität mit AMT.engine hängt nicht daran — die
Engine erreicht ein Ereignis über `amt:instanceOf rgzm:Event`, nie über die Form
seiner IRI.

**Ebenfalls geklärt.** Die beiden Golden Files widersprechen sich im
`ae:`-Namensraum: `romanempire.ttl` trägt `http://example.net/event#`,
`potterlimes.ttl` dagegen `http://data.archaeology.link/data/ae/` und
`alligator:` bereits auf `archaeology.link`. Die zweite Datei ist die jüngere
und zeigt, was der laufende Dienst heute schreibt; sie gilt. Der
PRIMER-Vorschlag `http://archaeology.link/event#` war eine Vermutung und wird
zurückgezogen.

Die Java-Ausgabe schreibt in `alligator_re_results_rdf.ttl` den Präfix
`alligator:` auf `http://rgzm.github.io/alligator/ontology#`, `RDFEvents.writeRDF`
dagegen auf `https://rgzm.github.io/alligator/vocab#`, und die aktuelle
`ontology/alligator.ttl` auf `http://archaeology.link/ontology#`. Drei URIs für
eine Sache; nach A4 gilt die dritte.

## A7. Das AGT-Format

Verbindliche Beschreibung, abgeglichen zwischen `alligator-ca/data/_format/agt.md`
und dem tatsächlichen Parserverhalten in `AlligatorAPI` und
`Alligator.writeToAlligatorEventList`.

```
#9999                                        Zeile 1: Wert, der ein floating date markiert
#true                                        Zeile 2: CA-Dimensionsgewichte benutzen?
#1.0|1.0|1.0                                 Zeile 3: Gewichte x|y|z
#data                                        Trenner
name	x	y	z	von	bis	fixed        Kopfzeile, genau 7 TAB-getrennte Spalten
Vespasian	0.0810	-0.1420	-0.1450	69	79	fixed
DomitianConsulate2	-0.2646	-0.8560	1.0336	9999	9999	floating
```

**Was der Parser wirklich tut:**

- Der Text wird am Literal `#data` geteilt. Aus dem vorderen Teil werden die
  Zeilenumbrüche entfernt, dann wird an `#` geteilt: `meta[1]` ist der
  Floating-Wert, `meta[2]` das Flag, `meta[3]` die Gewichte.
- Ist `meta[2] == "false"`, werden die Gewichte auf `1.0|1.0|1.0` gesetzt und
  Zeile 3 ignoriert.
- Die Kopfzeile muss **genau 7** Spalten haben; die Spaltennamen werden nie
  gelesen. Beide Schreibweisen kommen vor (`von`/`bis`/`fixed` in den Testdaten,
  `from`/`to`/`floating` in `agt.md`). Geparst wird strikt nach Position.
- Zahlenfelder können führende Leerzeichen tragen (`" 0.109"` in
  `ca_3Dcoordinates_4_2.agt`) — vor dem Parsen abschneiden.
- CRLF und LF kommen beide vor.
- **Spalte 7 entscheidet nicht.** Über den Metadatenweg — und das ist der
  einzige Weg, den die API benutzt — entscheidet der Floating-Wert:
  `von == Floating-Wert` heisst Anfang floating, `bis == Floating-Wert` heisst
  Ende floating. Beide Enden werden **unabhängig** beurteilt; `120 … 9999` ist
  gültig und kommt vor.
- Java setzt `startFixedValue` und `endFixedValue` beide auf `meta[1]`. Es gibt
  also nur einen Floating-Wert, nicht zwei.

## A8. Abweichungen vom Java-Original

Jede beabsichtigte Abweichung steht hier. Alle Befunde sind an
`v1/`-Referenzausgaben oder am Java-Quelltext belegt.

| ID | Java | alligator-engine | Warum |
|---|---|---|---|
| D-01 | pro Ereignis ein Hashid aus einer frischen Zufalls-UUID | deterministische ID aus dem Zeileninhalt | In `v1/` trägt **jede der sechs Dateien andere IDs**, weil jede aus einem eigenen API-Aufruf stammt. Ergebnisse sind so weder vergleichbar noch versionierbar. `--random-ids` bringt zufällige IDs zurück, aber nicht die Hashid-Bibliothek |
| D-02 | `Cypher` baut die Relationsnamen mit einer Kette von `replace()` | Dictionary | Belegt in `alligator_re_results_cypther.cql`: dort stehen `DURINGi`, `MEETSi`, `OVERLAPSi` statt `CONTAINS`, `MET_BY`, `OVERLAPPED_BY`. `di` wurde zu `DURING`+`i`, weil `d` zuerst ersetzt wird. Betrifft `mi`, `oi`, `si`, `fi`, `di` |
| D-03 | Startwert der Minimalsuche ist `200.0`; findet sich kein Nachbar, folgt eine `NullPointerException` | `--max-neighbour-distance`, Vorgabe `200.0`, sonst klarer Fehler | undokumentierte magische Zahl, unbrauchbarer Abbruch |
| D-04 | `String.valueOf(x) != "null"` filtert leere Relationen | expliziter `is None`-Test | funktioniert in Java nur über String-Interning |
| D-05 | `b < a` nach der Datierung → `Timeline.writeTimeline` tauscht `a` und `b` **im Ereignisobjekt**, Eintrag wird rot | `a` und `b` bleiben, wie sie berechnet wurden; `start`, `end` und `reversed` leiten das Getauschte ab, dazu eine Warnung | Gleiches Ergebnis in der Timeline, aber kein Schreiber verändert mehr den Zustand, den die anderen fünf lesen (A3). In Java hängt es an der Aufrufreihenfolge, ob ein Format das getauschte Intervall sieht |
| D-06 | alle RDF-Literale sind untypisierte Strings (`amt:weight "0.99"`) | typisierte Literale (`"0.99"^^xsd:decimal`) | AMT.engine schreibt und erwartet `xsd:decimal`; ihre SHACL-Shapes prüfen darauf. Untypisierte Zahlen sind für SPARQL ohnehin unbrauchbar |
| D-07 | die Relations-IRI wird ohne spitze Klammern in den String geschrieben und danach per `replace()` zu `time:…` repariert | echte IRIs über rdflib | das Zwischenergebnis war kein gültiges Turtle |
| D-08 | `/amtrepo` lädt per curl in ein RDF4J-Repository | entfällt | ausserhalb des Umfangs |
| D-09 | `minDistanceNorm`, `maxDistanceNorm`, `AllenObject`, Freksas Semi-Intervall-Relationen | entfallen | toter Code; die Semi-Intervalle werden nie aufgerufen |
| D-10 | die Distanzmatrix nutzt `DecimalFormat("0.0000")` ohne Locale | Punkt als Dezimaltrenner | belegt in `alligator_re_results_distancesmatrix.json`: dort steht `"0,7690"`. Auf einem englischen Server käme `"0.7690"` heraus — dieselbe Rechnung, andere Datei |
| D-11 | der AMT-Ontologieblock wird bei jedem Aufruf neu in den String geschrieben | statische `.ttl`, per rdflib gemischt | 980 Zeilen Vokabular sind Daten. AMT.engine lädt `amt.ttl` ohnehin selbst |
| D-12 | Blank Nodes der AMT-Reifikation sind Zufalls-Hashids (`_:p60nn4bO03`) | deterministische Labels aus Subjekt, Prädikat und Objekt | Folge von D-01 auf der Kantenebene |
| D-13 | Selbstrelationen stehen in Matrix, Graph und Cypher (`MERGE (NK81Wo)-[:EQUALS]->(NK81Wo)`), in RDF und AMT nicht | **überall ausgeschlossen** | Dass ein Intervall sich selbst gleicht, ist keine Aussage über die Chronologie. Java ist an dieser Stelle uneinheitlich, weil die sechs Schreiber zwei verschiedene Datenstrukturen lesen: `calculateAllenSigns` filtert `thisEvent != loopEvent` nur für die RDF-Listen, während Matrix, Graph und Cypher die vollständige `allenRelations`-Map durchlaufen |
| D-15 | die Alligator-Turtle typisiert jedes Ereignis als `alligator:event` | `alligator:Alligator_Event` | Die Klasse aus dem Java-String ist in **keiner** Fassung des Vokabulars deklariert — weder in der Triceratops Edition noch unter den beiden aufgegebenen URIs. Deklariert ist `:Alligator_Event rdfs:subClassOf time:Interval`. `a time:Interval` bleibt trotzdem ausdrücklich stehen, wie in der Referenz, damit ein Konsument ohne Reasoner es nicht verliert |
| D-16 | `writeRDFasText` schreibt `nfsn`/`nfen`, aber nicht `nfsnE`/`nfenE` | beide Nachbar-IRIs werden geschrieben | Das Vokabular deklariert `nfsnE` und `nfenE` als Object Properties, und `RDFEvents.writeRDF` — die Dateivariante derselben Klasse — schreibt sie. Nur der Pfad, den das Webtool aufruft, lässt sie weg, weshalb sie in den Golden Files fehlen. Ein Name ist keine Referenz: zwei Ereignisse dürfen denselben tragen |
| D-17 | die AMT-Datei legt Ereignisknoten (`rgzm:jNEOv3`) neben Rollen und Axiome (`rgzm:di`) in einen Namensraum | Ereignisse unter `ae:`, `rgzm:` nur noch Vokabular | Siehe A6. Nebenwirkung und eigentlicher Gewinn: Alligator-TTL und AMT-TTL eines Laufs benennen dieselben Ereignisse und lassen sich zu einem Graphen vereinigen. In Java war das ausgeschlossen, weil schon die IDs je Datei andere waren (D-01) |
| D-14 | `Cypher` verkettet den Ereignisnamen ohne Maskierung in das Statement | einfache Anführungszeichen und Backslashes werden maskiert | Ein Name mit Apostroph erzeugt in Java eine Datei, die Neo4j nicht liest. Für jeden Namen, der vorher funktioniert hat, ändert sich nichts — eine Abweichung ist es trotzdem |
| D-18 | — (in Java gab es keine Engine-Anbindung) | die Ausgabe von AMT.engine wurde bis S6c **nicht** versioniert, als einzige Ausgabe dieses Repos | `amt/core.py` iterierte die Axiomklassen über ein `set`, also entschied die String-Hashung die Anwendungsreihenfolge und damit die Reihenfolge der `amt:provenance`-Listen in `reasoned.ttl`, `.cypher` und `.edges.csv`. `PYTHONHASHSEED=0` legte sie fest, aber der gesetzte String-Hash hat zwischen Python 3.10 und 3.11 den Algorithmus gewechselt. **Aufgehoben mit AMT.engine 0.3.0**, die Axiomtypen und -subjekte sortiert ausliefert: zwei Läufe mit `PYTHONHASHSEED=1` und `=2` liefern fünf byte-gleiche Dateien. Die Abweichung endet mit S6c |
| D-19 | der Axiomblock erklärt `q` und `e` für selbstdisjunkt (`SDA001`, `SDA002`) und leitet zugleich `x q x` und `x e x` ab | beide Axiome entfernt | Gefunden über S6: der Konsistenzcheck der Engine meldete auf `romanempire` 14 Verletzungen und auf `potterlimes` 18, alle abgeleitet, keine in unserer Datei. `RCA0091` (`e ∘ e → e`) schließt sich über eine Relation, die die Datei symmetrisch trägt — wo `A e B` steht, steht auch `B e A` —, und `RCA0117` (`d ∘ di → q`) über ein `di`, das schon per `InverseAxiom` aus jedem `d` folgt. Die Folgerungen sind richtig, die Verbote nicht: `e` ist per Definition reflexiv, `q` ist die volle Disjunktion und schließt Gleichheit ein. Drei weitere Rollen sind nach ihren Labels ebenfalls reflexiv — `hh` *head to head with*, `tt` *tail to tail with*, `ct` *contemporary of* — und behalten ihre Axiome: keine Kette und keine Inverse dieses Blocks erzeugt eine Freksa-Rolle, sie sind also wirkungslos, und ob sie strikt gemeint sind, ist nicht aus der Datei zu lesen. **Entschieden in S8a: alle drei sind reflexiv, die Axiome sind weg — D-21** |
| D-20 | drei Zeilen der Kompositionstafel liefern die Inverse statt der Identität: `RCA0105` (`s ∘ e → si`), `RCA0119` (`d ∘ e → di`), `RCA0133` (`f ∘ e → fi`) | auf `s`, `d` und `f` korrigiert | Die Verknüpfung mit `e` muss die Identität sein, und in elf der vierzehn Zeilen ist sie es auch. Betroffen sind genau die drei Rollen, die ohne `i` geschrieben werden und deren Inverse sich nur durch das angehängte `i` unterscheidet — ein systematischer Tippfehler. Nachgewiesen gegen eine ausgerechnete Allen-Kompositionstafel: von den 169 Einträgen sind 97 eindeutig, davon stehen 96 richtig im Block und drei falsch; die beiden Einträge mit voller Disjunktion stehen als `q`, die übrigen 70 mehrdeutigen fehlen, was in einem Formalismus ohne Disjunktion die einzige ehrliche Möglichkeit ist. Wirkung: auf `potterlimes` fallen 22 falsch abgeleitete Kanten weg (144 → 122), auf `romanempire` keine, weil dort kein Ereignispaar ein Ende teilt |
| D-21 | der Axiomblock erklärt `hh`, `tt`, `bd`, `db` und `ct` für selbstdisjunkt (`SDA017`, `SDA018`, `SDA023`, `SDA024`, `SDA031`) | alle fünf entfernt | Gefunden in S8a. Nach Freksas Figure 7 ist eine Rolle genau dann reflexiv, wenn `=` zu ihrer Allen-Menge gehört, und nur eine nicht reflexive darf selbstdisjunkt sein. `hh` = `si = s`, `tt` = `fi = f`, `ct` = `o fi di si = s d f oi` — die drei, die D-19 stehen ließ — und zusätzlich `bd` (`α < Ω`) und `db` (`ω > Α`), deren Labels es nicht verraten und die D-19 übersehen hatte. Die 22 Rollen unter den 29, die selbstdisjunkt sein dürfen, stehen in `freksa_axioms.ttl`, dazu `pr` und `sd`. Wirkung: keine, `output/*/amt/` bleibt Zeile für Zeile gleich (138 und 122 Kanten), weil keiner der Datensätze eine dieser Rollen ableitet |
| D-22 | `IA015` und `IA016` erklären `hh` und `tt` zueinander invers | beide sind ihr eigenes Inverses: `IA015` → `hh`, `IA016` → `tt` | `hh` = `si = s` und `tt` = `fi = f` ändern sich nicht, wenn X und Y vertauscht werden (Freksa, Figure 2 führt die Inverse von `hh` als `hh` und die von `tt` als `tt`). Wirkung: keine, aus demselben Grund wie bei D-21 |
| D-23 | Der Allen-Block hat von den 97 eindeutigen Einträgen der Kompositionstafel 96 | `RCA0197` ergänzt: `fi ∘ o → o` | Gefunden in S8a, entschieden in S8b. Wirkung: keine auf den beiden Datensätzen |
| D-24 | Der Allen-Block hat zu 28 der 31 Rollen eine Inverse, `q`, `e` und `ct` fehlen | `IA029`, `IA030`, `IA031` ergänzt, je selbstinvers | Eine Kante `x ct y` erzwang vorher nicht `y ct x`. Wirkung: keine auf den beiden Datensätzen |
| D-28 | die Allen-Rollen und -Axiome der AMT-Datei stehen im Namensraum des RGZM, `rgzm:` = `http://rgzm.de/datingmechanism#` | Neuer Namensraum `allen:` = `http://archaeology.link/ontology/allen#`, **ohne Alias** | Beschluss des Autors (S9a). AMT.engine hängt nicht an der IRI (kein Treffer in `amt-engine`). Folge: Dateien aus Java-Zeiten und aus Läufen vor 0.12.0 tragen noch `rgzm:` und passen nicht zu den Axiomen dieser Fassung; die Java-Goldfiles bleiben unverändert und werden im Test übersetzt (`parse_reference_amt`). Der Namensraum bei AMT blieb dagegen unverändert, weil er in Daten und Artikeln steht |
| D-25 | Ein Punktereignis (`69–69`) hat nach Allens Algebra keine Relation, der Java-Alligator schreibt trotzdem `=` | Die Allen-Seite bleibt, wie sie ist. Für die **Halbintervall-Seite** gibt es zu einem Punktereignis keine Relation: sie verlangt `α < ω` | Freksas Mengen sind über echten Intervallen gerechnet; für einen Punkt wären die Aussagen teils leer, teils falsch. Auf `romanempire` betrifft das 76 der 132 geordneten Paare — dort entsteht deshalb keine einzige Halbintervall-Kante |

**Folgen von D-13, gemessen an `romanempire`:** die Allen-Matrix behält ihre
12×12-Form, aber die Hauptdiagonale wird leer statt `=`. Der Graph verliert 12
Kanten, Cypher 12 `MERGE`-Zeilen. RDF und AMT ändern sich nicht — dort waren
Selbstrelationen schon ausgeschlossen, die 68 Relationen und die 14 `rgzm:e`
bleiben. Die Golden-File-Tests für Matrix, Graph und Cypher müssen die Diagonale
also ausdrücklich ausnehmen.

---

## A9. LADO — ein Namensraum, drei Dateien

`http://archaeology.link/ontology#` ist **LADO**, die *Linked Archaeological
Data Ontology*, [`archaeolink/lado`](https://github.com/archaeolink/lado),
CC BY 4.0, Thiery & Mees. Alligator, TiGeR und LADO gehören alle zum
Alpaka-Rahmen und liegen in denselben Händen; das ist keine
Fremdabhängigkeit, sondern eine Frage der Bauform.

**Drei Dateien deklarieren `owl:Ontology` unter derselben IRI:**

| | Datei | Umfang | Selbstbezeichnung |
|---|---|---|---|
| Kern | [`archaeolink/lado`](https://github.com/archaeolink/lado) `lado.ttl` | 1007 Tripel, 51 Klassen, 48 Object-, 24 Datatype-Properties | „classes to describe data of the LEIZA" |
| Modul | `alligator-engine` `py/alligator/vocab/alligator.ttl` | 176 Tripel, 1 Klasse, 2 Object-, 10 Datatype-Properties | Triceratops Edition |
| Modul | [`leiza-rse/tiger`](https://github.com/leiza-rse/tiger) `ontology/TiGeR.ttl` | 85 Tripel, 1 Klasse, 5 Datatype-Properties | Stegosaurus Edition |

Der Kern trägt die Fachbegriffe — `Location`, `DiscoverySite`, `Event`
(Unterklasse von `crm:E5_Event`), `hasType`, dazu die ganze Terra-Sigillata-Welt
von `ChiefPotter` bis `KilnRegion`. Die beiden Module tragen je eine
Ereignisklasse und die Properties ihres Werkzeugs. Inhaltlich ist die
Arbeitsteilung also längst da; sie ist nur nirgends erklärt.

### Was daran zu reparieren ist

**Eine Ontologie-IRI für drei Dateien.** Wer alle lädt, bekommt *eine*
Ontologie mit drei Titeln, drei Beschreibungen und zwei Editionsangaben. Das
ist der eigentliche Baufehler, und er ist billig zu beheben: die
**Ontologie-IRI** und der **Term-Namensraum** dürfen verschieden sein. Drei
IRIs — etwa `…/ontology/lado`, `…/ontology/alligator`, `…/ontology/tiger` —,
die alle Terme weiterhin unter `…/ontology#` prägen, dazu `owl:imports` vom
Modul auf den Kern. Dann heißt „Triceratops Edition" auch etwas, nämlich die
Version des Alligator-Moduls, und nicht die Version von allem.

**`:cax` und `:cay` sind doppelt deklariert**, in `alligator.ttl` und in
`TiGeR.ttl`, mit verschiedener `rdfs:domain` — `Alligator_Event` gegen
`TiGeR_Event`. In OWL bedeutet mehrfache `rdfs:domain` den *Durchschnitt*:
alles mit einem `:cax` wäre beides zugleich. Im Kern stehen sie nicht. Sie
gehören dorthin: eine CA-Koordinate ist keine Eigenschaft eines Werkzeugs.

### Zielbild

Ein Kern und zwei Vokabulare darüber, alle drei unter `lado:`:

| Term | gehört nach | Begründung |
|---|---|---|
| `cax`, `cay`, `caz` | **Kern** | CA-Koordinaten; beide Werkzeuge lesen dieselben |
| Freksas 16 Halbintervall-Relationen (S8c) | **Kern** | so allgemein wie Allens; TiGeR schreibt bereits `time:intervalBefore` |
| `Alligator_Event` | Alligator-Modul, `rdfs:subClassOf lado:Event` | |
| `estimatedstart`, `estimatedend`, `startfixed`, `endfixed`, `nfsn`, `nfen`, `nfsnE`, `nfenE` | Alligator-Modul | Nachbarschaftsschätzung ist unser Verfahren, nicht LADOs Begriff |
| `TiGeR_Event` | TiGeR-Modul, `rdfs:subClassOf lado:Event` | |
| `cax_norm`, `tiger_cax_hex` | TiGeR-Modul | Normierung und Farbabbildung sind TiGeRs Verfahren |
| `eventname`, `teventname` | **Kern**, einer statt zwei | oder ganz weg zugunsten von `rdfs:label` — zu entscheiden |

`lado:Event` als gemeinsame Oberklasse existiert bereits und hängt an
`crm:E5_Event`. Die beiden Ereignisklassen darunter zu hängen kostet je ein
Tripel und macht aus zwei Inseln eine Hierarchie.

### Wo TiGeRs Vokabular und TiGeRs Daten auseinanderlaufen

Die Daten schreiben `lado:tiger_cax`, `lado:tiger_cay`, `lado:tiger_cax_norm`,
`lado:tiger_eventname`, `lado:tiger_id` — mit `tiger_` davor und keiner davon
in `TiGeR.ttl` deklariert. Umgekehrt kommen die dort deklarierten `cax`, `cay`,
`cax_norm`, `teventname` in den Daten nicht vor. Mit dem Zielbild oben löst sich
das auf: was in den Kern gehört, verliert das Präfix; was TiGeR-eigen ist,
behält es und wird endlich deklariert.

Zwei echte Kleinigkeiten bleiben: die Daten typisieren als `lado:ToGeR_Event`
statt `TiGeR_Event`, und `examples/london_small_formated.ttl` lässt sich nicht
parsen, weil die Präfixdeklarationen fehlen — `london_small.ttl` daneben ist in
Ordnung.

> **Korrektur.** Eine frühere Fassung dieses Abschnitts zählte auch
> `lado:hasType` und `lado:Location` als undeklariert. Das war falsch: beide
> stehen im Kern, den ich damals nicht geladen hatte. Genau diese Sorte Irrtum
> entsteht, wenn man ein Modul ohne seinen Kern betrachtet — was für sich schon
> ein Argument für `owl:imports` ist.

### Regel bis dahin

Für alles, was dieses Repo neu prägt: **erst gegen `lado.ttl` prüfen**, dann
gegen `TiGeR.ttl` *und* TiGeRs Beispieldaten, weil die beiden nicht
übereinstimmen. Und die Frage stellen, ob der Term wirklich alligator-spezifisch
ist — im Zweifel gehört er in den Kern.

# Teil B — Schrittübersicht

| ID | Schritt | hängt ab von | Status |
|---|---|---|---|
| S0 | Festlegungen, Repo-Skelett, kein Algorithmus | — | **erledigt** 2026-08-28 |
| S1 | Kern: AGT-Parser, Modell, Allen-Algebra, IDs | S0 | **erledigt** 2026-08-28 |
| S2 | Ausgaben: Timeline, Graph, Matrizen, Cypher, Abbildungen | S1 | **erledigt** 2026-08-28 |
| S3 | RDF-Ausgaben: Alligator-TTL und AMT-TTL | S1, S2 | **erledigt** 2026-08-28 |
| S4 | GitHub Pages | S2 | **erledigt** 2026-12-07 |
| S4b | Viewer im Stil der Organisation, Visualisierungen, Upload per Pyodide | S4, S8c | **erledigt** 2026-12-07 |
| S5 | CA-Phase: Zähltabelle → AGT, mit Protokoll (`#provenance`, JSON, Turtle), im Browser als Schritt 1 | S1 | **erledigt** 2026-12-07 |
| S6 | AMT-Anbindung: `amt-engine` als optionale Phase | S3 | **erledigt** 2026-08-28 |
| S6b | Korrektur des Allen-Axiomblocks | S6 | **erledigt** 2026-08-28 |
| S6c | Nachziehen auf AMT.engine 0.3 | S6b | **erledigt** 2026-12-07 |
| S7a | Politur, erster Teil: Engine-Pin 0.7.0, Lizenzfeld, Lint, Zeilenenden, Lücken im Allen-Block | — | **erledigt** 2026-12-07 |
| S7 | Politur, Rest: Umbenennung in `alligator-engine`, `CITATION.cff` erledigt (2026-12-07); Release `v0.16.0` (erstes Zenodo-Archiv, 2026-12-07) durch den Autor; `v1.0.0` bleibt dem Stand nach S9 vorbehalten | alle | teilweise |
| S8a | Freksas Semi-Intervalle als AMT-Vokabular | — | **erledigt** 2026-12-07 |
| S8b | Halbintervall-Relationen im Alligator | S8a, S1 | **erledigt** 2026-12-07 |
| S8c | Ausgaben und Vokabular für die Semi-Intervalle | S8b | **erledigt** 2026-12-07 |
| S9 | LADO-Konsolidierung: Kern und zwei Module | A9 | offen |

Die Spalte *Abhängigkeit* nennt, was zwingend vorher fertig sein muss, nicht
was zuerst drankommen sollte. **S6c, S4 und S8a** sind am 2026-12-07 in einem
Patch erledigt worden, **S7a, S8b und S8c** am selben Tag in einem zweiten.
Vorgeschlagene Reihenfolge des Rests: ein dritter Patch für die Überarbeitung
der Visualisierungen (Timeline mit Unsicherheit und eine zweite Variante,
Graph-Filter und -Layout, Matrizen als Heatmap, CA-Plot verknüpft) und den
Datei-Upload im Browser (Pyodide); danach S5, das der größte Brocken bleibt und
ein echtes Hindernis hat — den fehlenden Abnahmefall —, dann S7 und S9.

S4 hängt nur an S2, nicht an S3 — die Seite liest JSON, kein RDF. S5 hängt an
S1, weil die CA-Phase gegen den AGT-Schreiber prüft, nicht gegen den
Algorithmus. S6 setzt S3 voraus, weil die Engine unsere AMT-Datei liest.

---

# Teil C — Die Schritte

## S0 — Festlegungen und Skelett

**Ziel:** die Entscheidungen treffen, die später teuer werden, und ein Repo, in
dem ab S1 nur noch Logik dazukommt.

**Uploads:** keine.

**Ergebnis:** Verzeichnisbaum, `pyproject.toml`, `requirements.txt`, `LICENSE`,
`.gitignore`, `.gitattributes`, `py/main.py` als leerer Orchestrator, dieser
PRIMER.

**Fertig, wenn:** `python py/main.py --list` die vier Phasen ausgibt.

### Verzeichnisbaum

```
alligator-engine/
├── data/                          Eingaben, versioniert
│   └── romanempire/
│       ├── romanempire.csv            CA-Eingabe: name TAB name TAB count
│       ├── dates.csv                  CA-Eingabe: name,from,to,fixed,…
│       └── romanempire.agt            AGT — von der ca-Phase erzeugt, aufbewahrt
├── output/                        Ergebnisse, versioniert
│   └── romanempire/
│       ├── romanempire.ttl
│       ├── romanempire_amt.ttl
│       ├── romanempire.cypher
│       ├── romanempire_timeline.json
│       ├── romanempire_graph.json
│       ├── romanempire_matrix_allen.json  + .csv
│       └── romanempire_matrix_dist.json   + .csv
├── docs/                          GitHub Pages, erzeugt
│   ├── index.html
│   ├── vendor/                        vis.js, jQuery, Bootstrap, Fonts (MIT)
│   └── data/<dataset>/…
├── py/
│   ├── main.py                    der Einstiegspunkt
│   ├── alligator/
│   │   ├── agt.py                 Leser und Schreiber
│   │   ├── model.py               AlligatorEvent
│   │   ├── allen.py               Allen-Intervallalgebra
│   │   ├── ids.py                 deterministische IDs
│   │   ├── core.py                calculate()
│   │   ├── outputs/               timeline, graph, matrix, cypher, rdf, amt
│   │   └── vocab/                 alligator.ttl, amt_allen_axioms.ttl
│   ├── ca/ca.py                   Korrespondenzanalyse
│   └── build_docs.py
├── reference/
│   └── alligator-java/            der Java-Quelltext, unverändert, nur zum Nachschlagen
├── tests/
│   ├── reference/                 Golden Files aus dem Java-Werkzeug
│   └── test_*.py
├── .gitattributes  .gitignore  CITATION.cff  LICENSE  PRIMER.md  README.md
└── pyproject.toml  requirements.txt
```

### CLI

```bash
python py/main.py --list
python py/main.py ca         --dataset romanempire
python py/main.py alligator  --dataset romanempire
python py/main.py docs
python py/main.py all        --dataset romanempire
```

Global: `--dataset` · `--verbose` · `--strict` · `--out`.
Phase `alligator`: `--floating-value` · `--dimensions x|y|z` · `--formats` ·
`--max-neighbour-distance` · `--random-ids`.
Jedes Modul bleibt einzeln lauffähig; `main.py` orchestriert nur.

### S0 zu entscheiden

- **`ae:`-Namensraum** — `http://archaeology.link/event#` oder etwas anderes?
  Java nutzt `http://example.net/event#`, das ist in einer publizierten Datei
  kein haltbarer Namensraum.
- **Ort der Ereignisknoten in der AMT-Ausgabe** — `rgzm:` beibehalten oder
  trennen (A6)?
- ~~**Vergleich mit Float-Toleranz oder exakt?**~~ exakt, plus Warnung bei
  nicht ganzzahligen Daten — entschieden in S1, siehe A4.
- ~~**Spalte 7 gegen den Floating-Wert:**~~ Warnung, unter `--strict` Abbruch —
  entschieden in S1, siehe A4.

## S1 — Kern

**Ziel:** aus einem AGT-File die vollständig datierten Intervalle und ihre
Allen-Relationen, ohne jede Ausgabeformatierung.

**Uploads:** keine — `reference/alligator-java/` liegt im Repo.

**Ergebnis:** `agt.py`, `model.py`, `allen.py`, `ids.py`, `core.py` und ihre
Tests.

**Fertig, wenn:** `romanempire.agt` dieselben virtuellen Jahre und dieselbe
Allen-Matrix liefert wie `v1/alligator_re_results_allenmatrix.json` — bei
namensbasiertem Vergleich, nicht ID-basiert.

**Erledigt am 2026-08-28.** `calculate()` nimmt eine geparste AGT-Datei und
liefert ein `Result`; Dateien sieht der Kern nicht (A3). Geprüft wird gegen alle
drei Golden Files von `romanempire`: Allen-Matrix ohne Hauptdiagonale (D-13),
Distanzmatrix auf vier Nachkommastellen nach Komma-zu-Punkt (D-10), virtuelle
Jahre samt Nachbarnamen und Punktereignissen aus der Timeline. `potterlimes`
deckt die gewichteten Achsen und den gemischten Fall `120 … 9999` ab. 94 Tests.

### Das Distanzmodell

Die drei CA-Dimensionen werden am Verhältnis ihrer Eigenwerte skaliert; die
erste Achse behält Gewicht 1:

```
w₁ = 1
w₂ = d₂ / d₁
w₃ = d₃ / d₁

dist(P, Q) = √( (w₁Δx)² + (w₂Δy)² + (w₃Δz)² )
```

Bei `1.0|1.0|1.0` ist das der gewöhnliche euklidische Abstand. Bei
`0.365|0.149|0.145` werden die zweite und dritte Achse auf rund 0,41 und 0,40
gedämpft. Distanzen werden für **alle** Paare berechnet, auch für ein Ereignis
mit sich selbst.

### Die Datierung der floating events

Für jeden floating **Anfang** wird der nächstgelegene fixierte **Anfang**
gesucht und dessen Datum übernommen; unabhängig davon dasselbe für die Enden.
Das übernommene Datum ist das *virtuelle Jahr*.

Gegenprobe an `romanempire.agt`: `DomitianConsulate2` bekommt an beiden Enden
`Domitian` als Nachbarn und damit 81 bis 96 —
`v1/alligator_re_results_virtualtimeline.json` zeigt genau das, mit
`"className": "orange"` und `"content": "DomitianConsulate2-->Domitian,Domitian"`.

Zu beachten: bei Gleichstand behält Java den **ersten** Kandidaten in
Dateireihenfolge (strikt `<`). Das Ergebnis hängt damit an der Zeilenreihenfolge.
Das wird dokumentiert, nicht repariert.

### Die 13 Relationen

| Zeichen | Bedingung | Bedeutung | OWL-Time |
|---|---|---|---|
| `<` | `b₁ < a₂` | before | `time:intervalBefore` |
| `>` | `b₂ < a₁` | after | `time:intervalAfter` |
| `m` | `b₁ = a₂` | meets | `time:intervalMeets` |
| `mi` | `b₂ = a₁` | met-by | `time:intervalMetBy` |
| `o` | `a₁ < a₂ < b₁ < b₂` | overlaps | `time:intervalOverlaps` |
| `oi` | `a₂ < a₁ < b₂ < b₁` | overlapped-by | `time:intervalOverlappedBy` |
| `s` | `a₁ = a₂`, `b₁ < b₂` | starts | `time:intervalStarts` |
| `si` | `a₁ = a₂`, `b₂ < b₁` | started-by | `time:intervalStartedBy` |
| `f` | `b₁ = b₂`, `a₂ < a₁` | finishes | `time:intervalFinishes` |
| `fi` | `b₁ = b₂`, `a₁ < a₂` | finished-by | `time:intervalFinishedBy` |
| `d` | `a₂ < a₁`, `b₁ < b₂` | during | `time:intervalDuring` |
| `di` | `a₁ < a₂`, `b₂ < b₁` | contains | `time:intervalContains` |
| `=` | `a₁ = a₂`, `b₁ = b₂` | equals | `time:intervalEquals` |

Alle Bedingungen ausser `=` verlangen zusätzlich `a < b` auf beiden Intervallen.
**Punktereignisse bekommen deshalb nur `=`.** In `romanempire.agt` sind Galba,
Otho, Usurpator und Vitellius alle auf 69 datiert; die Referenzmatrix zeigt für
sie ausschliesslich `=` und sonst leere Zellen. Das ist keine Lücke im Port,
sondern das Verhalten des Originals.

Gespeichert wird nur die **erste** passende Relation. Ein Ereignis mit sich
selbst wird nicht bewertet (D-13).

### Deterministische IDs

```
id = "e" + base32( blake2s(f"{name}|{x}|{y}|{z}|{von}|{bis}", digest_size=8) )[:8]
```

Hängt nur an der eigenen AGT-Zeile, also stabil über Läufe, Maschinen und
Umsortierungen. Der führende Buchstabe ist nötig, weil Cypher-Variablennamen
nicht mit einer Ziffer beginnen dürfen — Java erzeugt den Hashid so lange neu,
bis das erfüllt ist.

Gehasht werden die **geparsten Zahlen**, jede in kanonischer Schreibweise —
`repr(float(...))`, also die kürzeste Zeichenkette, die wieder denselben Float
ergibt, seit Python 3.1 stabil. Eine ID benennt damit einen Punkt im CA-Raum mit
einem Datumsbereich, und `0.0810`, `0.081` und ` 0.081 ` sind derselbe Punkt.
Der Grund ist die CA-Phase: schriebe sie dieselben Koordinaten später mit vier
statt drei Nachkommastellen, würden bei einem Vergleich auf Zeichenebene
sämtliche Ereignisse im Repository umbenannt. Kanonisch heisst nicht unscharf —
`0.0811` bekommt eine andere ID.

Spalte 7 geht nicht ein, weil über das Floaten der Metadatenblock entscheidet
und nicht diese Spalte; die Zeilennummer auch nicht, damit Umsortieren die IDs
nicht neu vergibt. Beschlossen in S1, siehe A4.

**Achtung beim Vergleich mit `v1/`:** dort hat jede der sechs Dateien eigene
IDs. Golden-File-Tests müssen über `rdfs:label` beziehungsweise `content`
verknüpfen.

## S2 — Ausgaben ohne RDF

**Ziel:** Timeline, Graph, beide Matrizen, Cypher und die statischen Abbildungen.

**Uploads:** keine — die Golden Files liegen unter `tests/reference/`.

**Ergebnis:** `py/alligator/outputs/{timeline,graph,matrix,cypher,render}.py`,
dazu `outputs/files.py` für die Schreibkonventionen.

**Fertig, wenn:** die vier Dateien für `romanempire` gegen `v1/` bestehen und
zwei Läufe byte-identisch sind.

| Format | Datei | Anmerkung |
|---|---|---|
| Timeline | `<ds>_timeline.json` | vis.js-Items: `id`, `content`, `start`, `end`, `className`, `type`, `nn_start`, `nn_end` |
| Graph | `<ds>_graph.json` | `{nodes: [{id,label}], edges: [{from,to,label}]}` |
| Matrizen | `<ds>_matrix_allen.*`, `<ds>_matrix_dist.*` | Java liefert JSON-Arrays von Arrays; wir schreiben JSON **und** CSV — die Seite braucht JSON, die Auswertung CSV |
| Cypher | `<ds>.cypher` | `CREATE` / `MERGE` / `RETURN` |
| Abbildungen | `img/<ds>_{timeline,graph,matrix_allen,matrix_dist}.{svg,jpg}` | vier Ansichten, je zweimal; zusätzlich zur vis.js-Seite (A4) |

Farbregeln der Timeline, unverändert: `blue` = beide Enden fixiert, `orange` =
mindestens ein Ende über einen Nachbarn datiert, `red` = `b < a` nach der
Datierung. `a = b` ergibt zusätzlich `"type": "point"`.

Der Inhaltstext eines datierten Ereignisses lautet
`<name>-->` gefolgt von Anfangs- und Endnachbar, getrennt durch Komma, mit `*`
für ein fixiertes Ende. Bei zwei fixierten Enden steht nur der Name.

Zwei Stellen weichen hier bewusst von den Golden Files ab: die Cypher-Namen nach
D-02 (`CONTAINS` statt `DURINGi`) und die fehlenden Selbstrelationen nach D-13.
Beide gehören in den Testcode als ausdrückliche Ausnahme, nicht als
stillschweigend gelockerten Vergleich.

### Die Abbildungen

Vier Ansichten, jede einmal als SVG und einmal als JPEG mit 300 dpi aus
**einer** matplotlib-Figur — sonst können die beiden Fassungen auseinanderlaufen.
Das SVG ist die Archivfassung, das JPEG die, die sich überall einfügen lässt.

| Ansicht | Was sie zeigt |
|---|---|
| Timeline | ein Balken je Ereignis in Dateireihenfolge, in den drei Timeline-Farben; Punktereignisse als Raute |
| Graph | die Ereignisse auf einem Kreis, eine gebogene Kante je Relation, nach Allen-Zeichen eingefärbt, mit Legende. Keine Kantenbeschriftung — 68 Kanten tragen keine |
| Allen-Matrix | die Tafel als Farbfeld mit dem Zeichen in der Zelle, Hauptdiagonale leer (D-13) |
| Distanzmatrix | Heatmap mit Farbskala, Werte in den Zellen, solange die Matrix höchstens 20 Ereignisse hat |

Die Farben stammen nicht von uns. `CAA2026-alligator` zeichnet dieselben zwei
Ansichten für das Paper und hält in `py/viz/_prelude.py` fest, dass eine
Relation im Browser dieselbe Farbe haben muss wie im Druck. Übernommen sind
Palette, Abkürzungen, die Familienlegende und die graue Diagonale mit
Gedankenstrich. Zwei Dinge kommen hinzu, die dort nicht vorkommen können, weil
in jenen Daten jedes Clusterpaar in Beziehung steht: eine eigene, blassere
Füllung für ein Paar, das tatsächlich keine Relation hat — sonst läse sich die
Diagonale wie eine fehlende Antwort statt wie eine nicht gestellte Frage — und
in der Timeline ein Farbverlauf für ein Intervall mit einem datierten und einem
geschätzten Ende, das die Timeline-JSON zu schlichtem `orange` einebnet.

Byte-Gleichheit besorgt `py/wd_repro.py`, das Hausmodul der Familie, wortgleich
kopiert: es setzt `svg.hashsalt` auf `rcParamsDefault` statt auf `rcParams` —
sonst wirft ein späteres `plt.rcdefaults()` den Salt stillschweigend weg — und
`SOURCE_DATE_EPOCH=0`, sodass im SVG ein erkennbar synthetisches Datum steht
statt der Uhr. Lokal kommt dazu: Text als Pfade, damit die Datei nicht davon
abhängt, welche Schriften der Leser installiert hat, und das SVG wird **nicht**
von `savefig` geschrieben, sondern durch `outputs/files.py`. matplotlib öffnet
die Datei im Textmodus und schriebe unter Windows CRLF hinein, was
`.gitattributes` widerspricht und sie nach jedem Lauf als geändert erscheinen
liesse. Das ist die eine Stelle, an der dieses Repositorium etwas hat, das
`wd_repro` fehlt — gehört zurückgegeben.

Die Gleichheit gilt für einen installierten Satz von Versionen. Eine andere
matplotlib legt dieselbe Figur anders aus, ein anderes libjpeg komprimiert
anders — deshalb sind `matplotlib` und `pillow` in `requirements.txt` gepinnt.

**Erledigt am 2026-08-28.** `core.write()` schreibt die angeforderten Formate
und gibt zurück, was geschrieben wurde; `core.run()` ist nur noch die Schicht
darüber, die argparse auspackt. Geprüft gegen alle vier Golden Files von
`romanempire`, mit den zwei Abweichungen als benannte Ausnahmetabellen im
Testcode (`D_02_JAVA_NAMES` und der Diagonalfall) statt als gelockertem
Vergleich — eine dritte Abweichung fällt damit auf, statt durchzurutschen.
`ttl` und `amt` bleiben in `--formats` stehen und warnen, dass sie S3 sind.
Seit dem zweiten Referenzsatz aus `grapHNR23` wird der Cypher zusätzlich gegen
`potterlimes` geprüft, also gegen eine zweite Provenienz und die gewichteten
Achsen. 139 Tests.

## S3 — RDF

**Ziel:** die beiden Turtle-Ausgaben, gebaut mit rdflib und byte-stabil.
**Erledigt** am 2026-08-28.

**Ergebnis:** `outputs/turtle.py`, `outputs/rdf.py`, `outputs/amt.py`,
`vocab/amt_allen_axioms.ttl`, `tests/test_rdf.py`.

**Fertig, weil:** beide Dateien dieselben Tripel tragen wie die Referenz —
namensbasiert verglichen, jede Abweichung als benannte Tabelle in
`tests/test_rdf.py` —, die AMT-Datei die 921 Tripel der Allen-Axiome trägt und
drei Läufe in drei Prozessen byte-identisch sind. Die SHACL-Validierung durch
AMT.engine war zu diesem Zeitpunkt offen, weil deren Shapes nicht im Repo
liegen; sie ist mit S6 nachgeholt und besteht.
`test_the_axioms_are_the_ones_the_reference_carries` bleibt der Test, der ohne
die optionale Abhängigkeit läuft.

### Die Alligator-Datei

Je Ereignis: `a alligator:Alligator_Event` (D-15), `a time:Interval`,
`dc:identifier`, `rdfs:label`, `alligator:estimatedstart` / `estimatedend`,
`alligator:cax` / `cay` / `caz`, `alligator:startfixed` / `endfixed`; wo ein
Datum übernommen wurde zusätzlich `alligator:nfsn` / `nfen` mit dem Namen des
Nachbarn und `nfsnE` / `nfenE` mit seiner IRI (D-16). Danach die
Relationstripel über `time:`. In `romanempire` sind das 68 Relationen.

Die Literaltypen sind keine Ermessensfrage (D-06): das Vokabular schreibt sie
vor. `cax`, `cay`, `caz`, `estimatedstart` und `estimatedend` haben
`rdfs:range xsd:double`, `startfixed` und `endfixed` `xsd:boolean`, `nfsn` und
`nfen` `xsd:string`. Geschrieben wird die kürzeste Zahlform, die exakt
zurückliest — dieselbe Regel wie in `ids.normalise`, damit zwei Zeilen mit
gleicher ID auch gleiche Literale bekommen.

### Die AMT-Datei

Sie ist die Schnittstelle zu AMT.engine und wird deshalb an deren Format
ausgerichtet, nicht am Java-String:

- Knoten: `ae:<id> amt:instanceOf rgzm:Event` und `rdfs:label` (D-17).
- Kanten als Reifikation: `rdf:subject` / `rdf:predicate` / `rdf:object` plus
  `amt:weight` als `xsd:decimal`. Gewicht `0.99`, wenn beide Enden des Subjekts
  fixiert sind, sonst `0.95`. In `romanempire`: 61-mal `0.99`, 7-mal `0.95` —
  die sieben sind die Relationen mit `DomitianConsulate2` als Subjekt.
- Prädikate sind die Allen-Zeichen als Rollen, mit den Ersetzungen
  `<`→`b`, `>`→`a`, `=`→`e`.
- Die Axiome kommen wörtlich aus `vocab/amt_allen_axioms.ttl`: 921 Tripel,
  1 `amt:Concept`, 31 Rollen, 28 `InverseAxiom`, 126 `RoleChainAxiom`, 31
  `SelfDisjointAxiom`, 6 `DisjointAxiom`. Abschnittskommentare und Layout der
  veröffentlichten Datei bleiben stehen, damit ein Diff gegen eine bestehende
  AMT-Datei lesbar bleibt.
- Das allgemeine AMT-Vokabular (`amt:Concept rdfs:subClassOf rdfs:Class` und
  die zwölf Tripel daneben) wird **nicht** mitgeschrieben; AMT.engine lädt
  `ontology/amt.ttl` selbst. Genau diese dreizehn Tripel sind der ganze
  Unterschied zwischen unserer Vokabeldatei und dem Java-Block.

**Entschieden:** die alte zweistellige Form `amt:antecedent1` / `antecedent2`
bleibt. AMT.engine nimmt sie ausdrücklich an, die n-äre `amt:antecedents`-Liste
ist nur empfohlen, und 126 Axiome umzuschreiben ändert eine veröffentlichte
Datei ohne Not. Die Frage gehört auf die Engine-Seite; kommt sie von dort
zurück, ist es eine Ersetzung in einer statischen Datei und kein Codeeingriff.

### Kanonisches Turtle

**Gemessen, nicht geraten.** `rdflib.Graph.serialize` scheidet aus: derselbe
Graph mit Blank Nodes, dreimal in drei Prozessen serialisiert, ergibt drei
verschiedene SHA-256. Ohne Blank Nodes ist die Ausgabe stabil, aber das ist ein
Implementierungsdetail, das rdflib nirgends zusagt — und die AMT-Datei sind 68
Blank Nodes.

Deshalb `outputs/turtle.py`: der Graph wird weiter mit rdflib gebaut, rdflib
maskiert und kürzt auch die Terme, aber das Byte-Layout kommt von uns. Ein
Tripel pro Zeile, Subjekt wiederholt, Reihenfolge der AGT-Datei statt Sortierung
— wie in jeder anderen Ausgabe —, Blank-Node-Labels aus Subjekt, Rolle und
Objekt (D-12). Jedes Dokument parst am Ende seine eigene Ausgabe zurück und
vergleicht sie per `isomorphic` mit dem Graphen, aus dem es gebaut wurde; ein
Layoutfehler fällt beim Schreiben auf und nicht beim Lesen.

Der Test dafür startet drei Subprozesse mit verschiedenem `PYTHONHASHSEED`.
Zwei Läufe im selben Interpreter hätten das Problem nie gezeigt.

## S4 — GitHub Pages

**Ziel:** die Timeline und die übrigen Ansichten laufen ohne Server aus den
erzeugten Dateien.

**Uploads:** `alligator-app.zip` — die Front-End-Dateien liegen noch nicht im Repo.

**Ergebnis:** `docs/` und `py/build_docs.py`.

**Fertig, wenn:** die Seite auf GitHub Pages die Timeline von `romanempire`
zeigt und `python py/main.py docs` sie aus `output/` neu baut.

`alligator-app` rendert die Timeline bereits aus einem JSON-Array; zu ändern ist
allein die Herkunft. Aus

```javascript
$.ajax({ type: "POST", url: API_URL + selValue + "/", data: csvData, … })
```

wird ein `fetch` auf `data/<dataset>/timeline.json`. Damit entfallen API-URL,
CORS und das Upload-Formular.

Vendor-Dateien (vis.js, jQuery, CodeMirror, Bootstrap, Cairo, FontAwesome)
wandern unverändert mit ihren Lizenzen nach `docs/vendor/`; `alligator-app` ist
MIT. Ein Datensatz-Umschalter, sobald mehr als einer vorliegt. Links auf die
Turtle- und Cypher-Dateien in `output/`.

**Zu entscheiden.** Ein reiner Client-Modus, der ein hochgeladenes AGT im
Browser rechnet, hiesse den Algorithmus ein zweites Mal in JS zu halten.
Vorschlag: nein — die Seite ist ein Betrachter für abgelegte Ergebnisse.

**Zu entscheiden, aus S6c geerbt.** Ob die Seite den reasonierten AMT-Graphen
mit anzeigt. Tut sie es, brauchen wir die fertige `*.html` der Engine nicht und
sie bleibt ignoriert; tut sie es nicht, ist sie die einzige Ansicht des
Reasoning-Ergebnisses und gehört ins Repo. Die vier Datendateien der Engine
liegen ab S6c ohnehin unter `output/<ds>/amt/` bereit, `reasoned.ttl` und
`.edges.csv` sind beide lesbar genug für eine vis.js-Ansicht.

### Stand — erledigt 2026-12-07

`py/build_docs.py` kopiert je Datensatz die Dateien, die die Seite zeigt oder
zum Download anbietet, nach `docs/data/<ds>/` (gleiche Namen wie in
`output/<ds>/`) und schreibt `docs/data/index.json`. `index.html`, `assets/`
und `vendor/` sind geschrieben, nicht erzeugt. Die Seite lädt per `fetch`, hat
einen Datensatz-Umschalter und neun Ansichten (Timeline, Graph, beide Matrizen,
Alligator-Turtle, AMT-Turtle, reasonierter AMT-Graph, Cypher, Downloads).
Geprüft in Headless-Chrome für beide Datensätze und alle Ansichten, ohne
Konsolenfehler und ohne Netzzugriff. Beide ausstehenden Entscheidungen sind
gefallen (A4): kein Client-Modus, und der reasonierte Graph wird von der Seite
selbst gerendert; die Engine-`*.html` bleibt ignoriert.

Abweichung vom Plan oben: jQuery, `jquery.csv`, Bootstrap und Font Awesome
wandern **nicht** mit, weil die Seite ohne sie auskommt. Eine Datei, die niemand
lädt, ist nur Pflegeaufwand.

### S4b — Viewer im Stil der Organisation, Visualisierungen, Upload — erledigt 2026-12-07

**Beschlossen (A4, ersetzt dort „kein Client-Modus"):** Die Seite übernimmt die
Optik der Familie (`palette.css`, `site.css`, `site.js`, Roboto, hell/dunkel,
EN/DE, Kopf wie bei `amt-engine`), und zwar als **Kopie**, nicht als Link. Ein
hochgeladenes AGT wird im Browser gerechnet: Pyodide führt dasselbe Paket aus
wie die Kommandozeile (`alligator.web.transform_json`), den Algorithmus gibt es
nicht ein zweites Mal in JS. Ein Repo, die Namen bleiben; alle URLs zeigen auf
`alpaca-fair-framework`.

**Ansichten.** Timeline in zwei Varianten (Balken mit schraffiertem, aus dem
Nachbarn datierten Ende; Zeilen mit den CA-Koordinaten daneben, per Umschalter),
Allen-Graph mit Filter je Relationsgruppe und drei Layouts, beide Matrizen als
Heatmaps, CA-Plot, mit Timeline und Graph über Hover verknüpft. **Jede Abbildung**
lässt sich als SVG und als PNG (mindestens 3200 px) laden und im Vollbild zeigen.
Die klassische vis-Timeline ist entfallen.

**Neu.** `events` als achtes Ausgabeformat (`<ds>_events.json`), `alligator.web`,
`docs/data/alligator-engine.zip` (deterministisch: ZIP_STORED, festes Datum, sortierte
Namen), `index.json` Format 2 mit `package` und `version`.

**Grenzen.** Pyodide kommt von jsDelivr, rdflib über micropip von PyPI; offline
läuft nur die Betrachtung. Die reasonierten AMT-Ansichten gibt es für Uploads
nicht (sie brauchen AMT.engine). In PNGs fehlt Roboto (Canvas lädt keine
Webfonts), es greift die Systemschrift. Der Pyodide-Pfad wurde in Headless-Chrome
mit lokalem Pyodide und lokalen rdflib-Wheels geprüft, micropip selbst und die
CDN-Adresse nicht (im Sandkasten gesperrt).

**Weiter offen (Teil D):** Rest von S7 (Release, Zenodo), S9. D-26, das Hextupel
und S5 sind mit Patch 3 erledigt (unten).

### S4c — Patch 3: klassische Timeline, zwei Schritte, Herkunftsangaben — erledigt 2026-12-07

- **Klassische vis-Timeline** wieder da, als dritter Modus („Classic (zoom)")
  neben Balken und Zeilen mit CA. Der Figure-Export des klassischen Modus ist
  das Balkendiagramm, offscreen gezeichnet.
- **CA-Bild** neu: überlappungsfreie Beschriftung, dazu eine **3D-Variante**
  (SVG, per Zeigerziehen drehbar, Export über `Figure.fromChart`).
- **Zwei Schritte im Browser**, wie auf der ADP-Seite: Schritt 1 Zähltabelle und
  Datierungen → CA → AGT (Format Liste/Matrix, Feldtrenner, Texttrenner, Kopfzeile,
  Typ/Unit vertauschen, Minimum für Types/Units), Schritt 2 AGT → Alligator.
  Beides rechnet in Pyodide (`alligator.web.ca_json`, `transform_json`); das
  Ergebnis ist byteweise das der Kommandozeile (geprüft in Pyodide unter Node).
- **Umbenennung** `alligator-py` → `alligator-engine` (Repo, Paket, ZIP der Seite).
- Beschlüsse: **D-27** Hextupel, **D-28** Herkunftsangaben, **D-26** erledigt.



## S5 — Korrespondenzanalyse

**Ziel:** ein eigenständiges Python-Skript, das aus einer Zähltabelle und einer
Datumsliste ein AGT-File erzeugt und dabei dem Ergebnis der ADP-Seite nahekommt.

**Uploads:** `alligator-ca.zip` — das R-Skript liegt noch nicht im Repo.

**Ergebnis:** `py/ca/ca.py`, die Phase `ca` in `main.py`, Testdaten unter
`data/<dataset>/`.

**Fertig, wenn:** `python py/ca/ca.py data/romanempire/romanempire.csv --dates
data/romanempire/dates.csv --out data/romanempire/romanempire.agt` ein AGT-File
schreibt, das die Alligator-Phase ohne Nacharbeit verarbeitet, und die
Koordinaten den ADP-Werten in der Grössenordnung der dritten Nachkommastelle
entsprechen.

### Vorlage

`alligator-ca/R/2021-05-27_ca_script.R` von Allard Mees — die Fassung, die auf
<https://www4.leiza.de/adp/> unter „Korrespondenzanalyse" läuft. Sie ist die
Referenz, nicht `ca_script.R` (das ist Sophie C. Schmidts Umbauversuch mit dem
`ca`-Paket statt FactoMineR).

Alles andere in `alligator-ca` war ein Versuch, der nie ganz funktioniert hat,
und wird nicht nachgebaut.

### Was das Skript tut

1. Langtabelle einlesen: drei Spalten `zeile`, `spalte`, `anzahl`.
2. Zur Kontingenztafel drehen, fehlende Kombinationen als 0.
3. Korrespondenzanalyse, drei Dimensionen.
4. Koordinaten mit `dates.csv` über den Namen verbinden.
5. AGT schreiben: Floating-Wert, `#true`, die drei Eigenwerte, `#data`, dann
   sieben TAB-getrennte Spalten.

Die CA selbst sind rund vierzig Zeilen numpy und stehen im README ausgeschrieben:

```
P = N / N.sum()                          Korrespondenzmatrix
r = P.sum(axis=1);  c = P.sum(axis=0)    Zeilen- und Spaltenmassen
S = (P - r⊗c) / sqrt(r⊗c)                standardisierte Residuen
U, d, Vᵀ = svd(S)                        Singulärwertzerlegung
eig = d²                                 Eigenwerte = Trägheiten je Achse
F = U·diag(d) / sqrt(r)                  Hauptkoordinaten der Zeilen
G = V·diag(d) / sqrt(c)                  Hauptkoordinaten der Spalten
```

Kein `prince` (A4). Vierzig nachlesbare Zeilen sind einer Abhängigkeit
vorzuziehen, deren Konventionen man ohnehin gegen FactoMineR prüfen müsste.

### Befund: die Rekonstruktion trägt

Gegenprobe am 2026-08-28, `romanempire.csv` gegen `romanempire.agt`, Zeilen- und
Spaltenkoordinaten aus einem Lauf des obigen Verfahrens:

| Name | AGT x | berechnet | AGT y | berechnet | AGT z | berechnet |
|---|---|---|---|---|---|---|
| fruehkaiserzeitlich | −0,2660 | −0,2108 | 0,2530 | 0,2647 | 0,0072 | 0,0067 |
| 2ndHalfFirstCentury | 0,1235 | 0,0703 | −0,4078 | −0,4207 | −0,0481 | −0,0479 |
| Usurpator | 2,3415 | 2,1726 | 0,5180 | 0,4113 | 0,0610 | 0,0611 |
| Galba | 1,3550 | 1,3883 | 0,3500 | 0,2437 | 0,0580 | 0,0580 |
| Vespasian | 0,0810 | 0,0749 | −0,1420 | −0,1566 | −0,1450 | −0,1459 |
| Titus | −0,1320 | −0,1440 | −0,2240 | −0,2233 | −0,1790 | −0,1798 |
| Domitian | −0,1430 | −0,1612 | −0,2960 | −0,2939 | 0,1180 | 0,1194 |
| Trajan | −0,4230 | −0,3772 | 0,5490 | 0,5711 | 0,0170 | 0,0133 |
| **Vitellius** | **2,2780** | **1,3883** | 0,1590 | 0,2437 | 0,0560 | 0,0580 |
| DomitianConsulate2 | −0,2646 | −0,3303 | −0,8560 | −0,8416 | 1,0336 | 1,0421 |

Vier Schlüsse daraus:

- **Das Verfahren stimmt.** Die dritte Achse trifft bis auf die vierte
  Nachkommastelle, die zweite meist auf 0,01. Es sind Hauptkoordinaten, keine
  Standardkoordinaten — sonst läge ein Faktor √λ ≈ 0,49 dazwischen.
- **Die Vorzeichen der ersten beiden Achsen sind gedreht.** In der Tabelle ist
  das bereits korrigiert; roh liefert numpy sie gespiegelt. Das ist genau der in
  A4 vorgesehene Fall und der Grund für eine feste Konvention.
- **Das AGT enthält Zeilen *und* Spalten.** Die vier Kontexte
  (`fruehkaiserzeitlich`, `2ndHalfFirstCentury`, `Usurpator`,
  `DomitianConsulate2`) sind Zeilen der Tafel, die acht Kaiser sind Spalten, und
  alle zwölf stehen im AGT. Das R-Skript nimmt mit `get_ca_col` **nur die
  Spalten**. Die Auswahl muss also ein Parameter sein.
- **`romanempire.csv` ist nicht die Quelle von `romanempire.agt`.** In der
  abgelegten CSV hat Vitellius dasselbe Profil wie Galba und Otho und bekommt
  deshalb identische Koordinaten; im AGT liegt Vitellius bei 2,2780 statt 1,3550.
  Eine Zählung weicht ab. Die Abnahme kann also nicht „CSV rein, AGT raus"
  lauten — sie muss gegen einen ADP-Lauf mit bekannter Eingabe gehen.

### Parameter

Alles, was das R-Skript hartkodiert, wird ein Schalter. Positional der Pfad zur
Zähltabelle, alles Weitere optional mit Vorgaben:

| Schalter | Vorgabe | Wirkung |
|---|---|---|
| `counts` (positional) | — | Langtabelle mit drei Spalten |
| `--dates PATH` | `dates.csv` neben `counts` | Datumsliste |
| `--out PATH` | `<counts-stem>.agt` | Zieldatei |
| `--sep` | `\t` | Trennzeichen der Zähltabelle |
| `--dates-sep` | `,` | Trennzeichen der Datumsliste |
| `--header / --no-header` | erkannt | `ca_potterlimes.csv` hat eine Kopfzeile, `romanempire.csv` nicht |
| `--coords {col,row,both}` | `both` | welche Punkte ins AGT gehen. `col` ist das R-Verhalten, `both` das, was `romanempire.agt` zeigt |
| `--dims` | `3` | Zahl der Achsen; das AGT-Format kennt genau drei |
| `--floating-value` | `9999` | Metadatenzeile 1 |
| `--weights {eigen,equal}` | `eigen` | Metadatenzeile 3: Eigenwerte oder `1.0\|1.0\|1.0` |
| `--sign-convention {maxabs,lapack,none}` | `maxabs` | Vorzeichenfestlegung, siehe unten |
| `--precision` | `4` | Nachkommastellen der Koordinaten |
| `--drop-unmatched / --strict` | drop + Warnung | Punkte ohne Datumszeile |

### Vorzeichenkonvention

Singulärvektoren sind vorzeichenunbestimmt; R und numpy liefern die Achsen
regelmässig gespiegelt, wie die Gegenprobe oben zeigt. Auf die
Alligator-Ergebnisse wirkt sich das **nicht** aus — Distanzen sind unter einer
Spiegelung invariant, und nur Distanzen gehen in die Datierung ein. Auf die Bytes
des AGT wirkt es sich sehr wohl aus, und damit auf jeden Diff.

`maxabs`: je Achse wird das Vorzeichen so gewählt, dass die betragsgrösste
Koordinate positiv ist. Deterministisch, unabhängig von der LAPACK-Version,
und in der Gegenprobe hätte es genau die beobachtete Spiegelung geheilt.

`lapack` (seit Patch 7): die Vorzeichen, die R (und damit die ADP-Seite) liefert.
R und numpy rufen dieselbe LAPACK-Routine (`dgesdd`); das Vorzeichen hängt vom
Rechenweg ab und folgt keiner einfachen Regel (die beste Näherung, „erste Zeile
negativ", trifft nur in 73 % der Fälle). Deshalb wird gerechnet wie bisher und nur
das Vorzeichen jeder Achse am numpy-SVD ausgerichtet. Ohne numpy fällt der Lauf auf
`maxabs` zurück, sagt es in den Warnungen und schreibt die tatsächlich benutzte
Konvention ins Protokoll. Auf der Seite ist `lapack` die Vorgabe (lädt numpy),
auf der Kommandozeile bleibt `maxabs` die Vorgabe, damit die eingecheckten Dateien
nicht von der Umgebung abhängen.

### Metadatenzeile 3, geklärt

Die Frage aus dem ersten Entwurf — Eigenwerte oder Varianzanteile — ist
gegenstandslos. In das Distanzmodell geht nur das Verhältnis ein (`w₂ = d₂/d₁`),
und weil der Varianzanteil `pctᵢ = eigᵢ / Σeig · 100` ist, sind beide Verhältnisse
**identisch**. Wir schreiben die Eigenwerte, weil sie die primäre Grösse sind, und
halten es im README fest.

Damit ist auch der Fehler im R-Export benennbar: `write.table` schreibt drei
Zeilen mit je drei Spalten (`eig|pct|kumuliert`), eine je Dimension. Der
Java-Parser teilt die Metadaten an `#` und nimmt `meta[3]` — das ist die **erste
dieser Zeilen**, also `eig₁|pct₁|kum₁`. Er liest den Eigenwert der ersten Achse
und zweimal einen Prozentwert als Gewichte der zweiten und dritten. Gebraucht
wird eine Zeile mit drei Eigenwerten, wie sie die von Hand erstellte
`ca_3Dcoordinates_4_2.agt` mit `#0.365|0.149|0.145` zeigt.

### Warum die Phase überhaupt existiert

Der R-Export ist nachweislich unbrauchbar. `alligator-ca/export/SinkCAValues.agt`
entsteht über `sink(print(...))` und ist deshalb Festbreitentext mit
umgebrochenen Spalten:

```
              name           x           y           z  von
          AlbLimes  0.08790414  0.44748958  1.63639857   97
…
 bis    fixed
 260    fixed
```

Keine Tabulatoren, `bis` und `fixed` stehen unter der Tabelle statt daneben,
dazu der Metadatenfehler von oben. Deshalb ist die funktionierende
`ca_3Dcoordinates_4_2.agt` von Hand entstanden. Sophies letzte Zeile im Skript
benennt es: *„für sowas braucht man python."*

### Offen

- **Gegen welchen ADP-Lauf wird abgenommen?** Das ist die einzige Abhängigkeit
  dieses Plans, die verfallen kann, und sie sollte eingesammelt werden, bevor
  S5 an der Reihe ist — dieselbe Sorte wie die Golden Files vom Java-Dienst:
  solange die Seite steht, ist es eine Viertelstunde. Gebraucht wird ein Paar
  aus Eingabetabelle und ADP-Ergebnis, das nachweislich zusammengehört —
  `romanempire.csv` und `romanempire.agt` tun das nicht. Am einfachsten ein
  frischer Lauf auf der ADP-Seite mit einer Datei, die wir behalten.
- **Wie nahe ist nahe genug?** Vorschlag: gleiche Vorzeichen nach Konvention,
  Abweichung je Koordinate unter 0,01, gleiche Reihenfolge der Achsen. Als Test
  formulieren, nicht als Gefühl.
- **Bleibt `alligator-ca` bestehen?** Solange die ADP-Seite darauf läuft, ja.
  Ein Umzug der ADP-Seite ist keine Frage dieses Repos.

### Stand S5 — erledigt 2026-12-07

- `py/alligator/ca.py` (neu) rechnet die Korrespondenzanalyse **in reinem Python**,
  ohne numpy, damit die Seite in Pyodide nichts Zusätzliches lädt: Massen,
  standardisierte Residuen, Eigenzerlegung der kleineren Gram-Matrix (Jacobi),
  Hauptkoordinaten, Vorzeichen „grösster Betrag positiv". Gegen numpy auf
  2,5e-13 genau; die Konventionen sind die von FactoMineR (`CA`), dem Vorbild in
  Allards R-Skript.
- Die Einstellungen der ADP-Seite sind Parameter (Kommandozeile und Browser):
  Format Liste/Matrix, Feldtrenner, Texttrenner, Kopfzeile, Typ/Unit
  vertauschen, Minimum für Types und Units (iteriert bis stabil), doppelte Paare
  (`last` wie im R-Skript oder `sum`), welche Punkte geschrieben werden,
  Vorzeichen, Gewichte, Nachkommastellen, Platzhalter. Probe: Minimum 2/2 auf
  den Potter-Limes-Zählungen ergibt 533 → 396 Einträge, 128 Types, 10 Units —
  genau die Zahlen des ADP-Screenshots.
- **Kein ADP-Referenzpaar.** Die committeten AGT-Dateien stammen aus anderen
  Eingaben; ein Paar aus Tabelle und ADP-Ergebnis, das zusammengehört, liegt
  nicht vor. Abnahme daher: numpy-Vergleich, die ADP-Filterzahlen und innere
  Konsistenz, nicht Zeile für Zeile gegen die ADP-Seite.
- Das R-Skript schreibt nur Spaltenkoordinaten und hat einen Fehler bei den
  Metadaten (die Zeile Eigenwert/Prozent/kumuliert wird als Gewichte gelesen);
  beides ist hier nicht übernommen.
- Die Phase schreibt nach `output/<ds>/<ds>_ca.agt` und überschreibt so nie die
  committeten, aus anderen Eingaben stammenden `data/<ds>/<ds>.agt`.

### D-27 — Hextupel; D-28 — Herkunftsangaben der CA

**D-27.** Jede Allen-Relation der AMT-Datei trägt jetzt `fw:hasType` und
`fw:hasMethod`. Zwei bekannte Enden (beide Ereignisse in der Datei datiert):
`fw:Certainty`, Gewicht 1.0, Methode `alligator:GivenInFile`. Sonst:
`fw:Uncertainty`, Gewicht wie bisher (0.99 / 0.95), Methode
`alligator:NearestFixedNeighbour`. Halbintervall-Relationen bleiben ohne Typ
(Gewicht 0.99 beruht auf gegebenen Daten, würde bei `Certainty` aber AMT-W206
auslösen). **Folge:** Gewicht 1.0 statt 0.99 weicht vom Java-Original ab; die
Vergleiche mit den Goldenfiles prüfen deshalb die Relationen ohne Gewicht, und
ein eigener Test prüft Gewicht und Hextupel.

**D-28.** Was zwischen Zähltabelle und AGT entschieden und verworfen wurde, geht
nicht verloren: ein JSON-Protokoll (SHA-256 beider Eingaben, Einstellungen,
Eigenwerte, verworfene Types/Units/Punkte) steht am Ende der AGT-Datei unter
`#provenance`, wird von `agt.parse` gelesen, liegt als `<ds>_ca.json` und
`<ds>_ca.ttl` (PROV-O) daneben und steht, wenn vorhanden, auch im Alligator-Turtle
(`prov:wasGeneratedBy` an jedem Ereignis). Kein Zeitstempel, damit dieselbe
Eingabe dieselben Bytes schreibt. **Grenze:** der Java-Alligator liest
streng positionell und stolpert über die Zeile `#provenance`; dafür gibt es
`--no-provenance`. Vokabular: `py/alligator/vocab/ca_provenance.ttl` (Fragment
für das LADO-Modul, S9).

### Referenz-Repositorien

`leiza-rse/alligator-ca` (R-Skripte), `alligator-mt-data` (Originalausgaben und
Kaiser-Methodentest), `alligator-format` (Formatbeschreibung, Beispiel-AGTs),
`amt-limes` (Limes mit Nordseeküste). Sie wurden gelesen, nicht eingebunden.

### Offen für S9

Die Konsolidierung des LADO-Namensraums braucht Entscheidungen, die nicht im
Code liegen (siehe A9): welche Datei Kern wird, wohin `semi_intervals.ttl` und
`ca_provenance.ttl` ziehen, und wer die IRIs vergibt.

### S4d — Patch 4: Methodentest, AGT-Format, leerer Start — erledigt 2026-12-07

- **Zwei Unterseiten.** `docs/method-test.html` zeigt den Kaiser-Methodentest mit
  den heutigen Werkzeugen (Zeitleiste in drei Modi, Graph, Matrizen, CA in 2D und
  3D, Turtle, AMT) für das feste Datenset `romanempire` und bietet die
  Java-Originale (v1) zum Herunterladen an. `docs/format.html` beschreibt das
  AGT-Format, die Erweiterung `#provenance`, bietet die Beispiele an und prüft
  eine Datei im Browser (`alligator.web.check_json`, Pyodide). Beide Seiten
  benutzen dieselben Dateien wie die Startseite (`app.js` mit `data-dataset` am
  `body`, `format.js`).
- **Originale im Repo.** `reference/alligator-mt-data/` (v1: Java-Ergebnisse und
  Zähltabelle, v2: AGT, Lizenz ODC-BY) und `reference/alligator-format/` (die
  beiden Beispiel-AGT, `CITATION.cff`), jeweils mit einer README, die den
  Upstream-Commit nennt. Ein Test hält fest: `v2/romanempire.agt` und
  `v1/alligator_re_ca.csv` sind byteweise `data/romanempire/romanempire.agt` und
  `counts.csv`.
- **Startseite leer.** Kein Datensatz ist vorgewählt; die Auswahl hat einen
  Platzhalter, die Karte „Ausgabe" (Ansichten) erscheint erst nach der Wahl und
  steht **hinter** den Schritten 1 und 2. Beispiele für Schritt 1 (Zählungen mit
  Datierungen) und Schritt 2 (AGT) sind wählbar; sie kommen aus
  `docs/data/examples/`, das `build_docs.py` aus `data/` und `reference/` füllt.
- **Klassische Timeline:** ein Ereignis je Zeile, der Name steht in der linken
  Spalte statt im Balken. **3D-CA:** kugelig schattierte Punkte, grössere
  Projektion.
- **Offen:** die Seiten wurden in Headless-Chrome geprüft (leerer Start, Wahl,
  Classic, 3D, Beispiel, beide Unterseiten), das Pyodide-Laden über micropip und
  das CDN weiterhin nicht (Sandkasten).

### S4e — Patch 5: Kopfzeile, Schritte als Tabs, ALLEN_GROUP — erledigt 2026-12-07

- **Fehler behoben.** Patch 3 hatte in `charts.js` die Definition `ALLEN_GROUP`
  verloren; Allen-Graph und Semi-Intervall-Matrix zeigten „ALLEN_GROUP is not
  defined" (Startseite und Methodentest). Wieder eingesetzt; ein Test prüft, dass
  die Namen definiert sind, die `charts.js` benutzt. Lehre: die Browserprüfung
  muss **jede** Ansicht öffnen, nicht nur Zeitleiste und CA.
- **Kopfzeile.** Marke „ALLIGATOR.ENGINE" in Grossbuchstaben; Alpaka FAIR
  Framework, Methodentest und AGT-Format als Schaltflächen wie Sprache und Modus.
  GitHub, PRIMER und AMT.engine stehen in der Fusszeile.
- **Zwei Schritte als Tabs** („1 Korrespondenzanalyse → AGT", „2 AGT → Alligator
  und AMT"); die Karte ist auf Startseite und Methodentest immer sichtbar. Der
  Methodentest startet mit Zählungen und Datierungen der Kaiser; ein eigener Lauf
  trägt bei gleichem Namen das Suffix `_mine`, ein Knopf führt zurück zu den
  eingecheckten Kaisern.
- **Beispieldateien** in `docs/data/examples/` haben immer LF.
- **Offen:** der CA-Lauf im Browser (Pyodide über CDN/micropip) ist hier weiter
  nicht geprüft.

### S4f — Patch 6: Berechnungen und Plots nach der CA — erledigt 2026-12-07

- **Wie beim ADP nach „Einstellungen übernehmen".** Nach dem Lauf von Schritt 1
  zeigt die Seite 2D (Achsen wählbar, Anteil der Achse in der Beschriftung) und 3D
  (drehbar) mit Types und Units in zwei Farben, SVG/PNG-Export, und die
  Berechnungen als Text mit Download (`<name>_ca.txt`). Das gilt auch ohne
  Datierungen (dann steht die Vorlage im Feld und der AGT-Teil bleibt verborgen).
- **`alligator.ca.report`** schreibt den Text: Einstellungen, Datenmatrix nach den
  Minimalbedingungen, Hauptträgheiten mit Prozent und Scree, Zeilen und Spalten
  mit mass, qlt, inr und je Achse Koordinate, cor, ctr (je Tausend, wie das
  R-Paket `ca`), die 3D-Koordinaten im ADP-Format und die eingelesene Datei.
  Kein Zeitstempel, kein Pfad. Geprüft gegen den ADP-Lauf auf potterlimes
  (Minimum 4 / 2): Eigenwerte, Gesamtträgheit 0.711290 und die Zeile „Germanus i"
  stimmen; Unterschiede: qlt zählt über die drei gezeigten Achsen (ADP: zwei) und
  die Vorzeichen folgen `sign = maxabs`.
- **`alligator.ca.plot_data`** liefert die Punkte und die Achsenanteile; `web.ca`
  gibt beides mit zurück. Die CLI schreibt `output/<ds>/<ds>_ca.txt` neben AGT,
  JSON und Turtle (die drei anderen bleiben byteweise gleich).
- **Offen:** die Pyodide-Strecke im Browser ist weiter nicht hier geprüft; der
  Browsertest ersetzt nur `Upload.ca` durch die echten Python-Antworten.

### S4g — Patch 7: ADP als Referenz — erledigt 2026-12-07

- **„Einstellungen anwenden".** Vor der Berechnung zeigt Schritt 1 die Tabelle der
  ADP-Seite: Zeilennummer, Zeile der Datei (gelb), Zellen mit den Einstellungen
  (Überschrift blau, verwendet grün, wegen Minimalbedingungen verworfen orange,
  keine Zahl rot, von einer späteren Zeile überschrieben grau) und die Zähler
  (alle Einträge, verbleibende Einträge, Types, Units, Minimum). Python:
  `alligator.ca.preview`, `web.ca_preview(_json)`. Auf dem ADP-Beispiel (potterlimes,
  4 / 2) 533 → 180 Einträge, 37 Types, 8 Units, Zeilen 2–5 orange, Zeile 6 grün.
- **Bericht wie beim ADP.** Zeilen und Spalten mit den ersten zwei Achsen (qlt über
  zwei Achsen, als gerundete Summe), Reihenfolge nach erstem Auftreten in der Datei
  (die AGT-Dateien bleiben sortiert), Koordinaten der Types mit vier, der Units mit
  drei Nachkommastellen. Gegen die ADP-Ausgabe geprüft: alle 37 Zeilen und 8 Spalten
  der beiden Tabellen sind Zahl für Zahl gleich, ebenso die Eigenwerte und die
  3D-Koordinaten. Vorzeichen: siehe `lapack` oben.
- **Kugeln.** Radius nach Punktzahl (6 bis 3), 3D-Kugeln etwa halb so gross, nahe
  grösser als ferne.
- **Offen:** die Pyodide-Strecke, jetzt auch das Laden von numpy (`loadPackage`),
  ist hier nicht geprüft; schlägt es fehl, fällt die Analyse auf `maxabs` zurück und
  sagt es.

### S4h — Patch 9: Ansichten und Schritt 3 — erledigt 2026-12-07

- **Korrespondenzanalyse als eigener Tab** (2D/3D umschaltbar, 3D mit Mausrad-Zoom und
  Doppelklick-Reset, Kugeln mit Verlauf); das Seitenfenster neben Zeitleiste, Graph
  und Matrizen entfällt. Der Farbverlauf der Kugeln hat je Plot eine eigene id (eine
  doppelte id in einer versteckten oder geklonten Kopie malte nicht, im Vollbild fehlte
  die Schattierung).
- **Allen-Graph mit Fokus.** Ohne Auswahl sind alle Kanten blass und ohne Beschriftung;
  ein Klick auf einen Knoten zeigt nur seine Relationen, beschriftet; Klick auf den
  Hintergrund hebt es auf.
- **Matrizen** nach Beginn (Vorgabe) oder Name sortiert, Zeile und Spalte unter dem
  Zeiger markiert.
- **Schritt 3: AMT.engine im Browser.** `web.amt(_json)` führt `amt.runner.run_all` über
  das AMT-Turtle eines Datensatzes aus (minimal oder Entailment, mit SHACL oder ohne);
  die Engine reist als `docs/data/amt-engine.zip` (gebaut aus dem installierten `amt`,
  nur wenn es installiert ist; der Tab erscheint nur, wenn der Index `amt_package`
  nennt). `pyshacl` kommt per micropip; schlägt das fehl, läuft die Engine ohne SHACL und
  sagt es. `pyvis` wird durch eine Attrappe ersetzt (kein HTML-Export). Auf der
  Kommandozeile gegen die eingecheckten `amt/`-Dateien geprüft: `reasoned.ttl`,
  `.cypher`, `nodes.csv`, `edges.csv` byte-gleich.
- **Offen:** die Pyodide-Strecke (micropip, pyshacl, Engine-ZIP) ist hier nicht geprüft;
  die Ergebnisse von Schritt 3 erscheinen noch nicht als Ansichten, nur als Downloads
  und Bericht.

### S4i — Patch 10: Schritt 2 → 3 und AMT Explorer — erledigt 2026-12-07

- Unter der Ausgabe von Schritt 2 steht für eigene Datensätze die Schaltfläche „Weiter mit
  Schritt 3"; sie öffnet Schritt 3 mit diesem Datensatz und startet die AMT.engine sofort. Während
  des Laufs zeigt ein Hinweis mit Drehsymbol, dass gearbeitet wird.
- **AMT Explorer** (`docs/amt-explorer/`): eine Kopie des Explorers der amt-engine (Commit
  `dd076da`), unverändert bis auf `index.html` (Pfade, zwei Skriptzeilen) und `handoff.js`. Die
  Seite legt das AMT-Turtle unter `localStorage["alligator.amt.handoff"]` ab; der Explorer liest
  es statt seines Beispiels. Er erscheint in Schritt 3 eingebettet und lässt sich in einem neuen
  Tab öffnen. Gezeigt wird das **eingegebene** Turtle (`<ds>_amt.ttl`); „Reasoning" im Explorer
  schlussfolgert selbst. Das `reasoned.ttl` der Python-Engine liest der Explorer nicht (N3
  bricht in Zeile 19 ab) und bleibt ein Download. Lizenzen: `docs/vendor/LICENSES.md`.
- **Offen:** Pyodide-Strecke von Schritt 3 weiter ungeprüft.

### S4j — Patch 11: Schaltflächen und Changelog — erledigt 2026-12-07

- Die Schaltflächen von Schritt 3 („AMT.engine ausführen", „AMT Explorer in einem neuen Tab
  öffnen") und unter Schritt 2 („Weiter mit Schritt 3") haben den Stil von Schritt 1 (`btn-s`,
  Hauptaktion mit `on`). Der Explorer-Link ist eine Schaltfläche.
- In Schritt 3 ist die Ausgabe von Schritt 2 ausgeblendet (`body.on-step3`: Ausgabe, Abbildung,
  Dateiliste, Leseanleitung, Statuszeile). Ein Fehler der AMT.engine steht in Schritt 3 selbst
  (`#amt-error`).
- `CHANGELOG.md` listet alle Schritte mit Commit und Version. Versionierung nach SemVer vor
  1.0: Minor = Meilenstein, Patch = Korrektur; `v1.0.0` bleibt dem Stand nach S9 vorbehalten; das erste Release mit Zenodo-DOI ist `v0.16.0`. Annotierte Tags `v0.0.1` … `v0.10.2` mit den Schritt-IDs in der Meldung; die Tags
  setzt der Mensch. Paketversion (`pyproject.toml`, `CITATION.cff`, `alligator.__version__`)
  steht auf `0.10.2` und wird mit jedem Tag mitgezogen.

### S9a — Patch 15: Vokabular-Seiten und neuer Namensraum — erledigt 2026-12-07

- **Namensraum:** `rgzm:` → `allen:` (D-28), in `amt_allen_axioms.ttl`, `build_freksa.py` (→ `freksa_axioms.ttl`), `outputs/amt.py` (`ALLEN`), den Tests und den erzeugten Dateien. Kopfkommentar der Axiomdatei nennt die Herkunft.
- **Seiten:** `py/site_vocab.py` und `py/build_site.py` erzeugen `docs/vocab/` (Seite, `alligator.*`, `allen.*`, Übersichtsabbildung) und `docs/ontology/` (Datenmodell mit Beispielen, die ein Test parst und gegen das Vokabular prüft); Phase `site`. Nach dem Vorbild von amt-engine, aber nur Englisch.
- **Weiterleitungen:** `deploy/redirects.json` (statt YAML: keine neue Abhängigkeit) → `.htaccess` für `archaeology.link/ontology/allen`, w3id-Eintrag `alligator/` samt README; `py/site_redirects.py`.
- **Offen, durch den Autor:** `.htaccess` auf archaeology.link ausspielen; Pull Request für `w3id.org/alligator/`; die Namensraum-IRI `http://archaeology.link/ontology#` selbst gehört LADO (S9) und wird nicht von hier bedient.

### S9d — Patch 20: deutsche Seiten, Sprachlink, Links, einheitliche Breite — erledigt 2026-12-07

- **Beschluss des Autors:** „Allosaurus ist ok" (der Name bleibt) und soll auch im Menü und in der Überschrift der
  Vokabularseite stehen; die deutsche Fassung der erzeugten Seiten wird übersetzt; Links sind immer gut; neben
  dem PNG-Knopf ein SVG-Knopf; in der Kopfleiste jeder Seite ein Sprachlink, ausgegraut, wo es (noch) keine
  Seite in der Sprache gibt; die Breite der Inhaltsfläche soll auf allen Seiten gleich sein.
- **Deutsche Seiten:** `index.de.html` neben jeder erzeugten Seite (`vocab/`, `vocab/triceratops/`, `ontology/`,
  `freksa/`), von derselben Funktion mit `lang="de"` geschrieben; der Text steht als `t("English", "Deutsch")` an
  seiner Stelle (`py/site_i18n.py`). **Nicht übersetzt:** Abbildungen (Beschriftungen sind Terme der Vokabulare,
  Regel „Abbildungen englisch"), Labels und Kommentare der Terme (Daten des Vokabulars). Beides sagen die Seiten.
- **Sprachlink:** `menu.language_link`; `GERMAN` in `py/site_menu.py` nennt die Seiten mit deutscher Datei. Ein
  neuer Schlüssel ohne deutsche Datei zeigt „Deutsch" grau (`aria-disabled`). Die Viewer-Seiten haben beide Sprachen
  in einer Datei; ihr Menü schaltet mit dem Sprachknopf auf die deutschen Seiten um (`site.js`), und der Besuch
  einer deutschen Seite stellt den Viewer auf Deutsch.
- **Breite:** `--page-width: 76rem` für Kopf, Menü, Inhalt, Fuß auf allen Seiten (vorher 62rem/78rem gemischt);
  Fließtext der erzeugten Seiten höchstens 62rem.
- **Links:** Terme der Prosa → Karte im Vokabular, OWL-Time → W3C, Literatur → DOI; ein Test prüft jeden
  relativen Link und jedes `#fragment` der acht Seiten.
- **Erledigt nach S9d:** Verweis aus der Startseite (Absatz unter der Überschrift, zweisprachig) und aus dem
  Pages-Repository (Karte „Alligator" mit Links, README). Patches 21/22: Datum der Allosaurus Edition 2026-12-07,
  Logo im Kopf überall 44 px.
- **Offen:** Gegenlektüre der deutschen Texte durch den Autor; die Inhalte der Viewer-Seiten sind schon
  zweisprachig; ob die Beschreibungstexte der Terme (`rdfs:comment`) deutsch ergänzt werden sollen (als
  `@de`-Literale im Vokabular, würde die Dateien ändern); Kopf der drei Viewer-Seiten noch von Hand.

### S9c — Patch 18: Triceratops bleibt, Allosaurus Edition, Grafiken, Menü — erledigt 2026-12-07

- **Beschluss des Autors:** Die Ontologie dieses Repositories ist nicht mehr die Triceratops Edition des
  Java-Repositories, sondern eine Ausgabe weiter; sie braucht einen eigenen Dino als Namensträger. Die
  Triceratops Edition bleibt als **eigene Seite** (`docs/vocab/triceratops/`, HTML, Turtle, RDF/XML,
  JSON-LD) erhalten; die neue Ausgabe bekommt ein **Changelog** auf der Vokabularseite.
- **Name: „Allosaurus Edition"** (Vorschlag von Claude: A wie Allen und Alligator; TiGeR ist die
  Stegosaurus Edition). Eine Konstante, `EDITION` in `py/site_vocab.py`; wer einen anderen Dino will,
  ändert eine Zeile und führt `python py/main.py site` aus. **Vom Autor angenommen (S9d).**
- **Ontologie-Kopf der neuen Ausgabe:** `owl:versionInfo` = Allosaurus Edition, `owl:priorVersion` =
  Turtle-Datei der Triceratops Edition auf den Pages, `rdfs:isDefinedBy` = Vokabularseite. Die Datei
  `py/alligator/vocab/alligator.ttl` bleibt **unverändert** die Triceratops Edition (byte-gleich mit
  `leiza-rse/alligator`, `ontology/alligator.ttl`); der neue Kopf entsteht beim Zusammenführen in
  `vocabulary()`. Jedes Tripel der alten Ausgabe außer dem Kopf steht in der neuen (Test).
- **Grafiken** (`py/site_diagram.py`, `py/site_figures.py`): Karten für Klassen mit ihren Datenproperties,
  Chips mittig auf dem Pfeil, nur echte Properties als Beschriftung; der Baukasten prüft Überlappungen.
  SVG als Datei, **PNG im Browser** (`docs/assets/figures.js`), weil ein serverseitig gerendertes PNG
  (Schrift, Rasterisierer) je Rechner andere Bytes ergäbe und den Diff verschmutzte (Lehre aus den
  Matplotlib-SVGs).
- **Menü in Zeilen nach Kategorien** (Beschluss des Autors, Vorbild GeoScience-FAIRification-LOD): Werkzeug
  (Startseite, Methodentest, AGT-Format), Vokabular (Vokabular, Triceratops Edition, Datenmodell),
  Hintergrund (Allen & Freksa). Eine Definition, `py/site_menu.py` (`MENU`); die Phase `site` schreibt sie in
  alle erzeugten Seiten und zwischen die Marken `<!-- menu -->` der drei handgeschriebenen Seiten. Neue Seite =
  eine Zeile, neue Kategorie = ein Eintrag und eine Zeile mehr. Die Kopfleiste behält Marke, Alpaka-Link, Schalter.
- **Offen:** deutsche Fassung der Seiten der Phase `site`; Verweis aus Startseite und Pages-Repository;
  ob die Seiten des Viewers (`index.html`, `method-test.html`, `format.html`) dieselbe Kopfleiste
  aus einer Quelle erhalten sollen (heute dreifach von Hand im Link der Leiste).

### S9b — Patch 17: Informationsseite Allen & Freksa — erledigt 2026-12-07

- **Seite** `docs/freksa/` (Phase `site`, `py/site_freksa.py`), aus der HTML-Seite `allen-freksa-amt.html` des Chats „Allen-Freksa Intervalle und temporales Reasoning" übernommen und neu gebaut: Englisch wie die anderen erzeugten Seiten, im Rahmen und in den Farben der Site (heller und dunkler Modus), Abbildungen als Inline-SVG aus den Daten statt von Hand gezeichnet. Verlinkt als „Allen & Freksa" im Kopf jeder Seite.
- **Gerechnet statt gesetzt:** die 13 Zeichnungen (Test gegen `build_freksa.allen`), die 16 Nachbarschaftskanten (ein Endpunkt wird bewegt), die 808 Nachbarschaften (zusammenhängende Teilmengen), die 29 Mengen, Beschränkungen und Inversen aus `build_freksa.derive()`, die beiden Beispiele (`oc ⊗ hh = oc`, `m ⊗ yc = bc`, Figure 10 und 17) und die OWL-Time-Zeilen. **Zitiert mit Seite:** 82 konvexe Relationen, 169 → 100 → 54 → 25 → 7, 81 von 169, Faktor 2,4.
- **Gegen das PDF geprüft, drei Fehler der alten Seite behoben:** Abbildung 4 nannte „die 16 groben Relationen" und zeigte 18 (16 sind es ohne `pr` und `sd`); `time:intervalIn` enthält **nicht** `=` (W3C: Ausnahme für gleiche Anfänge und Enden), die alte Tabelle hatte `d s f =`; CIDOC-CRM P114–P120 sind mit ihren Inversen die 13 Allen-Relationen und keine Auswahl.
- **Gegen den Code geprüft:** die sichere Relation steht seit S8b in Alligator-Datei, AMT-Datei (Gewicht 0,99), Graph, Matrix und Cypher; die Seite sagt das so.
- **Mit dieser Lieferung:** Phase `site` nennt jede Datei einmal im Log (Doppelmeldung: `build_site.py` und `main.py` loggten beide). Neu: Test je Python-Datei unter `py/` auf einen Backslash im Ausdruck eines f-Strings (S4l, Lehre aus Patch 15). Version 0.13.0.
- **Offen:** eine deutsche Fassung der Seite (die Seiten der Phase `site` sind nur Englisch, A-Beschluss S9a); Verweis auf die Seite aus der Startseite und dem README des Pages-Repositories.

### S4k — Patch 13: Allen-Kette und Graph mit Schlussfolgerung — erledigt 2026-12-07

- **Allen-Kette** (`Charts.chain`, Ansicht `chain`): nach `plot_allen_chain` aus CAA2026-alligator.
  Jedes Ereignis behält nur die Relation zum nächsten früheren und späteren Nachbarn (nach
  Mittelpunkt); weil das die jeweils folgenden Ereignisse sind, läuft die Kette in dieser Reihenfolge,
  gleichmäßig verteilt in zwei Bahnen, mit der Datierung unter dem Namen. Linienstil nach Enge der
  Relation, Beschriftung als amberfarbener Chip auf der Linie.
- **Graph mit Schlussfolgerung** (`showReasoned`): eine Linie je geordnetem Paar, behauptete Rollen
  schlicht, abgeleitete in Klammern; Fokus per Klick, Filter nach Gewicht (alle / ≥ 0,99 / nur 1),
  Anordnung wie im Allen-Graph (`arrange`); Schleifen werden nicht gezeichnet.
- **Schritt 3 → Viewer:** `registerAmt` legt Knoten, Kanten, Turtle und Cypher eines Laufs unter
  `memory["amt/…"]` ab und trägt sie als `reasoned_*` in die Dateien des Datensatzes ein; die Schaltfläche
  „Ergebnis im Viewer zeigen" öffnet die Ansicht. Damit gibt es die Ansicht auch für eigene Datensätze.
- Nicht übernommen aus CAA2026: die Cluster-Timeline.

### S4l — Patch 14: Kette mit gleichen Mittelpunkten und Schaltfläche — erledigt 2026-12-07

- **Befund:** Die Allen-Kette wählte den nächsten früheren und späteren Nachbarn mit strengem `<` und `>` auf den Mittelpunkten. Ereignisse mit gleichem Mittelpunkt (in `romanempire` Galba, Otho, Vitellius und Usurpator, alle 69, Relation `=`) hatten dadurch keinen Nachbarn und standen ohne Linien da.
- **Beschluss des Autors:** Sie werden in der Reihenfolge der Liste verkettet, mit der Relation als Chip. Die Liste ist nach Mittelpunkt und dann nach Name sortiert; der nächste frühere Nachbar ist deshalb der nächste Eintrag davor, der nächste spätere der nächste dahinter, jeweils unter den Ereignissen, zwischen denen eine Relation besteht (`Charts.chain`).
- **Schaltfläche** „Weiter zu Schritt 3" unter der Ausgabe von Schritt 2 (`#to-amt`) steht rechtsbündig.
- Version 0.11.1, Tag `v0.11.1` (`837825d`). Ein Test hält beides fest (`test_the_allen_chain_and_the_reasoned_graph_are_views_that_a_run_of_step_three_feeds`).
- **Lehre aus Patch 15:** `requires-python` ist 3.10. Ein f-String mit Backslash im Ausdruck läuft unter 3.12 und höher, unter 3.10 und 3.11 ist er ein `SyntaxError`. Neue Dateien vor der Lieferung auch mit einem älteren Python übersetzen (`python3.11 -m py_compile`).

## S6 — AMT-Anbindung

**Ziel:** die erzeugte AMT-Datei tatsächlich durch AMT.engine schicken und die
Alpaka-Kette einmal von Ende zu Ende zeigen.

**Uploads:** keine.

**Ergebnis:** `py/amt_phase.py`, die Phase `amt` in `main.py`, das optionale
Extra `[amt]`, `--with-amt` für `all`, ein Abschnitt im README.

**Fertig, wenn:** `python py/main.py amt --dataset romanempire` die Datei
validiert, reasoniert und die Ausgaben der Engine unter `output/romanempire/amt/`
ablegt. — Erfüllt: SHACL besteht, 68 gesetzte Relationen werden zu 138, sechs
Dateien werden geschrieben.

### Keine Kopie von `run_amt.py`

Die README von `amt-runner` empfiehlt, `run_amt.py` in das eigene Repo zu
kopieren statt zu forken. Wir tun es trotzdem nicht, und der Grund ist nicht
Geschmack: Das Skript löst zwei Probleme, und beide Lösungen passen hier nicht.
Es beschafft die Engine per `git clone` in einen Cache und `pip install` zur
Laufzeit in den laufenden Interpreter — ein Skript, das beim Ausführen Pakete
nachinstalliert, ist das Gegenteil des S7-Kriteriums. Und es legt je Lauf einen
zeitgestempelten Ordner an, damit nichts überschrieben wird — wir wollen genau
das Gegenteil, einen festen Ordner, den man diffen kann.

Beschafft wird die Engine also dort, wo Abhängigkeiten hingehören: als Extra
`[amt]` in der `pyproject.toml`, per `pip install git+…@<SHA>`. Getestet: die
`ontology/`-Dateien kommen bei der Installation mit, die Engine findet ihre
Shapes. Auf einen Tag kann nicht gepinnt werden, weil `amt-engine` keine hat;
der Pin stand hier auf `968e80e` und zieht in S6c auf `a50822c` weiter — die
Tabelle in Teil A führt ihn.

### Aufruf als Subprozess

`py/amt_phase.py` ruft `python -m amt.runner` als Subprozess auf, nicht die
Bibliotheks-API. Das kostet einen Prozessstart und ist trotzdem richtig: Die
Engine lädt ihre Axiome mit `for atype in axiom_types:` über ein `set` von
URIRefs (`amt/core.py`), also entscheidet die String-Hashung, ob zuerst
Rollenketten oder Inverse angewandt werden. Der Graph ist in beiden Fällen
derselbe — die Reihenfolge der `amt:provenance`-Listen nicht, und drei der
sechs Ausgabedateien tragen Provenance. `PYTHONHASHSEED=0` legt das fest, und
eine Umgebungsvariable muss vor dem Interpreterstart gesetzt sein.

Was der Runner sonst noch anders macht als die CLI, nehmen wir mit: Er räumt
sein Ausgabeverzeichnis vor dem Schreiben leer, schreibt alle sechs Formate und
legt einen Markdown-Report dazu. Eine neue Ausgabeart der Engine landet damit
ohne Änderung hier.

### Was der erste Lauf ergeben hat

```
VAL  Validating romanempire_amt.ttl ...
OK   Validation passed.
OK   1 Concepts | 31 Roles | 12 Nodes | 68 Edges | 191 Axioms
FAIL 14 consistency violation(s)
     reasoning produced 70 inferred edge(s)
```

Die SHACL-Prüfung ist der eigentliche Abnahmetest für S3, und sie besteht. Der
Konsistenzcheck fiel zunächst durch, an keiner Stelle wegen unserer Daten: alle
14 Verletzungen waren Selbstschleifen, alle abgeleitet, keine davon stand in
unserer Datei. Sie folgten aus dem Axiomblock (D-19).

`potterlimes` hat dann etwas gezeigt, das `romanempire` nicht zeigen kann: 18
Verletzungen, darunter Selbstschleifen über `f` und `fi`, die auf drei
vertauschte Zeilen der Kompositionstafel führen (D-20). In `romanempire` teilt
sich kein Ereignispaar ein Ende, deshalb greift die Zeile dort nie. Das ist der
Grund, warum ein zweiter Datensatz mehr wert ist als ein zweiter Testlauf auf
demselben — und der Anlass für S6b, das beides behoben hat.

**Zu beachten:**

- Die Engine-Ausgabe bleibt git-ignoriert (D-18), anders als jede andere
  Ausgabe dieses Repos. Nicht wegen der Zeitstempel im Report — die betreffen
  nur eine der sechs Dateien —, sondern weil die Provenance-Reihenfolge an der
  Hash-Saat hängt und der gesetzte String-Hash sich zwischen Python 3.10 und
  3.11 geändert hat. Byte-Gleichheit gilt damit je Maschine, nicht über
  Versionen hinweg.
- Die zwei CSV-Ausgaben der Engine kommen mit CRLF. `amt_phase.normalise_newlines`
  schreibt sie auf LF um, damit der Arbeitsbaum der Zusage aus A3 entspricht und
  nicht nur der Git-Index über `.gitattributes`.
- Die Phase läuft in `all` nur mit `--with-amt`. Der ursprüngliche Grund — sie
  klont ein fremdes Repository — ist mit dem Extra entfallen; es bleibt, dass
  ein `pip install -r requirements.txt` die Engine nicht mitbringt.
- ~~**Zwei Punkte für `amt-engine`.**~~ Beide sind in 0.3.0 behoben, siehe S6c:
  `core.py` sortiert jetzt Axiomtypen *und* Axiomsubjekte, womit die Ausgabe
  ohne `PYTHONHASHSEED` reproduzierbar ist und D-18 wegfällt; und die Ontologie
  wird beim Bauen in den Paketnamensraum gelegt statt als Top-Level-`ontology/`
  in die `site-packages`.

## S6b — Korrektur des Allen-Axiomblocks

**Ziel:** die beiden Defekte beheben, die S6 im übernommenen Axiomblock
sichtbar gemacht hat, statt sie weiter zu erben.

**Uploads:** keine.

**Ergebnis:** `vocab/amt_allen_axioms.ttl` in fünf Tripeln geändert, beide
`output/*/[ds]_amt.ttl` neu erzeugt, die Ausnahmetabellen in `tests/test_rdf.py`.

**Fertig, wenn:** `python py/main.py amt --dataset <ds> --strict` für beide
Datensätze mit `Consistency check passed` und Rückgabewert 0 endet. — Erfüllt.

### Was geändert wurde

Fünf Tripel, in zwei Gruppen:

| | vorher | nachher |
|---|---|---|
| `RCA0105 amt:consequent` | `rgzm:si` | `rgzm:s` |
| `RCA0119 amt:consequent` | `rgzm:di` | `rgzm:d` |
| `RCA0133 amt:consequent` | `rgzm:fi` | `rgzm:f` |
| `SDA001` (`amt:role rgzm:q`) | vorhanden | entfernt |
| `SDA002` (`amt:role rgzm:e`) | vorhanden | entfernt |

Die Zahlen der Axiomdatei gehen damit von 921 auf 917 Tripel und von 31 auf 29
`SelfDisjointAxiom`; alles andere bleibt.

### Warum das keine Geschmacksfrage ist

Vor der Änderung ist die ganze Tafel gegen eine ausgerechnete
Allen-Kompositionstafel geprüft worden — 169 Einträge, per Brute Force über
alle Intervallpaare eines kleinen Zahlenbereichs bestimmt, nicht abgeschrieben.
Befund: 97 Einträge sind eindeutig, 96 davon stehen richtig im Block und drei
falsch. Die beiden Einträge, deren Ergebnis die volle Disjunktion ist (`b ∘ a`
und `d ∘ di`), stehen als `q`. Die übrigen 70 mehrdeutigen fehlen ganz, was in
einem Formalismus ohne Disjunktion die einzige ehrliche Möglichkeit ist. Die 28
`InverseAxiom` sind vollständig korrekt.

Es sind also genau drei Fehler, kein Muster, das man weiterdenken müsste — und
sie treffen genau die drei Rollen, die ohne `i` geschrieben werden und deren
Inverse sich nur durch das angehängte `i` unterscheidet.

### Wirkung

| | Verletzungen | Kanten nach Reasoning |
|---|---|---|
| `romanempire` vorher | 14 | 138 |
| `romanempire` nachher | 0 | 138 |
| `potterlimes` vorher | 18 | 144 |
| `potterlimes` nachher | 0 | **122** |

Die 22 Kanten, die auf `potterlimes` wegfallen, sind der eigentliche Gewinn:
`RCA0133` hat aus jedem `f` ein `fi` gemacht, also jede „endet mit"-Relation
über ein gleiches Intervall hinweg in die Gegenrichtung gedreht. Auf
`romanempire` greift die Zeile nie, weil dort kein Ereignispaar ein Ende teilt.

### Folgen für die Tests

`test_the_axioms_are_the_ones_the_reference_carries` vergleicht weiter Tripel
für Tripel mit der Java-Referenz, jetzt mit zwei benannten Ausnahmetabellen
(`D_20_FLIPPED_CONSEQUENTS`, `D_19_DROPPED_SELF_DISJOINT`) statt eines
gelockerten Vergleichs. Dazu kommt
`test_every_deviation_from_the_reference_block_is_a_registered_one`: die
Ausnahmen verbergen genau sieben Tripel der Referenz und fügen drei hinzu —
sieben, weil ein gestrichenes `SelfDisjointAxiom` zwei Tripel kostet. Damit
kann keine sechste Abweichung unbemerkt entstehen.

`amt_phase.review` bleibt, obwohl es nichts mehr zu melden hat. Es ist der
Wächter, der eine Rückkehr dieses Fehlerbilds als solche lesbar macht.

**Zu beachten:**

- Die Referenzdateien in `tests/reference/` tragen die Fehler weiter. Das ist
  richtig so — sie sind die Aufzeichnung dessen, was das Java-Werkzeug
  ausgibt, kein Sollwert.
- **[OFFEN]** Ob der Java-Alligator nachgezogen wird und was mit den bereits
  veröffentlichten AMT-Dateien in grapHNR23 geschieht. Das ist keine Frage
  dieses Repos, aber sie steht.

## S6c — Nachziehen auf AMT.engine 0.3

**Ziel:** den Pin auf die Fassung heben, die das Memo aus S8a umgesetzt hat, und
die drei Stellen zurückbauen, die es nur wegen der behobenen Mängel gab.

**Uploads:** keine.

**Ergebnis:** neuer Pin, `output/*/amt/` wird versioniert, `amt_phase.py`
aufgeräumt, D-18 geschlossen.

**Fertig, wenn:** beide Datensätze durchlaufen, die Engine-Ausgabe im Repo
liegt und ein Rebuild sie nicht anfasst.

### Was 0.3.0 gebracht hat

`memo-amt-subsumption.md` ist in
[`a50822c`](https://github.com/alpaca-fair-framework/amt-engine/commit/a50822cd758ca8b23dfdb373bcc987ba92e0e51d)
umgesetzt, und an zwei Stellen weiter, als das Memo gefragt hatte:

- **`amt:SubsumptionAxiom`** mit `amt:subRole`/`amt:superRole`, in zwei
  Semantiken — Entailment als Vorgabe, Unterdrückung über `--minimal`, mit der
  Gewichtsbedingung `w₁ ≥ w₂`.
- **Die Engine bildet die transitive Hülle selbst.** Deklariert werden muss nur
  die Überdeckungsrelation. Für die 29 Freksa-Rollen sind das 46 statt 137
  Axiome; das Memo hatte alle 137 vorgeschlagen.
- **Gesetzte Kanten werden nie unterdrückt.** Der Reasoner darf seine eigenen
  Schlüsse zurücknehmen, nicht aber löschen, was in der Eingabe stand. Stand
  nicht im Memo und ist richtig.
- **Sortierte Iteration** über Axiomtypen *und* -subjekte. Damit ist der
  Determinismus behoben, der D-18 begründet hat.
- **Ein Index über `(role, from, to)`** statt Neuaufbau je Axiomanwendung, und
  ein Reasoning-Lauf statt sechs. `romanempire` fällt von 2,5 s auf 1,6 s — bei
  zwölf Ereignissen belanglos, aber die Richtung stimmt für S8a mit 841 Ketten.
- **Die Ontologie liegt im Paketnamensraum**, nicht mehr als Top-Level-`ontology/`
  in den `site-packages`.

Nachgemessen, nicht angenommen:

| Prüfung | Ergebnis |
|---|---|
| zwei Läufe ohne `PYTHONHASHSEED` | fünf Dateien byte-gleich |
| `PYTHONHASHSEED=1` gegen `=2` | fünf Dateien byte-gleich |
| unveränderte `amt`-Phase gegen 0.3.0 | läuft durch, 189 Axiome, Konsistenz grün |

Der zweite Test ist der entscheidende: unterschiedliche Saaten sind der Ersatz
für den Wechsel zwischen Python 3.10 und 3.11, an dem D-18 hing.

### Was hier zu ändern ist

1. **Pin** in `pyproject.toml`: `968e80e` → `a50822c`.
2. **`.gitignore`:** `output/*/amt/` fällt weg, `*.report.md` bleibt ausgenommen
   — der Zeitstempel und der absolute Eingabepfad darin sind maschinenabhängig.
   Damit ist die Alpaka-Kette zum ersten Mal vollständig im Repo sichtbar.
3. **`py/amt_phase.py`:** `PYTHONHASHSEED=0` entfällt. Der Docstring-Abschnitt,
   der den Subprozess damit begründet, wird falsch und muss neu.
4. **`--minimal`** als durchgereichte Option der Phase. Ohne
   `SubsumptionAxiom` in der Eingabe ändert sie nichts, also ist sie hier
   folgenlos; sie steht bereit für S8a.
5. **Was bleibt:** die beiden CSV-Ausgaben kommen weiterhin mit CRLF,
   `normalise_newlines` wird also gebraucht. Und der Subprozess bleibt: seine
   Begründung ist nicht mehr der Hash-Seed, sondern dass der Runner die sechs
   Exporte in einem Lauf erledigt und wir sie sonst selbst verdrahten müssten.

### Zu beachten

- Punkt 2 macht aus einem Dokumentationsschritt einen mit Diff. **Versioniert
  werden die vier Datendateien** je Datensatz — `reasoned.ttl`, `.cypher`,
  `.nodes.csv`, `.edges.csv`. Ausgenommen bleiben `*.report.md`, dessen
  Zeitstempel und absoluter Eingabepfad maschinenabhängig sind, und `*.html`:
  das ist eine fertige pyvis-Seite von einigen hundert Kilobyte, und ob wir sie
  überhaupt wollen, entscheidet S4 — wenn die Pages-Seite den reasonierten
  Graphen selbst rendert, wäre sie doppelt. Bis dahin bleibt sie ignoriert. Die
  `.gitignore` bekommt also drei Zeilen statt einer gestrichenen.
- Der Zeitpunkt ist frei. S6c blockiert nichts, aber S8a wird dadurch kleiner:
  ohne S6c müsste der Generator die 137 Paare schreiben und die Phase weiter
  mit dem Hash-Seed arbeiten.

### Stand — erledigt 2026-12-07

Umgesetzt wie oben beschrieben, gegen AMT.engine 0.3.0 (Commit `a50822c`, in
`pyproject.toml` festgenagelt). `amt_phase.invoke` setzt keinen Hash-Seed mehr
und reicht `--minimal` durch (`python py/main.py amt --minimal`). Die vier
Datendateien je Datensatz sind versioniert, `*.report.md` und `*.html` stehen
in der `.gitignore`. Beim Wiederholen mit anderem `PYTHONHASHSEED` kommen sie
byte-gleich heraus. Neu: `main.py` kennt `--docs-dir` (Ziel der `docs`-Phase).

## S7 — Politur

**Ziel:** aus dem lauffähigen Werkzeug ein zitierbares Repositorium.

**Ergebnis:** README, `CITATION.cff`, geprüfte Versionspins, `.gitattributes`,
Release.

**Fertig, wenn:** ein frischer Klon nach `pip install -r requirements.txt` und
`python py/main.py all --dataset romanempire` alle Ausgaben erzeugt und
`git status` sauber bleibt.

- `CITATION.cff` aus der Java-Fassung abgeleitet: dieselben Autoren (Thiery,
  Mees), neuer Titel, neue `repository-code`, `version 0.1.0`, und ein
  `references`-Eintrag auf die DOI des Java-Alligators
  (`10.5281/zenodo.2540709`) — dies ist eine Portierung, kein Fork.
- README: was es ist · Installation · die Phasen mit Befehlen zum Kopieren ·
  AGT-Format · Ausgaben · Link auf die Pages-Seite · Verweis auf den PRIMER für
  die Begründungen · Zitation.
- Versionen erst pinnen, wenn sie installiert und gelaufen sind.
- **`ruff` meldet 25 Befunde**, alle älter als S6 und seither unverändert. Die
  Aufschlüsselung ist wichtiger als die Zahl: **16 × `PLR1716`
  boolean-chained-comparison**, also genau die verketteten Vergleiche, die die
  PRIMER-Tabellen zeilenweise spiegeln und die A6 ausdrücklich schützt. Ein
  `ruff --fix` würde sie umschreiben und damit bewusste Arbeit rückgängig
  machen — das ist kein Aufräumen, sondern ein Rückschritt. Richtig ist eine
  Regelausnahme in der `pyproject.toml` mit Kommentar auf A6. Übrig bleiben
  neun echte: 5 × `I001` unsortierte Importe, 2 × `UP031` `%`-Formatierung,
  1 × `FURB188`, 1 × `PLW1510` `subprocess.run` ohne `check`. Die neun sind ein
  Zehnminuten-Commit.
- **[OFFEN]** eigene Zenodo-DOI für alligator-engine, oder Teil einer
  Alpaka-Sammlung?

---

### Stand S7a — erledigt 2026-12-07

Der erste Teil der Politur, zusammen mit S8b und S8c erledigt:

- **Engine 0.7.0** festgenagelt (A4). Die Phase läuft unverändert; neu sind die
  Spalten `type` und `method` in `edges.csv` und die Properties im Cypher.
- **`license = "MIT"`** als SPDX-Zeichenkette mit `license-files`, und
  `setuptools>=77` in `build-system`; die Tabellenform wird ab 2027-02-18 nicht
  mehr gebaut.
- **Zeilenenden:** `.gitattributes` mit `eol=lf` gab es schon; was fehlte, war,
  dass die `amt`-Phase unter Windows nicht nur die CSVs, sondern auch
  `*.reasoned.ttl` und `*.cypher` auf LF bringt. Jetzt tut sie es.
- **`ruff`** meldet nichts mehr (die vier Befunde in den Tests sind behoben).
- Der Allen-Block ist an zwei Stellen ergänzt (D-23, D-24).

Offen für S7 bleiben `CITATION.cff` (Version, Verweis auf die Java-DOI),
Release und die Zenodo-Frage.

## S8a — Das Freksa-Modell als AMT-Vokabular

**Ziel:** Freksas Semi-Intervall-Relationen als zweites AMT-Vokabular, aus dem
Aufsatz abgeleitet und nicht abgeschrieben, unabhängig von jeder
Alligator-Änderung benutzbar.

**Uploads:** Freksa, C. (1992): *Temporal reasoning based on semi-intervals*.
Artificial Intelligence 54, 199–227. Liegt vor.

**Ergebnis:** `py/alligator/vocab/build_freksa.py`,
`py/alligator/vocab/freksa_axioms.ttl`, Tests, ein Memo an AMT.engine.

**Fertig, wenn:** die erzeugte Datei durch die SHACL-Shapes und den
Konsistenzcheck der Engine läuft und der Generator sie byte-gleich reproduziert.

### Warum das keine Bildauswertung braucht

Der Aufsatz enthält drei Tafeln als Symbolgrafik — Figure 9, 12 und 13 —, die
sich mit vertretbarem Aufwand nicht lesen lassen. Man muss sie auch nicht lesen.
**Figure 7** (S. 21) trägt für jede der 18 Relationen zwei Spalten: die
Disjunktion der Allen-Relationen und die Bedingungen über den Endpunkten
α, ω, Α, Ω. Beides ist Text, beides ist abgetippt, und beides beschreibt
dieselbe Menge — die eine Spalte prüft also die andere. Das ist geprüft: für
alle 18 Relationen stimmen die aus den Bedingungen errechneten Allen-Mengen mit
der ALLEN-Spalte überein. Ein Tippfehler der Sorte D-20 kann hier nicht
unbemerkt bleiben.

Alles Weitere folgt daraus durch Rechnung, nicht durch Abschreiben:

- **Figure 12, die 29×29-Tafel.** Jede Relation ist eine Menge von
  Allen-Relationen, die Komposition zweier Mengen ist die Vereinigung der
  paarweisen Allen-Kompositionen. Nachgerechnet: 841 Einträge, alle landen
  wieder in den 29 — der Satz ist unter Komposition abgeschlossen, genau wie
  Freksa auf S. 28 behauptet. `pr` und `sd` treten als Ergebnis nie auf, was
  ihre Auslassung aus der Tafel erklärt.
- **Die Inversen.** Mengenweise Inversion. Vier Relationen sind selbstinvers:
  `hh`, `tt`, `ct` und `?`.
- **Welche Rollen selbstdisjunkt sein dürfen.** Genau die, deren Menge `=`
  nicht enthält: 22 der 29. Damit ist entschieden, was in S6b offen blieb —
  `hh`, `tt` und `ct` enthalten `=`, ihre `SelfDisjointAxiom` sind falsch, und
  zwar nachweisbar statt nach Labellage vermutet (D-19).

### Der eigentliche Gewinn

In Allens 13×13-Tafel sind nur **97 von 169** Einträgen eindeutig; die übrigen
72 sind Disjunktionen. Der Java-Block bildet die 97 ab, schreibt zwei als `q`
und lässt 70 weg — jede dieser 70 Kompositionen verliert im Reasoning die
gesamte Information. Mit den 29 Freksa-Rollen sind **alle 169 benennbar**, weil
jede Disjunktion in Allens Tafel eine konzeptionelle Nachbarschaft ist und
jede dieser Nachbarschaften einen Namen hat. Nicht mehr Relationen sind der
Punkt, sondern kein Informationsverlust mehr.

### Umfang

| | heute (Allen-Block) | S8a (Freksa) |
|---|---|---|
| `amt:Role` | 31 | 29 (+ `pr`, `sd` ohne Ketten = 31) |
| `amt:RoleChainAxiom` | 126 | 841 |
| `amt:InverseAxiom` | 28 | 29 |
| `amt:SelfDisjointAxiom` | 29 | 22 |

### Zu entscheiden

- **Eigene Datei oder Erweiterung von `amt_allen_axioms.ttl`?** Vorschlag:
  eigene. Die Allen-Datei ist die dokumentierte Portierung eines
  veröffentlichten Blocks und soll gegen bestehende AMT-Dateien diffbar
  bleiben; die Freksa-Datei ist neu und unsere. Beide teilen `rgzm:` und die
  Rollennamen, die dort schon stehen.
- **`pr` und `sd`.** Als Rollen behalten, ohne Kettenaxiome. Als *Eingabe* sind
  sie sinnvoll — „endet nicht nach dem Beginn von" ist eine
  Halbintervall-Aussage —, als *Ergebnis* treten sie nie auf.
- ~~**Redundanz.**~~ **Erledigt, bevor S8a beginnt.** Die 29 überlappen: 137
  echte Teilmengenbeziehungen, `< ⊂ ob ⊂ ol ⊂ bd ⊂ ?`. Ohne Subsumption leitet
  das Reasoning zwischen einem Paar alle fünf gleichzeitig ab; alle sind wahr,
  vier sind nutzlos, und `?` — „über dieses Paar ist nichts bekannt" — ist bei
  einem Paar, über das etwas bekannt ist, schlicht falsch. `memo-amt-subsumption.md`
  hat das an die AMT-Seite gemeldet; AMT.engine 0.3.0 hat es umgesetzt (S6c).
  Für uns folgt daraus zweierlei: Der Generator schreibt nur die
  **Überdeckungsrelation, 46 Axiome statt 137**, weil die Engine die transitive
  Hülle selbst bildet. Und `--minimal` wird als Option der `amt`-Phase
  durchgereicht, damit sich beide Semantiken auf denselben Daten vergleichen
  lassen; Vorgabe bleibt Entailment.
- **Kreuztest.** Dass die Engine aus unseren 46 Überdeckungspaaren wieder genau
  die 137 Teilmengenbeziehungen herstellt, ist ein Test, den es umsonst dazu
  gibt: er prüft unsere Rechnung gegen ihre.
- **Laufzeit.** 841 Kettenaxiome statt 126, im Fixpunkt. Auf zwölf Ereignissen
  ist das gleichgültig, auf einer CA über fünfhundert Töpfer nicht. Messen,
  nicht schätzen — und zwar in S8a, bevor S8b darauf aufbaut.

### Stand — erledigt 2026-12-07

`vocab/build_freksa.py` erzeugt `vocab/freksa_axioms.ttl`; `--check` vergleicht
die Datei mit dem, was der Generator schreiben würde. Figure 7 steht zweimal im
Quelltext (beide Textspalten, getrennt abgetippt) und wird gegeneinander
geprüft; Kompositionen, Inverse und Teilmengenordnung werden gerechnet.
Nachgerechnet und bestätigt: 97 Kettenergebnisse mit eindeutiger Relation, 841
Kettenaxiome, 137 Teilmengenpaare, 46 Überdeckungen, 22 selbstdisjunkte unter
den 29, dazu `pr` und `sd`. Der Generator reproduziert alle 126 Ketten des
Allen-Blocks.

Inhalt der Datei: 31 Rollen, 31 Inverse, 24 `SelfDisjointAxiom`, 841
`RoleChainAxiom`, 52 `SubsumptionAxiom` (46 Überdeckungen plus je drei für `pr`
und `sd`, die Freksa als Vereinigungen führt). Das `DisjointAxiom` kam in S8b dazu.

Nebenbefunde, die in demselben Patch korrigiert sind: D-21 (fünf zu Unrecht
selbstdisjunkte Rollen im Allen-Block) und D-22 (`hh`, `tt` sind selbstinvers).
Beide ändern keine Ausgabe, weil keiner der beiden Datensätze die Rollen ableitet;
sie sind in `amt_allen_axioms.ttl` zeilenweise rückholbar.

**Laufzeit (gemessen, nicht geschätzt).** Reasoning mit der Freksa-Datei ist auf
acht bis zwölf Ereignissen rund vier- bis fünfmal langsamer: `romanempire`
1,8 → 9,3 s, `potterlimes` 1,9 → 7,4 s. Mit `--minimal` schrumpft die Kantenzahl
von 602 auf 99 beziehungsweise von 474 auf 85. Für eine CA über hundert und mehr
Ereignisse ist das der Punkt, an dem S5 hinschauen muss (Teil D).

## S8b — Halbintervalle im Alligator

**Ziel:** aus den *tatsächlich bekannten* Endpunkten die gröbste sichere
Relation bestimmen, statt ein unbekanntes Datum zu raten und mit ihm zu rechnen.

**Ergebnis:** `py/alligator/freksa.py`, eine Erweiterung von `core.calculate`,
und ein Abschnitt zum Algorithmus in der README.

### Der Algorithmus, wie er heute läuft

Das steht bisher nirgends zusammenhängend und gehört in die README, bevor ein
fünfter Schritt dazukommt:

1. **Korrespondenzanalyse** (S5, extern): aus der Zähltabelle werden drei
   Koordinaten je Ereignis.
2. **Distanz im CA-Raum**: gewichteter euklidischer Abstand zwischen allen
   Ereignispaaren, Gewichte aus der AGT-Kopfzeile.
3. **Nächster fixierter Nachbar**: für jeden unbekannten Anfang oder jedes
   unbekannte Ende (`#9999`) wird das Datum des nächstgelegenen *datierten*
   Nachbarn übernommen, begrenzt durch `--max-neighbour-distance`.
4. **Allen-Relationen**: über den nun vollständigen Intervallen.

Schritt 3 ist eine Schätzung, Schritt 4 behandelt sie wie eine Messung. Genau
hier setzt Freksa an.

### Wohin die Halbintervall-Relationen gehören

**Zwischen Schritt 2 und 3, als zweiter Zweig, nicht als fünfter Schritt.**

Die Semi-Intervall-Relation wird aus den rohen AGT-Endpunkten bestimmt: aus den
vier Vergleichen α:Α, α:Ω, ω:Α, ω:Ω werden diejenigen ausgewertet, deren beide
Seiten bekannt sind; übrig bleibt die Menge der noch möglichen
Allen-Relationen, und die ist nach Freksa eine der 29. Das ist Figure 7,
rückwärts gelesen: die CONSTRAINTS-Spalte als Berechnungsvorschrift statt als
Definition.

Der Grund für diese Stelle ist der Kern der Sache. Rechnet man die
Freksa-Relation *nach* Schritt 3, erbt sie die Schätzung und sagt nichts, was
die Allen-Relation nicht schon sagt — sie wäre nur deren gröbere Lesart. Vor
Schritt 3 gerechnet, ist sie eine **unabhängige zweite Ableitung aus derselben
Eingabe**: eine sichere und grobe neben einer vollständigen und geschätzten.

Daraus folgt ein Prüfschritt, den es umsonst dazu gibt: **die geschätzte
Allen-Relation muss in der sicheren Freksa-Nachbarschaft liegen.** Tut sie es
nicht, widerspricht der nächste Nachbar dem, was tatsächlich bekannt ist. Das
ist der erste Test, den die Nachbarschaftsheuristik je hatte.

Gemessen auf den beiden Datensätzen:

| | |
|---|---|
| `romanempire`, `DomitianConsulate2` beidseitig floating | alle 14 Paare `?` — sicher ist nichts |
| `potterlimes`, `HadriansWall` beidseitig floating | 14 Paare `?` |
| `potterlimes`, `NoordzeeKust` (120–unbekannt) | 8 von 14 Paaren `oc` bzw. `yc`, ohne jede Schätzung |
| beide Datensätze | 0 Widersprüche zwischen Schätzung und Sicherem |

Ein beidseitig floating Ereignis liefert erwartungsgemäß nichts; der Gewinn
liegt bei den halb datierten, und `NoordzeeKust` zeigt ihn.

### Zu entscheiden

- **Neben oder statt?** Vorschlag: neben. Die Allen-Relation bleibt, wie sie
  ist — sie ist das Ergebnis des portierten Java-Algorithmus und darf sich
  nicht ändern —, und die Freksa-Relation tritt als eigene Kante daneben. Wer
  nur Sicheres will, filtert; wer die Schätzung will, hat sie.
- **Gewichte.** Eine Freksa-Relation aus zwei bekannten Endpunkten steht auf
  festem Grund; heute bekommt eine Relation `0.95`, sobald *ein* Ende geschätzt
  wurde. Vorschlag: sichere Freksa-Kanten tragen `0.99`, unabhängig davon, ob
  das Ereignis floating ist — denn der geschätzte Endpunkt geht in sie gar
  nicht ein.
- **Punktereignisse.** `Usurpator` und `Galba` in `romanempire` sind
  69–69. Allens Algebra verlangt α < ω, für ein Punktintervall gibt es also
  *keine* Allen-Relation; der Java-Alligator liefert trotzdem `=`. Freksas
  Bedingungen greifen dagegen auch hier. Vor S8b klären, ob wir das nachbilden,
  reparieren oder registrieren.
- **`?` schreiben oder weglassen?** Ein Paar, über das nichts bekannt ist,
  liefert `?`. Als Kante ist das Rauschen; als Aussage ist es genau die, die
  D-13 für Selbstrelationen trifft. Vorschlag: nicht schreiben.

### Stand — erledigt 2026-12-07

`py/alligator/freksa.py` rechnet die sichere Relation je geordnetem Paar aus
den Enden, die die Datei wirklich angibt: höchstens vier Vergleiche, übrig
bleibt die Menge der noch möglichen Allen-Relationen, und die ist **in jedem
widerspruchsfreien Fall eine der 29** (nur die 160 widersprüchlichen
Kombinationen ergeben keine Menge) (Test:
`test_every_outcome_of_the_four_comparisons_is_one_of_the_29`). Die Mengen
kommen aus `build_freksa.py`, nichts ist doppelt getippt. `core.calculate` hat
einen fünften Schritt und `Result.semi`; die geschätzte Allen-Relation wird
gegen die sichere geprüft, ein Widerspruch ist eine Warnung (unter `--strict`
ein Fehler). Auf beiden Datensätzen: **0 Widersprüche**.

Gemessen: `potterlimes` 14 × `?` und 8 Kanten (`NoordzeeKust` gegen vier
Ereignisse, `oc`/`yc`); `romanempire` 14 × `?`, 76 Paare mit einem Punktereignis
(D-25), sonst nur feine Relationen — keine Kante.

Die vier Fragen aus „Zu entscheiden" sind beantwortet, wie vorgeschlagen:
**neben** der Allen-Relation; Gewicht **0.99**; Punktereignisse **keine**
Halbintervall-Relation (D-25); `?` **nicht** geschrieben. Dazu: eine feine
sichere Relation wird auch nicht geschrieben, sie wäre die Allen-Relation.

**Disjunktheit (Teil D, geklärt).** Zwei der 29 sind genau dann disjunkt, wenn
ihre Allen-Mengen es sind: 227 Paare. Die Datei schreibt 149 davon als
`DisjointAxiom` — jedes Paar mit mindestens einer Nachbarschaft. Die 78 Paare
zweier feiner Relationen bleiben beim Allen-Block, der sechs davon deklariert.
Damit fängt die Konsistenzprüfung der Engine einen Widerspruch zwischen
geschätzter und sicherer Relation (feine gegen grobe Rolle), und zwar auch im
Minimal-Modus, weil behauptete Kanten nie unterdrückt werden.

## S8c — Ausgaben und Vokabular

**Ziel:** die Semi-Intervall-Relationen in die bestehenden Ausgaben bringen und
die Properties dafür deklarieren.

**Ergebnis:** neue Properties im Alligator-Vokabular, erweiterte Turtle-,
Matrix-, Graph- und Cypher-Ausgabe, README, Registereinträge.

Für die 13 Allen-Relationen gibt es `time:`-Entsprechungen; für die 16
Nachbarschaften gibt es keine, und es wird auch keine geben, weil OWL-Time
Intervalle und keine Halbintervalle kennt. Sie werden also in LADO geprägt,
`http://archaeology.link/ontology#` — `:olderThan`, `:headToHeadWith`,
`:survivedBy` und so fort —, jeweils mit `rdfs:comment` auf Freksa und mit der
Angabe, welche Allen-Relationen sie umfasst. Für `rgzm:` bleibt es bei den
Rollen, die dort schon stehen; das ist die AMT-Seite.

**In den LADO-Kern, nicht in die Triceratops Edition.** Halbintervall-Relationen
sind so allgemein wie Allens; TiGeR schreibt bereits `time:intervalBefore` und
könnte sie ebenso gebrauchen. Sie alligator-spezifisch zu prägen wäre eine
Aussage über unser Werkzeug statt über die Zeit. Vor dem Prägen die Kurznamen
gegen `lado.ttl`, `TiGeR.ttl` und TiGeRs Beispieldaten prüfen — die drei
stimmen nicht überein, siehe A9.

**Zu beachten:**

- Die Matrix wird von einem Zeichen je Zelle auf zwei Werte je Zelle wachsen,
  sobald beide Relationstypen darin stehen. Ob das eine zweite Matrix wird oder
  eine zweispaltige, ist eine Frage an die Pages-Seite aus S4.
- Cypher bekommt einen zweiten Kantentyp, kein Problem.
- **[OFFEN]** Ob die neuen Properties in dieselbe Ontologiedatei gehören wie
  die Allen-Properties oder in ein eigenes Modul. Für ein eigenes spricht, dass
  die Allen-Datei die veröffentlichte Triceratops Edition ist — und dass ein
  gemeinsamer LADO-Kern ohnehin ansteht, sobald A9 entschieden ist. Die beiden
  Fragen sollten zusammen beantwortet werden.

### Stand — erledigt 2026-12-07

Alle vier Ausgaben tragen die Halbintervall-Kanten, jeweils hinter den
Allen-Kanten (A4): Alligator-Turtle, AMT-Turtle, Cypher (Relationship-Typen
`OLDER_CONTEMPORARY_OF` usw.) und Graph-JSON mit `"kind": "semi"`. Die Matrix
bekommt eine eigene Datei, `<ds>_matrix_semi.json` und `.csv`. Die Seite hat
einen Tab dafür und zeichnet die Halbintervall-Kanten im Graphen gestrichelt.
Die Referenzvergleiche der Tests laufen weiter gegen die Java-Ausgaben und
nehmen die neuen Kanten und Axiome ausdrücklich heraus (Konstanten
`SEMI_PREDICATES`, `LAYER_PREFIXES` in `test_rdf.py`).

Die offene Frage nach der Ontologiedatei ist **für jetzt** beantwortet: ein
eigenes Fragment, `vocab/semi_intervals.ttl`, erzeugt von `build_freksa.py`,
ohne `owl:Ontology`-Kopf. In den LADO-Kern zieht es S9 um.

**Laufzeit nach S8b.** `amt`-Phase mit Freksa-Schicht und `--minimal`:
`romanempire` 8,5 s, `potterlimes` 8,3 s, vorher 2,5 und 1,9 s. Entailment
dauert gleich lang, schreibt aber rund sechsmal so viele Kanten.

## S9 — LADO-Konsolidierung

**Ziel:** aus drei Dateien, die sich für dieselbe Ontologie halten, einen Kern
und zwei Module machen. Das Zielbild steht in A9.

**Uploads:** keine. `archaeolink/lado` und `leiza-rse/tiger` sind öffentlich.

**Ergebnis:** drei Pull Requests — `lado.ttl` bekommt die gemeinsamen Terme und
eine eigene Ontologie-IRI, `alligator.ttl` und `TiGeR.ttl` werden Module mit
`owl:imports` und eigener IRI.

**Fertig, wenn:** alle drei Dateien zusammen in einen Graphen geladen genau eine
`owl:Ontology` je Datei ergeben, `:cax` genau einmal deklariert ist und
`Alligator_Event` wie `TiGeR_Event` unter `lado:Event` hängen.

**Was auf dieses Repo entfällt:** `alligator.ttl` verliert `cax`, `cay`, `caz`
an den Kern und behält die acht Properties der Nachbarschaftsschätzung.
`Alligator_Event` bekommt `rdfs:subClassOf lado:Event`. Die Ausgabedateien
ändern sich dadurch **nicht** — die Terme behalten ihre IRIs, nur ihre
Deklaration zieht um. Ein Test, der beide Turtle-Ausgaben gegen die
zusammengeladenen Vokabulare prüft, wäre hier zum ersten Mal möglich und
sinnvoll.

**Zu beachten:**

- Reihenfolge: der Kern zuerst, sonst importieren die Module ins Leere.
- Die Triceratops Edition ist veröffentlicht. Eine Termdeklaration von einer
  Datei in eine andere zu verschieben ändert die Semantik nicht, die IRI bleibt
  — aber es ist eine neue Version und gehört in `owl:versionInfo`.
- **[OFFEN]** Ob `eventname` und `teventname` in den Kern wandern oder
  zugunsten von `rdfs:label` entfallen. Letzteres wäre sauberer und bricht
  bestehende Daten.
- Sinnvoll erst nach S8c: dann ist klar, wie viele Terme insgesamt in den Kern
  gehören, und es wird ein Umzug statt zweier.

# Teil D — Offene Punkte

Nicht einem Schritt zugeordnet, aber nicht zu vergessen:

- **Goldene `ca.py` — umgesetzt (C3, 2026-12-07).** Die Rechnung von Schritt 1 kommt aus
  [alligator-ca](https://github.com/alpaca-fair-framework/alligator-ca): `py/alligator_ca/` ist eine Kopie von
  `python/src/alligator_ca/` (Version, Commit und SHA-256 je Datei in `ORIGIN.json`; `py/sync_alligator_ca.py <checkout>`
  schreibt sie, `tests/test_alligator_ca.py` prüft sie, mit `ALLIGATOR_CA_CHECKOUT` auch gegen einen Checkout). Entschieden im
  Dialog: **Kopie mit Versionsstempel** (läuft offline und unter Pyodide; pip und Submodul wurden verworfen) und **dünne Schicht** in
  `py/alligator/ca.py` für das, was nur die Engine kann: `--sign-convention lapack` (numpy; nimmt die Zeichen aus
  `svd` und dreht die Achsen von `alligator_ca` mit `sign="none"`), `preview()`, `report()` (der ADP-Text), `plot_data()`, die
  Schalter der Kommandozeile und `AlligatorError` statt `CaError`. Die Provenienz nennt `alligator-ca` (neu: `software.language`),
  das PROV-O-Turtle `prov:wasAssociatedWith` zeigt auf dessen Repository; die sechs Dateien `output/<ds>/<ds>_ca.{agt,json,ttl}`
  ändern sich nur dadurch, Koordinaten, Bericht und Plot nicht. **Regel:** Rechnung ändern heißt in alligator-ca ändern, dort
  taggen, hier neu kopieren. `docs/data/alligator-engine.zip` trägt `alligator_ca/` mit.
- **Die Golden Files müssen neu gezogen werden.** Die sechs Dateien in `v1/`
  stammen aus einem früheren Stand und aus je einem eigenen API-Aufruf, weshalb
  jede andere IDs trägt. Für S1 bis S3 genügt das, weil namensbasiert verglichen
  wird. Für einen belastbaren Abnahmetest sollten alle sechs Ausgaben in einer
  Sitzung von <https://tools.leiza.de/alligator/> gezogen und mit dem
  Eingabefile zusammen unter `tests/reference/` abgelegt werden.
  **Teilweise entschärft am 2026-08-28:** `leiza-scit/grapHNR23` veröffentlicht
  Cypher, Turtle und AMT für genau den `potterlimes`-Datensatz — dieselbe
  AGT-Datei bis auf die Kopfzeilennamen. Sie liegen jetzt unter
  `tests/reference/potterlimes/` und bestätigen S1 und den Cypher-Teil von S2
  auf dem gewichteten Fall, unabhängig von `v1/`. Was weiterhin fehlt: eine
  einzige Sitzung, eine protokollierte Dienstversion, und Timeline, Graph und
  Matrizen für den zweiten Datensatz, die dort nie veröffentlicht wurden.
- **Der `ae:`-Namensraum ist in freier Wildbahn dreifach belegt.** Java schreibt
  `http://example.net/event#`, `grapHNR23` veröffentlicht
  `http://data.archaeology.link/data/ae/`, `CAA2026-alligator` nutzt
  `http://leiza-scit.github.io/CAA2026-alligator/`. Die gelebte Praxis ist also
  ein Namensraum **pro Datensatz beziehungsweise pro Repositorium**, nicht ein
  globaler. S3 hat den mittleren festgeschrieben, weil eine Festlegung besser
  ist als eine Vermutung (A6), aber der Punkt bleibt offen: sobald ein zweites
  Repositorium diese Ausgaben veröffentlicht, braucht `rdf.EVENT` ein
  `--base-uri` auf der Kommandozeile. Solange es eine Konstante an genau einer
  Stelle ist, kostet dieser Schritt eine Zeile.
- **Die SVG-Byte-Stabilität hält innerhalb einer Maschine, aber nicht über
  Maschinen hinweg.** Beim Neubau in S3 kamen `<ds>_timeline.svg` und
  `<ds>_matrix_dist.svg` beider Datensätze verändert heraus, obwohl an den
  Abbildungen nichts angefasst wurde. Der ganze Unterschied ist `M -0` statt
  `M 0` in einem Markerpfad und die daraus folgende andere Pfad-ID: negatives
  Null. Gleiche matplotlib-, pillow- und numpy-Version, zweimal hintereinander
  auf derselben Maschine byte-gleich — es liegt an der Gleitkommaarithmetik
  darunter, nicht an `wd_repro.py`. Für die Praxis heisst das: `output/` bleibt
  reproduzierbar für den, der es gebaut hat, und wer die Abbildungen auf einer
  anderen Maschine neu baut, bekommt einen Diff über vier Dateien ohne
  inhaltlichen Unterschied. Zu entscheiden in S7, ob `short_float_fmt` das
  Vorzeichen der Null normalisieren soll oder ob die SVGs aus `output/`
  ausziehen.
- Der Dezimaltrenner der Distanzmatrix hängt an der Server-Locale (D-10). Falls
  jemand veröffentlichte Alligator-Matrizen weiterverarbeitet, ist das eine
  Fussangel, die nicht bei uns liegt, aber erwähnt gehört.
- Die Freksa-Semi-Intervallrelationen sind in `AllenInttervalAlgebra`
  implementiert und werden nie aufgerufen; die 20 zugehörigen Rollen (`ol`,
  `yo`, `hh`, `tt`, `sv`, `sb`, `pr`, `sd`, `bd`, `db`, `ob`, `ys`, `sc`, `bc`,
  `oc`, `yc`, `ct`) stehen aber im AMT-Block und tragen dort Axiome. Sie kommen
  also nur über das Reasoning ins Spiel. Beim Extrahieren der Axiomdatei nicht
  wegkürzen.
- `getAllenRelationShortDescriptions` hat zwei kollidierende Zweige: `sb` gibt
  einmal *survived by* und einmal *survives* zurück, der zweite ist
  unerreichbar. Nur relevant, falls die Beschreibungen je in eine Ausgabe
  wandern.
- **`rgzm:q` ist geklärt** (S3). Die Rolle trägt das Label `questionmark`,
  steht in 30 der 126 Rollenkettenaxiome und hat keine Entsprechung unter den
  13 Allen-Zeichen — sie ist die *unbestimmte* Relation der Kompositionstafel.
  Zwei Eigenschaften belegen das: sobald `q` in einer Kette vorkommt, ist die
  Folgerung wieder `q`, sie absorbiert also; und sie ist die Folgerung überall
  dort, wo die Komposition zweier Relationen mehrdeutig ist (`b ∘ a`, `d ∘ di`).
  Wir schreiben sie nie als Kante — sie entsteht erst im Reasoning der Engine.
  Die Axiomdatei trägt sie vollständig. S6 hat die Deutung bestätigt: In Allens
  Kompositionstafel sind `b;bi` und `d;di` genau die beiden Einträge, deren
  Ergebnis die volle Menge aller 13 Relationen ist. AMT kann keine Disjunktion
  ausdrücken, also steht `q` für eine. Daraus folgt auch D-19: „irgendeine
  Relation" schließt Gleichheit ein, `q` kann nicht selbstdisjunkt sein.
  **Belegt** ist es seit S8a: Freksa führt die Relation in Figure 7 als `?`,
  *no information*, mit der Disjunktion aller dreizehn Allen-Relationen und der
  Bedingung *none*. Die Herleitung aus der Kompositionstafel und der Aufsatz
  sagen dasselbe.
- **Der Java-Axiomblock war an fünf Stellen falsch** (S6, S6b): drei Zeilen der
  Kompositionstafel (D-20) und zwei `SelfDisjointAxiom` (D-19). Beides ist in
  `vocab/amt_allen_axioms.ttl` korrigiert, in einem Zug, weil ein Teilfix die
  Verletzungen nur verschoben hätte. Die veröffentlichten Java-Ausgaben in
  `tests/reference/` tragen die Fehler weiter; wer sie mit unseren vergleicht,
  findet genau diese fünf Stellen und keine sechste — `test_rdf.py` prüft das.
  Offen bleibt, ob der Java-Alligator und die Dateien in grapHNR23 nachgezogen
  werden.
- **Die drei stehengelassenen `SelfDisjointAxiom` sind entschieden und
  gestrichen** (S6b, S8a). `hh`, `tt` und `ct` behielten ihre Axiome, weil ihre
  Labels dagegen sprachen, ihre gemeinte Lesart aber nicht aus der Datei zu
  lesen war. Freksas Figure 7 liest sie: `hh` = `si = s`, `tt` = `fi = f`,
  `ct` = `o fi di si = s d f oi` — alle drei enthalten `=`, alle drei sind
  reflexiv, alle drei dürfen nicht selbstdisjunkt sein. Die Rechnung in S8a hat
  zwei weitere gefunden, `bd` und `db`; zusammen D-21. Dazu D-22 (`hh`, `tt`
  selbstinvers).
- **Disjunktheit zwischen feinen Relationen — erledigt (D-26).** Der Allen-Block
  deklariert von den 78 Paaren zweier feiner Relationen nur zwei (`a`/`b`,
  `m`/`mi`, je beide Richtungen; die Java-Fassung hat es so). Die übrigen 76
  stehen seit Patch 3 in `freksa_axioms.ttl` (jetzt 225 statt 149
  `DisjointAxiom`); `build_freksa.py` nimmt nur die beiden des Allen-Blocks aus.
  Die frühere Zahl 74 war falsch gezählt. Ein Paar mit `<` und `o` zugleich
  fängt die Konsistenzprüfung damit. Die Ausgaben beider Datensätze wurden neu
  gebaut; die Engine meldet keine neuen Inkonsistenzen.
- **Laufzeit und S5.** Siehe S8b: das Reasoning mit 1103 Axiomen kostet auf
  acht bis zwölf Ereignissen rund acht Sekunden. S5 sollte, bevor ein grosser
  Datensatz durch die `amt`-Phase geht, die Zahl der Ereignisse gegen die
  Laufzeit messen; das Wachstum ist mindestens kubisch (Ketten über Tripel).
- **Das Hextupel der Engine 0.7.0 — erledigt (D-27, siehe unten).** Ursprüngliche Frage: Seit 0.6.0 kann jede Aussage
  `fw:hasType` (`fw:Vagueness`, `fw:Uncertainty`, `fw:FuzzinessWobbliness`,
  seit 0.7.0 `fw:Certainty`) und `fw:hasMethod` tragen. Wir schreiben beides
  nicht. Naheliegend wäre: eine aus zwei bekannten Enden gerechnete Relation
  als `fw:Certainty`, eine aus geschätzten Enden als `fw:Uncertainty`, mit der
  Methode „nächster fixierter Nachbar". Das ersetzte die beiden Gewichte `0.99`
  und `0.95`, die heute dasselbe ausdrücken müssen. Zu entscheiden, wenn die
  Visualisierungen den Typ anzeigen sollen.
- **Neubau mit `--formats ttl,amt`.** Wer nach geänderten Axiomen
  `python py/main.py alligator --dataset <ds>` ohne `--formats` laufen lässt,
  schreibt auch die SVGs neu und bekommt den `-0`-Diff (siehe oben, S7). Für den
  Neubau von Turtle und AMT genügt `--formats ttl,amt`.
- `Timeline.writeTimeline` und `Graph.writeGraph` schreiben nach `../timeline/`
  und `../graph/`, `AlligatorAPI.loadCAgetRDF` nach
  `/opt/tomcat/webapps/alligator-files/`. Alle drei sind tote Pfade aus der
  Serverzeit und erklären, warum das Werkzeug nie Dateien abgelegt hat, die
  jemand wiederfinden konnte.
- **Läuft der Java-Alligator noch, wenn wir ihn brauchen?** Die Golden Files
  hängen daran. Sobald sie einmal gezogen und im Repo sind, ist die Abhängigkeit
  erledigt — das sollte früh geschehen, nicht in S7. Beim Neuziehen zu
  protokollieren: Datum, die von `GET /` gemeldete Version aus `POM.getInfo()`,
  und dass alle sieben Ausgaben aus **einer** Sitzung mit **einer**
  Eingabedatei stammen. Beides gehört nach `tests/reference/README.md`.
- `alligator-app` liest die AGT-Datei clientseitig mit `jquery.csv` und schickt
  sie unverändert weiter. Der Parser dort ist also gar keiner; falls die
  Pages-Seite je wieder Dateien annehmen soll, ist das eine offene Baustelle.
- **`data/romanempire/romanempire.csv` und `romanempire.agt` gehören nicht
  zusammen** (S5). Beide bleiben als Testdaten liegen, die CSV taugt aber nicht
  als Abnahmefall für die CA-Phase. Wenn ein passendes Paar vorliegt, wird die
  alte CSV entweder ersetzt oder als „Beispiel, nicht Quelle" gekennzeichnet.
- Der Java-Alligator wertet die Zeile `#true` / `#false` aus, aber weder das
  R-Skript noch die Formatbeschreibung sagen, wann `false` sinnvoll ist. Mit
  `--weights equal` bildet die CA-Phase es ab; ob es jemals benutzt wurde, ist
  unklar.
- Die JPEGs sind das erste Binärformat im versionierten `output/`. Bei zwei
  Datensätzen sind das rund 3 MB; bei einer CA über 500 Töpfer wird die
  Distanzmatrix als Bild sinnlos und als Datei gross. Zusammen mit dem Punkt
  unten neu zu entscheiden — womöglich Bilder nur für die Datensätze, die auch
  im Paper stehen.
- Ob `output/` dauerhaft versioniert bleibt, hängt daran, wie viele Datensätze
  dazukommen. Bei einem Dutzend Ereignissen sind es Kilobytes; bei einer CA über
  500 Töpfer wächst die Distanzmatrix quadratisch. Neu entscheiden, sobald der
  erste grosse Datensatz vorliegt.
