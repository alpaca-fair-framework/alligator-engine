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
      "view.timeline": "Timeline", "view.graph": "Allen graph", "view.matrix_allen": "Allen matrix",
      "view.matrix_semi": "Semi-interval matrix", "view.matrix_dist": "Distance matrix",
      "view.ttl": "Turtle", "view.amt_ttl": "AMT Turtle", "view.cypher": "Cypher",
      "view.reasoned": "Reasoned graph", "view.reasoned_ttl": "Reasoned Turtle",
      "mode.bars": "Bars", "mode.rows": "Rows with CA",
      "fig.svg": "SVG", "fig.png": "PNG (high resolution)", "fig.full": "Full screen",
      "sort.label": "Sort by", "sort.start": "start", "sort.name": "name", "sort.x": "CA x", "sort.y": "CA y", "sort.z": "CA z",
      "layout.label": "Layout", "layout.force": "force", "layout.circle": "circle", "layout.time": "by time",
      "filter.label": "Show", "filter.semi": "semi-interval", "filter.inferred": "inferred edges",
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
      "aria.timeline": "Timeline of the events", "aria.ca": "Events in CA space, axes {axes}",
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
      "view.timeline": "Zeitleiste", "view.graph": "Allen-Graph", "view.matrix_allen": "Allen-Matrix",
      "view.matrix_semi": "Halbintervall-Matrix", "view.matrix_dist": "Distanzmatrix",
      "view.ttl": "Turtle", "view.amt_ttl": "AMT-Turtle", "view.cypher": "Cypher",
      "view.reasoned": "Graph mit Schlussfolgerung", "view.reasoned_ttl": "Turtle mit Schlussfolgerung",
      "mode.bars": "Balken", "mode.rows": "Zeilen mit CA",
      "fig.svg": "SVG", "fig.png": "PNG (hochauflösend)", "fig.full": "Vollbild",
      "sort.label": "Sortieren nach", "sort.start": "Beginn", "sort.name": "Name", "sort.x": "CA x", "sort.y": "CA y", "sort.z": "CA z",
      "layout.label": "Anordnung", "layout.force": "Kräfte", "layout.circle": "Kreis", "layout.time": "nach Zeit",
      "filter.label": "Zeigen", "filter.semi": "Halbintervall", "filter.inferred": "abgeleitete Kanten",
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
      "aria.timeline": "Zeitleiste der Ereignisse", "aria.ca": "Ereignisse im CA-Raum, Achsen {axes}",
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
    { id: "graph", needs: ["graph"] },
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
    file: document.getElementById("agt-file")
  };

  var state = {
    index: null, datasets: [], dataset: null, view: null, live: null,
    mode: "bars", sort: "start", layout: "force", proj: "xy",
    hidden: {}, inferred: true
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

  // the CA plot beside a view, with a choice of the two axes
  function sidePanel(events) {
    els.split.className = "split";
    els.side.hidden = false;
    els.side.innerHTML = "<h3>" + escapeHtml(t("side.ca")) + "</h3>";
    var pick = segmented(
      [["xy", "x / y"], ["xz", "x / z"], ["yz", "y / z"]], state.proj,
      function (value) { state.proj = value; render(); }
    );
    var head = document.createElement("div");
    head.className = "sub";
    head.appendChild(labelled(t("side.axes"), pick));
    els.side.appendChild(head);
    var holder = document.createElement("div");
    holder.className = "ca-holder";
    Charts.caPlot(holder, events, state.proj);
    els.side.appendChild(Figure.bar(
      holder, function () { return Figure.fromChart(holder.querySelector("svg.chart")); },
      state.dataset.id + "_ca_" + state.proj, figureLabel
    ));
    els.side.appendChild(holder);
  }

  // ----------------------------------------------------------------- views
  function showTimeline(dataset) {
    var modes = [["bars", t("mode.bars")], ["rows", t("mode.rows")]];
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

    return loadEvents(dataset).then(function (events) {
      legend([
        chip(t("legend.fixed"), "background: var(--fixed)"),
        chip(t("legend.floating"), "color: var(--floating); border-color: var(--floating)", "hatch"),
        chip(t("legend.error"), "background: var(--error)"),
        chip(t("legend.link"), "color: var(--muted)", "dash")
      ]);
      Charts.timeline(els.canvas, events, { strips: state.mode === "rows", sort: state.sort });
      figure(function () { return Figure.fromChart(els.canvas.querySelector("svg.chart")); }, state.mode);
      sidePanel(events);
    });
  }

  function edgeGroup(edge) {
    return edge.kind === "semi" ? "semi" : Charts.allenGroup(edge.label);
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
        toolbar([wrap, labelled(t("layout.label"), layout)]);
        legend(order.map(function (group) {
          return chip(group === "semi" ? t("legend.semi") : t("group." + group), "background: color-mix(in srgb, var(--g-" + group + ") 55%, var(--card))", "");
        }));

        var edgeItems = graph.edges.map(function (edge, n) {
          var group = edgeGroup(edge);
          var semi = group === "semi";
          return {
            id: n, from: edge.from, to: edge.to, label: edge.label, arrows: "to", dashes: semi, group: group,
            hidden: !!state.hidden[group],
            color: { color: color("--g-" + group), highlight: color("--fg"), hover: color("--fg") },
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

        function applyFilter() {
          edgeSet.update(edgeSet.get().map(function (edge) {
            return { id: edge.id, hidden: !!state.hidden[edge.group] };
          }));
        }

        function place() {
          if (state.layout === "force") {
            network.setOptions({ physics: { enabled: true } });
            return;
          }
          network.setOptions({ physics: { enabled: false } });
          var updates = [];
          if (state.layout === "circle") {
            var radius = Math.max(220, nodes.length * 34);
            nodes.forEach(function (id, n) {
              var angle = (2 * Math.PI * n) / nodes.length - Math.PI / 2;
              updates.push({ id: id, x: radius * Math.cos(angle), y: radius * Math.sin(angle) });
            });
          } else {
            var timed = nodes.map(function (id) {
              var e = byId[id];
              return { id: id, at: e ? (e.start + e.end) / 2 : 0, start: e ? e.start : 0 };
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
        if (events.length) {
          sidePanel(events);
        }
      });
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
      events.forEach(function (e) { byName[e.name] = e.id; });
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

  function showReasoned(dataset) {
    return Promise.all([
      load(dataset.files.reasoned_nodes, "text"),
      load(dataset.files.reasoned_edges, "text")
    ]).then(function (texts) {
      var nodes = parseCsv(texts[0]);
      var edges = parseCsv(texts[1]);
      var asserted = edges.filter(function (e) { return e.inferred === "false"; }).length;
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
      toolbar([box]);
      els.canvas.className = "network";

      var nodeSet = new vis.DataSet(
        nodes.map(function (n) {
          return {
            id: n.iri, label: n.label, shape: "box",
            color: { background: mix(color("--card"), color("--fixed")), border: color("--fixed") },
            font: { color: color("--fg"), face: "Roboto" }
          };
        })
      );
      var edgeSet = new vis.DataSet(
        edges.map(function (e, n) {
          var inferred = e.inferred === "true";
          return {
            id: n, from: e.source_iri, to: e.target_iri, label: roleName(e.role_iri),
            title: roleName(e.role_iri) + ", weight " + e.weight + (inferred ? ", inferred" : ", asserted"),
            arrows: "to", dashes: inferred, hidden: inferred && !state.inferred, inferred: inferred,
            color: { color: inferred ? color("--floating") : color("--fg") },
            font: { color: color("--fg"), strokeWidth: 3, strokeColor: color("--card"), size: 11, face: "Roboto" },
            smooth: { type: "curvedCW", roundness: 0.2 }
          };
        })
      );
      var net = new vis.Network(els.canvas, { nodes: nodeSet, edges: edgeSet }, networkOptions());
      state.live = net;
      figure(function () { return Figure.fromNetwork(net, nodeSet, edgeSet); });
      input.addEventListener("change", function () {
        state.inferred = input.checked;
        edgeSet.update(edgeSet.get().map(function (edge) {
          return { id: edge.id, hidden: edge.inferred && !state.inferred };
        }));
      });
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
    else if (view.id === "graph") job = showGraph(dataset);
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
    els.dataset.innerHTML = state.datasets
      .map(function (d) {
        return "<option value='" + escapeHtml(d.id) + "'>" + escapeHtml(d.id) + (d.uploaded ? escapeHtml(t("upload.label")) : "") + "</option>";
      })
      .join("");
    els.dataset.value = state.dataset ? state.dataset.id : "";
  }

  function select(datasetId, viewId) {
    state.dataset = state.datasets.filter(function (d) { return d.id === datasetId; })[0] || state.datasets[0];
    state.view = viewId || state.view;
    els.dataset.value = state.dataset.id;
    renderTabs();
    renderDownloads();
    if (!state.view) {
      clear();
      say(t("none"));
      return;
    }
    if (!state.dataset.uploaded) {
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
  }

  function handleFile(file) {
    if (!file) { return; }
    els.upload.hidden = false;
    els.drop.classList.remove("over");
    progress(0, 4);
    Upload.transform(file, DATA + (state.index.package || "alligator-py.zip"), progress)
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

  function wireUpload() {
    els.file.addEventListener("change", function () {
      handleFile(els.file.files[0]);
      els.file.value = "";
    });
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
      handleFile(event.dataTransfer && event.dataTransfer.files[0]);
    });
  }

  // ----------------------------------------------------------------- start
  // the colours of the charts come from CSS variables, and vis.js and the
  // networks need them resolved: redraw when the theme or the language changes
  function watch() {
    var again = function () { if (state.dataset && state.view) { renderTabs(); renderDownloads(); renderDatasetList(); render(); } };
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
        state.datasets = index.datasets.slice();
        wireUpload();
        if (!state.datasets.length) {
          say(t("nodata"));
          return;
        }
        renderDatasetList();
        els.dataset.addEventListener("change", function () { select(els.dataset.value, null); });
        var wanted = location.hash.replace(/^#/, "").split("/");
        select(wanted[0], wanted[1] || "timeline");
        watch();
      })
      .catch(fail);
  }

  start();
})();
