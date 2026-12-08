(function () {
  // Domain guide tab: render the embedded Markdown, give headings ids, link .md files to the docs viewer, build the contents.
  const out = document.getElementById("doc"), src = document.getElementById("dg-md");
  if (!out || !src || !window.marked) { if (out) out.innerHTML = '<p class="doc-status">Could not load the Markdown renderer. Check your internet connection.</p>'; return; }
  const md = src.textContent.split("<" + "\\/").join("</");
  out.innerHTML = marked.parse(md, { gfm: true });
  const first = out.querySelector("h1"); if (first) first.remove();
  const firstP = out.querySelector("p");
  if (firstP && firstP.querySelectorAll("a").length > 1) {
    firstP.classList.add("doc-crumb");
    const intro = firstP.nextElementSibling;                  // the intro is already shown in the hero
    if (intro && intro.tagName === "P") intro.remove();
  }
  out.querySelectorAll("hr").forEach(hr => hr.remove());      // h2 already draws a divider
  const seen = {};
  out.querySelectorAll("h1,h2,h3,h4,h5,h6").forEach(h => {
    let id = h.textContent.trim().toLowerCase().replace(/[^\w\- ]+/g, "").replace(/ /g, "-");
    if (seen[id] !== undefined) { seen[id]++; id += "-" + seen[id]; } else seen[id] = 0;
    h.id = id;
  });
  const base = new URL(window.DG_BASE || "", new URL("../../", location.href));
  const root = new URL("../../", location.href);
  out.querySelectorAll("a[href]").forEach(a => {
    const href = a.getAttribute("href");
    if (/^#/.test(href)) return;
    if (/^https?:/i.test(href)) { a.target = "_blank"; a.rel = "noopener"; return; }
    const u = new URL(href, base);
    const rel = decodeURIComponent(u.pathname.slice(root.pathname.length));
    if (/\.md$/i.test(rel)) a.href = root.href + "docs.html?f=" + encodeURIComponent(rel).replace(/%2F/g, "/") + u.hash;
  });
  // contents: the h2 sections (skip the guide's own Contents list)
  const toc = document.getElementById("dg-toc");
  const contents = [...out.querySelectorAll("p > strong")].find(s => s.textContent === "Contents");
  if (contents) { const p = contents.parentElement, ol = p.nextElementSibling; if (ol && ol.tagName === "OL") ol.remove(); p.remove(); }
  const h2s = [...out.querySelectorAll("h2")];
  toc.innerHTML = h2s.map(h => '<li><a href="#' + h.id + '"></a></li>').join("");
  toc.querySelectorAll("a").forEach((a, i) => a.textContent = h2s[i].textContent.replace(/^\d+\.\s*/, ""));
  const links = [...toc.querySelectorAll("a")];
  const spy = () => {
    let cur = 0;
    h2s.forEach((h, i) => { if (h.getBoundingClientRect().top < 120) cur = i; });
    links.forEach((a, i) => a.classList.toggle("on", i === cur));
  };
  addEventListener("scroll", spy, { passive: true }); spy();
  if (location.hash) { const t = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) t.scrollIntoView(); }
})();
