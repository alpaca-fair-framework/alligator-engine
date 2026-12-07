/* The Turtle that the page of alligator-engine hands over (step 3, "Open in the AMT Explorer"):
 * it is left in localStorage under this key and read here, before amt.js asks where its data comes from.
 * Without it the Explorer does what it always does: the ?ttl= parameter or its own example. */
(function () {
  "use strict";
  try {
    var raw = window.localStorage.getItem("alligator.amt.handoff");
    if (!raw) { return; }
    var handed = JSON.parse(raw);
    if (handed && typeof handed.text === "string") {
      window.ALLIGATOR_HANDOFF = { text: handed.text, name: handed.name || "alligator" };
      window.AMT_SOURCE = window.ALLIGATOR_HANDOFF;
      document.title = "AMT Explorer – " + (handed.name || "alligator");
    }
  } catch (error) {
    /* storage refused or the value is not ours: the Explorer starts as usual */
  }
})();

/* The Explorer chooses its own example once the page is ready and so would overwrite the hand-over;
 * install() runs after amt-render.js and makes that choice give way to it. */
window.alligatorHandoffInstall = function () {
  "use strict";
  if (!window.ALLIGATOR_HANDOFF || typeof window.chooseExample !== "function") { return; }
  var own = window.chooseExample;
  window.chooseExample = function (file, fallbackTitle) {
    if (window.ALLIGATOR_HANDOFF) {
      window.AMT_SOURCE = window.ALLIGATOR_HANDOFF;
      window._AMT.title = window.ALLIGATOR_HANDOFF.name;
      return;
    }
    own(file, fallbackTitle);
  };
  /* a file chosen by hand, or an example, takes over from here on */
  var load = window.loadLocalFile;
  window.loadLocalFile = function (input) { window.ALLIGATOR_HANDOFF = null; return load(input); };
};
