/* Topic tabs and phone layout, shared by all three pages. Load it after the page has drawn itself.
   A pane with data-controls="off" hides the shared inputs. Links to a section (#forest, #inputs ...) open its tab. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var tabs = Array.prototype.slice.call(document.querySelectorAll("[role=tab]")), controls = $("controls");

  // Name every cell after its column, so wide tables can be shown as cards on a phone
  function label(t) {
    var head = t.querySelector("tr"), names = head ? Array.prototype.map.call(head.querySelectorAll("th"), function (h) { return h.textContent; }) : [];
    if (names.length < 3 || t.classList.contains("rob") || "plain" in t.dataset) return;
    t.classList.add("cards"); head.classList.add("head");
    // data-keep lists the columns a folded card still shows; the rest open with a button
    var keep = t.dataset.keep ? t.dataset.keep.split(",").map(Number) : null;
    var lead = t.dataset.lead ? +t.dataset.lead : 0; // column used as the card title
    Array.prototype.forEach.call(t.querySelectorAll("tr:not(.head)"), function (r) {
      Array.prototype.forEach.call(r.children, function (c, i) {
        if (c.hasAttribute("data-label") || c.colSpan > 1) return;
        c.setAttribute("data-label", names[i] || "");
        if (i === lead) c.classList.add("first");
        else if (!c.classList.contains("num") && c.textContent.length > 40) c.classList.add("text");
        var v = document.createElement("div"); v.className = "val";
        while (c.firstChild) v.appendChild(c.firstChild);
        c.appendChild(v);
        if (!keep) return;
        if (i !== lead) { if (keep.indexOf(i) < 0) c.classList.add("extra"); return; }
        var b = document.createElement("button");
        b.type = "button"; b.className = "cardbtn"; b.setAttribute("aria-expanded", "false"); b.textContent = "Details";
        b.onclick = function () { var o = r.classList.toggle("open"); b.setAttribute("aria-expanded", o); b.textContent = o ? "Hide" : "Details"; };
        c.appendChild(b);
      });
    });
  }
  Array.prototype.forEach.call(document.querySelectorAll("table"), function (t) {
    if (!t.closest(".scroll,[style*=overflow]")) { // a wide table scrolls inside its own box, never the page
      var w = document.createElement("div"); w.className = "scroll"; t.parentNode.insertBefore(w, t); w.appendChild(t);
    }
    label(t);
    new MutationObserver(function () { label(t); }).observe(t, { childList: true });
  });

  function show(id, focus) {
    tabs.forEach(function (b) {
      var on = b.dataset.tab === id;
      b.setAttribute("aria-selected", on); b.tabIndex = on ? 0 : -1; $(b.dataset.tab).hidden = !on;
      if (on && focus) b.focus();
    });
    if (controls) controls.hidden = $(id).dataset.controls === "off";
    Array.prototype.forEach.call($(id).querySelectorAll(".js-plotly-plot"), function (c) { Plotly.Plots.resize(c); });
  }
  function fromHash() {
    var el = location.hash && $(location.hash.slice(1)), pane = el && el.closest(".pane");
    show(pane ? pane.id : tabs[0].dataset.tab);
    if (pane && el !== pane) window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - document.querySelector("nav.tabs").offsetHeight);
  }
  function pick(b, focus) {
    history.replaceState(null, "", "#" + b.dataset.tab); show(b.dataset.tab, focus);
    var top = document.querySelector("header").offsetHeight;
    if (window.scrollY > top) window.scrollTo(0, top);
  }
  tabs.forEach(function (b, i) {
    b.onclick = function () { pick(b); };
    b.onkeydown = function (e) {
      var n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (n !== undefined) { e.preventDefault(); pick(tabs[(n + tabs.length) % tabs.length], true); }
    };
  });
  window.addEventListener("hashchange", fromHash);
  fromHash();
})();
