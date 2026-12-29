// Copy button shared by the skills' pages: copies the document with its look, ready to paste.
// - target: the [data-copy] element, else the whole page. Button: the page's own `.copy`, else a bar added on top.
// - The look lives in CSS classes, lost on paste: the computed styles are written on each element of the copy.
// - Odoo's editor drops the styles of foreign HTML but keeps those of its own clipboard format, which only a `copy`
//   event can write (navigator.clipboard refuses it). Other editors (mail, Docs, Word) read text/html.
(function () {
  var fr = document.documentElement.lang === "fr";
  var L = fr ? ["Copier le document", "✓ Copié, collez-le (Ctrl+V)", "Échec : Ctrl+A puis Ctrl+C"]
             : ["Copy document", "✓ Copied, paste it (Ctrl+V)", "Failed: Ctrl+A then Ctrl+C"];
  var PROPS = ["color", "background-color", "font-size", "font-weight", "font-style", "text-align", "text-transform",
    "letter-spacing", "line-height", "vertical-align", "float", "margin-top", "margin-right", "margin-bottom",
    "margin-left", "padding-top", "padding-right", "padding-bottom", "padding-left", "border-top", "border-right",
    "border-bottom", "border-left", "border-radius", "border-collapse", "max-width"];
  var INHERITED = ["color", "font-size", "font-weight", "font-style", "text-align", "text-transform", "letter-spacing",
    "line-height"];
  var ZERO = /^(0px( none.*)?|none|normal|auto|baseline|separate|rgba\(0, 0, 0, 0\))$/;
  var KEEP = ["href", "src", "alt", "colspan", "rowspan", "start", "target"];

  function inline(source, copy, root) {
    var s = getComputedStyle(source), up = root ? null : getComputedStyle(source.parentElement), css = "";
    // Block tags have margins of their own in the target: theirs are always written, zero included.
    var block = /^(H[1-6]|P|UL|OL|LI|TABLE|TD|TH)$/.test(source.tagName);
    PROPS.forEach(function (p) {
      var v = s.getPropertyValue(p);
      if (/^border-(top|right|bottom|left)$/.test(p) && /none/.test(v)) return;
      if (INHERITED.indexOf(p) >= 0 ? (up && !block && v === up.getPropertyValue(p))
                                    : (ZERO.test(v) && !(block && /^margin/.test(p)))) return;
      css += p + ":" + v + ";";
    });
    if (source.tagName === "TABLE" && source.offsetWidth > source.parentElement.clientWidth * 0.8) css += "width:100%;";
    Array.from(copy.attributes).forEach(function (a) { if (KEEP.indexOf(a.name) < 0) copy.removeAttribute(a.name); });
    if (css) copy.setAttribute("style", css);
    for (var i = 0; i < source.children.length; i++) inline(source.children[i], copy.children[i], false);
  }

  function content() {
    var target = document.querySelector("[data-copy]") || document.body, copy = target.cloneNode(true);
    inline(target, copy, true);
    copy.querySelectorAll("script, style, button").forEach(function (n) { n.remove(); });
    if (target === document.body) copy.firstElementChild.remove();      // the bar
    return {html: copy.innerHTML.replace(/<!--[\s\S]*?-->/g, "").replace(/>\s*\n\s*</g, "><"), target: target};
  }

  function copyDocument() {
    var c = content(), ok = false, range = document.createRange(), sel = getSelection();
    range.selectNodeContents(c.target); sel.removeAllRanges(); sel.addRange(range);
    var text = sel.toString();
    function onCopy(ev) {
      ev.preventDefault();
      ev.clipboardData.setData("text/plain", text);
      ev.clipboardData.setData("text/html", c.html);
      ev.clipboardData.setData("application/vnd.odoo.odoo-editor", c.html);
      ok = true;
    }
    document.addEventListener("copy", onCopy);
    try { ok = document.execCommand("copy") && ok; } catch (e) { ok = false; }
    document.removeEventListener("copy", onCopy);
    sel.removeAllRanges();
    return ok;
  }

  var button = document.querySelector("button.copy");
  if (!button) {
    var style = document.createElement("style"), bar = document.createElement("div");
    style.textContent = "#copybar{position:sticky;top:0;z-index:9;display:flex;justify-content:space-between;"
      + "align-items:center;background:#714b67;color:#fff;padding:9px 18px;font:600 14px sans-serif}"
      + "#copybar button{background:#fff;color:#714b67;border:0;border-radius:6px;padding:7px 15px;font:inherit;"
      + "cursor:pointer}@media print{#copybar{display:none}}";
    document.head.appendChild(style);
    bar.id = "copybar";
    bar.appendChild(document.createElement("span")).textContent = document.title;
    button = bar.appendChild(document.createElement("button"));
    button.type = "button"; button.textContent = L[0];
    document.body.prepend(bar);
  }
  button.addEventListener("click", function () {
    var label = button.dataset.label || (button.dataset.label = button.textContent);
    button.textContent = copyDocument() ? L[1] : L[2];
    setTimeout(function () { button.textContent = label; }, 3000);
  });
})();
