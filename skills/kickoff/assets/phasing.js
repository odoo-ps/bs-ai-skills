// Renders the phasing slide from the JSON in #data. Edit mode changes hours and texts in place and recomputes the
// totals; moving or adding a phase is done by asking the agent, which rewrites .phasing.json.
var D = JSON.parse(document.getElementById("data").textContent), L = D.labels, editing = false;

function esc(s) {
  return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; });
}
function ed(k, i, v) { return '<span data-k="' + k + '" data-i="' + i + '">' + esc(v) + "</span>"; }
function fill(t, v) { return t.replace(/\{(\w+)\}/g, function (_, k) { return v[k]; }); }

function render() {
  var n = D.months.length, pm = +D.pm.hours || 0;
  var total = pm + D.phases.reduce(function (a, p) { return a + (+p.hours || 0); }, 0);
  var over = Math.max(0, total - D.pack), base = Math.max(total, D.pack);
  var later = D.phases.filter(function (p) { return p.later; }).map(function (p) { return p.name.toLowerCase(); });

  var h = '<header><div><h1>' + esc(L.title) + '</h1><div class="sub">' + esc(D.client) + ' · Odoo</div>'
    + '<div class="golive">● ' + esc(L.golive) + " " + esc(D.golive) + "</div></div>"
    + (D.provisional ? '<div class="prov"><b>' + esc(L.provisional) + "</b>" + esc(D.provisional) + "</div>" : "") + "</header>";

  h += '<div class="gantt" style="--n:' + n + '"><div></div><div class="months">'
    + D.months.map(function (m) { return "<div>" + esc(m) + "</div>"; }).join("") + "</div>";
  h += '<div class="label pmlabel"><div class="chip" style="background:#4b5563"></div><div><div class="name">' + esc(L.pm)
    + ' <span class="h">· ' + pm + ' h</span></div><div class="apps">' + esc(L.pm_does) + "</div></div></div>"
    + '<div class="track"><div class="pmbar"><span>' + esc(L.pm_bar) + "</span></div></div>";
  D.phases.forEach(function (p, i) {
    var left = p.start / n * 100, width = (p.end - p.start) / n * 100, txt = ed("does", i, p.does), side = "";
    var short = (p.end - p.start) < 2;
    if (short) {
      side = p.end <= n - 2
        ? '<div class="side" style="left:calc(' + (left + width) + '% + 6px)">' + txt + "</div>"
        : '<div class="side" style="right:calc(' + (100 - left) + '% + 6px);text-align:right">' + txt + "</div>";
    }
    h += '<div class="label"><div class="chip" style="background:' + p.color + '"></div><div><div class="name">' + esc(p.name)
      + ' <span class="h">· ' + ed("hours", i, p.hours) + ' h</span></div><div class="apps">' + ed("apps", i, p.apps) + "</div></div></div>"
      + '<div class="track"><div class="arrow' + (p.later ? " later" : "") + '" style="left:' + left + "%;width:" + width
      + "%;background-color:" + p.color + '">' + (short ? "" : txt) + "</div>" + side + "</div>";
  });
  h += "</div>";

  var note = fill(L.pm_note, {pm: pm, does: L.pm_does}) + " "
    + (over ? fill(later.length ? L.over_later : L.over, {over: over, later: later.join(", ")}) : L.fits);
  h += '<div class="budget"><div><div class="btitle">' + fill(L.hours, {total: total, pack: D.pack}) + '</div><div class="bnote">'
    + esc(note) + '</div></div><div class="gauge">'
    + '<div class="seg pmseg" style="width:' + (pm / base * 100) + '%">' + esc(L.pm) + "</div>";
  D.phases.forEach(function (p) { h += '<div class="seg" style="width:' + (p.hours / base * 100) + "%;background:" + p.color + '"></div>'; });
  if (over) h += '<div class="overzone" style="left:' + (D.pack / base * 100) + '%"><span>+' + over + " h</span></div>";
  h += '<div class="pack" style="left:' + (D.pack / base * 100) + '%"><span>' + esc(L.pack) + " " + D.pack + " h</span></div>"
    + '<div class="tot">~' + total + " h</div></div></div>";
  h += "<footer><span>" + esc(L.footer) + "</span><span>" + esc(L.title) + " · " + esc(D.client) + "</span></footer>";

  var s = document.getElementById("slide");
  s.innerHTML = h;
  var g = s.querySelector(".gantt"), m = document.createElement("div");
  m.className = "milestone";
  m.innerHTML = "<span>" + esc(L.start) + "</span>";
  m.style.left = "calc(78mm + (100% - 78mm) * " + (D.golive_at / n) + ")";
  m.style.top = "6mm";
  m.style.bottom = "0";
  g.style.position = "relative";
  g.appendChild(m);

  s.classList.toggle("edit", editing);
  s.querySelectorAll("[data-k]").forEach(function (el) {
    el.contentEditable = editing;
    el.onblur = function () {
      var p = D.phases[+el.dataset.i], k = el.dataset.k, v = el.textContent.trim();
      p[k] = k === "hours" ? (parseFloat(v.replace(",", ".")) || 0) : v;
      render();
    };
    el.onkeydown = function (e) { if (e.key === "Enter") { e.preventDefault(); el.blur(); } };
  });
}

function toggleEdit() {
  editing = !editing;
  var b = document.getElementById("edit");
  b.classList.toggle("on", editing);
  b.textContent = editing ? L.done : L.edit;
  render();
}

render();
