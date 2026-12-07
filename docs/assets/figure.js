/* What every figure of the viewer can do: be downloaded as SVG, be downloaded
 * as a high-resolution PNG, and be shown full screen.
 *
 * A view gives `Figure.bar` a function that returns a self-contained SVG
 * element. The charts of charts.js are SVG already and only need their styles
 * written into the elements, because the page styles them through CSS
 * variables that a downloaded file does not have. The matrices (an HTML table)
 * and the networks (a canvas) are redrawn as SVG from what the page knows about
 * them, so all three exports look like what is on the screen.
 *
 * The PNG is drawn from the same SVG, at least 3200 pixels wide. An SVG that is
 * drawn into a canvas cannot load web fonts, so the PNG uses the fallback sans
 * serif where the page uses Roboto; the SVG file names Roboto first.
 */
(function (root) {
  "use strict";

  var NS = "http://www.w3.org/2000/svg";
  var FAMILY = "Roboto, Arial, Helvetica, sans-serif";
  var PROPERTIES = [
    "fill", "fill-opacity", "stroke", "stroke-width", "stroke-dasharray", "stroke-opacity",
    "opacity", "font-size", "font-weight", "text-anchor", "paint-order"
  ];

  function css(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  }

  function svg(name, attributes, parent, text) {
    var node = document.createElementNS(NS, name);
    Object.keys(attributes || {}).forEach(function (key) { node.setAttribute(key, attributes[key]); });
    if (text !== undefined) { node.textContent = text; }
    if (parent) { parent.appendChild(node); }
    return node;
  }

  // Write the computed look of every element of `live` into the same element of
  // `clone`, so that the clone no longer depends on the style sheet.
  function inline(live, clone) {
    if (live.nodeType !== 1) { return; }
    var style = getComputedStyle(live);
    PROPERTIES.forEach(function (property) {
      var value = style.getPropertyValue(property);
      if (value) { clone.style.setProperty(property, value); }
    });
    if (live.tagName.toLowerCase() === "text") {
      clone.style.setProperty("font-family", FAMILY);
    }
    for (var i = 0; i < live.children.length; i++) {
      inline(live.children[i], clone.children[i]);
    }
  }

  // a copy of a chart on the page, with its styles inlined and a background
  function fromChart(live) {
    var clone = live.cloneNode(true);
    inline(live, clone);
    Array.prototype.slice.call(clone.querySelectorAll(".hit")).forEach(function (n) { n.remove(); });
    var box = live.viewBox.baseVal;
    clone.setAttribute("xmlns", NS);
    clone.setAttribute("width", box.width);
    clone.setAttribute("height", box.height);
    clone.removeAttribute("class");
    clone.removeAttribute("style");
    var back = svg("rect", { x: box.x, y: box.y, width: box.width, height: box.height, fill: css("--card") });
    clone.insertBefore(back, clone.firstChild);
    return clone;
  }

  // the matrix table as SVG: one rect and one text per cell, colours as computed
  function fromTable(table) {
    var cell = 30;
    var rows = Array.prototype.slice.call(table.querySelectorAll("tbody tr"));
    var heads = Array.prototype.slice.call(table.querySelectorAll("thead th")).slice(1);
    var labels = rows.map(function (row) { return row.querySelector("th").getAttribute("title") || row.querySelector("th").textContent; });
    var names = heads.map(function (h) { return h.getAttribute("title") || h.textContent; });
    var left = 12 + Math.max.apply(null, labels.map(function (l) { return l.length; })) * 7;
    var top = 12 + Math.max.apply(null, names.map(function (l) { return l.length; })) * 7;
    var width = left + heads.length * cell + 12;
    var height = top + rows.length * cell + 12;
    var node = svg("svg", { xmlns: NS, width: width, height: height, viewBox: "0 0 " + width + " " + height });
    svg("rect", { width: width, height: height, fill: css("--card") }, node);
    names.forEach(function (name, c) {
      svg("text", {
        transform: "translate(" + (left + c * cell + cell / 2 + 4) + " " + (top - 6) + ") rotate(-90)",
        "font-family": FAMILY, "font-size": 12, fill: css("--fg")
      }, node, name);
    });
    rows.forEach(function (row, r) {
      svg("text", {
        x: left - 8, y: top + r * cell + cell / 2 + 4, "text-anchor": "end",
        "font-family": FAMILY, "font-size": 12, fill: css("--fg")
      }, node, labels[r]);
      Array.prototype.forEach.call(row.querySelectorAll("td"), function (td, c) {
        var style = getComputedStyle(td);
        svg("rect", {
          x: left + c * cell + 1, y: top + r * cell + 1, width: cell - 2, height: cell - 2, rx: 3,
          fill: style.backgroundColor
        }, node);
        if (td.textContent) {
          svg("text", {
            x: left + c * cell + cell / 2, y: top + r * cell + cell / 2 + 4, "text-anchor": "middle",
            "font-family": FAMILY, "font-size": 11, fill: style.color
          }, node, td.textContent);
        }
      });
    });
    return node;
  }

  // where the line from the middle of a box to a point leaves the box
  function leave(box, point) {
    var cx = (box.left + box.right) / 2;
    var cy = (box.top + box.bottom) / 2;
    var dx = point.x - cx;
    var dy = point.y - cy;
    if (dx === 0 && dy === 0) { return { x: cx, y: cy }; }
    var scale = Math.min(
      dx === 0 ? Infinity : (box.right - box.left) / 2 / Math.abs(dx),
      dy === 0 ? Infinity : (box.bottom - box.top) / 2 / Math.abs(dy)
    );
    return { x: cx + dx * scale, y: cy + dy * scale };
  }

  // a vis.js network as SVG, from the positions and boxes it holds
  function fromNetwork(network, nodeSet, edgeSet) {
    var nodes = nodeSet.get();
    var boxes = {};
    var minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    nodes.forEach(function (n) {
      var b = network.getBoundingBox(n.id);
      boxes[n.id] = b;
      minX = Math.min(minX, b.left); minY = Math.min(minY, b.top);
      maxX = Math.max(maxX, b.right); maxY = Math.max(maxY, b.bottom);
    });
    var pad = 60;
    var x0 = minX - pad, y0 = minY - pad;
    var width = maxX - minX + 2 * pad, height = maxY - minY + 2 * pad;
    var node = svg("svg", { xmlns: NS, width: width, height: height, viewBox: x0 + " " + y0 + " " + width + " " + height });
    svg("rect", { x: x0, y: y0, width: width, height: height, fill: css("--card") }, node);
    var defs = svg("defs", {}, node);
    var made = {};
    function arrow(colour) {
      var id = "arrow-" + colour.replace(/[^a-z0-9]/gi, "");
      if (!made[id]) {
        made[id] = true;
        var marker = svg("marker", { id: id, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 8, markerHeight: 8, orient: "auto-start-reverse" }, defs);
        svg("path", { d: "M0 0 L10 5 L0 10 z", fill: colour }, marker);
      }
      return "url(#" + id + ")";
    }
    var labels = [];
    edgeSet.get().forEach(function (edge) {
      if (edge.hidden || !boxes[edge.from] || !boxes[edge.to]) { return; }
      var a = boxes[edge.from], b = boxes[edge.to];
      var ca = { x: (a.left + a.right) / 2, y: (a.top + a.bottom) / 2 };
      var cb = { x: (b.left + b.right) / 2, y: (b.top + b.bottom) / 2 };
      var round = edge.smooth && edge.smooth.roundness || 0;
      var mid = { x: (ca.x + cb.x) / 2 - (cb.y - ca.y) * round, y: (ca.y + cb.y) / 2 + (cb.x - ca.x) * round };
      var s = leave(a, mid), e = leave(b, mid);
      var colour = edge.color && edge.color.color || css("--fg");
      var attributes = {
        d: "M" + s.x + " " + s.y + " Q" + mid.x + " " + mid.y + " " + e.x + " " + e.y,
        fill: "none", stroke: colour, "stroke-width": 1.5, "marker-end": arrow(colour)
      };
      if (edge.dashes) { attributes["stroke-dasharray"] = "6 4"; }
      svg("path", attributes, node);
      if (edge.label) {
        labels.push({ x: (s.x + 2 * mid.x + e.x) / 4, y: (s.y + 2 * mid.y + e.y) / 4, text: edge.label });
      }
    });
    labels.forEach(function (l) {
      svg("text", {
        x: l.x, y: l.y + 4, "text-anchor": "middle", "font-family": FAMILY, "font-size": 12,
        fill: css("--fg"), stroke: css("--card"), "stroke-width": 3, "paint-order": "stroke"
      }, node, l.text);
    });
    nodes.forEach(function (n) {
      var b = boxes[n.id];
      svg("rect", {
        x: b.left, y: b.top, width: b.right - b.left, height: b.bottom - b.top, rx: 4,
        fill: n.color.background, stroke: n.color.border, "stroke-width": 1.5
      }, node);
      svg("text", {
        x: (b.left + b.right) / 2, y: (b.top + b.bottom) / 2 + 5, "text-anchor": "middle",
        "font-family": FAMILY, "font-size": 14, fill: css("--fg")
      }, node, n.label);
    });
    return node;
  }

  // ----------------------------------------------------------- downloading
  function text(node) {
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + new XMLSerializer().serializeToString(node) + "\n";
  }

  function save(blob, filename) {
    var link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(function () { URL.revokeObjectURL(link.href); }, 2000);
  }

  function toSvg(node, filename) {
    save(new Blob([text(node)], { type: "image/svg+xml;charset=utf-8" }), filename + ".svg");
  }

  function toPng(node, filename) {
    var width = parseFloat(node.getAttribute("width"));
    var height = parseFloat(node.getAttribute("height"));
    var scale = Math.min(Math.max(3200 / width, 2), 8000 / Math.max(width, height));
    var image = new Image();
    image.onload = function () {
      var canvas = document.createElement("canvas");
      canvas.width = Math.round(width * scale);
      canvas.height = Math.round(height * scale);
      var context = canvas.getContext("2d");
      context.fillStyle = css("--card");
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.drawImage(image, 0, 0, canvas.width, canvas.height);
      canvas.toBlob(function (blob) { save(blob, filename + ".png"); }, "image/png");
    };
    image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(text(node));
  }

  // A row of three buttons. `getSvg()` returns the SVG to export, `target` is
  // what goes full screen, `label(key)` returns the button text.
  function bar(target, getSvg, filename, label) {
    var box = document.createElement("div");
    box.className = "figbar";
    function button(key, onClick) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "btn-s";
      b.textContent = label(key);
      b.addEventListener("click", onClick);
      box.appendChild(b);
      return b;
    }
    button("svg", function () { toSvg(getSvg(), filename); });
    button("png", function () { toPng(getSvg(), filename); });
    var full = button("full", function () {
      if (document.fullscreenElement) {
        document.exitFullscreen();
      } else if (target.requestFullscreen) {
        target.requestFullscreen();
      }
    });
    if (!target.requestFullscreen) { full.hidden = true; }
    return box;
  }

  root.Figure = { bar: bar, fromChart: fromChart, fromTable: fromTable, fromNetwork: fromNetwork };
})(window);
