/* The charts of the viewer: two timelines, the CA plot and the matrix heatmaps.
 *
 * Plain SVG and HTML, no library. Every colour is a CSS variable of palette.css
 * (set in app.css), so the charts follow the light and dark mode without being
 * redrawn. The charts do not know each other; they share only `Charts.hub`,
 * through which a hover on an event in one chart marks the same event in the
 * others (timeline, CA plot, graph).
 *
 * `Charts.text(key, vars)` is set by app.js and returns the label in the
 * language of the page.
 */
(function (root) {
  "use strict";

  var NS = "http://www.w3.org/2000/svg";

  // ----------------------------------------------------------------- helpers
  function svg(name, attributes, parent, text) {
    var node = document.createElementNS(NS, name);
    Object.keys(attributes || {}).forEach(function (key) {
      node.setAttribute(key, attributes[key]);
    });
    if (text !== undefined) {
      node.textContent = text;
    }
    if (parent) {
      parent.appendChild(node);
    }
    return node;
  }

  function number(value) {
    return Math.round(value * 100) / 100;
  }

  function short(text, length) {
    return text.length > length ? text.slice(0, length - 1) + "…" : text;
  }

  // 1, 2, 5 times a power of ten: the usual friendly steps of an axis
  function niceStep(range, ticks) {
    var raw = range / ticks;
    var power = Math.pow(10, Math.floor(Math.log10(raw)));
    var scaled = raw / power;
    var nice = scaled < 1.5 ? 1 : scaled < 3.5 ? 2 : scaled < 7.5 ? 5 : 10;
    return nice * power;
  }

  function ticksOf(low, high, target) {
    var step = niceStep(high - low, target);
    var out = [];
    for (var v = Math.ceil(low / step) * step; v <= high + step * 1e-9; v += step) {
      out.push(Math.round(v / step) * step);
    }
    return out;
  }

  function year(value) {
    return String(Math.round(value * 100) / 100).replace("-", "−");
  }

  function t(key, vars) {
    return Charts.text ? Charts.text(key, vars) : key;
  }

  // ------------------------------------------------------------------- hub
  var hub = {
    handlers: [],
    on: function (handler) {
      hub.handlers.push(handler);
    },
    emit: function (id) {
      hub.handlers.forEach(function (handler) { handler(id); });
    },
    reset: function () {
      hub.handlers = [];
    }
  };

  // ---------------------------------------------------------- tooltip text
  function describe(event) {
    var lines = [event.name];
    var range = year(event.start) + " – " + year(event.end);
    lines.push(event.point ? year(event.start) : range);
    if (event.reversed) {
      lines.push(t("tip.reversed"));
    }
    if (!event.start_fixed) {
      lines.push(t("tip.start", { name: event.nn_start, d: number(event.nn_start_distance) }));
    }
    if (!event.end_fixed) {
      lines.push(t("tip.end", { name: event.nn_end, d: number(event.nn_end_distance) }));
    }
    lines.push("CA  x " + number(event.x) + "  y " + number(event.y) + "  z " + number(event.z));
    return lines.join("\n");
  }

  function kindOf(event) {
    return event.reversed ? "error" : event.start_fixed && event.end_fixed ? "fixed" : "floating";
  }

  function sorted(events, how) {
    var copy = events.slice();
    var compare = {
      start: function (a, b) { return a.start - b.start || a.end - b.end || (a.name < b.name ? -1 : 1); },
      name: function (a, b) { return a.name < b.name ? -1 : a.name > b.name ? 1 : 0; },
      x: function (a, b) { return a.x - b.x; },
      y: function (a, b) { return a.y - b.y; },
      z: function (a, b) { return a.z - b.z; }
    }[how];
    return compare ? copy.sort(compare) : copy;
  }

  // -------------------------------------------------------------- timeline
  // One row per event. `options.strips` adds three columns with the CA
  // coordinates on one common scale, so that the order in time can be read
  // against the order in CA space. `options.sort` is start, name, x, y or z.
  function timeline(container, events, options) {
    options = options || {};
    var rows = sorted(events, options.sort || "start");
    var strips = !!options.strips;
    var rowHeight = strips ? 22 : 28;
    var width = 760;
    var labelWidth = 150;
    var stripWidth = strips ? 62 : 0;
    var stripGap = strips ? 4 : 0;
    var stripsTotal = strips ? 3 * (stripWidth + stripGap) + 10 : 0;
    var left = labelWidth + 10;
    var right = width - 16 - stripsTotal;
    var top = 34;
    var height = top + rows.length * rowHeight + 12;

    var low = Math.min.apply(null, rows.map(function (e) { return e.start; }));
    var high = Math.max.apply(null, rows.map(function (e) { return e.end; }));
    if (high === low) { high = low + 1; }
    var pad = (high - low) * 0.03;
    low -= pad;
    high += pad;
    function x(value) { return left + ((value - low) / (high - low)) * (right - left); }

    var node = svg("svg", {
      "class": "chart", viewBox: "0 0 " + width + " " + height, role: "img",
      "aria-label": t("aria.timeline")
    });
    var defs = svg("defs", {}, node);
    var hatch = svg("pattern", {
      id: "hatch-floating", width: 5, height: 5, patternUnits: "userSpaceOnUse",
      patternTransform: "rotate(45)"
    }, defs);
    svg("rect", { width: 5, height: 5, style: "fill: var(--card)" }, hatch);
    svg("line", { x1: 0, y1: 0, x2: 0, y2: 5, style: "stroke: var(--floating); stroke-width: 2" }, hatch);
    var hatchError = svg("pattern", {
      id: "hatch-error", width: 5, height: 5, patternUnits: "userSpaceOnUse",
      patternTransform: "rotate(45)"
    }, defs);
    svg("rect", { width: 5, height: 5, style: "fill: var(--card)" }, hatchError);
    svg("line", { x1: 0, y1: 0, x2: 0, y2: 5, style: "stroke: var(--error); stroke-width: 2" }, hatchError);

    // axis and grid
    var axis = svg("g", { "class": "axis" }, node);
    ticksOf(low, high, 9).forEach(function (tick) {
      svg("line", { "class": "grid", x1: x(tick), x2: x(tick), y1: top - 6, y2: height - 8 }, axis);
      svg("text", { x: x(tick), y: top - 12, "text-anchor": "middle" }, axis, year(tick));
    });
    if (low < 0 && high > 0) {
      svg("line", { "class": "zero", x1: x(0), x2: x(0), y1: top - 6, y2: height - 8 }, node);
    }

    // strip headers and common scale
    var reach = 1;
    if (strips) {
      reach = Math.max.apply(null, rows.map(function (e) {
        return Math.max(Math.abs(e.x), Math.abs(e.y), Math.abs(e.z));
      })) || 1;
      ["x", "y", "z"].forEach(function (axisName, n) {
        var x0 = width - 16 - stripsTotal + 10 + n * (stripWidth + stripGap);
        svg("text", { x: x0 + stripWidth / 2, y: top - 12, "text-anchor": "middle", "class": "muted" }, node,
          "CA " + axisName);
        svg("line", { "class": "zero", x1: x0 + stripWidth / 2, x2: x0 + stripWidth / 2, y1: top - 6, y2: height - 8 }, node);
      });
    }

    var groups = {};
    rows.forEach(function (event, n) {
      var kind = kindOf(event);
      var y = top + n * rowHeight;
      var middle = y + rowHeight / 2;
      var g = svg("g", { "class": "row", "data-id": event.id }, node);
      svg("title", {}, g, describe(event));
      svg("rect", { "class": "hit", x: 0, y: y, width: width, height: rowHeight }, g);
      svg("text", { x: labelWidth, y: middle + 4, "text-anchor": "end" }, g, short(event.name, 24));

      if (event.point) {
        var s = 6;
        svg("path", {
          "class": "pt " + kind,
          d: "M" + x(event.start) + " " + (middle - s) + " l" + s + " " + s + " l" + (-s) + " " + s + " l" + (-s) + " " + (-s) + " z"
        }, g);
      } else {
        var barHeight = strips ? 8 : 12;
        var x0 = x(event.start);
        var x1 = x(event.end);
        svg("rect", {
          "class": "bar " + kind, x: x0, y: middle - barHeight / 2,
          width: Math.max(x1 - x0, 2), height: barHeight, rx: 2
        }, g);
        // an end that the file did not date: hatched, because the value is an
        // estimate from the nearest fixed neighbour and not a measurement
        var cap = Math.min(16, Math.max((x1 - x0) / 2, 4));
        var low_floating = event.reversed ? !event.end_fixed : !event.start_fixed;
        var high_floating = event.reversed ? !event.start_fixed : !event.end_fixed;
        [[low_floating, x0], [high_floating, x1 - cap]].forEach(function (end) {
          if (end[0]) {
            svg("rect", {
              "class": "edge-est" + (event.reversed ? " error" : ""),
              x: end[1], y: middle - barHeight / 2, width: cap, height: barHeight, rx: 2,
              style: event.reversed ? "fill: url(#hatch-error)" : ""
            }, g);
          }
        });
      }

      if (strips) {
        ["x", "y", "z"].forEach(function (axisName, k) {
          var x0 = width - 16 - stripsTotal + 10 + k * (stripWidth + stripGap);
          var cx = x0 + stripWidth / 2 + (event[axisName] / reach) * (stripWidth / 2 - 6);
          svg("line", { "class": "strip", x1: x0, x2: x0 + stripWidth, y1: middle, y2: middle }, g);
          svg("circle", { "class": "pt " + kind, cx: cx, cy: middle, r: 4.5 }, g);
        });
      }

      g.addEventListener("mouseenter", function () { hub.emit(event.id); });
      g.addEventListener("mouseleave", function () { hub.emit(null); });
      groups[event.id] = g;
    });

    hub.on(function (id) {
      Object.keys(groups).forEach(function (key) {
        groups[key].classList.toggle("on", key === id);
        groups[key].classList.toggle("dim", id !== null && key !== id);
      });
    });

    container.innerHTML = "";
    var wrap = document.createElement("div");
    wrap.className = "scroll-x";
    wrap.appendChild(node);
    container.appendChild(wrap);
  }

  // --------------------------------------------------------------- CA plot
  // Two of the three CA axes, one dot per event. A dashed line joins an event
  // to the fixed neighbour its date was taken from, so that the estimates can
  // be seen as what they are: a step through CA space.
  function caPlot(container, events, projection) {
    var axes = projection || "xy";
    var a = axes[0];
    var b = axes[1];
    var size = 320;
    var margin = 34;
    var reach = Math.max.apply(null, events.map(function (e) {
      return Math.max(Math.abs(e[a]), Math.abs(e[b]));
    })) || 1;
    reach *= 1.08;
    function px(value) { return margin + ((value + reach) / (2 * reach)) * (size - 2 * margin); }
    function py(value) { return size - margin - ((value + reach) / (2 * reach)) * (size - 2 * margin); }

    var node = svg("svg", {
      "class": "chart", viewBox: "0 0 " + size + " " + size, role: "img",
      "aria-label": t("aria.ca", { axes: a + " / " + b })
    });
    var axis = svg("g", { "class": "axis" }, node);
    ticksOf(-reach, reach, 4).forEach(function (tick) {
      svg("line", { "class": "grid", x1: px(tick), x2: px(tick), y1: margin, y2: size - margin }, axis);
      svg("line", { "class": "grid", x1: margin, x2: size - margin, y1: py(tick), y2: py(tick) }, axis);
      svg("text", { x: px(tick), y: size - margin + 14, "text-anchor": "middle" }, axis, number(tick));
      svg("text", { x: margin - 6, y: py(tick) + 4, "text-anchor": "end" }, axis, number(tick));
    });
    svg("line", { "class": "zero", x1: px(0), x2: px(0), y1: margin, y2: size - margin }, node);
    svg("line", { "class": "zero", x1: margin, x2: size - margin, y1: py(0), y2: py(0) }, node);
    svg("text", { x: size - margin, y: size - 6, "text-anchor": "end", "class": "muted" }, node, "CA " + a);
    svg("text", { x: 4, y: margin - 12, "class": "muted" }, node, "CA " + b);

    var byName = {};
    events.forEach(function (e) { byName[e.name] = e; });
    var drawn = {};
    events.forEach(function (e) {
      [e.nn_start, e.nn_end].forEach(function (name) {
        var other = name && byName[name];
        var key = e.id + ">" + name;
        if (other && !drawn[key]) {
          drawn[key] = true;
          svg("line", {
            "class": "link", x1: px(e[a]), y1: py(e[b]), x2: px(other[a]), y2: py(other[b])
          }, node);
        }
      });
    });

    var dots = {};
    var labels = {};
    events.forEach(function (e) {
      var kind = kindOf(e);
      var g = svg("g", { "class": "row", "data-id": e.id }, node);
      svg("title", {}, g, describe(e));
      svg("circle", { "class": "pt " + kind, cx: px(e[a]), cy: py(e[b]), r: 6 }, g);
      // a label that would run out of the plot on the right goes to the left of its dot
      var flip = px(e[a]) > size * 0.62;
      var label = svg("text", {
        "class": "plabel", x: px(e[a]) + (flip ? -9 : 9), y: py(e[b]) + 4,
        "text-anchor": flip ? "end" : "start"
      }, g, short(e.name, 16));
      g.addEventListener("mouseenter", function () { hub.emit(e.id); });
      g.addEventListener("mouseleave", function () { hub.emit(null); });
      dots[e.id] = g;
      labels[e.id] = label;
    });
    hub.on(function (id) {
      Object.keys(dots).forEach(function (key) {
        dots[key].classList.toggle("dim", id !== null && key !== id);
        dots[key].querySelector("circle").classList.toggle("on", key === id);
      });
    });

    container.innerHTML = "";
    container.appendChild(node);
  }

  // --------------------------------------------------------------- matrices
  var ALLEN_GROUP = {
    "<": "before", ">": "before", m: "meets", mi: "meets", o: "overlaps", oi: "overlaps",
    s: "borders", si: "borders", f: "borders", fi: "borders", d: "inside", di: "inside",
    "=": "equals"
  };

  function html(value) {
    return String(value).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  // `rows` is the matrix as the files hold it: a header row, then one row per
  // event with its name first. `kind` is allen, semi or dist. `ids` lists the
  // event ids in the same order, so a hover on a header reaches the other charts.
  function heatmap(container, rows, kind, ids) {
    var header = rows[0];
    var maximum = 0;
    if (kind === "dist") {
      rows.slice(1).forEach(function (row) {
        row.slice(1).forEach(function (cell) { maximum = Math.max(maximum, parseFloat(cell) || 0); });
      });
    }
    var out = "<div class='matrix-wrap'><table class='matrix'><thead><tr><th></th>";
    header.slice(1).forEach(function (name, n) {
      out += "<th data-col='" + n + "' title='" + html(name) + "'>" + html(short(name, 24)) + "</th>";
    });
    out += "</tr></thead><tbody>";
    rows.slice(1).forEach(function (row, r) {
      out += "<tr data-row='" + r + "'><th class='rowhead' data-row='" + r + "'>" + html(short(row[0], 28)) + "</th>";
      row.slice(1).forEach(function (cell, c) {
        var cls = "";
        var text = cell;
        if (kind === "dist") {
          var v = parseFloat(cell) || 0;
          if (r === c) {
            cls = "diag";
            text = "·";
          } else {
            var share = maximum ? Math.round((v / maximum) * 70) : 0;
            out += "<td data-row='" + r + "' data-col='" + c + "' title='" + html(row[0] + " – " + header[c + 1] + ": " + cell) +
              "' style='background: color-mix(in srgb, var(--pal-green) " + share + "%, var(--card))'>" + number(v).toFixed(2) + "</td>";
            return;
          }
        } else if (cell === "") {
          cls = r === c ? "diag" : "empty";
          text = r === c ? "·" : "";
        } else {
          cls = kind === "semi" ? "g-semi" : "g-" + (ALLEN_GROUP[cell] || "any");
        }
        out += "<td class='" + cls + "' data-row='" + r + "' data-col='" + c + "' title='" +
          html(row[0] + " " + cell + " " + header[c + 1]) + "'>" + html(text) + "</td>";
      });
      out += "</tr>";
    });
    container.innerHTML = out + "</tbody></table></div>";

    var table = container.querySelector("table");
    function mark(r, c) {
      Array.prototype.forEach.call(table.querySelectorAll(".on, .rc"), function (n) {
        n.classList.remove("on");
        n.classList.remove("rc");
      });
      if (r !== null) {
        Array.prototype.forEach.call(table.querySelectorAll("td[data-row='" + r + "']"), function (n) { n.classList.add("rc"); });
        table.querySelector("th.rowhead[data-row='" + r + "']").classList.add("on");
      }
      if (c !== null) {
        Array.prototype.forEach.call(table.querySelectorAll("td[data-col='" + c + "']"), function (n) { n.classList.add("rc"); });
        table.querySelector("thead th[data-col='" + c + "']").classList.add("on");
      }
      if (r !== null && c !== null) {
        table.querySelector("td[data-row='" + r + "'][data-col='" + c + "']").classList.add("on");
      }
    }
    table.addEventListener("mouseover", function (event) {
      var cell = event.target.closest("td, th");
      if (!cell) { return; }
      var r = cell.getAttribute("data-row");
      var c = cell.getAttribute("data-col");
      mark(r === null ? null : +r, c === null ? null : +c);
      var which = r !== null ? +r : c !== null ? +c : null;
      hub.emit(which !== null && ids ? ids[which] || null : null);
    });
    table.addEventListener("mouseleave", function () {
      mark(null, null);
      hub.emit(null);
    });
  }

  var Charts = {
    hub: hub,
    text: null,
    timeline: timeline,
    caPlot: caPlot,
    heatmap: heatmap,
    groups: ["before", "meets", "overlaps", "borders", "inside", "equals", "any"],
    allenGroup: function (relation) { return ALLEN_GROUP[relation] || "any"; }
  };
  root.Charts = Charts;
})(window);
