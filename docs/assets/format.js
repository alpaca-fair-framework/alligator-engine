/* The AGT format page: examples to download and a checker that reads a file the way the engine does. */
(function () {
  "use strict";
  var DATA = "data/";
  var TEXT = {
    en: {
      example: "— load an example —", running: "Reading the file…", step: "Step {n} of {of}",
      ok: "{events} events, floating value {floating}, weights {weights}, CA values {ca}.",
      error: "This is not a readable AGT file: {message}", empty: "Paste a file or load an example first.",
      name: "Name", fixed: "Fixed", from: "From", to: "To",
      provenance: "Provenance record of a correspondence analysis: {name}, {entries} entries read, {kept} kept; {dropped} left out. Settings: {settings}.",
      notes: "Notes", yes: "used", no: "not used"
    },
    de: {
      example: "— Beispiel laden —", running: "Lese die Datei …", step: "Schritt {n} von {of}",
      ok: "{events} Ereignisse, Floating-Wert {floating}, Gewichte {weights}, CA-Werte {ca}.",
      error: "Das ist keine lesbare AGT-Datei: {message}", empty: "Füge erst eine Datei ein oder lade ein Beispiel.",
      name: "Name", fixed: "Fixed", from: "Von", to: "Bis",
      provenance: "Protokoll einer Korrespondenzanalyse: {name}, {entries} Einträge gelesen, {kept} behalten; {dropped} weggelassen. Einstellungen: {settings}.",
      notes: "Hinweise", yes: "benutzt", no: "nicht benutzt"
    }
  };
  function lang() { return document.documentElement.getAttribute("data-lang") === "de" ? "de" : "en"; }
  function t(key, vars) {
    return (TEXT[lang()][key] || TEXT.en[key] || key).replace(/\{(\w+)\}/g, function (m, n) { return vars && vars[n] !== undefined ? vars[n] : m; });
  }
  function el(id) { return document.getElementById(id); }
  function cell(tag, text) { var c = document.createElement(tag); c.textContent = text; return c; }

  var packageUrl = null;
  var examples = [];

  function fill() {
    var select = el("fmt-example");
    select.innerHTML = "";
    var first = document.createElement("option");
    first.value = ""; first.textContent = t("example");
    select.appendChild(first);
    examples.forEach(function (item, i) {
      var o = document.createElement("option");
      o.value = String(i); o.textContent = item.label;
      select.appendChild(o);
    });
  }

  function show(answer) {
    var out = el("fmt-result");
    out.innerHTML = "";
    var summary = document.createElement("p");
    summary.className = "note";
    summary.textContent = t("ok", {
      events: answer.events, floating: answer.floating_value, weights: answer.weights,
      ca: answer.use_ca_values ? t("yes") : t("no")
    });
    out.appendChild(summary);
    var wrap = document.createElement("div");
    wrap.className = "table-wrap";
    var table = document.createElement("table");
    var head = document.createElement("tr");
    ["name", "x", "y", "z", "from", "to", "fixed"].forEach(function (k) {
      head.appendChild(cell("th", ["x", "y", "z"].indexOf(k) >= 0 ? k : t(k)));
    });
    table.appendChild(head);
    answer.rows.forEach(function (row) {
      var tr = document.createElement("tr");
      ["name", "x", "y", "z", "from", "to", "fixed"].forEach(function (k) { tr.appendChild(cell("td", row[k])); });
      table.appendChild(tr);
    });
    wrap.appendChild(table);
    out.appendChild(wrap);
    if (answer.provenance) {
      var p = answer.provenance;
      var dropped = p.discarded.by_minimum.length + p.discarded.analysed_without_date.length + p.discarded.dated_without_point.length;
      var note = document.createElement("p");
      note.className = "note";
      note.textContent = t("provenance", {
        name: p.name || "–", entries: p.input.entries, kept: p.input.entries_kept, dropped: dropped,
        settings: Object.keys(p.settings).map(function (k) { return k + "=" + p.settings[k]; }).join(", ")
      });
      out.appendChild(note);
    }
    if (answer.notes.length) {
      var list = document.createElement("ul");
      answer.notes.forEach(function (n) { var li = document.createElement("li"); li.textContent = n; list.appendChild(li); });
      var h = document.createElement("p");
      h.className = "note"; h.textContent = t("notes") + ":";
      out.appendChild(h); out.appendChild(list);
    }
  }

  function run() {
    var text = el("fmt-text").value;
    var out = el("fmt-result");
    var bar = el("fmt-progress");
    if (!text.trim()) { out.textContent = t("empty"); return; }
    out.textContent = t("running");
    var button = el("fmt-run");
    button.disabled = true;
    Upload.check(text, DATA + packageUrl, function (n, of) {
      bar.hidden = false; bar.value = Math.round(n / of * 100);
      out.textContent = t("running") + " " + t("step", { n: n, of: of });
    }).then(function (answer) {
      bar.hidden = true; button.disabled = false; show(answer);
    }).catch(function (error) {
      bar.hidden = true; button.disabled = false;
      out.textContent = t("error", { message: error.message });
      out.className = "error";
    });
  }

  function start() {
    fetch(DATA + "index.json").then(function (r) { return r.json(); }).then(function (index) {
      packageUrl = index.package;
      examples = (index.examples && index.examples.agt) || [];
      fill();
      el("fmt-example").addEventListener("change", function () {
        var item = examples[el("fmt-example").value];
        if (!item) { return; }
        fetch(DATA + item.file).then(function (r) { return r.text(); }).then(function (text) { el("fmt-text").value = text; });
      });
    });
    el("fmt-file").addEventListener("change", function () {
      var file = el("fmt-file").files[0];
      el("fmt-file").value = "";
      if (file) { file.text().then(function (text) { el("fmt-text").value = text; }); }
    });
    el("fmt-run").addEventListener("click", run);
    new MutationObserver(fill).observe(document.documentElement, { attributes: true, attributeFilter: ["data-lang"] });
  }
  start();
})();
