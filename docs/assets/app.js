/* The viewer of step S4 (PRIMER, part C).
 *
 * alligator-app posted an uploaded *.agt file to a REST service and rendered the
 * answer. This page reads the files that `python py/main.py docs` copied to
 * data/<dataset>/, so there is no API, no CORS and no upload form. Same views,
 * different origin.
 *
 * Plain ES2015, no framework. vis.js (Timeline, Network) and CodeMirror are
 * vendored under vendor/.
 */
(function () {
  "use strict";

  var DATA = "data/";

  // The views in the order of the tabs. A view is offered when its files exist.
  var VIEWS = [
    { id: "timeline", label: "Timeline", needs: ["timeline"] },
    { id: "graph", label: "Allen graph", needs: ["graph"] },
    { id: "matrix_allen", label: "Allen matrix", needs: ["matrix_allen"] },
    { id: "matrix_semi", label: "Semi-interval matrix", needs: ["matrix_semi"] },
    { id: "matrix_dist", label: "Distance matrix", needs: ["matrix_dist"] },
    { id: "ttl", label: "Turtle", needs: ["ttl"], text: { key: "ttl", mode: "text/turtle" } },
    { id: "amt_ttl", label: "AMT Turtle", needs: ["amt_ttl"], text: { key: "amt_ttl", mode: "text/turtle" } },
    { id: "cypher", label: "Cypher", needs: ["cypher"], text: { key: "cypher", mode: null } },
    { id: "reasoned", label: "Reasoned graph", needs: ["reasoned_nodes", "reasoned_edges"] },
    { id: "reasoned_ttl", label: "Reasoned Turtle", needs: ["reasoned_ttl"], text: { key: "reasoned_ttl", mode: "text/turtle" } }
  ];

  var DOWNLOAD_LABELS = {
    timeline: "timeline (JSON)",
    graph: "graph (JSON)",
    matrix_allen: "Allen matrix (JSON)",
    matrix_dist: "distance matrix (JSON)",
    matrix_semi: "semi-interval matrix (JSON)",
    matrix_semi_csv: "semi-interval matrix (CSV)",
    matrix_allen_csv: "Allen matrix (CSV)",
    matrix_dist_csv: "distance matrix (CSV)",
    ttl: "Alligator Turtle",
    amt_ttl: "AMT Turtle",
    cypher: "Cypher",
    reasoned_ttl: "reasoned Turtle (AMT.engine)",
    reasoned_cypher: "reasoned Cypher (AMT.engine)",
    reasoned_nodes: "reasoned nodes (CSV)",
    reasoned_edges: "reasoned edges (CSV)",
    fig_timeline: "figure: timeline (SVG)",
    fig_graph: "figure: graph (SVG)",
    fig_matrix_allen: "figure: Allen matrix (SVG)",
    fig_matrix_dist: "figure: distance matrix (SVG)"
  };

  var els = {
    dataset: document.getElementById("dataset"),
    views: document.getElementById("views"),
    message: document.getElementById("message"),
    legend: document.getElementById("legend"),
    canvas: document.getElementById("canvas"),
    options: document.getElementById("options"),
    downloads: document.getElementById("downloads"),
    downloadsList: document.getElementById("downloads-list")
  };

  var state = { index: null, dataset: null, view: null, live: null };

  // ---------------------------------------------------------------- loading
  function load(path, as) {
    return fetch(DATA + path).then(function (response) {
      if (!response.ok) {
        throw new Error(path + ": HTTP " + response.status);
      }
      return as === "json" ? response.json() : response.text();
    });
  }

  function fail(error) {
    els.message.hidden = false;
    els.message.className = "error";
    els.message.textContent =
      error.message +
      " — the page needs to be served over HTTP, for example with " +
      "`python -m http.server -d docs`; opening the file directly is blocked by the browser.";
  }

  function say(text) {
    els.message.hidden = !text;
    els.message.className = "";
    els.message.textContent = text || "";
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

  // ------------------------------------------------------------------ views
  function clear() {
    if (state.live && state.live.destroy) {
      state.live.destroy();
    }
    state.live = null;
    els.canvas.innerHTML = "";
    els.canvas.className = "";
    els.legend.hidden = true;
    els.legend.innerHTML = "";
    els.options.hidden = true;
    els.options.innerHTML = "";
  }

  function legend(items) {
    els.legend.innerHTML = items
      .map(function (item) {
        return '<span><i style="background:' + item[1] + ";border-color:" + item[2] + '"></i>' + item[0] + "</span>";
      })
      .join("");
    els.legend.hidden = false;
  }

  function showTimeline(dataset) {
    return load(dataset.files.timeline, "json").then(function (items) {
      legend([
        ["fixed", "#d5ddf6", "#97b0f8"],
        ["floating: start and end from the next fixed neighbour", "gold", "orange"],
        ["error: the end lies before the start", "red", "darkred"]
      ]);
      state.live = new vis.Timeline(els.canvas, new vis.DataSet(items), {});
    });
  }

  function showGraph(dataset) {
    return load(dataset.files.graph, "json").then(function (graph) {
      els.canvas.className = "network";
      // An edge with kind "semi" is a safe semi-interval relation (Freksa):
      // dashed and in another colour, so it reads apart from the Allen ones.
      var edges = graph.edges.map(function (edge) {
        var semi = edge.kind === "semi";
        return {
          from: edge.from,
          to: edge.to,
          label: edge.label,
          arrows: "to",
          dashes: semi,
          color: { color: semi ? "#f4b183" : "#9fd3d3", highlight: "#ffffff" },
          font: { color: "#ffffff", strokeWidth: 0, size: 12 },
          smooth: { type: "curvedCW", roundness: semi ? 0.35 : 0.18 }
        };
      });
      var nodes = graph.nodes.map(function (node) {
        return { id: node.id, label: node.label, shape: "box", color: "#d5ddf6", font: { face: "Cairo" } };
      });
      state.live = new vis.Network(
        els.canvas,
        { nodes: new vis.DataSet(nodes), edges: new vis.DataSet(edges) },
        networkOptions()
      );
    });
  }

  function showMatrix(dataset, key) {
    return load(dataset.files[key], "json").then(function (rows) {
      var html = "<div class='matrix-wrap'><table class='matrix'><tr>";
      rows[0].forEach(function (cell) {
        html += "<th>" + escapeHtml(cell) + "</th>";
      });
      html += "</tr>";
      rows.slice(1).forEach(function (row) {
        html += "<tr>";
        row.forEach(function (cell, n) {
          var cls = n === 0 ? "rowhead" : cell === "" ? "empty" : "";
          html += "<td class='" + cls + "'>" + (cell === "" ? "·" : escapeHtml(cell)) + "</td>";
        });
        html += "</tr>";
      });
      els.canvas.innerHTML = html + "</table></div>";
    });
  }

  function showText(dataset, spec) {
    return load(dataset.files[spec.key], "text").then(function (text) {
      var options = { value: text, lineNumbers: true, readOnly: true, theme: "darcula" };
      if (spec.mode) {
        options.mode = spec.mode;
      }
      state.live = { editor: CodeMirror(els.canvas, options), destroy: function () {} };
    });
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
        ["asserted (" + asserted + ")", "#ffffff", "#ffffff"],
        ["inferred by AMT.engine (" + (edges.length - asserted) + ")", "#f4b183", "#f4b183"]
      ]);
      els.options.hidden = false;
      els.options.innerHTML =
        "<label><input type='checkbox' id='inferred' checked /> show inferred edges</label>";
      els.canvas.className = "network";

      var nodeSet = new vis.DataSet(
        nodes.map(function (n) {
          return { id: n.iri, label: n.label, shape: "box", color: "#d5ddf6", font: { face: "Cairo" } };
        })
      );
      var edgeSet = new vis.DataSet(
        edges.map(function (e, n) {
          var inferred = e.inferred === "true";
          return {
            id: n,
            from: e.source_iri,
            to: e.target_iri,
            label: roleName(e.role_iri),
            title: roleName(e.role_iri) + ", weight " + e.weight + (inferred ? ", inferred" : ", asserted"),
            arrows: "to",
            dashes: inferred,
            hidden: false,
            inferred: inferred,
            color: { color: inferred ? "#f4b183" : "#ffffff" },
            font: { color: "#ffffff", strokeWidth: 0, size: 11 },
            smooth: { type: "curvedCW", roundness: 0.2 }
          };
        })
      );
      state.live = new vis.Network(
        els.canvas,
        { nodes: nodeSet, edges: edgeSet },
        networkOptions()
      );
      document.getElementById("inferred").addEventListener("change", function (event) {
        var show = event.target.checked;
        edgeSet.update(
          edgeSet.get().map(function (edge) {
            return { id: edge.id, hidden: edge.inferred && !show };
          })
        );
      });
    });
  }

  function escapeHtml(value) {
    return String(value).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  // ---------------------------------------------------------------- control
  function viewsOf(dataset) {
    return VIEWS.filter(function (view) {
      return view.needs.every(function (key) { return dataset.files[key]; });
    });
  }

  function render() {
    var dataset = state.dataset;
    var view = VIEWS.filter(function (v) { return v.id === state.view; })[0];
    clear();
    say("Loading…");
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
      button.textContent = view.label;
      button.addEventListener("click", function () { select(state.dataset.id, view.id); });
      els.views.appendChild(button);
    });
  }

  function renderDownloads() {
    var files = state.dataset.files;
    var keys = Object.keys(DOWNLOAD_LABELS).filter(function (key) { return files[key]; });
    els.downloadsList.innerHTML = keys
      .map(function (key) {
        return '<li><a href="' + DATA + files[key] + '" download>' + DOWNLOAD_LABELS[key] + "</a></li>";
      })
      .join("");
    els.downloads.hidden = !keys.length;
  }

  function select(datasetId, viewId) {
    state.dataset = state.index.datasets.filter(function (d) { return d.id === datasetId; })[0] || state.index.datasets[0];
    state.view = viewId || state.view;
    els.dataset.value = state.dataset.id;
    renderTabs();
    renderDownloads();
    if (!state.view) {
      clear();
      say("No view is available for this dataset.");
      return;
    }
    history.replaceState(null, "", "#" + state.dataset.id + "/" + state.view);
    render();
  }

  function start() {
    load("index.json", "json")
      .then(function (index) {
        state.index = index;
        if (!index.datasets.length) {
          say("No dataset yet. Run python py/main.py alligator, then python py/main.py docs.");
          return;
        }
        els.dataset.innerHTML = index.datasets
          .map(function (d) { return "<option value='" + escapeHtml(d.id) + "'>" + escapeHtml(d.id) + "</option>"; })
          .join("");
        els.dataset.addEventListener("change", function () { select(els.dataset.value, null); });
        var wanted = location.hash.replace(/^#/, "").split("/");
        select(wanted[0], wanted[1] || "timeline");
      })
      .catch(fail);
  }

  start();
})();
