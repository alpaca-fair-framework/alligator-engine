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
    off: function (handler) {
      hub.handlers = hub.handlers.filter(function (h) { return h !== handler; });
    },
    reset: function () {
      hub.handlers = [];
    }
  };

  // ---------------------------------------------------------- tooltip text
  function describe(event) {
    if (event.group) {
      // a point of a correspondence analysis that is not a dated event: a type or a unit
      return [event.name, event.label || event.group, "CA  x " + number(event.x) + "  y " + number(event.y) + "  z " + number(event.z)].join("\n");
    }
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
    if (event.group) { return event.group; }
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
  // Labels for a scatter: each gets the first of eight places around its dot
  // where it touches no dot and no label placed before it and stays inside the
  // plot. A label that finds none is hidden and shown on hover instead, so a
  // crowd of points is a plot with fewer names, not a smear of them.
  var SPOTS = [[1, 0], [-1, 0], [0, -1], [0, 1], [1, -1], [1, 1], [-1, -1], [-1, 1]];

  function placeLabels(points, width, height, margin) {
    var boxes = [];
    function hits(box) {
      return boxes.some(function (o) {
        return box.x < o.x + o.w && box.x + box.w > o.x && box.y < o.y + o.h && box.y + box.h > o.y;
      });
    }
    points.forEach(function (p) { boxes.push({ x: p.x - 8, y: p.y - 8, w: 16, h: 16 }); });
    return points.map(function (p) {
      var w = p.text.length * 6 + 4;
      var h = 13;
      for (var n = 0; n < SPOTS.length; n++) {
        var dx = SPOTS[n][0];
        var dy = SPOTS[n][1];
        var box = {
          x: dx > 0 ? p.x + 9 : dx < 0 ? p.x - 9 - w : p.x - w / 2,
          y: dy > 0 ? p.y + 9 : dy < 0 ? p.y - 9 - h : p.y - h / 2,
          w: w, h: h
        };
        if (box.x < margin - 28 || box.x + w > width - 2 || box.y < 4 || box.y + h > height - 4) { continue; }
        if (hits(box)) { continue; }
        boxes.push(box);
        return {
          x: dx > 0 ? p.x + 9 : dx < 0 ? p.x - 9 : p.x,
          y: box.y + h - 3,
          anchor: dx > 0 ? "start" : dx < 0 ? "end" : "middle"
        };
      }
      return null;
    });
  }

  // points that land on the same spot are one dot with one label
  function merged(items) {
    var seen = {};
    var out = [];
    items.forEach(function (item) {
      var key = Math.round(item.x / 3) + "/" + Math.round(item.y / 3);
      if (seen[key]) {
        seen[key].members.push(item);
      } else {
        seen[key] = { x: item.x, y: item.y, members: [item], depth: item.depth };
        out.push(seen[key]);
      }
    });
    return out;
  }

  function groupText(group) {
    var first = short(group.members[0].event.name, 14);
    return group.members.length > 1 ? first + " +" + (group.members.length - 1) : first;
  }

  // dots, labels and the hover link; `place` gives the position of an event
  // the dots get smaller as there are more of them
  function dotRadius(count) {
    return count > 150 ? 3 : count > 60 ? 4 : count > 25 ? 5 : 6;
  }

  function scatter(node, events, place, size, margin, extra) {
    var items = events.map(function (e) {
      var spot = place(e);
      return { x: spot.x, y: spot.y, depth: spot.depth || 0, event: e };
    });
    var groups = merged(items).sort(function (a, b) { return a.depth - b.depth; });
    var spots = placeLabels(groups.map(function (g) { return { x: g.x, y: g.y, text: groupText(g) }; }), size, size, margin);
    var dots = {};
    groups.forEach(function (group, n) {
      var g = svg("g", { "class": "row", "data-id": group.members[0].event.id }, node);
      svg("title", {}, g, group.members.map(function (m) { return describe(m.event); }).join("\n\n"));
      var kind = kindOf(group.members[0].event);
      var radius = dotRadius(events.length) * (extra && extra.scale ? extra.scale(group.depth) : 1);
      svg("circle", { "class": "pt " + kind, cx: group.x, cy: group.y, r: radius }, g);
      if (extra && extra.shade) {
        // a ball, not a disc: light from the upper left, a darker rim, a soft shadow below
        svg("circle", { "class": "shade", cx: group.x, cy: group.y, r: radius, fill: "url(#" + extra.shade + ")" }, g);
      }
      var spot = spots[n];
      svg("text", {
        "class": "plabel" + (spot ? "" : " hidden"),
        x: spot ? spot.x : group.x + 9, y: spot ? spot.y : group.y + 4,
        "text-anchor": spot ? spot.anchor : "start"
      }, g, groupText(group));
      g.addEventListener("mouseenter", function () { group.members.forEach(function (m) { hub.emit(m.event.id); }); });
      g.addEventListener("mouseleave", function () { hub.emit(null); });
      group.members.forEach(function (m) { dots[m.event.id] = g; });
    });
    var handler = function (id) {
      Object.keys(dots).forEach(function (key) {
        dots[key].classList.toggle("dim", id !== null && dots[key] !== dots[id]);
        dots[key].querySelector("circle").classList.toggle("on", key === id);
      });
    };
    hub.on(handler);
    return handler;
  }

  // `labels` ({x, y, z}) replaces the plain axis names, e.g. with the share of each axis
  function caPlot(container, events, projection, labels) {
    var axes = projection || "xy";
    var a = axes[0];
    var b = axes[1];
    var size = 360;
    var margin = 36;
    var reach = Math.max.apply(null, events.map(function (e) {
      return Math.max(Math.abs(e[a]), Math.abs(e[b]));
    })) || 1;
    reach *= 1.12;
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
    svg("text", { x: size - margin, y: size - 6, "text-anchor": "end", "class": "muted" }, node, labels && labels[a] || "CA " + a);
    svg("text", { x: 4, y: margin - 14, "class": "muted" }, node, labels && labels[b] || "CA " + b);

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

    scatter(node, events, function (e) { return { x: px(e[a]), y: py(e[b]) }; }, size, margin);
    container.innerHTML = "";
    container.appendChild(node);
  }

  // The three axes at once: a box in perspective-free projection that turns when
  // it is dragged. `view` ({yaw, pitch}, radians) is kept by the caller so that a
  // redraw after a change of theme or language keeps the angle; the SVG that is
  // exported is the one on the screen.
  var ballCounter = 0;
  function ca3d(container, events, view, labels) {
    // every plot has its own gradient: one with the same id inside a hidden or cloned copy would not paint
    var shadeId = "ball-shade-" + (++ballCounter);
    var size = 360;
    var margin = 30;
    var reach = (Math.max.apply(null, events.map(function (e) {
      return Math.max(Math.abs(e.x), Math.abs(e.y), Math.abs(e.z));
    })) || 1) * 1.1;
    var node = svg("svg", {
      "class": "chart ca3d", viewBox: "0 0 " + size + " " + size, role: "img",
      "aria-label": t("aria.ca", { axes: "x / y / z" })
    });

    function project(x, y, z) {
      var cy = Math.cos(view.yaw);
      var sy = Math.sin(view.yaw);
      var cp = Math.cos(view.pitch);
      var sp = Math.sin(view.pitch);
      var x1 = (cy * x + sy * z) / reach;
      var z1 = (-sy * x + cy * z) / reach;
      var y1 = (cp * (y / reach) - sp * z1);
      var z2 = (sp * (y / reach) + cp * z1);
      // The cube of side 2 turns inside a sphere of radius sqrt(3); this unit keeps every corner on the plot.
      var unit = (size / 2 - 12) / 1.73 * (view.zoom || 1);
      return { x: size / 2 + x1 * unit, y: size / 2 - y1 * unit, depth: z2 };
    }

    var handler = null;
    function draw() {
      while (node.firstChild) { node.removeChild(node.firstChild); }
      if (handler) { hub.off(handler); }
      var defs = svg("defs", {}, node);
      var shade = svg("radialGradient", { id: shadeId, cx: "34%", cy: "28%", r: "75%" }, defs);
      [["0", "#fff", ".95"], ["0.18", "#fff", ".45"], ["0.5", "#fff", "0"], ["0.78", "#000", ".18"], ["1", "#000", ".6"]].forEach(function (stop) {
        svg("stop", { offset: stop[0], "stop-color": stop[1], "stop-opacity": stop[2] }, shade);
      });
      var axis = svg("g", { "class": "axis" }, node);
      [[1, 0, 0, "x"], [0, 1, 0, "y"], [0, 0, 1, "z"]].forEach(function (a) {
        var from = project(-a[0] * reach, -a[1] * reach, -a[2] * reach);
        var to = project(a[0] * reach, a[1] * reach, a[2] * reach);
        svg("line", { "class": "grid", x1: from.x, y1: from.y, x2: to.x, y2: to.y }, axis);
        svg("text", { x: to.x + (to.x > size / 2 ? 4 : -4), y: to.y + 4, "text-anchor": to.x > size / 2 ? "start" : "end", "class": "muted" }, node, labels && labels[a[3]] || "CA " + a[3]);
      });
      // the three coordinate planes through the origin, as faint frames
      [[0, 1], [0, 2], [1, 2]].forEach(function (pair) {
        var corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(function (c) {
          var v = [0, 0, 0];
          v[pair[0]] = c[0] * reach;
          v[pair[1]] = c[1] * reach;
          return project(v[0], v[1], v[2]);
        });
        svg("polygon", {
          "class": "plane", points: corners.map(function (c) { return number(c.x) + "," + number(c.y); }).join(" ")
        }, axis);
      });

      handler = scatter(node, events, function (e) {
        var spot = project(e.x, e.y, e.z);
        return { x: spot.x, y: spot.y, depth: spot.depth };
      }, size, margin, {
        // nearer balls are a little bigger; the farthest are about half the size of a flat dot
        shade: shadeId, scale: function (depth) { return 0.45 + 0.5 * Math.max(0, Math.min(1, (depth + 1.73) / 3.46)); }
      });

    }
    draw();

    // dragging turns the box; the plot is drawn again from the new angle
    var last = null;
    node.style.touchAction = "none";
    node.style.cursor = "grab";
    node.addEventListener("pointerdown", function (event) {
      last = { x: event.clientX, y: event.clientY };
      node.setPointerCapture(event.pointerId);
      node.style.cursor = "grabbing";
    });
    node.addEventListener("pointermove", function (event) {
      if (!last) { return; }
      view.yaw += (event.clientX - last.x) * 0.01;
      view.pitch = Math.max(-1.5, Math.min(1.5, view.pitch + (event.clientY - last.y) * 0.01));
      last = { x: event.clientX, y: event.clientY };
      draw();
    });
    // the wheel zooms (the plot is clipped to its frame), a double click puts it back
    node.addEventListener("wheel", function (event) {
      event.preventDefault();
      var zoom = (view.zoom || 1) * Math.exp(-event.deltaY * 0.0015);
      view.zoom = Math.max(0.5, Math.min(8, zoom));
      draw();
    }, { passive: false });
    node.addEventListener("dblclick", function () { view.zoom = 1; draw(); });
    function release() { last = null; }
    node.addEventListener("pointerup", release);
    node.addEventListener("pointercancel", release);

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


  // ----------------------------------------------------------- Allen chain
  // After CAA2026-alligator (plot_allen_chain): not every pair, only the relation
  // of each event to its nearest earlier and its nearest later neighbour, by
  // midpoint. The nodes run in the order of the midpoints; the line style says
  // how the pair relates (solid and thick: meets, dashed:
  // overlaps, dotted: borders and inside, thin: before), the chip names the relation.
  var CHAIN_PRIORITY = { m: 0, mi: 0, o: 1, oi: 1, s: 2, si: 2, f: 2, fi: 2, d: 3, di: 3, "=": 3 };
  var CHAIN_DASH = [null, "7 3", "2 3", "1 3", null];

  function chain(container, events, rows, options) {
    options = options || {};
    var names = rows[0].slice(1);
    var rowOf = {};
    rows.slice(1).forEach(function (row, n) { rowOf[row[0]] = n + 1; });
    function relation(a, b) {
      var row = rows[rowOf[a.name]];
      var column = names.indexOf(b.name) + 1;
      return row && column > 0 ? row[column] : "";
    }
    var list = events.slice().sort(function (a, b) {
      return (a.start + a.end) - (b.start + b.end) || (a.name < b.name ? -1 : 1);
    });
    var kept = {};
    // the list is in the order of the midpoints (then by name), so the nearest earlier neighbour is the
    // closest one before it in the list; events with the same midpoint are neighbours too
    list.forEach(function (e, i) {
      var before = null;
      var after = null;
      list.forEach(function (o, j) {
        if (i === j || !relation(e, o)) { return; }
        if (j < i && (before === null || j > before)) { before = j; }
        if (j > i && (after === null || j < after)) { after = j; }
      });
      [before, after].forEach(function (j) { if (j !== null) { kept[i + ">" + j] = [i, j]; } });
    });

    // the nearest neighbours of an event are the next ones in the order of the midpoints, so the chain
    // runs in that order, evenly spaced and in two lanes so that the names have room; the dates stand under the names
    var width = Math.max(900, list.length * 96 + 120);
    var left = 70;
    var right = width - 70;
    var top = 40;
    var laneHeight = 96;
    var height = top + 46 + laneHeight + 54;
    var spot = list.map(function (e, n) {
      return {
        x: list.length > 1 ? left + (n / (list.length - 1)) * (right - left) : width / 2,
        y: top + 46 + (n % 2) * laneHeight
      };
    });

    var node = svg("svg", {
      "class": "chart chain", viewBox: "0 0 " + width + " " + height, role: "img", "aria-label": t("aria.chain")
    });
    svg("text", { x: left - 40, y: 18, "class": "muted" }, node, t("chain.order"));

    var radius = 8;
    var links = svg("g", {}, node);
    var chips = svg("g", {}, node);
    Object.keys(kept).forEach(function (key) {
      var a = spot[kept[key][0]];
      var b = spot[kept[key][1]];
      var ea = list[kept[key][0]];
      var eb = list[kept[key][1]];
      var label = relation(ea, eb);
      var rank = CHAIN_PRIORITY[label] === undefined ? 4 : CHAIN_PRIORITY[label];
      var dx = b.x - a.x;
      var dy = b.y - a.y;
      var length = Math.sqrt(dx * dx + dy * dy) || 1;
      var bend = Math.min(70, 16 + length * 0.18);
      var cx = (a.x + b.x) / 2 - (dy / length) * bend;
      var cy = (a.y + b.y) / 2 + (dx / length) * bend;
      var tx = b.x - cx;
      var ty = b.y - cy;
      var tl = Math.sqrt(tx * tx + ty * ty) || 1;
      var ex = b.x - (tx / tl) * (radius + 2);
      var ey = b.y - (ty / tl) * (radius + 2);
      var group = Charts.allenGroup(label);
      var style = "stroke: var(--g-" + group + "); stroke-width: " + (rank === 0 ? 2.6 : rank === 4 ? 1.2 : 1.9) + ";" +
        (CHAIN_DASH[rank] ? " stroke-dasharray: " + CHAIN_DASH[rank] + ";" : "");
      var sx = a.x + ((cx - a.x) / (Math.sqrt((cx - a.x) * (cx - a.x) + (cy - a.y) * (cy - a.y)) || 1)) * (radius + 1);
      var sy = a.y + ((cy - a.y) / (Math.sqrt((cx - a.x) * (cx - a.x) + (cy - a.y) * (cy - a.y)) || 1)) * (radius + 1);
      var g = svg("g", { "class": "chain-edge" }, links);
      svg("title", {}, g, ea.name + "  " + label + "  " + eb.name);
      svg("path", { d: "M " + number(sx) + " " + number(sy) + " Q " + number(cx) + " " + number(cy) + " " + number(ex) + " " + number(ey), fill: "none", style: style }, g);
      var ux = tx / tl;
      var uy = ty / tl;
      svg("polygon", {
        points: [number(ex), number(ey), number(ex - ux * 9 + uy * 4.5), number(ey - uy * 9 - ux * 4.5),
                 number(ex - ux * 9 - uy * 4.5), number(ey - uy * 9 + ux * 4.5)].join(" "),
        style: "fill: var(--g-" + group + "); stroke: none"
      }, g);
      // the chip sits on the middle of the curve
      var mx = 0.25 * sx + 0.5 * cx + 0.25 * ex;
      var my = 0.25 * sy + 0.5 * cy + 0.25 * ey;
      var chipWidth = 10 + label.length * 7;
      var chip = svg("g", { "class": "chain-chip" }, chips);
      svg("rect", { x: number(mx - chipWidth / 2), y: number(my - 9), width: chipWidth, height: 18, rx: 4 }, chip);
      svg("text", { x: number(mx), y: number(my + 4), "text-anchor": "middle" }, chip, label);
    });

    var byId = {};
    list.forEach(function (event, n) {
      var kind = kindOf(event);
      var g = svg("g", { "class": "row chain-node", "data-id": event.id }, node);
      svg("title", {}, g, describe(event));
      svg("circle", { "class": "hit", cx: spot[n].x, cy: spot[n].y, r: radius + 8 }, g);
      svg("circle", { "class": "pt " + kind, cx: spot[n].x, cy: spot[n].y, r: radius }, g);
      // the upper lane keeps its names above the nodes, the lower lane below, out of the way of the lines between them
      var up = n % 2 === 0;
      svg("text", { x: spot[n].x, y: spot[n].y + (up ? -radius - 22 : radius + 15), "text-anchor": "middle" }, g, short(event.name, 22));
      svg("text", { x: spot[n].x, y: spot[n].y + (up ? -radius - 8 : radius + 29), "text-anchor": "middle", "class": "muted" }, g,
        event.point ? year(event.start) : year(event.start) + " – " + year(event.end));
      byId[event.id] = g;
      g.addEventListener("pointerenter", function () { hub.emit(event.id); });
      g.addEventListener("pointerleave", function () { hub.emit(null); });
    });
    hub.on(function (id) {
      Object.keys(byId).forEach(function (key) {
        byId[key].classList.toggle("on", key === id);
        byId[key].classList.toggle("dim", id !== null && key !== id);
      });
    });
    container.innerHTML = "";
    container.appendChild(node);
  }

  var Charts = {
    hub: hub,
    text: null,
    timeline: timeline,
    caPlot: caPlot,
    ca3d: ca3d,
    heatmap: heatmap,
    chain: chain,
    groups: ["before", "meets", "overlaps", "borders", "inside", "equals", "any"],
    allenGroup: function (relation) { return ALLEN_GROUP[relation] || "any"; }
  };
  root.Charts = Charts;
})(window);
