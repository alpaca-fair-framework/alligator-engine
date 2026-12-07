/* The upload: an *.agt file is transformed in the browser by the same Python
 * package as on the command line, run under Pyodide (CPython compiled to
 * WebAssembly). Nothing is sent anywhere.
 *
 * Pyodide is the one thing the page does not carry itself: about 10 MB of
 * WebAssembly, loaded from cdn.jsdelivr.net, and rdflib from PyPI through
 * micropip. Both are fetched only after somebody has chosen a file. A mirror
 * can be named in the address, `?pyodide=<address of the mirror>`, for a
 * network that cannot reach the CDN.
 *
 * The package is `data/alligator-engine.zip`, written by `python py/main.py docs`
 * from py/alligator/; `alligator.web.transform_json` (step 2) and
 * `alligator.web.ca_json` (step 1) are the only functions the page calls.
 */
(function (root) {
  "use strict";

  var PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
  var cache = null;

  function base() {
    var wanted = null;
    try {
      wanted = new URLSearchParams(location.search).get("pyodide");
    } catch (error) {
      wanted = null;
    }
    if (!wanted) {
      return PYODIDE;
    }
    return /\/$/.test(wanted) ? wanted : wanted + "/";
  }

  function script(source) {
    return new Promise(function (resolve, reject) {
      var tag = document.createElement("script");
      tag.src = source;
      tag.onload = resolve;
      tag.onerror = function () { reject(new Error("could not load " + source)); };
      document.head.appendChild(tag);
    });
  }

  // rdflib is pure Python; micropip fetches it and its two small dependencies.
  // A test (or a mirror without micropip) replaces this through Upload.hooks.
  function install(pyodide) {
    return pyodide.loadPackage("micropip").then(function () {
      return pyodide.runPythonAsync("import micropip\nawait micropip.install('rdflib')");
    });
  }

  // `progress(step, of)` is called as the work moves on, step 1 to 4.
  function ready(packageUrl, progress) {
    if (cache) {
      return cache;
    }
    var from = base();
    cache = script(from + "pyodide.js")
      .then(function () {
        progress(1, 4);
        return root.loadPyodide({ indexURL: from });
      })
      .then(function (pyodide) {
        progress(2, 4);
        var hook = Upload.hooks.install || install;
        return Promise.resolve(hook(pyodide)).then(function () { return pyodide; });
      })
      .then(function (pyodide) {
        progress(3, 4);
        return fetch(packageUrl)
          .then(function (response) {
            if (!response.ok) { throw new Error(packageUrl + ": HTTP " + response.status); }
            return response.arrayBuffer();
          })
          .then(function (buffer) {
            pyodide.FS.mkdirTree("/pkg");
            pyodide.unpackArchive(new Uint8Array(buffer), "zip", { extractDir: "/pkg" });
            pyodide.runPython("import sys\nif '/pkg' not in sys.path:\n    sys.path.insert(0, '/pkg')");
            return pyodide;
          });
      });
    // a failed start must not stay cached: the next try starts again
    cache.catch(function () { cache = null; });
    return cache;
  }

  function stem(filename) {
    var name = filename.replace(/\.[^.]*$/, "").replace(/[^A-Za-z0-9_-]+/g, "_");
    return name || "upload";
  }

  // Resolves to {name, files: {relative name: text}, warnings: [...]}.
  function transform(file, packageUrl, progress) {
    progress = progress || function () {};
    return file.text().then(function (text) {
      return ready(packageUrl, progress).then(function (pyodide) {
        progress(4, 4);
        var name = stem(file.name);
        pyodide.globals.set("agt_text", text);
        pyodide.globals.set("agt_name", name);
        // let the browser paint the last progress step before Python takes over
        return new Promise(function (resolve) { setTimeout(resolve, 30); }).then(function () {
          var answer = JSON.parse(pyodide.runPython(
            "from alligator.web import transform_json\ntransform_json(agt_text, agt_name)"
          ));
          if (answer.error) {
            throw new Error(answer.error);
          }
          return answer;
        });
      });
    });
  }

  // numpy is only needed for the sign of the axes "as in the ADP" (R's LAPACK); a failed load
  // is not an error here: the analysis then says that it fell back to another convention
  function withNumpy(pyodide, settings) {
    if (!settings || settings.sign !== "lapack") { return Promise.resolve(); }
    return pyodide.loadPackage("numpy").catch(function () {});
  }

  // "Apply the settings": every line of the counts and what became of it, `{lines, entries, kept, ...}`.
  function caPreview(counts, settings, packageUrl, progress) {
    progress = progress || function () {};
    return ready(packageUrl, progress).then(function (pyodide) {
      progress(4, 4);
      pyodide.globals.set("ca_counts", counts);
      pyodide.globals.set("ca_settings", JSON.stringify(settings));
      return new Promise(function (resolve) { setTimeout(resolve, 30); }).then(function () {
        var answer = JSON.parse(pyodide.runPython(
          "import json\nfrom alligator.web import ca_preview_json\nca_preview_json(ca_counts, json.loads(ca_settings))"
        ));
        if (answer.error) {
          throw new Error(answer.error);
        }
        return answer;
      });
    });
  }

  // Step 1: counts and dates in, `{agt, dates_template, warnings, summary, report, plot}` out.
  function ca(counts, dates, settings, packageUrl, progress) {
    progress = progress || function () {};
    return ready(packageUrl, progress).then(function (pyodide) {
      return withNumpy(pyodide, settings).then(function () { return pyodide; });
    }).then(function (pyodide) {
      progress(4, 4);
      pyodide.globals.set("ca_counts", counts);
      pyodide.globals.set("ca_dates", dates);
      pyodide.globals.set("ca_settings", JSON.stringify(settings));
      return new Promise(function (resolve) { setTimeout(resolve, 30); }).then(function () {
        var answer = JSON.parse(pyodide.runPython(
          "import json\nfrom alligator.web import ca_json\nca_json(ca_counts, ca_dates, json.loads(ca_settings))"
        ));
        if (answer.error) {
          throw new Error(answer.error);
        }
        return answer;
      });
    });
  }

  var amtReady = null;

  // AMT.engine is pure Python and travels as a ZIP of its own; pyshacl (for the validation) comes from PyPI
  // and is optional: without it the engine runs without the SHACL check and says so.
  function loadAmt(pyodide, amtUrl, validate) {
    var engine = amtReady || (amtReady = fetch(amtUrl)
      .then(function (response) {
        if (!response.ok) { throw new Error(amtUrl + ": HTTP " + response.status); }
        return response.arrayBuffer();
      })
      .then(function (buffer) {
        pyodide.unpackArchive(new Uint8Array(buffer), "zip", { extractDir: "/pkg" });
      }));
    engine.catch(function () { amtReady = null; });
    return engine.then(function () {
      if (!validate || root.__pyshaclTried) { return; }
      root.__pyshaclTried = true;
      return pyodide.runPythonAsync("import micropip\nawait micropip.install('pyshacl')").catch(function () {});
    });
  }

  // Step 3: the AMT Turtle in, `{name, files, log, validated, notes}` out.
  function amt(ttl, name, settings, packageUrl, amtUrl, progress) {
    progress = progress || function () {};
    return ready(packageUrl, progress).then(function (pyodide) {
      return loadAmt(pyodide, amtUrl, settings.validate).then(function () { return pyodide; });
    }).then(function (pyodide) {
      progress(4, 4);
      pyodide.globals.set("amt_ttl", ttl);
      pyodide.globals.set("amt_name", name);
      pyodide.globals.set("amt_settings", JSON.stringify(settings));
      return new Promise(function (resolve) { setTimeout(resolve, 30); }).then(function () {
        var answer = JSON.parse(pyodide.runPython(
          "import json\nfrom alligator.web import amt_json\namt_json(amt_ttl, amt_name, json.loads(amt_settings))"
        ));
        if (answer.error) {
          throw new Error(answer.error);
        }
        return answer;
      });
    });
  }

  // The format check: what an AGT file says about itself, `{rows, notes, provenance, ...}`.
  function check(text, packageUrl, progress) {
    progress = progress || function () {};
    return ready(packageUrl, progress).then(function (pyodide) {
      progress(4, 4);
      pyodide.globals.set("check_text", text);
      return new Promise(function (resolve) { setTimeout(resolve, 30); }).then(function () {
        var answer = JSON.parse(pyodide.runPython("from alligator.web import check_json\ncheck_json(check_text)"));
        if (answer.error) {
          throw new Error(answer.error);
        }
        return answer;
      });
    });
  }

  var Upload = { transform: transform, amt: amt, ca: ca, caPreview: caPreview, check: check, stem: stem, hooks: { install: null } };
  root.Upload = Upload;
})(window);
