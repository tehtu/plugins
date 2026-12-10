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
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      padding: 7px 12px;
      border-radius: 8px;
      font-size: 13px;
      cursor: pointer;
    }
    button:hover { background: var(--bg); }
    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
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
    .search {
      width: 260px;
      max-width: 100%;
      padding: 7px 10px;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 13px;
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
    th, td {
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }
    th {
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
    tr.total td {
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
    @media print {
      body { background: #fff; padding: 0; }
      .shell { border: none; box-shadow: none; }
      .actions, .toolbar { display: none; }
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
    <div class="kpis" id="kpis"></div>
    <div id="notices"></div>
    <div class="toolbar">
      <input id="filter" class="search" type="search" placeholder="Filter account or line..." aria-label="Filter report lines">
      <div class="meta" id="row-count"></div>
    </div>
    <div id="sections"></div>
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

    function render(query) {
      const q = (query || "").trim().toLowerCase();
      document.getElementById("company-name").textContent = REPORT_DATA.company;
      document.getElementById("report-title").textContent = REPORT_DATA.reportTitle;
      document.getElementById("report-meta").textContent =
        "Period: " + REPORT_DATA.periodLabel + " | Snapshot: " + REPORT_DATA.generatedAt;
      document.getElementById("currency-note").textContent = "Currency: " + REPORT_DATA.currency;

      const kpisEl = document.getElementById("kpis");
      kpisEl.replaceChildren();
      (REPORT_DATA.kpis || []).forEach(function (item) {
        const card = el("div", "kpi");
        card.appendChild(el("div", "kpi-label", item.label));
        card.appendChild(el("div", "kpi-value", item.value));
        kpisEl.appendChild(card);
      });
      kpisEl.style.display = (REPORT_DATA.kpis || []).length ? "grid" : "none";

      const noticesEl = document.getElementById("notices");
      noticesEl.replaceChildren();
      (REPORT_DATA.notices || []).forEach(function (msg) {
        noticesEl.appendChild(el("div", "notice", msg));
      });

      const sectionsEl = document.getElementById("sections");
      sectionsEl.replaceChildren();
      let visibleRows = 0;

      (REPORT_DATA.sections || []).forEach(function (sec) {
        const numeric = new Set(sec.numericColumns || []);
        const matched = (sec.rows || []).filter(function (row) {
          if (!q || row.isTotal) return true;
          return (row.cells || []).some(function (cell) {
            return String(cell).toLowerCase().includes(q);
          });
        });

        const sectionNode = el("section");
        if (sec.title) sectionNode.appendChild(el("h2", "", sec.title));

        const table = el("table");
        const thead = el("thead");
        const headRow = el("tr");
        (sec.columns || []).forEach(function (col, idx) {
          headRow.appendChild(el("th", numeric.has(idx) ? "num" : "", col));
        });
        thead.appendChild(headRow);
        table.appendChild(thead);

        const tbody = el("tbody");
        matched.forEach(function (row) {
          if (!row.isTotal) visibleRows += 1;
          const tr = el("tr", row.isTotal ? "total" : "");
          (row.cells || []).forEach(function (cell, idx) {
            const cls = numeric.has(idx) ? "num" : "";
            tr.appendChild(el("td", cls, cell));
          });
          tbody.appendChild(tr);
        });
        table.appendChild(tbody);
        sectionNode.appendChild(table);
        sectionsEl.appendChild(sectionNode);
      });

      document.getElementById("row-count").textContent =
        visibleRows + (visibleRows === 1 ? " line shown" : " lines shown");
    }

    document.getElementById("filter").addEventListener("input", function (e) {
      render(e.target.value);
    });
    render("");
  </script>
</body>
</html>
```
