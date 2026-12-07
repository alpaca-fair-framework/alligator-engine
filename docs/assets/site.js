/* Theme toggle for the static pages: follows the system until the visitor chooses. */
(function () {
  var key = "alpaca-theme", root = document.documentElement;
  function read() { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function write(v) { try { localStorage.setItem(key, v); } catch (e) { /* private mode: ignore */ } }
  var saved = read();
  if (saved === "light" || saved === "dark") root.setAttribute("data-theme", saved);
  /* language of the start page: English unless the visitor chose German */
  var lkey = "alpaca-lang";
  function readLang() { try { return localStorage.getItem(lkey); } catch (e) { return null; } }
  function writeLang(v) { try { localStorage.setItem(lkey, v); } catch (e) { /* ignore */ } }
  function applyLang(v) { root.setAttribute("data-lang", v); root.setAttribute("lang", v); }
  /* a generated page is in one language (data-fixed-lang); visiting it makes that the language of the viewer pages, too */
  var fixed = root.getAttribute("data-fixed-lang");
  if (fixed === "de" || fixed === "en") { applyLang(fixed); writeLang(fixed); }
  else { applyLang(readLang() === "de" ? "de" : "en"); }
  /* the menu of a bilingual page links to the German page where there is one */
  function menuLinks() {
    var de = root.getAttribute("data-lang") === "de";
    Array.prototype.forEach.call(document.querySelectorAll("nav.menu a[data-de]"), function (a) {
      a.setAttribute("href", de ? a.getAttribute("data-de") : a.getAttribute("data-en"));
    });
  }
  document.addEventListener("DOMContentLoaded", function () {
    var lb = document.getElementById("lang-toggle");
    if (lb) {
      var setLabel = function () { lb.textContent = root.getAttribute("data-lang") === "de" ? "English" : "Deutsch"; };
      lb.addEventListener("click", function () {
        var next = root.getAttribute("data-lang") === "de" ? "en" : "de";
        applyLang(next); writeLang(next); setLabel(); menuLinks();
        document.dispatchEvent(new Event("alpaka-lang"));
      });
      setLabel();
    }
    menuLinks();
  });
  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.getElementById("theme-toggle");
    if (!btn) return;
    function effective() {
      var t = root.getAttribute("data-theme");
      if (t) return t;
      return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    }
    function label() {
      var de = root.getAttribute("data-lang") === "de";
      btn.textContent = effective() === "dark" ? (de ? "Heller Modus" : "Light mode") : (de ? "Dunkler Modus" : "Dark mode");
    }
    document.addEventListener("alpaka-lang", label);
    btn.addEventListener("click", function () {
      var next = effective() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      write(next);
      label();
    });
    label();
  });
})();
