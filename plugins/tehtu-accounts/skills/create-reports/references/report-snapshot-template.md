# Snapshot report Artifact HTML template

Use the complete self-contained HTML document below when building a static
snapshot Claude Artifact or saving a local HTML report from Tehtu Accounts.
Map the exact values returned by Tehtu MCP tools into
`<script id="report-data" type="application/json">` (never paste an unmapped
raw API payload directly and never invent rows, totals, or dates), using
script-safe JSON escapes (`<` as `\u003c`, `>` as `\u003e`, `&` as `\u0026`,
U+2028 as `\u2028`, and U+2029 as `\u2029`).

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Tehtu Accounts Report Snapshot</title>
  <style>
    :root {
      --bg: #f8f9fb;
      --surface: #ffffff;
      --border: #e2e8f0;
      --control-border: #64748b;
      --control-border-hover: #475569;
      --focus-ring: #0f766e;
      --text: #0f172a;
      --muted: #475569;
      --accent: #0f766e;
      --accent-soft: #f0fdfa;
      --warn-bg: #fffbeb;
      --warn-border: #fde68a;
      --warn-text: #92400e;
      --neg: #b91c1c;
      --pos: #047857;
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 24px;
      background: var(--bg);
      color: var(--text);
      font-family: var(--sans);
      line-height: 1.5;
    }
    .shell {
      max-width: 980px;
      margin: 0 auto;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
    }
    header {
      padding: 24px 28px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 16px;
      align-items: flex-start;
    }
    .eyebrow {
      font-size: 12px;
      font-weight: 600;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 4px;
    }
    h1 {
      margin: 0 0 6px;
      font-size: 22px;
      font-weight: 700;
    }
    .meta {
      font-size: 13px;
      color: var(--muted);
    }
    .actions {
      display: flex;
      gap: 8px;
      align-items: center;
    }
    button {
      border: 1px solid var(--control-border);
      background: var(--surface);
      color: var(--text);
      padding: 7px 12px;
      border-radius: 8px;
      font-size: 13px;
      cursor: pointer;
    }
    button:hover {
      background: var(--bg);
      border-color: var(--control-border-hover);
    }
    button:focus-visible,
    .search:focus-visible {
      outline: 2px solid var(--focus-ring);
      outline-offset: 2px;
    }
    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      margin: 0;
      padding: 20px 28px;
      border-bottom: 1px solid var(--border);
      background: #fcfcfd;
    }
    .kpi {
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px 14px;
      background: var(--surface);
    }
    .kpi-label {
      font-size: 12px;
      color: var(--muted);
      margin-bottom: 4px;
    }
    .kpi-value {
      margin: 0;
      font-size: 20px;
      font-weight: 700;
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
    }
    .notice {
      margin: 16px 28px 0;
      padding: 10px 14px;
      border-radius: 8px;
      background: var(--warn-bg);
      border: 1px solid var(--warn-border);
      color: var(--warn-text);
      font-size: 13px;
    }
    .toolbar {
      padding: 16px 28px 8px;
      display: flex;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      align-items: center;
    }
    .filter-control {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      max-width: 100%;
    }
    .search-label {
      font-size: 13px;
      font-weight: 600;
      color: var(--text);
      white-space: nowrap;
    }
    .search {
      width: 260px;
      max-width: 100%;
      padding: 7px 10px;
      border: 1px solid var(--control-border);
      background: var(--surface);
      color: var(--text);
      border-radius: 8px;
      font-size: 13px;
    }
    .search:hover {
      border-color: var(--control-border-hover);
    }
    section {
      padding: 12px 28px 20px;
    }
    h2 {
      font-size: 15px;
      margin: 0 0 10px;
      color: var(--text);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }
    .table-scroll-wrap {
      position: relative;
    }
    .table-scroll-wrap.is-scrollable {
      border: 1px solid rgba(15, 118, 110, 0.22);
      border-radius: 8px;
    }
    .table-scroll-wrap::before,
    .table-scroll-wrap::after {
      content: "";
      position: absolute;
      top: 0;
      bottom: 0;
      width: 28px;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.15s ease;
      z-index: 1;
    }
    .table-scroll-wrap::before {
      left: 0;
      border-radius: 7px 0 0 7px;
      background: linear-gradient(to right, var(--surface) 0%, rgba(255, 255, 255, 0.78) 55%, rgba(255, 255, 255, 0) 100%);
    }
    .table-scroll-wrap::after {
      right: 0;
      border-radius: 0 7px 7px 0;
      background: linear-gradient(to left, var(--surface) 0%, rgba(255, 255, 255, 0.78) 55%, rgba(255, 255, 255, 0) 100%);
    }
    .table-scroll-wrap.can-scroll-left::before { opacity: 1; }
    .table-scroll-wrap.can-scroll-right::after { opacity: 1; }
    .table-scroll {
      overflow-x: auto;
      max-width: 100%;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: thin;
      scrollbar-color: #cbd5e1 #f1f5f9;
    }
    .table-scroll-wrap.is-scrollable .table-scroll {
      border-radius: 7px;
    }
    .table-scroll::-webkit-scrollbar { height: 6px; }
    .table-scroll::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 9999px; }
    .table-scroll::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 9999px; }
    .table-scroll::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
    .table-scroll:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
      border-radius: 8px;
    }
    th, td {
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }
    thead th {
      font-size: 12px;
      font-weight: 600;
      color: var(--muted);
      background: var(--bg);
    }
    th.num, td.num {
      text-align: right;
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }
    tr.total th, tr.total td {
      font-weight: 700;
      background: var(--accent-soft);
      border-top: 2px solid var(--border);
    }
    td.neg { color: var(--neg); }
    td.pos { color: var(--pos); }
    footer {
      padding: 14px 28px;
      border-top: 1px solid var(--border);
      font-size: 12px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }
    @media (max-width: 600px) {
      body { padding: 8px; }
      header { padding: 18px 14px 16px; }
      .kpis { padding: 14px; }
      .notice { margin: 12px 14px 0; }
      .toolbar { padding: 14px 14px 8px; }
      .search { width: 100%; }
      section { padding: 12px 14px 18px; }
      footer { padding: 12px 14px; }
    }
    @media print {
      body { background: #fff; padding: 0; }
      .shell { border: none; box-shadow: none; }
      .table-scroll { overflow: visible; }
      .table-scroll-wrap { border: none; }
      .table-scroll-wrap::before,
      .table-scroll-wrap::after { display: none; }
      .actions, .toolbar { display: none; }
      tbody tr[hidden] { display: table-row; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <header>
      <div>
        <div class="eyebrow" id="company-name">Tehtu Accounts</div>
        <h1 id="report-title">Financial Report</h1>
        <div class="meta" id="report-meta"></div>
      </div>
      <div class="actions">
        <button type="button" onclick="window.print()">Print / Save PDF</button>
      </div>
    </header>
    <main>
      <dl class="kpis" id="kpis"></dl>
      <div id="notices"></div>
      <div class="toolbar">
        <div class="filter-control">
          <label for="filter" class="search-label">Filter lines</label>
          <input id="filter" class="search" type="search" placeholder="e.g. 4000 or Sales">
        </div>
        <div class="meta" id="row-count" role="status" aria-live="polite" aria-atomic="true"></div>
      </div>
      <div id="sections"></div>
    </main>
    <footer>
      <span id="snapshot-note">Static snapshot generated from Tehtu Accounts data.</span>
      <span id="currency-note"></span>
    </footer>
  </div>

  <!--
    Map the exact values returned by Tehtu MCP tools into this JSON schema
    (do not paste an unmapped raw API payload directly). Never invent rows,
    totals, or dates. Escape '<' as \u003c, '>' as \u003e, '&' as \u0026,
    U+2028 as \u2028, and U+2029 as \u2029 so untrusted text can never break
    out of the script element.

    Schema:
      company: string
      reportTitle: string
      periodLabel: string
      currency: string
      generatedAt: string (ISO-8601 UTC timestamp)
      notices: string[]
      kpis: Array<{ label: string, value: string }>
      sections: Array<{
        title: string,
        columns: string[],
        numericColumns: number[],
        rows: Array<{ cells: string[], isTotal: boolean }>
      }>
  -->
  <script id="report-data" type="application/json">
    {
      "company": "Example Company OÜ",
      "reportTitle": "Income Statement",
      "periodLabel": "2026-01-01 to 2026-12-31",
      "currency": "EUR",
      "generatedAt": "2026-12-08T00:00:00Z",
      "notices": [],
      "kpis": [
        { "label": "Revenue", "value": "0.00 EUR" }
      ],
      "sections": [
        {
          "title": "Revenue",
          "columns": ["Code", "Account", "Amount"],
          "numericColumns": [2],
          "rows": [
            { "cells": ["4000", "Sales revenue", "0.00"], "isTotal": false },
            { "cells": ["", "Total revenue", "0.00"], "isTotal": true }
          ]
        }
      ]
    }
  </script>

  <script>
    const REPORT_DATA = JSON.parse(document.getElementById("report-data").textContent || "{}");

    function el(tag, className, text) {
      const node = document.createElement(tag);
      if (className) node.className = className;
      if (text !== undefined && text !== null) node.textContent = String(text);
      return node;
    }

    const FILTER_DEBOUNCE_MS = 150;
    const filterableRows = [];
    let rowCountEl = null;
    let filterTimer = null;
    let lastAppliedQuery = null;

    let scrollObservers = [];
    let resizeCleanups = [];

    function clearScrollCues() {
      scrollObservers.forEach(function (ro) { ro.disconnect(); });
      scrollObservers = [];
      resizeCleanups.forEach(function (fn) { fn(); });
      resizeCleanups = [];
    }

    function attachScrollCue(wrap, scroll) {
      function update() {
        const maxScroll = scroll.scrollWidth - scroll.clientWidth;
        const isScrollable = maxScroll > 1;
        wrap.classList.toggle("is-scrollable", isScrollable);
        wrap.classList.toggle("can-scroll-left", isScrollable && scroll.scrollLeft > 1);
        wrap.classList.toggle("can-scroll-right", isScrollable && scroll.scrollLeft < maxScroll - 1);
      }
      scroll.addEventListener("scroll", update, { passive: true });
      if (typeof ResizeObserver === "function") {
        const ro = new ResizeObserver(update);
        ro.observe(scroll);
        if (scroll.firstElementChild) ro.observe(scroll.firstElementChild);
        scrollObservers.push(ro);
      } else {
        window.addEventListener("resize", update, { passive: true });
        resizeCleanups.push(function () { window.removeEventListener("resize", update); });
      }
      requestAnimationFrame(update);
    }

    function mountReport() {
      document.getElementById("company-name").textContent = REPORT_DATA.company;
      document.getElementById("report-title").textContent = REPORT_DATA.reportTitle;
      document.getElementById("report-meta").textContent =
        "Period: " + REPORT_DATA.periodLabel + " | Snapshot: " + REPORT_DATA.generatedAt;
      document.getElementById("currency-note").textContent = "Currency: " + REPORT_DATA.currency;

      const kpisEl = document.getElementById("kpis");
      kpisEl.replaceChildren();
      (REPORT_DATA.kpis || []).forEach(function (item) {
        const card = el("div", "kpi");
        card.appendChild(el("dt", "kpi-label", item.label));
        card.appendChild(el("dd", "kpi-value", item.value));
        kpisEl.appendChild(card);
      });
      kpisEl.style.display = (REPORT_DATA.kpis || []).length ? "grid" : "none";

      const noticesEl = document.getElementById("notices");
      noticesEl.replaceChildren();
      (REPORT_DATA.notices || []).forEach(function (msg) {
        const notice = el("div", "notice", msg);
        notice.setAttribute("role", "note");
        noticesEl.appendChild(notice);
      });

      if (filterTimer !== null) {
        clearTimeout(filterTimer);
        filterTimer = null;
      }
      lastAppliedQuery = null;
      clearScrollCues();
      const sectionsEl = document.getElementById("sections");
      sectionsEl.replaceChildren();
      filterableRows.length = 0;

      function findTotalLabelIdx(cells, numeric) {
        let lastNonEmpty = -1;
        let firstNonNum = -1;
        cells.forEach(function (cell, idx) {
          if (!numeric.has(idx)) {
            if (firstNonNum === -1) firstNonNum = idx;
            if (String(cell === undefined || cell === null ? "" : cell).trim() !== "") {
              lastNonEmpty = idx;
            }
          }
        });
        if (lastNonEmpty !== -1) return lastNonEmpty;
        return firstNonNum !== -1 ? firstNonNum : 0;
      }

      (REPORT_DATA.sections || []).forEach(function (sec, secIdx) {
        const numeric = new Set(sec.numericColumns || []);
        const sectionNode = el("section");
        let labelId = "report-title";
        if (sec.title) {
          labelId = "section-heading-" + secIdx;
          const h2 = el("h2", "", sec.title);
          h2.id = labelId;
          sectionNode.appendChild(h2);
        }
        sectionNode.setAttribute("aria-labelledby", labelId);

        const table = el("table");
        table.setAttribute("aria-labelledby", labelId);
        const thead = el("thead");
        const headRow = el("tr");
        (sec.columns || []).forEach(function (col, idx) {
          const th = el("th", numeric.has(idx) ? "num" : "", col);
          th.setAttribute("scope", "col");
          headRow.appendChild(th);
        });
        thead.appendChild(headRow);
        table.appendChild(thead);

        const tbody = el("tbody");
        (sec.rows || []).forEach(function (row) {
          const tr = el("tr", row.isTotal ? "total" : "");
          const cells = row.cells || [];
          const labelIdx = row.isTotal ? findTotalLabelIdx(cells, numeric) : -1;
          cells.forEach(function (cell, idx) {
            const cls = numeric.has(idx) ? "num" : "";
            if (row.isTotal && idx === labelIdx) {
              const th = el("th", cls, cell);
              th.setAttribute("scope", "row");
              tr.appendChild(th);
            } else {
              tr.appendChild(el("td", cls, cell));
            }
          });
          tbody.appendChild(tr);

          if (!row.isTotal) {
            filterableRows.push({
              tr: tr,
              searchCells: cells.map(function (cell) {
                return String(cell).toLowerCase();
              }),
              hidden: false
            });
          }
        });
        table.appendChild(tbody);
        const scrollWrap = el("div", "table-scroll-wrap");
        const scroll = el("div", "table-scroll");
        scroll.setAttribute("role", "region");
        scroll.setAttribute("tabindex", "0");
        scroll.setAttribute("aria-labelledby", labelId);
        scroll.appendChild(table);
        scrollWrap.appendChild(scroll);
        sectionNode.appendChild(scrollWrap);
        sectionsEl.appendChild(sectionNode);
        attachScrollCue(scrollWrap, scroll);
      });

      rowCountEl = document.getElementById("row-count");
      applyFilter("", true);
    }

    function applyFilter(query, immediate) {
      const q = (query || "").trim().toLowerCase();
      if (!immediate && q === lastAppliedQuery) return;
      let visibleRows = 0;

      for (let i = 0; i < filterableRows.length; i += 1) {
        const entry = filterableRows[i];
        const matched = !q || entry.searchCells.some(function (cell) {
          return cell.includes(q);
        });
        const shouldHide = !matched;
        if (entry.hidden !== shouldHide) {
          entry.tr.hidden = shouldHide;
          entry.hidden = shouldHide;
        }
        if (matched) visibleRows += 1;
      }

      lastAppliedQuery = q;
      rowCountEl.textContent = visibleRows + (visibleRows === 1 ? " line shown" : " lines shown");
    }

    document.getElementById("filter").addEventListener("input", function (e) {
      const value = e.target.value;
      if (filterTimer !== null) clearTimeout(filterTimer);
      filterTimer = setTimeout(function () {
        filterTimer = null;
        applyFilter(value, false);
      }, FILTER_DEBOUNCE_MS);
    });
    mountReport();
  </script>
</body>
</html>
```
