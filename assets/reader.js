// Section routes work from file:// as well as from a web server.
(() => {
  const root = document.documentElement;
  const side = document.querySelector("#side");
  const menu = document.querySelector(".sidebar-toggle");
  const theme = document.querySelector(".sidebar-toggle-btn");
  const search = side.querySelector("input");
  const hits = side.querySelector(".hits");
  const view = document.querySelector("#view");
  const main = document.querySelector("#main");
  const pages = [...main.querySelectorAll("[data-route]")];
  const units = pages.slice(1);
  const links = [...side.querySelectorAll("[data-section]")];
  const mobile = matchMedia("(max-width: 768px)");
  const byRoute = new Map(pages.map(p => [p.dataset.route, p]));
  let current, full = false;
  const create = (type, text, cls) => {
    const el = document.createElement(type);
    if (text) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  };
  function changeMenu(open) {
    document.body.classList.toggle("close", mobile.matches ? open : !open);
    menu.setAttribute("aria-expanded", String(open));
    menu.setAttribute("aria-label", open ? "收起目录" : "展开目录");
    side.inert = !open;
  }
  changeMenu(!mobile.matches);
  menu.onclick = () => {
    const open = menu.getAttribute("aria-expanded") !== "true";
    changeMenu(open);
    if (open && mobile.matches) search.focus({preventScroll: true});
  };
  mobile.addEventListener("change", () => changeMenu(!mobile.matches));
  document.querySelector("#shade").onclick = () => changeMenu(false);
  function paintTheme() {
    const dark = root.classList.contains("dark");
    theme.textContent = dark ? "🌙 Switch to Light" : "☀️ Switch to Dark";
    theme.setAttribute("aria-label", dark ? "切换浅色模式" : "切换深色模式");
    theme.setAttribute("aria-pressed", String(dark));
  }
  theme.onclick = () => {
    const dark = root.classList.toggle("dark");
    try { localStorage.setItem("rag-theme", dark ? "dark" : "light"); } catch {}
    paintTheme();
  };
  paintTheme();

  // Keep the comparison labels next to their values when a table is too wide.
  for (const table of main.querySelectorAll(".table-scroll table")) {
    const headers = [...table.querySelectorAll("thead th")].map(th => th.textContent.trim());
    if (!headers.length) continue;
    for (const row of table.tBodies[0]?.rows || []) {
      for (const cell of row.cells) {
        cell.dataset.label = headers[cell.cellIndex];
        const value = create("span");
        value.append(...cell.childNodes);
        cell.append(value);
      }
    }
    table.classList.add("comparison");
  }

  const byUnit = new Map();
  const searchIndex = [];
  const counts = new Map();
  for (const [i, page] of pages.entries()) {
    const clone = page.cloneNode(true);
    clone.querySelectorAll("script, svg, form, noscript").forEach(e => e.remove());
    const words = clone.textContent.match(/[\u3400-\u9fff]|[a-zA-Z0-9]+/g);
    counts.set(page, words?.length || 0);
    if (!i) continue;
    page.id = "unit-" + i;
    const h1 = page.querySelector("h1");
    h1.before(create("p", page.dataset.chapter, "chapter-name"));
    const headings = [...page.querySelectorAll(":scope > h2,:scope > h3")];
    const list = create("ul", null, "app-sub-sidebar");
    let branch = list;
    for (const [j, h] of headings.entries()) {
      h.id = "s" + i + "-" + (j + 1);
      const name = h.textContent;
      const anchor = create("a", null, "anchor");
      anchor.href = "#" + page.dataset.route + "?id=" + h.id;
      anchor.append(create("span", name));
      h.replaceChildren(anchor);
      const row = create("li");
      const a = create("a", name);
      a.href = anchor.getAttribute("href");
      a.title = name;
      row.append(a);
      if (h.tagName === "H2") {
        list.append(row);
        branch = create("ul");
        row.append(branch);
      } else {
        branch.append(row);
      }
    }
    // Index visible instructional paragraphs independently of the current page.
    let href = "#" + page.dataset.route;
    let label = page.dataset.title;
    for (const part of page.querySelectorAll("h1,h2,h3,p,li,tr,pre,figcaption")) {
      if (part.matches("h2,h3") && part.id) {
        href = "#" + page.dataset.route + "?id=" + part.id;
        label = part.textContent;
      }
      if (part.classList.contains("chapter-name")) continue;
      const text = part.textContent.replace(/\s+/g, " ").trim();
      if (text) searchIndex.push({text, href, label, page});
    }
    list.hidden = true;
    links[i - 1].after(list);
    byUnit.set(page, {list, link:links[i - 1], headings});
  }

  function searchPages() {
    const query = search.value.trim();
    const key = query.toLowerCase();
    hits.replaceChildren();
    hits.hidden = !query;
    side.classList.toggle("searching", !!query);
    if (!query) return;
    const results = new Map();
    for (const record of searchIndex) {
      const at = record.text.toLowerCase().indexOf(key);
      if (at === -1 || results.has(record.href)) continue;
      const a = create("a", null, "match");
      a.href = record.href;
      a.append(create("b",record.page.dataset.title + (record.label === record.page.dataset.title ? "" : " / " + record.label)));
      const left = Math.max(0, at - 17);
      const end = at + key.length;
      const desc = create("span");
      desc.append((left ? "…" : "") + record.text.slice(left,at),
        create("em",record.text.slice(at,end),"search-keyword"),
        record.text.slice(end,end+35) + (record.text.length > end+35 ? "…" : ""));
      a.append(desc);
      results.set(record.href,a);
    }
    if (results.size) hits.append(...results.values());
    else hits.append(create("p","找不到结果，试试“分块”或“重排序”。"));
  }
  function resetSearch() {
    search.value = "";
    searchPages();
  }
  search.addEventListener("input", searchPages);
  search.addEventListener("keydown", event => {
    if (event.key === "Enter") {
      event.preventDefault();
      hits.querySelector("a")?.click();
    }
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      if (search.value) resetSearch();
      else if (mobile.matches) { changeMenu(false); menu.focus(); }
    } else if (event.key === "/" && !event.ctrlKey && !event.metaKey &&
               !event.target.matches("input,textarea,select,[contenteditable]")) {
      event.preventDefault();
      changeMenu(true);
      side.scrollTop = 0;
      search.focus();
    }
  });

  function activate(page, reveal) {
    if (current === page) return;
    current = page;
    for (const [unit, entry] of byUnit) {
      const on = unit === page;
      entry.list.hidden = !on;
      entry.link.parentElement.classList.toggle("active", on);
      if (on) entry.link.setAttribute("aria-current","page");
      else entry.link.removeAttribute("aria-current");
    }
    if (reveal && byUnit.has(page)) {
      const bounds = byUnit.get(page).link.getBoundingClientRect();
      if (bounds.top < 5 || bounds.bottom > side.clientHeight - 50) {
        side.scrollTop += bounds.top - 90;
      }
    } else if (page === pages[0]) side.scrollTop = 0;
  }
  function setPosition() {
    if (full) {
      const active = units.filter(e => e.getBoundingClientRect().top < 125).pop();
      activate(active || units[0], false);
    }
    const section = byUnit.get(current);
    if (!section) return;
    const visible = section.headings.filter(h => h.getBoundingClientRect().top < 110).pop();
    for (const link of section.list.querySelectorAll("a")) {
      if (visible && link.hash.endsWith("=" + visible.id)) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  }
  let frame;
  window.addEventListener("scroll", () => {
    if (!frame) frame = requestAnimationFrame(() => {frame = 0; setPosition();});
  }, {passive:true});

  const pagination = document.querySelector(".pagination");
  function pager(page, direction, name) {
    const a = create("a", null, direction);
    a.href = "#" + page.dataset.route;
    a.append(create("small",name),create("span",page.dataset.title));
    pagination.append(a);
  }
  const oldSections = {
    "sec-01":0, "sec-02":4, "sec-03":5, "sec-04":10, "sec-05":15,
    "sec-06":16, "sec-07":17, "sec-08":17, reading:0,
    "/chapter1/04":0, "/chapter2/03":4, "/chapter5/02":15, "/chapter6/03":16
  };
  function show() {
    const [route, params] = location.hash.slice(1).split("?");
    const anchor = new URLSearchParams(params).get("id");
    const dest = document.getElementById(anchor || route);
    full = route === "/all";
    const target = dest?.closest("[data-route]") ? dest : null;
    const page = byRoute.get(route) || target?.closest("[data-route]") ||
      units[oldSections[route]] || (full ? units[0] : pages[0]);
    const pos = pages.indexOf(page);
    main.classList.toggle("reading-all", full);
    for (const unit of pages) unit.hidden = full ? unit === pages[0] : unit !== page;
    view.value = full ? "all" : "section";
    if (search.value) resetSearch();
    activate(page,true);
    pagination.replaceChildren();
    if (full || pos === pages.length-1) pager(pages[0],"next","回到首页");
    else pager(pages[pos+1],"next","下一章节");
    if (!full && pos > 0) pager(pages[pos-1],"previous",pos === 1 ? "首页" : "上一章节");
    const words = full ? units.reduce((sum,unit) => sum+counts.get(unit),0) : counts.get(page);
    main.querySelector(".count").textContent = words + " 字  |  " + Math.max(1,Math.ceil(words/400)) + " 分钟";
    document.title = (full ? main.dataset.name : page.dataset.title) + " | RAG 学习手记";
    if (mobile.matches) changeMenu(false);
    if (target && !target.closest("[hidden]")) target.scrollIntoView({block:"start"});
    else window.scrollTo(0,0);
    setPosition();
  }
  view.addEventListener("change", () => {
    location.hash = view.value === "all" ? "/all" + (current?.id ? "?id="+current.id : "") :
      (current?.dataset.route || "/");
  });
  document.addEventListener("click", event => {
    const a = event.target.closest("a[href]");
    if (!a || !a.getAttribute("href").startsWith("#") || event.ctrlKey || event.metaKey) return;
    let hash = a.hash;
    if (full && !a.closest(".hits") && (a.closest(".unit") || a.closest(".sidebar-nav"))) {
      const [route, params] = hash.slice(1).split("?");
      const unit = byRoute.get(route);
      if (unit?.id) hash = "#/all?id=" + (new URLSearchParams(params).get("id") || unit.id);
    }
    event.preventDefault();
    if (location.hash === hash) show();
    else location.hash = hash;
  });
  window.addEventListener("hashchange",show);
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  show();
  window.addEventListener("load", () => { if (location.hash && !search.value) show(); }, {once:true});

  for (const pre of main.querySelectorAll("pre")) {
    const code = pre.querySelector("code");
    if (!code) continue;
    const copy = create("button", "复制", "copy");
    copy.type = "button";
    copy.setAttribute("aria-label","复制代码");
    copy.onclick = async () => {
      try {
        await navigator.clipboard.writeText(code.textContent);
        copy.textContent = "已复制";
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        copy.textContent = document.execCommand("copy") ? "已复制" : "请手动复制";
      }
      setTimeout(() => { copy.textContent = "复制"; },1500);
    };
    pre.dataset.lang = code.className.replace("language-", "");
    pre.append(copy);
  }

  const queryVector = document.querySelector("#query-vector");
  if (queryVector) {
    function updateSimilarity() {
      const axis = Number(queryVector.value);
      const line = document.querySelector("#query-line");
      line.setAttribute("x2", [237, 37][axis]);
      line.setAttribute("y2", [246, 46][axis]);
      const a = [0.8, 0.6][axis], b = [0.6, 0.8][axis];
      document.querySelector("#similarity").textContent =
        "甲为 " + a + "，乙为 " + b + "。" + (a > b ? "甲" : "乙") + "排第一。";
    }
    queryVector.addEventListener("change", updateSimilarity);
    updateSimilarity();
  }

  const wikiImgs = [...document.querySelectorAll(".wiki-figure img")];
  if (wikiImgs.length) {
    const overlay = document.createElement("div");
    overlay.className = "img-lightbox";
    overlay.hidden = true;
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.setAttribute("aria-label", "图片放大预览");
    const fullImg = document.createElement("img");
    const caption = document.createElement("p");
    overlay.append(fullImg, caption);
    document.body.append(overlay);
    const closeZoom = () => { overlay.hidden = true; fullImg.removeAttribute("src"); };
    overlay.addEventListener("click", closeZoom);
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !overlay.hidden) closeZoom(); });
    for (const img of wikiImgs) {
      img.title = "点击放大查看";
      img.addEventListener("click", () => {
        fullImg.src = img.src;
        fullImg.alt = img.alt;
        caption.textContent = img.alt || "";
        overlay.hidden = false;
      });
    }
  }
})();
