/* The viewer (steps S4 and S4b of the work plan, PRIMER part C).
 *
 * It shows the files that `python py/main.py docs` copied to data/<dataset>/,
 * and, after an upload, the files that `alligator.web` returned for an *.agt
 * file under Pyodide (upload.js). Both come through the same `load`, so no view
 * knows where its file came from.
 *
 * Plain ES2015, no framework. The charts are in charts.js; vis.js (networks) and CodeMirror are vendored under vendor/.
 */
(function () {
  "use strict";

  var DATA = "data/";
  var root = document.documentElement;

  // ------------------------------------------------------------------ text
  var TEXT = {
    en: {
      "view.timeline": "Timeline", "view.ca": "Correspondence analysis", "view.graph": "Allen graph", "view.chain": "Allen chain", "view.matrix_allen": "Allen matrix",
      "view.matrix_semi": "Semi-interval matrix", "view.matrix_dist": "Distance matrix",
      "view.ttl": "Turtle", "view.amt_ttl": "AMT Turtle", "view.cypher": "Cypher",
      "view.reasoned": "Reasoned graph", "view.reasoned_ttl": "Reasoned Turtle",
      "mode.bars": "Bars", "mode.rows": "Rows with CA", "mode.classic": "Classic (zoom)",
      "side.2d": "2D", "side.3d": "3D", "side.hint3d": "Drag the plot to turn it, scroll to zoom, double-click to reset.",
      "ca.run": "Calculating the correspondence analysis…", "ca.failed": "The analysis failed: {message}",
      "ca.summary": "{entries} entries, {kept} after the minimum conditions; {types} types, {units} units; {points} points written, eigenvalues {eig}.",
      "ca.discarded": "Left out: {types} type(s) and {units} unit(s) under the minimum, {nodate} point(s) without a date, {nopoint} date(s) without a point.",
      "ca.recorded": "The settings and what was left out travel with the file (#provenance) and as JSON and Turtle.",
      "ca.template": "No dates given: a table to fill in was written into the field. Enter from, to and fixed, then run again.",
      "ca.nocounts": "Open a file of counts first.", "amt.none": "No dataset with an AMT Turtle yet: run step 2 first.", "amt.run": "Running AMT.engine …", "amt.done": "{name}: {edges} edges after the reasoning{validated}.", "amt.validated": ", validated with SHACL", "amt.failed": "AMT.engine failed: {message}",
      "ca.analysed": "{entries} entries, {kept} after the minimum conditions; {types} types, {units} units; total inertia {inertia}.",
      "ca.axis": "{a} ({p} %)", "ca.axis2": "Dimension {n} ({p} %)", "ca.kind.type": "type", "ca.kind.unit": "unit",
      "ca.o.list": "list: type, unit, incidences", "ca.o.matrix": "matrix of types and units",
      "ca.o.tab": "tab", "ca.o.comma": "comma", "ca.o.semicolon": "semicolon", "ca.o.space": "space",
      "ca.o.double": "double quote", "ca.o.single": "single quote", "ca.o.none": "none",
      "ca.o.auto": "detect", "ca.o.yes": "yes", "ca.o.no": "no",
      "ca.o.both": "units and types", "ca.o.col": "units only (as the R script)", "ca.o.row": "types only",
      "ca.o.last": "last count (as the R script)", "ca.o.sum": "add up",
      "ca.o.maxabs": "largest coordinate positive", "ca.o.asis": "as calculated",
      "ca.o.lapack": "as on the ADP page (R, LAPACK; loads numpy)",
      "pv.line": "Line", "pv.file": "Data from the file", "pv.applied": "Data with the settings applied",
      "pv.all": "All entries", "pv.kept": "Remaining entries", "pv.types": "Remaining types", "pv.units": "Remaining units",
      "pv.min": "Minimum", "pv.minvalue": "types {t}, units {u}",
      "pv.more": "Only the first {n} of {total} lines are shown; the counts are of the whole file.",
      "pv.errors": "{n} cell(s) are not numbers; the analysis stops at the first one.",
      "pv.run": "Reading the settings…",
      "ca.o.eigen": "eigenvalues", "ca.o.equal": "equal, 1|1|1",
      "fig.svg": "SVG", "fig.png": "PNG (high resolution)", "fig.full": "Full screen",
      "sort.label": "Sort by", "sort.start": "start", "sort.name": "name", "sort.x": "CA x", "sort.y": "CA y", "sort.z": "CA z",
      "graph.hint": "Click a node to show only its relations (with their labels); click the background to show all.", "msort.label": "Order", "msort.start": "by start", "msort.name": "by name", "layout.label": "Layout", "layout.force": "force", "layout.circle": "circle", "layout.time": "by time",
      "chain.hint": "Each event keeps only the relation to its nearest earlier and its nearest later neighbour (by midpoint); the line style tells how close the relation is: thick = meets, dashed = overlaps, dotted = borders and inside, thin = before.", "reasoned.hint": "Roles in brackets are inferred; loops are not drawn. Click a node to show only its relations; click the background to show all.", "filter.weight": "weight", "weight.all": "all", "weight.high": "at least 0.99", "weight.one": "1 only", "filter.label": "Show", "filter.semi": "semi-interval", "filter.inferred": "inferred edges",
      "group.before": "before / after", "group.meets": "meets", "group.overlaps": "overlaps",
      "group.borders": "starts / finishes", "group.inside": "during / contains", "group.equals": "equals", "group.any": "other",
      "legend.fixed": "both ends dated by the file",
      "legend.floating": "an end dated from the nearest fixed neighbour (hatched)",
      "legend.error": "the end lies before the start",
      "legend.link": "dashed line: neighbour the date was taken from",
      "legend.semi": "semi-interval relation", "legend.asserted": "asserted", "legend.inferred": "inferred by AMT.engine",
      "legend.near": "near", "legend.far": "far",
      "side.ca": "Correspondence analysis", "side.axes": "axes",
      "tip.start": "start estimated from {name} (CA distance {d})",
      "tip.end": "end estimated from {name} (CA distance {d})",
      "tip.reversed": "the end lies before the start",
      "aria.timeline": "Timeline of the events", "aria.chain": "Allen chain: each event with its nearest earlier and later neighbour", "chain.order": "ordered by the midpoint of the dates", "aria.ca": "Events in CA space, axes {axes}",
      "back.fixed": "← the committed emperors",
      "choose": "Choose a dataset above, or make your own: pick an example or open files in the two steps below.",
      "choose.option": "— choose a dataset —", "example.option": "— load an example —",
      "example.loading": "Loading the example…", "example.failed": "The example could not be loaded: {message}",
      "loading": "Loading…", "none": "No view is available for this dataset.",
      "nodata": "No dataset yet. Run python py/main.py alligator, then python py/main.py docs.",
      "serve": " — the page needs to be served over HTTP, for example with `python -m http.server -d docs`; opening the file directly is blocked by the browser.",
      "upload.step": "Transforming in the browser, step {n} of {of}: {what}…",
      "upload.s1": "loading Python", "upload.s2": "loading rdflib", "upload.s3": "unpacking Alligator", "upload.s4": "calculating",
      "upload.done": "{name}: {n} events transformed in your browser.",
      "upload.warnings": "{n} warning(s): {first}",
      "upload.failed": "The file could not be transformed: {message}",
      "upload.label": " (your file)",
      "dl.timeline": "timeline (JSON)", "dl.events": "events and CA coordinates (JSON)", "dl.graph": "graph (JSON)",
      "dl.matrix_allen": "Allen matrix (JSON)", "dl.matrix_dist": "distance matrix (JSON)", "dl.matrix_semi": "semi-interval matrix (JSON)",
      "dl.matrix_semi_csv": "semi-interval matrix (CSV)", "dl.matrix_allen_csv": "Allen matrix (CSV)", "dl.matrix_dist_csv": "distance matrix (CSV)",
      "dl.ttl": "Alligator Turtle", "dl.amt_ttl": "AMT Turtle", "dl.cypher": "Cypher",
      "dl.reasoned_ttl": "reasoned Turtle (AMT.engine)", "dl.reasoned_cypher": "reasoned Cypher (AMT.engine)",
      "dl.reasoned_nodes": "reasoned nodes (CSV)", "dl.reasoned_edges": "reasoned edges (CSV)",
      "dl.fig_timeline": "figure: timeline (SVG)", "dl.fig_graph": "figure: graph (SVG)",
      "dl.fig_matrix_allen": "figure: Allen matrix (SVG)", "dl.fig_matrix_dist": "figure: distance matrix (SVG)"
    },
    de: {
      "view.timeline": "Zeitleiste", "view.ca": "Korrespondenzanalyse", "view.graph": "Allen-Graph", "view.chain": "Allen-Kette", "view.matrix_allen": "Allen-Matrix",
      "view.matrix_semi": "Halbintervall-Matrix", "view.matrix_dist": "Distanzmatrix",
      "view.ttl": "Turtle", "view.amt_ttl": "AMT-Turtle", "view.cypher": "Cypher",
      "view.reasoned": "Graph mit Schlussfolgerung", "view.reasoned_ttl": "Turtle mit Schlussfolgerung",
      "mode.bars": "Balken", "mode.rows": "Zeilen mit CA", "mode.classic": "Klassisch (Zoom)",
      "side.2d": "2D", "side.3d": "3D", "side.hint3d": "Zum Drehen den Plot ziehen, mit dem Mausrad zoomen, Doppelklick setzt zurück.",
      "ca.run": "Die Korrespondenzanalyse wird berechnet …", "ca.failed": "Die Analyse ist fehlgeschlagen: {message}",
      "ca.summary": "{entries} Einträge, {kept} nach den Minimalbedingungen; {types} Types, {units} Units; {points} Punkte geschrieben, Eigenwerte {eig}.",
      "ca.discarded": "Weggelassen: {types} Type(s) und {units} Unit(s) unter dem Minimum, {nodate} Punkt(e) ohne Datierung, {nopoint} Datierung(en) ohne Punkt.",
      "ca.recorded": "Einstellungen und Verworfenes reisen mit der Datei (#provenance) sowie als JSON und Turtle.",
      "ca.template": "Keine Datierungen angegeben: eine Tabelle zum Ausfüllen steht jetzt im Feld. Trage from, to und fixed ein und starte erneut.",
      "ca.nocounts": "Öffne zuerst eine Datei mit Zählungen.", "amt.none": "Noch kein Datensatz mit AMT-Turtle: zuerst Schritt 2 ausführen.", "amt.run": "AMT.engine läuft …", "amt.done": "{name}: {edges} Kanten nach dem Schlussfolgern{validated}.", "amt.validated": ", mit SHACL validiert", "amt.failed": "AMT.engine fehlgeschlagen: {message}",
      "ca.analysed": "{entries} Einträge, {kept} nach den Minimalbedingungen; {types} Types, {units} Units; Gesamtträgheit {inertia}.",
      "ca.axis": "{a} ({p} %)", "ca.axis2": "Dimension {n} ({p} %)", "ca.kind.type": "Type", "ca.kind.unit": "Unit",
      "ca.o.list": "Liste: Type, Unit, Incidences", "ca.o.matrix": "Matrix aus Types und Units",
      "ca.o.tab": "Tabulator", "ca.o.comma": "Komma", "ca.o.semicolon": "Semikolon", "ca.o.space": "Leerzeichen",
      "ca.o.double": "doppeltes Anführungszeichen", "ca.o.single": "einfaches Anführungszeichen", "ca.o.none": "keiner",
      "ca.o.auto": "erkennen", "ca.o.yes": "ja", "ca.o.no": "nein",
      "ca.o.both": "Units und Types", "ca.o.col": "nur Units (wie das R-Skript)", "ca.o.row": "nur Types",
      "ca.o.last": "letzte Zählung (wie das R-Skript)", "ca.o.sum": "addieren",
      "ca.o.maxabs": "größte Koordinate positiv", "ca.o.asis": "wie berechnet",
      "ca.o.lapack": "wie auf der ADP-Seite (R, LAPACK; lädt numpy)",
      "pv.line": "Zeile", "pv.file": "Daten aus Datei", "pv.applied": "Daten mit angewandten Einstellungen",
      "pv.all": "Anzahl aller Einträge", "pv.kept": "Anzahl verbleibender Einträge", "pv.types": "Anzahl verbleibender Types", "pv.units": "Anzahl verbleibender Units",
      "pv.min": "Minimum", "pv.minvalue": "Types {t}, Units {u}",
      "pv.more": "Nur die ersten {n} von {total} Zeilen werden gezeigt; die Zahlen gelten für die ganze Datei.",
      "pv.errors": "{n} Zelle(n) sind keine Zahlen; die Analyse bricht bei der ersten ab.",
      "pv.run": "Lese die Einstellungen…",
      "ca.o.eigen": "Eigenwerte", "ca.o.equal": "gleich, 1|1|1",
      "fig.svg": "SVG", "fig.png": "PNG (hochauflösend)", "fig.full": "Vollbild",
      "sort.label": "Sortieren nach", "sort.start": "Beginn", "sort.name": "Name", "sort.x": "CA x", "sort.y": "CA y", "sort.z": "CA z",
      "graph.hint": "Auf einen Knoten klicken: nur seine Relationen (mit Beschriftung) bleiben sichtbar; Klick auf den Hintergrund zeigt wieder alle.", "msort.label": "Reihenfolge", "msort.start": "nach Beginn", "msort.name": "nach Name", "layout.label": "Anordnung", "layout.force": "Kräfte", "layout.circle": "Kreis", "layout.time": "nach Zeit",
      "chain.hint": "Jedes Ereignis behält nur die Relation zu seinem nächsten früheren und nächsten späteren Nachbarn (nach Mittelpunkt); die Linie zeigt, wie eng die Relation ist: dick = trifft, gestrichelt = überlappt, gepunktet = Rand und innen, dünn = davor.", "reasoned.hint": "Rollen in Klammern sind abgeleitet; Schleifen werden nicht gezeichnet. Auf einen Knoten klicken: nur seine Relationen bleiben sichtbar; Klick auf den Hintergrund zeigt wieder alle.", "filter.weight": "Gewicht", "weight.all": "alle", "weight.high": "mindestens 0,99", "weight.one": "nur 1", "filter.label": "Zeigen", "filter.semi": "Halbintervall", "filter.inferred": "abgeleitete Kanten",
      "group.before": "vor / nach", "group.meets": "trifft", "group.overlaps": "überlappt",
      "group.borders": "beginnt / endet", "group.inside": "während / enthält", "group.equals": "gleich", "group.any": "sonstige",
      "legend.fixed": "beide Enden von der Datei datiert",
      "legend.floating": "ein Ende vom nächsten festen Nachbarn datiert (schraffiert)",
      "legend.error": "das Ende liegt vor dem Beginn",
      "legend.link": "gestrichelte Linie: Nachbar, von dem das Datum stammt",
      "legend.semi": "Halbintervall-Relation", "legend.asserted": "behauptet", "legend.inferred": "von AMT.engine abgeleitet",
      "legend.near": "nah", "legend.far": "fern",
      "side.ca": "Korrespondenzanalyse", "side.axes": "Achsen",
      "tip.start": "Beginn geschätzt nach {name} (CA-Distanz {d})",
      "tip.end": "Ende geschätzt nach {name} (CA-Distanz {d})",
      "tip.reversed": "das Ende liegt vor dem Beginn",
      "aria.timeline": "Zeitleiste der Ereignisse", "aria.chain": "Allen-Kette: jedes Ereignis mit seinem nächsten früheren und späteren Nachbarn", "chain.order": "geordnet nach dem Mittelpunkt der Datierung", "aria.ca": "Ereignisse im CA-Raum, Achsen {axes}",
      "back.fixed": "← die eingecheckten Kaiser",
      "choose": "Wähle oben einen Datensatz, oder mache einen eigenen: nimm ein Beispiel oder öffne in den zwei Schritten unten Dateien.",
      "choose.option": "— Datensatz wählen —", "example.option": "— Beispiel laden —",
      "example.loading": "Lade das Beispiel …", "example.failed": "Das Beispiel ließ sich nicht laden: {message}",
      "loading": "Lade …", "none": "Für diesen Datensatz gibt es keine Ansicht.",
      "nodata": "Noch kein Datensatz. Führe python py/main.py alligator aus, danach python py/main.py docs.",
      "serve": " — die Seite muss über HTTP ausgeliefert werden, etwa mit `python -m http.server -d docs`; die Datei direkt zu öffnen blockiert der Browser.",
      "upload.step": "Umwandlung im Browser, Schritt {n} von {of}: {what} …",
      "upload.s1": "Python wird geladen", "upload.s2": "rdflib wird geladen", "upload.s3": "Alligator wird entpackt", "upload.s4": "es wird gerechnet",
      "upload.done": "{name}: {n} Ereignisse in deinem Browser umgewandelt.",
      "upload.warnings": "{n} Warnung(en): {first}",
      "upload.failed": "Die Datei konnte nicht umgewandelt werden: {message}",
      "upload.label": " (deine Datei)",
      "dl.timeline": "Zeitleiste (JSON)", "dl.events": "Ereignisse und CA-Koordinaten (JSON)", "dl.graph": "Graph (JSON)",
      "dl.matrix_allen": "Allen-Matrix (JSON)", "dl.matrix_dist": "Distanzmatrix (JSON)", "dl.matrix_semi": "Halbintervall-Matrix (JSON)",
      "dl.matrix_semi_csv": "Halbintervall-Matrix (CSV)", "dl.matrix_allen_csv": "Allen-Matrix (CSV)", "dl.matrix_dist_csv": "Distanzmatrix (CSV)",
      "dl.ttl": "Alligator-Turtle", "dl.amt_ttl": "AMT-Turtle", "dl.cypher": "Cypher",
      "dl.reasoned_ttl": "Turtle mit Schlussfolgerung (AMT.engine)", "dl.reasoned_cypher": "Cypher mit Schlussfolgerung (AMT.engine)",
      "dl.reasoned_nodes": "Knoten mit Schlussfolgerung (CSV)", "dl.reasoned_edges": "Kanten mit Schlussfolgerung (CSV)",
      "dl.fig_timeline": "Abbildung: Zeitleiste (SVG)", "dl.fig_graph": "Abbildung: Graph (SVG)",
      "dl.fig_matrix_allen": "Abbildung: Allen-Matrix (SVG)", "dl.fig_matrix_dist": "Abbildung: Distanzmatrix (SVG)"
    }
  };

  function lang() {
    return root.getAttribute("data-lang") === "de" ? "de" : "en";
  }

  function t(key, vars) {
    var text = (TEXT[lang()][key] !== undefined ? TEXT[lang()][key] : TEXT.en[key]);
    if (text === undefined) { return key; }
    return text.replace(/\{(\w+)\}/g, function (match, name) {
      return vars && vars[name] !== undefined ? vars[name] : match;
    });
  }
  Charts.text = t;

  // ----------------------------------------------------------------- views
  // The views in the order of the tabs. A view is offered when its files exist.
  var VIEWS = [
    { id: "timeline", needs: ["timeline", "events"] },
    { id: "ca", needs: ["events"] },
    { id: "graph", needs: ["graph"] },
    { id: "chain", needs: ["events", "matrix_allen"] },
    { id: "matrix_allen", needs: ["matrix_allen"] },
    { id: "matrix_semi", needs: ["matrix_semi"] },
    { id: "matrix_dist", needs: ["matrix_dist"] },
    { id: "ttl", needs: ["ttl"], text: { key: "ttl", mode: "text/turtle" } },
    { id: "amt_ttl", needs: ["amt_ttl"], text: { key: "amt_ttl", mode: "text/turtle" } },
    { id: "cypher", needs: ["cypher"], text: { key: "cypher", mode: null } },
    { id: "reasoned", needs: ["reasoned_nodes", "reasoned_edges"] },
    { id: "reasoned_ttl", needs: ["reasoned_ttl"], text: { key: "reasoned_ttl", mode: "text/turtle" } }
  ];

  // The files offered for download, in this order, with the label dl.<key>.
  var DOWNLOADS = [
    "timeline", "events", "graph", "matrix_allen", "matrix_allen_csv", "matrix_semi", "matrix_semi_csv",
    "matrix_dist", "matrix_dist_csv", "ttl", "amt_ttl", "cypher", "reasoned_ttl", "reasoned_cypher",
    "reasoned_nodes", "reasoned_edges", "fig_timeline", "fig_graph", "fig_matrix_allen", "fig_matrix_dist"
  ];

  // What an uploaded dataset's files are called, as key -> suffix after the name
  var UPLOAD_SUFFIX = {
    timeline: "_timeline.json", events: "_events.json", graph: "_graph.json",
    matrix_allen: "_matrix_allen.json", matrix_dist: "_matrix_dist.json", matrix_semi: "_matrix_semi.json",
    matrix_allen_csv: "_matrix_allen.csv", matrix_dist_csv: "_matrix_dist.csv", matrix_semi_csv: "_matrix_semi.csv",
    ttl: ".ttl", amt_ttl: "_amt.ttl", cypher: ".cypher"
  };

  var els = {
    dataset: document.getElementById("dataset"),
    views: document.getElementById("views"),
    message: document.getElementById("message"),
    toolbar: document.getElementById("toolbar"),
    figbar: document.getElementById("figbar"),
    pane: document.getElementById("main-pane"),
    legend: document.getElementById("legend"),
    split: document.getElementById("split"),
    canvas: document.getElementById("canvas"),
    side: document.getElementById("side"),
    downloads: document.getElementById("downloads"),
    downloadsList: document.getElementById("downloads-list"),
    upload: document.getElementById("upload"),
    drop: document.getElementById("drop"),
    progress: document.getElementById("upload-progress"),
    file: document.getElementById("agt-file"),
    outputs: document.getElementById("outputs")
  };

  // A page that shows one dataset only (the method test) names it on the body.
  var FIXED = document.body.getAttribute("data-dataset") || "";

  var state = {
    index: null, datasets: [], dataset: null, view: null, live: null,
    mode: "bars", sort: "start", msort: "start", layout: "force", proj: "xy", dim: "2d", turn: { yaw: 0.6, pitch: 0.35 },
    ca: null,
    hidden: {}, inferred: true, minWeight: "0", amtLast: null
  };
  var memory = {};
  var blobs = {};
  var eventCache = {};

  // --------------------------------------------------------------- loading
  function load(path, as) {
    if (memory[path] !== undefined) {
      var text = memory[path];
      return Promise.resolve(as === "json" ? JSON.parse(text) : text);
    }
    return fetch(DATA + path).then(function (response) {
      if (!response.ok) {
        throw new Error(path + ": HTTP " + response.status);
      }
      return as === "json" ? response.json() : response.text();
    });
  }

  function urlOf(path) {
    if (memory[path] === undefined) {
      return DATA + path;
    }
    if (!blobs[path]) {
      blobs[path] = URL.createObjectURL(new Blob([memory[path]], { type: "text/plain;charset=utf-8" }));
    }
    return blobs[path];
  }

  function loadEvents(dataset) {
    var key = dataset.id;
    if (!eventCache[key]) {
      eventCache[key] = load(dataset.files.events, "json");
    }
    return eventCache[key];
  }

  function fail(error) {
    els.message.hidden = false;
    els.message.className = "error";
    els.message.textContent = error.message + (error.message.indexOf("HTTP") >= 0 || error instanceof TypeError ? t("serve") : "");
  }

  function say(text, kind) {
    els.message.hidden = !text;
    els.message.className = kind || "";
    els.message.textContent = text || "";
    var status = document.getElementById("upload-status");
    if (status && els.upload && !els.upload.hidden) {
      status.textContent = text || "";
      status.className = "note " + (kind || "");
    }
  }

  function escapeHtml(value) {
    return String(value).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  // The CSV the engine writes quotes fields that contain a comma or a quote.
  function parseCsv(text) {
    var rows = [];
    var row = [];
    var field = "";
    var quoted = false;
    for (var i = 0; i < text.length; i++) {
      var c = text[i];
      if (quoted) {
        if (c === '"' && text[i + 1] === '"') {
          field += '"';
          i++;
        } else if (c === '"') {
          quoted = false;
        } else {
          field += c;
        }
      } else if (c === '"') {
        quoted = true;
      } else if (c === ",") {
        row.push(field);
        field = "";
      } else if (c === "\n") {
        row.push(field);
        rows.push(row);
        row = [];
        field = "";
      } else if (c !== "\r") {
        field += c;
      }
    }
    if (field !== "" || row.length) {
      row.push(field);
      rows.push(row);
    }
    var header = rows.shift() || [];
    return rows.map(function (cells) {
      var record = {};
      header.forEach(function (name, n) {
        record[name] = cells[n];
      });
      return record;
    });
  }

  // ------------------------------------------------------------ small kit
  function color(name) {
    return getComputedStyle(root).getPropertyValue(name).trim();
  }

  function clear() {
    if (state.live && state.live.destroy) {
      state.live.destroy();
    }
    state.live = null;
    Charts.hub.reset();
    els.canvas.innerHTML = "";
    els.canvas.className = "";
    els.legend.hidden = true;
    els.legend.innerHTML = "";
    els.toolbar.hidden = true;
    els.toolbar.innerHTML = "";
    els.figbar.hidden = true;
    els.figbar.innerHTML = "";
    els.side.hidden = true;
    els.side.innerHTML = "";
    els.split.className = "split single";
  }

  function legend(items) {
    els.legend.innerHTML = items.join("");
    els.legend.hidden = false;
  }

  function chip(label, style, cls) {
    return "<span><i class='" + (cls || "") + "' style='" + (style || "") + "'></i>" + label + "</span>";
  }

  // a group of buttons of which one is pressed: [[value, label], ...]
  function segmented(items, current, onPick) {
    var box = document.createElement("span");
    box.className = "seg";
    items.forEach(function (item) {
      var button = document.createElement("button");
      button.type = "button";
      button.textContent = item[1];
      button.setAttribute("aria-pressed", String(item[0] === current));
      button.addEventListener("click", function () { onPick(item[0]); });
      box.appendChild(button);
    });
    return box;
  }

  function labelled(text, control) {
    var label = document.createElement("span");
    label.textContent = text;
    var box = document.createElement("span");
    box.appendChild(label);
    box.appendChild(document.createTextNode(" "));
    box.appendChild(control);
    return box;
  }

  function toolbar(nodes) {
    els.toolbar.innerHTML = "";
    nodes.forEach(function (node) { els.toolbar.appendChild(node); });
    els.toolbar.hidden = !nodes.length;
  }

  function figureLabel(key) {
    return t("fig." + key);
  }

  function filename(suffix) {
    return state.dataset.id + "_" + state.view + (suffix ? "_" + suffix : "");
  }

  // the buttons above the main figure: SVG, PNG, full screen
  function figure(getSvg, suffix) {
    els.figbar.innerHTML = "";
    els.figbar.appendChild(Figure.bar(els.pane, getSvg, filename(suffix), figureLabel));
    els.figbar.hidden = false;
  }

  // the correspondence analysis as a view of its own: two axes at a time, or all three turned and zoomed by hand
  function showCa(dataset) {
    return loadEvents(dataset).then(function (events) {
      var nodes = [segmented([["2d", t("side.2d")], ["3d", t("side.3d")]], state.dim, function (value) { state.dim = value; render(); })];
      if (state.dim === "3d") {
        var hint = document.createElement("span");
        hint.className = "note";
        hint.textContent = t("side.hint3d");
        nodes.push(hint);
      } else {
        nodes.push(labelled(t("side.axes"), segmented(
          [["xy", "x / y"], ["xz", "x / z"], ["yz", "y / z"]], state.proj,
          function (value) { state.proj = value; render(); }
        )));
      }
      toolbar(nodes);
      var holder = document.createElement("div");
      holder.className = "ca-holder ca-big";
      els.canvas.appendChild(holder);
      if (state.dim === "3d") {
        Charts.ca3d(holder, events, state.turn);
      } else {
        Charts.caPlot(holder, events, state.proj);
      }
      figure(function () { return Figure.fromChart(holder.querySelector("svg.chart")); }, "ca_" + (state.dim === "3d" ? "3d" : state.proj));
    });
  }

  // ----------------------------------------------------------------- views
  // The timeline of the first version of the page: vis.js, with zoom and pan.
  // Years become dates (the year 69 is 69 CE) so that the axis reads as years.
  function yearDate(value) {
    var date = new Date(Date.UTC(2000, 0, 1));
    date.setUTCFullYear(Math.floor(value), 0, 1);
    return date;
  }

  function showClassic(dataset) {
    return Promise.all([load(dataset.files.timeline, "json"), loadEvents(dataset)]).then(function (both) {
      // One row per event, its name in the left column: a name that is longer than its
      // bar then never runs over the next bar, and the bars need no text of their own.
      var groups = [];
      var items = both[0].map(function (item, n) {
        var start = Math.min(item.start, item.end);
        var end = Math.max(item.start, item.end);
        var plain = String(item.content).replace(/<[^>]*>/g, "");
        groups.push({ id: n, content: escapeHtml(plain) });
        var out = { id: item.id, group: n, content: "", title: plain + ": " + start + " – " + end, className: item.className, start: yearDate(start) };
        if (item.type === "point" || start === end) {
          out.type = "point";
        } else {
          out.end = yearDate(end);
        }
        return out;
      });
      legend([
        chip(t("legend.fixed"), "background: var(--fixed)"),
        chip(t("legend.floating"), "background: var(--floating)"),
        chip(t("legend.error"), "background: var(--error)")
      ]);
      state.live = new vis.Timeline(els.canvas, new vis.DataSet(items), new vis.DataSet(groups), {
        orientation: "top",
        stack: false, groupHeightMode: "fixed",
        format: { minorLabels: { year: "Y" }, majorLabels: { year: "", month: "Y", day: "Y" } }
      });
      // the figure of this variant is the bars chart of the same events
      figure(function () {
        var scratch = document.createElement("div");
        scratch.style.cssText = "position:absolute;left:-9999px;top:0;width:900px";
        document.body.appendChild(scratch);
        try {
          Charts.timeline(scratch, both[1], { strips: false, sort: "start" });
          return Figure.fromChart(scratch.querySelector("svg.chart"));
        } finally {
          document.body.removeChild(scratch);
        }
      }, "bars");
    });
  }

  function showTimeline(dataset) {
    var modes = [["bars", t("mode.bars")], ["rows", t("mode.rows")], ["classic", t("mode.classic")]];
    var nodes = [segmented(modes, state.mode, function (value) { state.mode = value; render(); })];
    {
      var select = document.createElement("select");
      ["start", "name", "x", "y", "z"].forEach(function (key) {
        var option = document.createElement("option");
        option.value = key;
        option.textContent = t("sort." + key);
        option.selected = key === state.sort;
        select.appendChild(option);
      });
      select.addEventListener("change", function () { state.sort = select.value; render(); });
      nodes.push(labelled(t("sort.label"), select));
    }
    toolbar(nodes);

    if (state.mode === "classic") {
      return showClassic(dataset);
    }
    return loadEvents(dataset).then(function (events) {
      legend([
        chip(t("legend.fixed"), "background: var(--fixed)"),
        chip(t("legend.floating"), "color: var(--floating); border-color: var(--floating)", "hatch"),
        chip(t("legend.error"), "background: var(--error)"),
        chip(t("legend.link"), "color: var(--muted)", "dash")
      ]);
      Charts.timeline(els.canvas, events, { strips: state.mode === "rows", sort: state.sort });
      figure(function () { return Figure.fromChart(els.canvas.querySelector("svg.chart")); }, state.mode);
    });
  }

  function edgeGroup(edge) {
    return edge.kind === "semi" ? "semi" : Charts.allenGroup(edge.label);
  }

  // the Allen chain: each event with its nearest earlier and later neighbour only (after CAA2026-alligator)
  function showChain(dataset) {
    return Promise.all([loadEvents(dataset), load(dataset.files.matrix_allen, "json")]).then(function (loaded) {
      var hint = document.createElement("span");
      hint.className = "note";
      hint.textContent = t("chain.hint");
      toolbar([hint]);
      legend(["before", "meets", "overlaps", "borders", "inside", "equals"].map(function (group) {
        return chip(t("group." + group), "background: color-mix(in srgb, var(--g-" + group + ") 55%, var(--card))", "");
      }));
      Charts.chain(els.canvas, loaded[0], loaded[1]);
      figure(function () { return Figure.fromChart(els.canvas.querySelector("svg.chart")); });
    });
  }

  function showGraph(dataset) {
    return Promise.all([load(dataset.files.graph, "json"), dataset.files.events ? loadEvents(dataset) : Promise.resolve([])])
      .then(function (loaded) {
        var graph = loaded[0];
        var events = loaded[1];
        var byId = {};
        events.forEach(function (e) { byId[e.id] = e; });
        els.canvas.className = "network";

        var present = {};
        graph.edges.forEach(function (edge) { present[edgeGroup(edge)] = true; });
        var order = Charts.groups.concat(["semi"]).filter(function (g) { return present[g]; });
        var nodes = [];

        var boxes = order.map(function (group) {
          var box = document.createElement("label");
          var input = document.createElement("input");
          input.type = "checkbox";
          input.checked = !state.hidden[group];
          input.addEventListener("change", function () {
            state.hidden[group] = !input.checked;
            applyFilter();
          });
          box.appendChild(input);
          box.appendChild(document.createTextNode(" " + (group === "semi" ? t("filter.semi") : t("group." + group))));
          var swatch = document.createElement("i");
          swatch.style.cssText = "display:inline-block;width:.9rem;height:.6rem;border-radius:2px;border:1px solid var(--line);" +
            "background: color-mix(in srgb, var(--g-" + group + ") 55%, var(--card))";
          box.insertBefore(swatch, input.nextSibling);
          return box;
        });
        var wrap = document.createElement("span");
        wrap.className = "sub";
        wrap.style.margin = "0";
        var lab = document.createElement("span");
        lab.textContent = t("filter.label");
        wrap.appendChild(lab);
        boxes.forEach(function (box) { wrap.appendChild(box); });
        var layout = segmented(
          [["force", t("layout.force")], ["circle", t("layout.circle")], ["time", t("layout.time")]],
          state.layout, function (value) { state.layout = value; render(); }
        );
        var hint = document.createElement("span");
        hint.className = "note";
        hint.textContent = t("graph.hint");
        toolbar([wrap, labelled(t("layout.label"), layout), hint]);
        legend(order.map(function (group) {
          return chip(group === "semi" ? t("legend.semi") : t("group." + group), "background: color-mix(in srgb, var(--g-" + group + ") 55%, var(--card))", "");
        }));

        var edgeItems = graph.edges.map(function (edge, n) {
          var group = edgeGroup(edge);
          var semi = group === "semi";
          return {
            id: n, from: edge.from, to: edge.to, label: "", rel: edge.label, arrows: "to", dashes: semi, group: group,
            hidden: !!state.hidden[group],
            width: 1,
            color: { color: color("--g-" + group), highlight: color("--fg"), hover: color("--fg"), opacity: 0.4 },
            font: { color: color("--fg"), strokeWidth: 3, strokeColor: color("--card"), size: 12, face: "Roboto" },
            smooth: { type: "curvedCW", roundness: semi ? 0.35 : 0.18 }
          };
        });
        // vis.js 4 cannot read color-mix(): a node is its status colour, blended 35:65 into the card
        var nodeItems = graph.nodes.map(function (node) {
          var e = byId[node.id];
          var kind = color(e ? (e.reversed ? "--error" : e.start_fixed && e.end_fixed ? "--fixed" : "--floating") : "--line");
          nodes.push(node.id);
          return {
            id: node.id, label: node.label, shape: "box",
            color: { background: mix(color("--card"), kind), border: kind, highlight: { background: color("--accent"), border: color("--fg") } },
            font: { color: color("--fg"), face: "Roboto" }
          };
        });
        var nodeSet = new vis.DataSet(nodeItems);
        var edgeSet = new vis.DataSet(edgeItems);
        var network = new vis.Network(els.canvas, { nodes: nodeSet, edges: edgeSet }, networkOptions());
        state.live = network;
        figure(function () { return Figure.fromNetwork(network, nodeSet, edgeSet); }, state.layout);

        // the focus: with a node chosen only its relations stay, with their labels; without one every edge is faint and unlabelled
        var focused = null;
        function applyFilter() {
          edgeSet.update(edgeSet.get().map(function (edge) {
            var mine = focused !== null && (edge.from === focused || edge.to === focused);
            var color = Object.assign({}, edge.color, { opacity: focused === null ? 0.4 : 1 });
            return {
              id: edge.id, hidden: !!state.hidden[edge.group] || (focused !== null && !mine),
              label: mine ? edge.rel : "", width: mine ? 2 : 1, color: color
            };
          }));
        }
        network.on("click", function (params) {
          focused = params.nodes.length ? params.nodes[0] : null;
          applyFilter();
        });

        function place() {
          arrange(network, nodeSet, nodes, function (id) {
            var e = byId[id];
            return { at: e ? (e.start + e.end) / 2 : 0, start: e ? e.start : 0 };
          });
        }
        network.once("stabilizationIterationsDone", function () { if (state.layout === "force") { network.fit(); } });
        if (state.layout !== "force") {
          place();
        }

        Charts.hub.on(function (id) {
          if (id && nodeSet.get(id)) {
            network.selectNodes([id]);
          } else {
            network.unselectAll();
          }
        });
        network.on("hoverNode", function (params) { Charts.hub.emit(params.node); });
        network.on("blurNode", function () { Charts.hub.emit(null); });
      });
  }

  // the three layouts of the two networks; `timeOf(id)` gives the midpoint and the start of the event of a node
  function arrange(network, nodeSet, ids, timeOf) {
    if (state.layout === "force") {
      network.setOptions({ physics: { enabled: true } });
      return;
    }
    network.setOptions({ physics: { enabled: false } });
    var updates = [];
    if (state.layout === "circle") {
      var radius = Math.max(220, ids.length * 34);
      ids.forEach(function (id, n) {
        var angle = (2 * Math.PI * n) / ids.length - Math.PI / 2;
        updates.push({ id: id, x: radius * Math.cos(angle), y: radius * Math.sin(angle) });
      });
    } else {
      var timed = ids.map(function (id) {
        var when = timeOf(id);
        return { id: id, at: when.at, start: when.start };
      }).sort(function (a, b) { return a.at - b.at || a.start - b.start; });
      var low = timed[0].at;
      var span = (timed[timed.length - 1].at - low) || 1;
      timed.forEach(function (item, n) {
        updates.push({ id: item.id, x: ((item.at - low) / span) * 1400 - 700, y: ((n % 5) - 2) * 110 });
      });
    }
    nodeSet.update(updates);
    network.fit();
  }

  // vis.js 4.21 takes plain colours; this blends two resolved colours 35:65
  function mix(base, tint) {
    var a = parseRgb(base);
    var b = parseRgb(tint);
    if (!a || !b) { return base; }
    var out = [0, 1, 2].map(function (n) { return Math.round(b[n] * 0.35 + a[n] * 0.65); });
    return "rgb(" + out.join(",") + ")";
  }

  function parseRgb(text) {
    var hex = /^#([0-9a-f]{6})$/i.exec(text);
    if (hex) {
      var n = parseInt(hex[1], 16);
      return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
    }
    var rgb = /rgb\((\d+),\s*(\d+),\s*(\d+)/.exec(text);
    return rgb ? [+rgb[1], +rgb[2], +rgb[3]] : null;
  }

  // One layout for both networks: far enough apart that the labels of a dense
  // graph stay readable, and a fixed seed so a reload looks the same.
  function networkOptions() {
    return {
      layout: { randomSeed: 1 },
      interaction: { hover: true },
      physics: {
        barnesHut: { gravitationalConstant: -14000, springLength: 300, springConstant: 0.02, avoidOverlap: 0.8 },
        stabilization: { iterations: 400 }
      }
    };
  }

  function showMatrix(dataset, key) {
    var kind = key.slice("matrix_".length);
    var pending = [load(dataset.files[key], "json")];
    if (dataset.files.events) {
      pending.push(loadEvents(dataset));
    }
    return Promise.all(pending).then(function (loaded) {
      var rows = loaded[0];
      var events = loaded[1] || [];
      var byName = {};
      var startOf = {};
      events.forEach(function (e) { byName[e.name] = e.id; startOf[e.name] = e.start; });
      var order = [segmented([["start", t("msort.start")], ["name", t("msort.name")]], state.msort, function (value) { state.msort = value; render(); })];
      toolbar([labelled(t("msort.label"), order[0])]);
      if (state.msort === "start" && events.length) {
        // the same order for the rows and the columns, by the start of the event, so that the diagonal reads as a time line
        var names = rows.slice(1).map(function (row) { return row[0]; });
        var sorted = names.map(function (name, n) { return { n: n, name: name }; }).sort(function (a, b) {
          return (startOf[a.name] - startOf[b.name]) || (a.name < b.name ? -1 : 1);
        });
        var header = rows[0];
        var lookup = {};
        header.slice(1).forEach(function (name, n) { lookup[name] = n + 1; });
        rows = [[header[0]].concat(sorted.map(function (item) { return item.name; }))].concat(sorted.map(function (item) {
          var row = rows[item.n + 1];
          return [row[0]].concat(sorted.map(function (other) { return row[lookup[other.name]]; }));
        }));
      }
      var ids = rows.slice(1).map(function (row) { return byName[row[0]] || null; });
      if (kind === "dist") {
        legend([
          "<span>" + t("legend.near") + " <i class='ramp' style='--ramp-lo: color-mix(in srgb, var(--pal-green) 0%, var(--card)); --ramp-hi: color-mix(in srgb, var(--pal-green) 70%, var(--card))'></i> " + t("legend.far") + "</span>"
        ]);
      } else if (kind === "allen") {
        legend(Charts.groups.map(function (group) {
          return chip(t("group." + group), "", "g-" + group);
        }));
      } else {
        legend([chip(t("legend.semi"), "", "g-semi")]);
      }
      Charts.heatmap(els.canvas, rows, kind, ids);
      var table = els.canvas.querySelector("table.matrix");
      if (table) {
        // the row and the column under the pointer are marked, so that a cell can be followed to both of its names
        table.addEventListener("mouseover", function (event) {
          var cell = event.target.closest("td[data-row]");
          Array.prototype.forEach.call(table.querySelectorAll(".cross"), function (node) { node.classList.remove("cross"); });
          if (!cell) { return; }
          Array.prototype.forEach.call(table.querySelectorAll("[data-row='" + cell.dataset.row + "'], [data-col='" + cell.dataset.col + "']"), function (node) { node.classList.add("cross"); });
        });
        table.addEventListener("mouseleave", function () {
          Array.prototype.forEach.call(table.querySelectorAll(".cross"), function (node) { node.classList.remove("cross"); });
        });
      }
      figure(function () { return Figure.fromTable(els.canvas.querySelector("table")); });
    });
  }

  function showText(dataset, spec) {
    return load(dataset.files[spec.key], "text").then(function (text) {
      var options = { value: text, lineNumbers: true, readOnly: true };
      if (spec.mode) {
        options.mode = spec.mode;
      }
      state.live = { editor: CodeMirror(els.canvas, options), destroy: function () {} };
    });
  }

  function roleName(iri) {
    return iri.slice(iri.lastIndexOf("#") + 1);
  }

  // The graph after AMT.engine: one line per ordered pair, with the roles asserted by the file and the roles inferred
  // (in brackets). With a node chosen only its lines stay, with their roles; without one every line is faint and bare.
  function showReasoned(dataset) {
    return Promise.all([
      load(dataset.files.reasoned_nodes, "text"),
      load(dataset.files.reasoned_edges, "text"),
      dataset.files.events ? loadEvents(dataset) : Promise.resolve([])
    ]).then(function (loaded) {
      var nodes = parseCsv(loaded[0]);
      var edges = parseCsv(loaded[1]);
      var byId = {};
      loaded[2].forEach(function (e) { byId[e.id] = e; });
      function eventOf(iri) { return byId[iri.slice(iri.lastIndexOf("/") + 1)]; }

      var pairs = {};
      var keys = [];
      var asserted = 0;
      edges = edges.filter(function (e) { return e.source_iri !== e.target_iri; });
      edges.forEach(function (e) {
        var key = e.source_iri + " " + e.target_iri;
        if (!pairs[key]) {
          pairs[key] = { from: e.source_iri, to: e.target_iri, asserted: [], inferred: [] };
          keys.push(key);
        }
        var inferred = e.inferred === "true";
        if (!inferred) { asserted += 1; }
        pairs[key][inferred ? "inferred" : "asserted"].push({ role: roleName(e.role_iri), weight: parseFloat(e.weight) });
      });
      legend([
        chip(t("legend.asserted") + " (" + asserted + ")", "background: var(--fg)"),
        chip(t("legend.inferred") + " (" + (edges.length - asserted) + ")", "color: var(--floating)", "dash")
      ]);

      var box = document.createElement("label");
      var input = document.createElement("input");
      input.type = "checkbox";
      input.checked = state.inferred;
      box.appendChild(input);
      box.appendChild(document.createTextNode(" " + t("filter.inferred")));
      var weight = document.createElement("select");
      [["0", t("weight.all")], ["0.99", t("weight.high")], ["1", t("weight.one")]].forEach(function (pair) {
        var option = document.createElement("option");
        option.value = pair[0];
        option.textContent = pair[1];
        option.selected = pair[0] === state.minWeight;
        weight.appendChild(option);
      });
      var layout = segmented(
        [["force", t("layout.force")], ["circle", t("layout.circle")], ["time", t("layout.time")]],
        state.layout, function (value) { state.layout = value; render(); }
      );
      var hint = document.createElement("span");
      hint.className = "note";
      hint.textContent = t("reasoned.hint");
      toolbar([box, labelled(t("filter.weight"), weight), labelled(t("layout.label"), layout), hint]);
      els.canvas.className = "network";

      var kept = [];
      var nodeSet = new vis.DataSet(
        nodes.map(function (n) {
          var e = eventOf(n.iri);
          var kind = color(e ? (e.reversed ? "--error" : e.start_fixed && e.end_fixed ? "--fixed" : "--floating") : "--fixed");
          kept.push(n.iri);
          return {
            id: n.iri, label: n.label, shape: "box",
            color: { background: mix(color("--card"), kind), border: kind, highlight: { background: color("--accent"), border: color("--fg") } },
            font: { color: color("--fg"), face: "Roboto" }
          };
        })
      );
      var focused = null;
      // what of a pair is on show: the roles that pass the filters, asserted ones plain and inferred ones in brackets
      function shown(pair) {
        var low = parseFloat(state.minWeight);
        var plain = pair.asserted.filter(function (r) { return r.weight >= low; }).map(function (r) { return r.role; });
        var derived = state.inferred ? pair.inferred.filter(function (r) { return r.weight >= low; }).map(function (r) { return "(" + r.role + ")"; }) : [];
        return plain.concat(derived);
      }
      function item(key, n) {
        var pair = pairs[key];
        var roles = shown(pair);
        var mine = focused !== null && (pair.from === focused || pair.to === focused);
        var solid = pair.asserted.length > 0;
        return {
          id: n, from: pair.from, to: pair.to, arrows: "to", dashes: !solid, key: key,
          hidden: !roles.length || (focused !== null && !mine),
          label: mine ? roles.join(" ") : "", title: roles.join(" "), width: mine ? 2 : 1,
          color: { color: solid ? color("--fg") : color("--floating"), highlight: color("--fg"), hover: color("--fg"), opacity: focused === null ? 0.4 : 1 },
          font: { color: color("--fg"), strokeWidth: 3, strokeColor: color("--card"), size: 12, face: "Roboto" },
          smooth: { type: "curvedCW", roundness: 0.18 }
        };
      }
      var edgeSet = new vis.DataSet(keys.map(item));
      function refresh() { edgeSet.update(keys.map(item)); }
      var net = new vis.Network(els.canvas, { nodes: nodeSet, edges: edgeSet }, networkOptions());
      state.live = net;
      figure(function () { return Figure.fromNetwork(net, nodeSet, edgeSet); }, state.layout);
      net.on("click", function (params) {
        focused = params.nodes.length ? params.nodes[0] : null;
        refresh();
      });
      input.addEventListener("change", function () { state.inferred = input.checked; refresh(); });
      weight.addEventListener("change", function () { state.minWeight = weight.value; refresh(); });
      function place() {
        arrange(net, nodeSet, kept, function (id) {
          var e = eventOf(id);
          return { at: e ? (e.start + e.end) / 2 : 0, start: e ? e.start : 0 };
        });
      }
      net.once("stabilizationIterationsDone", function () { if (state.layout === "force") { net.fit(); } });
      if (state.layout !== "force") { place(); }
    });
  }

  // --------------------------------------------------------------- control
  function viewsOf(dataset) {
    return VIEWS.filter(function (view) {
      return view.needs.every(function (key) { return dataset.files[key]; });
    });
  }

  function render() {
    var dataset = state.dataset;
    var view = VIEWS.filter(function (v) { return v.id === state.view; })[0];
    clear();
    say(t("loading"));
    var job;
    if (view.id === "timeline") job = showTimeline(dataset);
    else if (view.id === "ca") job = showCa(dataset);
    else if (view.id === "graph") job = showGraph(dataset);
    else if (view.id === "chain") job = showChain(dataset);
    else if (view.id.indexOf("matrix_") === 0) job = showMatrix(dataset, view.id);
    else if (view.id === "reasoned") job = showReasoned(dataset);
    else job = showText(dataset, view.text);
    job.then(function () {
      say("");
      els.canvas.setAttribute("data-ready", dataset.id + "/" + view.id);
    }).catch(fail);
  }

  function renderTabs() {
    var available = viewsOf(state.dataset);
    if (!available.some(function (v) { return v.id === state.view; })) {
      state.view = available.length ? available[0].id : null;
    }
    els.views.innerHTML = "";
    if (FIXED && state.dataset.uploaded) {
      var back = document.createElement("button");
      back.type = "button";
      back.className = "btn-s";
      back.textContent = t("back.fixed");
      back.addEventListener("click", function () { select(FIXED, "timeline"); });
      els.views.appendChild(back);
    }
    available.forEach(function (view) {
      var button = document.createElement("button");
      button.type = "button";
      button.setAttribute("role", "tab");
      button.setAttribute("aria-selected", String(view.id === state.view));
      button.textContent = t("view." + view.id);
      button.addEventListener("click", function () { select(state.dataset.id, view.id); });
      els.views.appendChild(button);
    });
  }

  function renderDownloads() {
    var files = state.dataset.files;
    var keys = DOWNLOADS.filter(function (key) { return files[key]; });
    els.downloadsList.innerHTML = keys
      .map(function (key) {
        var path = files[key];
        return '<li><a href="' + urlOf(path) + '" download="' + escapeHtml(path.split("/").pop()) + '">' + escapeHtml(t("dl." + key)) + "</a></li>";
      })
      .join("");
    els.downloads.hidden = !keys.length;
  }

  function renderDatasetList() {
    if (!els.dataset) { return; }
    els.dataset.innerHTML = "<option value=''>" + escapeHtml(t("choose.option")) + "</option>" + state.datasets
      .map(function (d) {
        return "<option value='" + escapeHtml(d.id) + "'>" + escapeHtml(d.id) + (d.uploaded ? escapeHtml(t("upload.label")) : "") + "</option>";
      })
      .join("");
    els.dataset.value = state.dataset ? state.dataset.id : "";
  }

  // Nothing chosen yet: the page starts empty and says what to do.
  function showEmpty() {
    state.dataset = null;
    clear();
    if (els.outputs) { els.outputs.hidden = true; }
    els.downloads.hidden = true;
    if (els.dataset) { els.dataset.value = ""; }
    say(t("choose"));
    history.replaceState(null, "", location.pathname + location.search);
  }

  function select(datasetId, viewId) {
    state.dataset = state.datasets.filter(function (d) { return d.id === datasetId; })[0] || null;
    if (!state.dataset) {
      showEmpty();
      return;
    }
    state.view = viewId || state.view;
    if (els.outputs) { els.outputs.hidden = false; }
    if (els.dataset) { els.dataset.value = state.dataset.id; }
    renderTabs();
    renderDownloads();
    offerStep3();
    if (!state.view) {
      clear();
      say(t("none"));
      return;
    }
    if (!state.dataset.uploaded && !FIXED) {
      history.replaceState(null, "", "#" + state.dataset.id + "/" + state.view);
    }
    render();
  }

  // ---------------------------------------------------------------- upload
  function progress(step, of) {
    els.progress.hidden = false;
    els.progress.value = Math.round((step / of) * 100);
    say(t("upload.step", { n: step, of: of, what: t("upload.s" + step) }));
  }

  function register(answer) {
    var files = {};
    Object.keys(UPLOAD_SUFFIX).forEach(function (key) {
      var name = answer.name + UPLOAD_SUFFIX[key];
      if (answer.files[name] !== undefined) {
        memory["upload/" + name] = answer.files[name];
        files[key] = "upload/" + name;
      }
    });
    delete eventCache[answer.name];
    state.datasets = state.datasets.filter(function (d) { return d.id !== answer.name; });
    state.datasets.push({ id: answer.name, files: files, uploaded: true });
    renderDatasetList();
    select(answer.name, "timeline");
    if (els.outputs) { els.outputs.scrollIntoView({ behavior: "smooth", block: "start" }); }
  }

  function handleFile(file) {
    if (!file) { return; }
    // a file that carries the name of a committed dataset must not replace it
    var stem = Upload.stem(file.name);
    if (state.datasets.some(function (d) { return d.id === stem && !d.uploaded; })) {
      file = new File([file], stem + "_mine.agt", { type: "text/plain" });
    }
    els.upload.hidden = false;
    els.drop.classList.remove("over");
    progress(0, 4);
    Upload.transform(file, DATA + (state.index.package || "alligator-engine.zip"), progress)
      .then(function (answer) {
        els.progress.hidden = true;
        register(answer);
        var n = JSON.parse(memory["upload/" + answer.name + "_events.json"]).length;
        if (answer.warnings.length) {
          say(t("upload.done", { name: answer.name, n: n }) + " " + t("upload.warnings", { n: answer.warnings.length, first: answer.warnings[0] }), "warn");
        } else {
          say(t("upload.done", { name: answer.name, n: n }));
        }
      })
      .catch(function (error) {
        els.progress.hidden = true;
        say(t("upload.failed", { message: error.message }), "error");
      });
  }

  // ------------------------------------------------- step 1: the analysis
  // the choices of step 1, value -> text key (the select boxes are filled from
  // here so that the words follow the language of the page)
  var CA_CHOICES = {
    "ca-layout": ["list", "matrix"],
    "ca-sep": ["tab", "comma", "semicolon", "space"],
    "ca-quote": ["double", "single", "none"],
    "ca-header": ["auto", "yes", "no"],
    "ca-coords": ["both", "col", "row"],
    "ca-duplicates": ["last", "sum"],
    "ca-sign": ["lapack", "maxabs", "asis"],
    "ca-weights": ["eigen", "equal"]
  };

  function fillChoices() {
    Object.keys(CA_CHOICES).forEach(function (id) {
      var box = document.getElementById(id);
      var current = box.value;
      box.innerHTML = CA_CHOICES[id].map(function (value) {
        return "<option value='" + value + "'>" + escapeHtml(t("ca.o." + value)) + "</option>";
      }).join("");
      box.value = current || CA_CHOICES[id][0];
    });
  }

  function caSettings() {
    function value(id) { return document.getElementById(id).value; }
    var header = value("ca-header");
    var sign = value("ca-sign");
    return {
      layout: value("ca-layout"), sep: value("ca-sep"), quote: value("ca-quote"),
      header: header === "auto" ? null : header === "yes",
      swap: document.getElementById("ca-swap").checked,
      min_types: Math.max(1, parseInt(value("ca-min-types"), 10) || 1),
      min_units: Math.max(1, parseInt(value("ca-min-units"), 10) || 1),
      coords: value("ca-coords"), duplicates: value("ca-duplicates"),
      sign: sign === "asis" ? "none" : sign, weights: value("ca-weights"),
      precision: Math.max(1, Math.min(10, parseInt(value("ca-precision"), 10) || 4)),
      floating_value: value("ca-floating") || "9999"
    };
  }

  function runCa() {
    var counts = state.ca && state.ca.counts;
    if (!counts) { say(t("ca.nocounts"), "warn"); return; }
    var dates = document.getElementById("ca-dates").value;
    var button = document.getElementById("ca-run");
    button.disabled = true;
    say(t("ca.run"));
    Upload.ca(counts, dates, caSettings(), DATA + (state.index.package || "alligator-engine.zip"), progress)
      .then(function (answer) {
        els.progress.hidden = true;
        button.disabled = false;
        var result = document.getElementById("ca-result");
        // the table of the settings and its preview are done with once the analysis is run
        document.getElementById("ca-preview").hidden = true;
        state.ca.preview = null;
        // what the analysis calculated is shown with or without dates: the plots and the printed calculations
        state.ca.report = answer.report || "";
        document.getElementById("ca-report").textContent = state.ca.report;
        showCaFigures(answer.plot);
        if (!answer.agt) {
          document.getElementById("ca-dates").value = answer.dates_template;
          document.getElementById("ca-agt-part").hidden = true;
          document.getElementById("ca-record").textContent = "";
          document.getElementById("ca-summary").textContent = t("ca.analysed", answer.summary) + " " + t("ca.template");
          result.hidden = false;
          say(t("ca.template"), "warn");
          return;
        }
        document.getElementById("ca-agt-part").hidden = false;
        state.ca.agt = answer.agt;
        state.ca.json = answer.provenance_json || "";
        state.ca.ttl = answer.provenance_ttl || "";
        var drop = answer.provenance.discarded;
        var count = function (kind) { return drop.by_minimum.filter(function (item) { return item.kind === kind; }).length; };
        var record = document.getElementById("ca-record");
        record.textContent = t("ca.discarded", {
          types: count("type"), units: count("unit"),
          nodate: drop.analysed_without_date.length, nopoint: drop.dated_without_point.length
        }) + " " + t("ca.recorded");
        document.getElementById("ca-agt").textContent = answer.agt;
        var info = answer.summary;
        var note = t("ca.summary", {
          entries: info.entries, kept: info.kept, types: info.types, units: info.units,
          points: info.points, eig: info.eigenvalues.join(" | ")
        });
        document.getElementById("ca-summary").textContent = note + (answer.warnings.length ? " " + answer.warnings.join(" ") : "");
        result.hidden = false;
        say(note, answer.warnings.length ? "warn" : undefined);
      })
      .catch(function (error) {
        els.progress.hidden = true;
        button.disabled = false;
        say(t("ca.failed", { message: error.message }), "error");
      });
  }

  // "apply the settings": the table of the ADP page, with its colours, before anything is calculated
  function runPreview() {
    var counts = state.ca && state.ca.counts;
    if (!counts) { say(t("ca.nocounts"), "warn"); return; }
    var button = document.getElementById("ca-preview-run");
    button.disabled = true;
    say(t("pv.run"));
    Upload.caPreview(counts, caSettings(), DATA + (state.index.package || "alligator-engine.zip"), progress)
      .then(function (answer) {
        els.progress.hidden = true;
        button.disabled = false;
        renderPreview(answer);
        say("");
      })
      .catch(function (error) {
        els.progress.hidden = true;
        button.disabled = false;
        say(t("ca.failed", { message: error.message }), "error");
      });
  }

  function renderPreview(answer) {
    var box = document.getElementById("ca-preview");
    var counts = document.getElementById("ca-preview-counts");
    var table = document.getElementById("ca-preview-table");
    var pairs = [
      ["pv.all", answer.entries], ["pv.kept", answer.kept], ["pv.types", answer.types], ["pv.units", answer.units],
      ["pv.min", t("pv.minvalue", { t: answer.min_types, u: answer.min_units })]
    ];
    counts.innerHTML = pairs.map(function (pair) {
      return "<div><dt>" + escapeHtml(t(pair[0])) + "</dt><dd>" + escapeHtml(String(pair[1])) + "</dd></div>";
    }).join("");
    var width = answer.lines.reduce(function (most, line) { return Math.max(most, line.cells.length); }, 1);
    var rows = ["<thead><tr><th>" + escapeHtml(t("pv.line")) + "</th><th>" + escapeHtml(t("pv.file")) + "</th><th colspan='" + width + "'>" +
      escapeHtml(t("pv.applied")) + "</th></tr></thead><tbody>"];
    answer.lines.forEach(function (line) {
      rows.push("<tr><td class='n'>" + line.n + "</td><td class='file'>" + escapeHtml(line.raw.replace(/\t/g, " ")) + "</td>" +
        line.cells.map(function (cell) { return "<td class='" + cell[1] + "'>" + escapeHtml(cell[0]) + "</td>"; }).join("") + "</tr>");
    });
    table.innerHTML = rows.join("") + "</tbody>";
    var more = [];
    if (answer.total_lines > answer.lines.length) { more.push(t("pv.more", { n: answer.lines.length, total: answer.total_lines })); }
    if (answer.errors) { more.push(t("pv.errors", { n: answer.errors })); }
    answer.notes.forEach(function (note) { more.push(note); });
    var old = box.querySelector(".pv-notes");
    if (old) { old.parentNode.removeChild(old); }
    if (more.length) {
      var note = document.createElement("p");
      note.className = "note pv-notes";
      note.textContent = more.join(" ");
      box.insertBefore(note, counts);
    }
    box.hidden = false;
    state.ca.preview = answer;
    drawPreviewPlot(answer);
  }

  // a large 2D plot of the analysis as the settings read it, shown with the table
  function drawPreviewPlot(answer) {
    var holder = document.getElementById("ca-preview-2d");
    holder.innerHTML = "";
    if (!answer.plot) { return; }
    var events = [];
    [["types", "type"], ["units", "unit"]].forEach(function (pair) {
      answer.plot[pair[0]].forEach(function (point, i) {
        events.push({ id: "pv:" + pair[1] + ":" + i, name: point.name, x: point.x, y: point.y, z: point.z, group: pair[1],
          label: t("ca.kind." + pair[1]) });
      });
    });
    var percent = answer.plot.percent || [];
    var long = {};
    ["x", "y", "z"].forEach(function (axis, i) {
      long[axis] = t("ca.axis2", { n: i + 1, p: percent[i] === undefined ? "?" : percent[i] });
    });
    Charts.caPlot(holder, events, "xy", long);
  }

  // the plots after a run: the types and the units of the analysis, in 2D and in 3D, as on the ADP page
  function showCaFigures(plot) {
    if (!plot) { return; }
    var events = [];
    [["types", "type"], ["units", "unit"]].forEach(function (pair) {
      plot[pair[0]].forEach(function (point, i) {
        events.push({ id: "ca:" + pair[1] + ":" + i, name: point.name, x: point.x, y: point.y, z: point.z, group: pair[1] });
      });
    });
    state.ca.events = events;
    state.ca.percent = plot.percent || [];
    drawCaFigures();
  }

  function drawCaFigures() {
    var events = state.ca && state.ca.events;
    if (!events) { return; }
    events.forEach(function (e) { e.label = t("ca.kind." + e.group); });
    var percent = state.ca.percent;
    var labels = {};
    ["x", "y", "z"].forEach(function (axis, i) {
      labels[axis] = t("ca.axis", { a: axis, p: percent[i] === undefined ? "?" : percent[i] });
    });
    var name = (document.getElementById("ca-name").value || "mydata").replace(/[^A-Za-z0-9_-]+/g, "_");
    var axes = document.getElementById("ca-axes");
    var holder2 = document.getElementById("ca-2d");
    var holder3 = document.getElementById("ca-3d");
    state.ca.proj = state.ca.proj || "xy";
    state.ca.turn = state.ca.turn || { yaw: 0.6, pitch: 0.35 };
    axes.innerHTML = "";
    axes.appendChild(labelled(t("side.axes"), segmented(
      [["xy", "x / y"], ["xz", "x / z"], ["yz", "y / z"]], state.ca.proj,
      function (value) { state.ca.proj = value; drawCaFigures(); }
    )));
    var long = {};
    ["x", "y", "z"].forEach(function (axis, i) {
      long[axis] = t("ca.axis2", { n: i + 1, p: percent[i] === undefined ? "?" : percent[i] });
    });
    Charts.caPlot(holder2, events, state.ca.proj, long);
    Charts.ca3d(holder3, events, state.ca.turn, labels);
    [[holder2, "ca_2d_" + state.ca.proj], [holder3, "ca_3d"]].forEach(function (pair) {
      var holder = pair[0];
      var old = holder.parentNode.querySelector(".figbar");
      if (old) { old.parentNode.removeChild(old); }
      holder.parentNode.insertBefore(Figure.bar(
        holder, function () { return Figure.fromChart(holder.querySelector("svg.chart")); },
        name + "_" + pair[1], figureLabel
      ), holder);
    });
  }

  function readInto(inputId, nameId, onText) {
    var input = document.getElementById(inputId);
    input.addEventListener("change", function () {
      var file = input.files[0];
      input.value = "";
      if (!file) { return; }
      file.text().then(function (text) {
        document.getElementById(nameId).textContent = file.name;
        onText(text, file);
      });
    });
  }

  function wireCa() {
    fillChoices();
    state.ca = { counts: "", agt: "" };
    readInto("ca-counts-file", "ca-counts-name", function (text, file) {
      state.ca.counts = text;
      document.getElementById("ca-name").value = Upload.stem(file.name) === "counts" ? "mydata" : Upload.stem(file.name);
      var first = text.split(/\r?\n/)[0] || "";
      var guess = first.indexOf("\t") >= 0 ? "tab" : first.indexOf(";") >= 0 ? "semicolon" : first.indexOf(",") >= 0 ? "comma" : null;
      if (guess) { document.getElementById("ca-sep").value = guess; }
    });
    readInto("ca-dates-file", "ca-dates-name", function (text) {
      document.getElementById("ca-dates").value = text;
    });
    document.getElementById("ca-run").addEventListener("click", runCa);
    document.getElementById("ca-preview-run").addEventListener("click", runPreview);
    function save(key, extension, type) {
      document.getElementById("ca-download-" + extension).addEventListener("click", function () {
        var name = (document.getElementById("ca-name").value || "mydata").replace(/[^A-Za-z0-9_-]+/g, "_");
        var link = document.createElement("a");
        link.href = URL.createObjectURL(new Blob([state.ca[key]], { type: type + ";charset=utf-8" }));
        link.download = name + (extension === "agt" ? "" : "_ca") + "." + extension;
        link.click();
        setTimeout(function () { URL.revokeObjectURL(link.href); }, 2000);
      });
    }
    save("agt", "agt", "text/plain");
    save("report", "txt", "text/plain");
    save("json", "json", "application/json");
    save("ttl", "ttl", "text/turtle");
    document.getElementById("ca-use").addEventListener("click", function () {
      showStep(2);
      var name = (document.getElementById("ca-name").value || "mydata").replace(/[^A-Za-z0-9_-]+/g, "_");
      handleFile(new File([state.ca.agt], name + ".agt", { type: "text/plain" }));
    });
  }

  // The examples of the page: counts with their dates (step 1) and AGT files (step 2).
  function fillExamples(select, items) {
    select.innerHTML = "<option value=''>" + escapeHtml(t("example.option")) + "</option>" +
      items.map(function (item, i) { return "<option value='" + i + "'>" + escapeHtml(item.label) + "</option>"; }).join("");
  }

  function wireExamples(examples) {
    var counts = document.getElementById("ca-example");
    var agtSelect = document.getElementById("agt-example");
    state.examples = examples;
    if (counts) {
      fillExamples(counts, examples.counts);
      counts.addEventListener("change", function () {
        var item = examples.counts[counts.value];
        if (!item) { return; }
        say(t("example.loading"));
        Promise.all([load(item.counts, "text"), load(item.dates, "text")]).then(function (both) {
          state.ca.counts = both[0];
          document.getElementById("ca-counts-name").textContent = item.id + "_counts.csv";
          document.getElementById("ca-dates-name").textContent = item.id + "_dates.csv";
          document.getElementById("ca-dates").value = both[1];
          document.getElementById("ca-name").value = item.id;
          document.getElementById("ca-sep").value = "tab";
          say("");
        }).catch(function (error) { say(t("example.failed", { message: error.message }), "error"); });
      });
    }
    if (agtSelect) {
      fillExamples(agtSelect, examples.agt);
      agtSelect.addEventListener("change", function () {
        var item = examples.agt[agtSelect.value];
        agtSelect.value = "";
        if (!item) { return; }
        say(t("example.loading"));
        load(item.file, "text").then(function (text) {
          handleFile(new File([text], item.id + ".agt", { type: "text/plain" }));
        }).catch(function (error) { say(t("example.failed", { message: error.message }), "error"); });
      });
    }
  }

  // a fixed page starts step 1 with the counts and dates of its own dataset
  function preload(id) {
    var item = ((state.examples && state.examples.counts) || []).filter(function (e) { return e.id === id; })[0];
    if (!item) { return; }
    Promise.all([load(item.counts, "text"), load(item.dates, "text")]).then(function (both) {
      state.ca.counts = both[0];
      document.getElementById("ca-counts-name").textContent = item.id + "_counts.csv";
      document.getElementById("ca-dates-name").textContent = item.id + "_dates.csv";
      document.getElementById("ca-dates").value = both[1];
      document.getElementById("ca-name").value = item.id;
      document.getElementById("ca-sep").value = "tab";
    });
  }

  wireExamples.refresh = function (examples) {
    var counts = document.getElementById("ca-example");
    var agtSelect = document.getElementById("agt-example");
    if (counts) { var a = counts.value; fillExamples(counts, examples.counts); counts.value = a; }
    if (agtSelect) { fillExamples(agtSelect, examples.agt); }
  };

  // the two steps are tabs: 1 counts and dates to an AGT file, 2 an AGT file to the views
  function showStep(n) {
    [1, 2, 3].forEach(function (k) {
      var step = document.getElementById("step" + k);
      var tab = document.getElementById("tab-step" + k);
      if (!step || !tab) { return; }
      step.hidden = k !== n;
      tab.setAttribute("aria-selected", String(k === n));
    });
    // step 3 shows only its own result: the output of step 2 is out of the way
    document.body.classList.toggle("on-step3", n === 3);
    if (n === 3) { fillAmtSources(); }
  }

  // step 3: AMT.engine over the AMT Turtle of a dataset (committed or made in step 2)
  function amtDatasets() {
    return state.datasets.filter(function (d) { return d.files && d.files.amt_ttl; });
  }

  function fillAmtSources() {
    var box = document.getElementById("amt-source");
    var current = box.value || (state.dataset && state.dataset.id);
    box.innerHTML = amtDatasets().map(function (d) {
      return "<option value='" + escapeHtml(d.id) + "'>" + escapeHtml(d.id) + "</option>";
    }).join("");
    if (current) { box.value = current; }
  }

  // the Explorer of AMT.engine (docs/amt-explorer/) reads the Turtle that is left for it in localStorage
  var HANDOFF = "alligator.amt.handoff";

  function handOver(name, ttl) {
    try {
      window.localStorage.setItem(HANDOFF, JSON.stringify({ name: name, text: ttl }));
      return true;
    } catch (error) {
      return false;
    }
  }

  // the files of a run become views of the dataset: the reasoned graph, the reasoned Turtle and the downloads
  function registerAmt(dataset, answer) {
    var suffix = { reasoned_nodes: ".nodes.csv", reasoned_edges: ".edges.csv", reasoned_ttl: ".reasoned.ttl", reasoned_cypher: ".cypher" };
    Object.keys(suffix).forEach(function (key) {
      var name = answer.name + suffix[key];
      if (answer.files[name] !== undefined) {
        memory["amt/" + name] = answer.files[name];
        delete blobs["amt/" + name];
        dataset.files[key] = "amt/" + name;
      }
    });
    state.amtLast = dataset.id;
    if (state.dataset && state.dataset.id === dataset.id) {
      renderTabs();
      renderDownloads();
    }
  }

  function showAmtResult() {
    if (!state.amtLast) { return; }
    showStep(2);
    select(state.amtLast, "reasoned");
    if (els.outputs) { els.outputs.scrollIntoView({ behavior: "smooth", block: "start" }); }
  }

  function runAmt() {
    var box = document.getElementById("amt-source");
    var chosen = amtDatasets().filter(function (d) { return d.id === box.value; })[0];
    if (!chosen) { say(t("amt.none"), "warn"); return; }
    var button = document.getElementById("amt-run");
    var busy = document.getElementById("amt-busy");
    button.disabled = true;
    busy.hidden = false;
    document.getElementById("amt-result").hidden = true;
    document.getElementById("amt-error").hidden = true;
    say(t("amt.run"));
    var settings = {
      minimal: document.getElementById("amt-minimal").checked,
      validate: document.getElementById("amt-validate").checked
    };
    var source = null;
    load(chosen.files.amt_ttl, "text").then(function (ttl) {
      source = ttl;
      return Upload.amt(ttl, chosen.id, settings, DATA + (state.index.package || "alligator-engine.zip"),
        DATA + state.index.amt_package, progress);
    }).then(function (answer) {
      els.progress.hidden = true;
      button.disabled = false;
      busy.hidden = true;
      var frame = document.getElementById("amt-explorer");
      if (handOver(answer.name, source)) {
        frame.hidden = false;
        frame.src = "amt-explorer/index.html?run=" + Date.now();
        document.getElementById("amt-explorer-link").hidden = false;
      } else {
        frame.hidden = true;
        document.getElementById("amt-explorer-link").hidden = true;
      }
      var edges = (answer.files[answer.name + ".edges.csv"] || "").split("\n").filter(Boolean).length - 1;
      var note = t("amt.done", { name: answer.name, edges: Math.max(edges, 0), validated: answer.validated ? t("amt.validated") : "" });
      document.getElementById("amt-summary").textContent = note + (answer.notes.length ? " " + answer.notes.join(" ") : "");
      var list = document.getElementById("amt-files");
      list.innerHTML = "";
      Object.keys(answer.files).forEach(function (file) {
        var item = document.createElement("li");
        var link = document.createElement("a");
        link.textContent = file;
        link.download = file;
        link.href = URL.createObjectURL(new Blob([answer.files[file]], { type: "text/plain;charset=utf-8" }));
        item.appendChild(link);
        list.appendChild(item);
      });
      var report = Object.keys(answer.files).filter(function (f) { return /\.report\.md$/.test(f); })[0];
      document.getElementById("amt-report").textContent = report ? answer.files[report] : answer.log;
      registerAmt(chosen, answer);
      document.getElementById("amt-result").hidden = false;
      say(note, answer.notes.length ? "warn" : undefined);
    }).catch(function (error) {
      els.progress.hidden = true;
      button.disabled = false;
      busy.hidden = true;
      var failure = document.getElementById("amt-error");
      failure.textContent = t("amt.failed", { message: error.message });
      failure.hidden = false;
      say(failure.textContent, "error");
    });
  }

  // under the output of step 2: carry the dataset over to step 3 and start AMT.engine at once
  function offerStep3() {
    var card = document.getElementById("to-amt");
    if (!card) { return; }
    card.hidden = !(state.index && state.index.amt_package && state.dataset && state.dataset.uploaded && state.dataset.files.amt_ttl);
  }

  function goToStep3() {
    showStep(3);
    var box = document.getElementById("amt-source");
    box.value = state.dataset.id;
    document.getElementById("upload").scrollIntoView({ behavior: "smooth", block: "start" });
    runAmt();
  }

  function wireUpload() {
    wireCa();
    [1, 2, 3].forEach(function (n) {
      var tab = document.getElementById("tab-step" + n);
      if (tab) { tab.addEventListener("click", function () { showStep(n); }); }
    });
    var run = document.getElementById("amt-run");
    if (run) { run.addEventListener("click", runAmt); }
    var show = document.getElementById("amt-show");
    if (show) { show.addEventListener("click", showAmtResult); }
    var explorer = document.getElementById("amt-explorer-link");
    if (explorer) {
      explorer.addEventListener("click", function () {
        window.open("amt-explorer/index.html?run=" + Date.now(), "_blank", "noopener");
      });
    }
    var onward = document.getElementById("to-amt-button");
    if (onward) { onward.addEventListener("click", goToStep3); }
    if (els.file) {
      els.file.addEventListener("change", function () {
        showStep(2);
        handleFile(els.file.files[0]);
        els.file.value = "";
      });
    }
    ["dragenter", "dragover"].forEach(function (name) {
      document.addEventListener(name, function (event) {
        event.preventDefault();
        els.upload.hidden = false;
        els.drop.classList.add("over");
      });
    });
    document.addEventListener("dragleave", function (event) {
      if (event.target === els.drop || event.target === document.documentElement) {
        els.drop.classList.remove("over");
      }
    });
    document.addEventListener("drop", function (event) {
      event.preventDefault();
      showStep(2);
      handleFile(event.dataTransfer && event.dataTransfer.files[0]);
    });
  }

  // ----------------------------------------------------------------- start
  // the colours of the charts come from CSS variables, and vis.js and the
  // networks need them resolved: redraw when the theme or the language changes
  function watch() {
    var again = function () {
      fillChoices();
      if (state.examples) { wireExamples.refresh(state.examples); }
      if (!FIXED) {
        var picked = els.dataset.value;
        renderDatasetList();
        els.dataset.value = picked;
      }
      if (state.ca && state.ca.events) { drawCaFigures(); }
      if (state.ca && state.ca.preview) { renderPreview(state.ca.preview); }
      if (state.dataset && state.view) { renderTabs(); renderDownloads(); render(); } else if (!state.dataset) { say(t("choose")); }
    };
    new MutationObserver(again).observe(root, { attributes: true, attributeFilter: ["data-theme", "data-lang"] });
    if (window.matchMedia) {
      var query = matchMedia("(prefers-color-scheme: dark)");
      if (query.addEventListener) { query.addEventListener("change", again); }
    }
  }

  // the canvas of a network does not follow a change of size by itself
  document.addEventListener("fullscreenchange", function () {
    if (state.live && state.live.redraw && state.live.fit) {
      setTimeout(function () { state.live.redraw(); state.live.fit(); }, 150);
    }
  });

  function start() {
    load("index.json", "json")
      .then(function (index) {
        state.index = index;
        var amtTab = document.getElementById("tab-step3");
        if (amtTab) { amtTab.hidden = !index.amt_package; }
        state.datasets = index.datasets.slice();
        wireUpload();
        wireExamples(index.examples || { counts: [], agt: [] });
        if (FIXED) { preload(FIXED); }
        if (!state.datasets.length) {
          say(t("nodata"));
          return;
        }
        var wanted = location.hash.replace(/^#/, "").split("/");
        if (FIXED) {
          select(FIXED, wanted[1] || "timeline");
        } else {
          renderDatasetList();
          els.dataset.addEventListener("change", function () { select(els.dataset.value, null); });
          if (wanted[0]) { select(wanted[0], wanted[1] || "timeline"); } else { showEmpty(); }
        }
        watch();
      })
      .catch(fail);
  }

  start();
})();
