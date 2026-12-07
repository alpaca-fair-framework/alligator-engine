/* The PNG download of the figures of the vocabulary and data-model pages.
 *
 * The SVG of such a figure is a file next to the page and an ordinary link. The
 * PNG is drawn here, in the browser, from the SVG that is on the page: the
 * figure has its own white ground and literal colours, so the PNG is the same
 * picture in light and dark mode. It is at least 3200 pixels wide. A web font
 * cannot be loaded into an SVG that is drawn on a canvas, so the PNG uses the
 * fallback sans serif where the SVG file names Roboto first.
 */
(function () {
  "use strict";

  function save(blob, name) {
    var link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = name;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(function () { URL.revokeObjectURL(link.href); }, 2000);
  }

  function png(figure, name) {
    var svg = figure.querySelector("svg");
    if (!svg) { return; }
    var box = svg.viewBox.baseVal;
    var clone = svg.cloneNode(true);
    clone.setAttribute("width", box.width);
    clone.setAttribute("height", box.height);
    var scale = Math.min(Math.max(3200 / box.width, 2), 8000 / Math.max(box.width, box.height));
    var image = new Image();
    image.onload = function () {
      var canvas = document.createElement("canvas");
      canvas.width = Math.round(box.width * scale);
      canvas.height = Math.round(box.height * scale);
      var context = canvas.getContext("2d");
      context.fillStyle = "#ffffff";
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.drawImage(image, 0, 0, canvas.width, canvas.height);
      canvas.toBlob(function (blob) { save(blob, name + ".png"); }, "image/png");
    };
    image.src = "data:image/svg+xml;charset=utf-8," +
      encodeURIComponent('<?xml version="1.0" encoding="UTF-8"?>\n' + new XMLSerializer().serializeToString(clone));
  }

  document.addEventListener("DOMContentLoaded", function () {
    Array.prototype.forEach.call(document.querySelectorAll("figure[data-file] button[data-png]"), function (button) {
      button.addEventListener("click", function () {
        png(button.closest("figure"), button.getAttribute("data-png"));
      });
    });
  });
})();
