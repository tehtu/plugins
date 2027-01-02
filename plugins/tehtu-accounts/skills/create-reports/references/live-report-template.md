# Live report Artifact HTML template

Use the complete self-contained HTML document below when building a live Claude
Artifact for Tehtu Accounts. Replace only the JSON inside
`<script id="live-report-config" type="application/json">` following
`references/live-artifact.md` (never embed rows, totals, balances, or a
prepopulated company name), using script-safe JSON escapes (`<` as `\u003c`,
`>` as `\u003e`, `&` as `\u0026`, U+2028 as `\u2028`, and U+2029 as `\u2029`).

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Tehtu Accounts Live Report</title>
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
      --err-bg: #fef2f2;
      --err-border: #fecaca;
      --err-text: #991b1b;
      --warn-bg: #fffbeb;
      --warn-border: #fde68a;
      --warn-text: #92400e;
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
    h1 { margin: 0 0 6px; font-size: 22px; font-weight: 700; }
    .meta { font-size: 13px; color: var(--muted); }
    .actions { display: flex; gap: 8px; align-items: center; }
    button {
      border: 1px solid var(--accent);
      background: var(--surface);
      color: var(--accent);
      padding: 7px 14px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
    }
    button.secondary { border-color: var(--control-border); color: var(--text); font-weight: 500; }
    button:disabled { opacity: 0.5; cursor: default; }
    button:hover:not(:disabled) { background: var(--accent-soft); }
    button.secondary:hover:not(:disabled) { background: var(--bg); border-color: var(--control-border-hover); }
    button:focus-visible,
    .search:focus-visible {
      outline: 2px solid var(--focus-ring);
      outline-offset: 2px;
    }
    .state {
      margin: 16px 28px;
      padding: 14px 16px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg);
      font-size: 13px;
    }
    .state.error { background: var(--err-bg); border-color: var(--err-border); color: var(--err-text); }
    .state.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn-text); }
    .state-code { font-family: var(--mono); font-size: 12px; margin-top: 6px; opacity: 0.85; }
    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 10px;
      margin: 12px 0 16px;
    }
    .kpi {
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      background: #fcfcfd;
    }
    .kpi-label { font-size: 12px; color: var(--muted); }
    .kpi-value { margin: 0; font-size: 18px; font-weight: 700; font-family: var(--mono); font-variant-numeric: tabular-nums; }
    section.report-block { padding: 18px 28px 22px; border-bottom: 1px solid var(--border); }
    h2 { font-size: 16px; margin: 0 0 4px; }
    h3 { font-size: 13px; color: var(--muted); margin: 14px 0 6px; text-transform: uppercase; letter-spacing: 0.03em; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; margin-bottom: 12px; }
    .table-scroll-wrap { position: relative; margin-bottom: 12px; }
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
    .table-scroll-wrap.is-scrollable .table-scroll { border-radius: 7px; }
    .table-scroll::-webkit-scrollbar { height: 6px; }
    .table-scroll::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 9999px; }
    .table-scroll::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 9999px; }
    .table-scroll::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
    .table-scroll:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
      border-radius: 8px;
    }
    .table-scroll table { margin-bottom: 0; }
    .table-pager {
      position: relative;
      z-index: 2;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 8px 10px;
      border-top: 1px solid var(--border);
      background: var(--bg);
      font-size: 12px;
      color: var(--muted);
    }
    .table-scroll-wrap.is-scrollable .table-pager { border-radius: 0 0 7px 7px; }
    .table-pager-actions { display: flex; gap: 8px; align-items: center; }
    .table-pager button { padding: 5px 10px; font-size: 12px; }
    th, td { padding: 7px 10px; border-bottom: 1px solid var(--border); text-align: left; }
    thead th { font-size: 12px; font-weight: 600; color: var(--muted); background: var(--bg); }
    th.num, td.num { text-align: right; font-family: var(--mono); font-variant-numeric: tabular-nums; white-space: nowrap; }
    tr.total th, tr.total td { font-weight: 700; background: var(--accent-soft); border-top: 2px solid var(--border); }
    footer {
      padding: 14px 28px;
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
      .state { margin: 12px 14px; }
      section.report-block { padding: 16px 14px 18px; }
      footer { padding: 12px 14px; }
    }
    .sr-only {
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      white-space: nowrap;
      border: 0;
    }
    @media print {
      body { background: #fff; padding: 0; }
      .shell { border: none; box-shadow: none; }
      .table-scroll { overflow: visible; }
      .table-scroll-wrap { border: none; }
      .table-scroll-wrap::before,
      .table-scroll-wrap::after { display: none; }
      .actions,
      .table-pager { display: none; }
    }
  </style>
</head>
<body>
  <div id="live-status" class="sr-only" role="status" aria-live="polite" aria-atomic="true"></div>
  <div class="shell" id="app">
    <main>
      <div class="state">Loading live Tehtu Accounts report...</div>
    </main>
  </div>

  <!--
    Live Artifact configuration only. Set "server" to the exact Tehtu Accounts
    connector display name shown by the Artifact tool (typically "Tehtu Accounts").
    Never embed rows, totals, balances, or company names meant to stay hidden
    before access verification: the company name is displayed only after
    list_companies confirms access to tenant_id. Escape '<' as \u003c, '>' as
    \u003e, '&' as \u0026, U+2028 as \u2028, and U+2029 as \u2029.
  -->
  <script id="live-report-config" type="application/json">
    {
      "server": "Tehtu Accounts",
      "tenant_id": "00000000-0000-4000-8000-000000000000",
      "title": "Financial Health Report",
      "currency": "EUR",
      "sections": [
        {
          "heading": "Income Statement (Last month)",
          "report_type": "income_statement",
          "period_label": "Last month",
          "period_preset": "last_month"
        },
        {
          "heading": "Balance Sheet (As of today)",
          "report_type": "balance_sheet",
          "period_label": "As of today",
          "period_preset": "today"
        }
      ],
      "notes": []
    }
  </script>

  <script>
    (function () {
      const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
      const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
      const PERIOD_REPORTS = new Set(["income_statement", "cash_flow"]);
      const ASOF_REPORTS = new Set(["trial_balance", "balance_sheet"]);
      const FORBIDDEN_KEYS = ["rows", "totals", "kpis", "accounts", "assets", "revenue", "expenses"];
      const TABLE_PAGE_SIZE = 200;
      const pendingTableFlushes = new Set();

      function flushAllPendingTables() {
        Array.from(pendingTableFlushes).forEach((flush) => flush());
      }
      window.addEventListener("beforeprint", flushAllPendingTables);

      function el(tag, className, text) {
        const node = document.createElement(tag);
        if (className) node.className = className;
        if (text !== undefined && text !== null) node.textContent = String(text);
        return node;
      }

      function stateBox(kind, title, message, code, opts) {
        const box = el("div", "state" + (kind ? " " + kind : ""));
        const role = opts && Object.prototype.hasOwnProperty.call(opts, "role")
          ? opts.role
          : (kind === "error" ? "alert" : (kind === "warn" ? "note" : null));
        if (role) box.setAttribute("role", role);
        box.appendChild(el("strong", "", title));
        if (message) box.appendChild(el("div", "", message));
        if (code) box.appendChild(el("div", "state-code", "Code: " + code));
        return box;
      }

      function announceStatus(message) {
        document.getElementById("live-status").textContent = message;
      }

      function renderFatal(title, message, code) {
        const main = el("main");
        main.appendChild(stateBox("error", title, message, code));
        replaceContent(document.getElementById("app"), main);
      }

      // Parse JSON while preserving exact decimal digits of numeric values as strings
      // so large ledger amounts (e.g. 100000000000000000.01) never lose precision.
      function parseExactJson(text) {
        let out = "";
        let last = 0;
        let i = 0;
        const n = text.length;
        while (i < n) {
          const code = text.charCodeAt(i);
          if (code === 34) { // '"'
            let j = i + 1;
            while (j < n) {
              const c = text.charCodeAt(j);
              if (c === 92) { j += 2; continue; } // '\\'
              if (c === 34) { j += 1; break; } // '"'
              j += 1;
            }
            i = j;
            continue;
          }
          if (code === 45 || (code >= 48 && code <= 57)) { // '-' or '0'..'9'
            let j = i;
            if (code === 45) j += 1;
            while (j < n) {
              const c = text.charCodeAt(j);
              if (c < 48 || c > 57) break;
              j += 1;
            }
            if (j < n && text.charCodeAt(j) === 46) { // '.'
              j += 1;
              while (j < n) {
                const c = text.charCodeAt(j);
                if (c < 48 || c > 57) break;
                j += 1;
              }
            }
            if (j < n) {
              const e = text.charCodeAt(j);
              if (e === 101 || e === 69) { // 'e' or 'E'
                j += 1;
                if (j < n) {
                  const sign = text.charCodeAt(j);
                  if (sign === 43 || sign === 45) j += 1; // '+' or '-'
                }
                while (j < n) {
                  const c = text.charCodeAt(j);
                  if (c < 48 || c > 57) break;
                  j += 1;
                }
              }
            }
            out += text.slice(last, i) + '"' + text.slice(i, j) + '"';
            last = j;
            i = j;
            continue;
          }
          i += 1;
        }
        if (last === 0) return JSON.parse(text);
        out += text.slice(last);
        return JSON.parse(out);
      }

      function isoDateUTC(d) {
        return d.toISOString().slice(0, 10);
      }

      function resolveDates(section) {
        const now = new Date();
        const y = now.getUTCFullYear();
        const m = now.getUTCMonth();
        const preset = section.period_preset;
        if (ASOF_REPORTS.has(section.report_type)) {
          if (preset === "today") return { as_of_date: isoDateUTC(now) };
          if (preset === "last_month_end") return { as_of_date: isoDateUTC(new Date(Date.UTC(y, m, 0))) };
          if (DATE_RE.test(section.as_of_date || "")) return { as_of_date: section.as_of_date };
          throw new Error("Missing valid as_of_date or period_preset for " + section.report_type);
        }
        if (PERIOD_REPORTS.has(section.report_type)) {
          if (preset === "this_month") return { start_date: isoDateUTC(new Date(Date.UTC(y, m, 1))), end_date: isoDateUTC(now) };
          if (preset === "last_month") return { start_date: isoDateUTC(new Date(Date.UTC(y, m - 1, 1))), end_date: isoDateUTC(new Date(Date.UTC(y, m, 0))) };
          if (preset === "this_quarter") {
            const qStart = Math.floor(m / 3) * 3;
            return { start_date: isoDateUTC(new Date(Date.UTC(y, qStart, 1))), end_date: isoDateUTC(now) };
          }
          if (preset === "year_to_date") return { start_date: isoDateUTC(new Date(Date.UTC(y, 0, 1))), end_date: isoDateUTC(now) };
          if (DATE_RE.test(section.start_date || "") && DATE_RE.test(section.end_date || "")) {
            return { start_date: section.start_date, end_date: section.end_date };
          }
          throw new Error("Missing valid start_date/end_date or period_preset for " + section.report_type);
        }
        throw new Error("Unsupported report_type: " + section.report_type);
      }

      function validateConfig(cfg) {
        if (!cfg || typeof cfg !== "object" || Array.isArray(cfg)) return "Configuration must be a JSON object.";
        for (const bad of FORBIDDEN_KEYS) {
          if (bad in cfg) return "Live config must not embed precomputed field: " + bad;
        }
        if (typeof cfg.server !== "string" || !cfg.server.trim()) return "Missing MCP connector display name.";
        if (typeof cfg.tenant_id !== "string" || !UUID_RE.test(cfg.tenant_id)) return "Missing valid tenant_id UUID.";
        if (!Array.isArray(cfg.sections) || cfg.sections.length === 0) return "At least one report section is required.";
        for (const s of cfg.sections) {
          if (!s || typeof s !== "object") return "Invalid report section.";
          for (const bad of FORBIDDEN_KEYS) {
            if (bad in s) return "Section must not embed precomputed field: " + bad;
          }
          try { resolveDates(s); } catch (e) { return e.message; }
        }
        return null;
      }

      function extractPayload(result) {
        if (!result || typeof result !== "object") return null;
        if (Array.isArray(result.content)) {
          for (const item of result.content) {
            if (item && item.type === "text" && typeof item.text === "string") {
              try { return parseExactJson(item.text); } catch { return null; }
            }
          }
        }
        if (result.payload !== undefined) return result.payload;
        return null;
      }

      function describeError(err) {
        const code = err && typeof err.code === "string" && err.code ? err.code : "unknown";
        switch (code) {
          case "mcp_unavailable":
          case "not_granted":
          case "capability_disabled":
          case "capability_removed":
            return { code, title: "Live connector calls are not enabled", msg: "Connect Tehtu Accounts under Settings > Connectors and turn on artifact connectors in Settings > Capabilities." };
          case "server_not_connected":
          case "needs_reauth":
            return { code, title: "Tehtu Accounts is not connected", msg: "Connect or reconnect Tehtu Accounts under Settings > Connectors, then click Refresh." };
          case "tenant_mismatch":
            return { code, title: "Company access unavailable", msg: "The active Tehtu connection does not include the company pinned in this report." };
          default:
            return { code, title: "Could not load Tehtu report", msg: (err && err.message) ? String(err.message) : "Unexpected error." };
        }
      }

      const scrollCleanups = new WeakMap();
      function attachScrollCue(wrap, scroll, onCleanup) {
        const update = () => {
          const maxScroll = scroll.scrollWidth - scroll.clientWidth;
          const isScrollable = maxScroll > 1;
          wrap.classList.toggle("is-scrollable", isScrollable);
          wrap.classList.toggle("can-scroll-left", isScrollable && scroll.scrollLeft > 1);
          wrap.classList.toggle("can-scroll-right", isScrollable && scroll.scrollLeft < maxScroll - 1);
        };
        scroll.addEventListener("scroll", update, { passive: true });
        let ro = null;
        if (typeof ResizeObserver === "function") {
          ro = new ResizeObserver(update);
          ro.observe(scroll);
          if (scroll.firstElementChild) ro.observe(scroll.firstElementChild);
        } else {
          window.addEventListener("resize", update, { passive: true });
        }
        const frame = requestAnimationFrame(update);
        scrollCleanups.set(scroll, () => {
          if (ro) ro.disconnect();
          else window.removeEventListener("resize", update);
          scroll.removeEventListener("scroll", update);
          cancelAnimationFrame(frame);
          if (typeof onCleanup === "function") onCleanup();
        });
      }

      function replaceContent(target, ...nodes) {
        target.querySelectorAll(".table-scroll").forEach((scroll) => {
          const cleanup = scrollCleanups.get(scroll);
          if (cleanup) cleanup();
          scrollCleanups.delete(scroll);
        });
        target.replaceChildren(...nodes);
      }

      function findTotalLabelIdx(cells, numeric) {
        let lastNonEmpty = -1;
        let firstNonNum = -1;
        cells.forEach((cell, idx) => {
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

      function createRowElement(row, numeric) {
        const tr = el("tr", row.isTotal ? "total" : "");
        const labelIdx = row.isTotal ? findTotalLabelIdx(row.cells, numeric) : -1;
        row.cells.forEach((cell, i) => {
          const cls = numeric.has(i) ? "num" : "";
          if (row.isTotal && i === labelIdx) {
            const th = el("th", cls, cell);
            th.setAttribute("scope", "row");
            tr.appendChild(th);
          } else {
            tr.appendChild(el("td", cls, cell));
          }
        });
        return tr;
      }

      function buildTable(columns, numericIdx, rows, labelledBy) {
        const numeric = new Set(numericIdx);
        const table = el("table");
        if (labelledBy) table.setAttribute("aria-labelledby", labelledBy);
        const thead = el("thead");
        const hr = el("tr");
        columns.forEach((c, i) => {
          const th = el("th", numeric.has(i) ? "num" : "", c);
          th.setAttribute("scope", "col");
          hr.appendChild(th);
        });
        thead.appendChild(hr);
        table.appendChild(thead);

        const hasTrailingTotal = rows.length > 0 && !!rows[rows.length - 1].isTotal;
        const detailRows = hasTrailingTotal ? rows.slice(0, -1) : rows;
        const trailingTotalRow = hasTrailingTotal ? rows[rows.length - 1] : null;

        const tbody = el("tbody");
        const initialCount = Math.min(detailRows.length, TABLE_PAGE_SIZE);
        const initialFrag = document.createDocumentFragment();
        for (let i = 0; i < initialCount; i += 1) {
          initialFrag.appendChild(createRowElement(detailRows[i], numeric));
        }
        tbody.appendChild(initialFrag);
        const trailingTotalEl = trailingTotalRow ? createRowElement(trailingTotalRow, numeric) : null;
        if (trailingTotalEl) tbody.appendChild(trailingTotalEl);
        table.appendChild(tbody);

        const scrollWrap = el("div", "table-scroll-wrap");
        const scroll = el("div", "table-scroll");
        scroll.setAttribute("role", "region");
        scroll.setAttribute("tabindex", "0");
        if (labelledBy) scroll.setAttribute("aria-labelledby", labelledBy);
        else scroll.setAttribute("aria-label", "Report table");
        scroll.appendChild(table);
        scrollWrap.appendChild(scroll);

        let cleanupFlush = null;
        if (detailRows.length > TABLE_PAGE_SIZE) {
          let rendered = initialCount;
          const pager = el("div", "table-pager");
          const status = el("span", "table-pager-status");
          status.setAttribute("role", "status");
          status.setAttribute("aria-live", "polite");
          const actions = el("div", "table-pager-actions");
          const nextBtn = el("button", "secondary", "Show next " + TABLE_PAGE_SIZE);
          nextBtn.type = "button";
          const allBtn = el("button", "secondary", "Show all");
          allBtn.type = "button";
          actions.appendChild(nextBtn);
          actions.appendChild(allBtn);
          pager.appendChild(status);
          pager.appendChild(actions);

          const updateStatus = () => {
            status.textContent = "Showing " + rendered + " of " + detailRows.length + " rows";
          };

          const appendBatch = (endIdx) => {
            const target = Math.min(endIdx, detailRows.length);
            if (target <= rendered) return;
            const frag = document.createDocumentFragment();
            for (let i = rendered; i < target; i += 1) {
              frag.appendChild(createRowElement(detailRows[i], numeric));
            }
            if (trailingTotalEl) tbody.insertBefore(frag, trailingTotalEl);
            else tbody.appendChild(frag);
            rendered = target;
            if (rendered >= detailRows.length) {
              pendingTableFlushes.delete(flushAll);
              const pagerHadFocus = pager.contains(document.activeElement);
              pager.remove();
              if (pagerHadFocus) scroll.focus();
            } else {
              updateStatus();
            }
          };

          const flushAll = () => appendBatch(detailRows.length);
          pendingTableFlushes.add(flushAll);
          cleanupFlush = () => pendingTableFlushes.delete(flushAll);

          nextBtn.addEventListener("click", () => appendBatch(rendered + TABLE_PAGE_SIZE));
          allBtn.addEventListener("click", flushAll);
          updateStatus();
          scrollWrap.appendChild(pager);
        }

        attachScrollCue(scrollWrap, scroll, cleanupFlush);
        return scrollWrap;
      }

      function renderKpis(items) {
        const grid = el("dl", "kpis");
        items.forEach((item) => {
          const card = el("div", "kpi");
          card.appendChild(el("dt", "kpi-label", item.label));
          card.appendChild(el("dd", "kpi-value", item.value));
          grid.appendChild(card);
        });
        return grid;
      }

      function fmtAmt(v, currency) {
        return String(v === undefined || v === null ? "0.00" : v) + " " + currency;
      }

      function renderReportPayload(section, data, currency, resolved, sectionIdx, headingId) {
        const wrap = el("div");
        const basis = resolved.as_of_date ? ("As of " + resolved.as_of_date) : (resolved.start_date + " to " + resolved.end_date);
        wrap.appendChild(el("div", "meta", (section.period_label ? section.period_label + " (" + basis + ")" : basis)));

        if (section.report_type === "income_statement") {
          wrap.appendChild(renderKpis([
            { label: "Total Revenue", value: fmtAmt(data.total_revenue, currency) },
            { label: "Total Expenses", value: fmtAmt(data.total_expenses, currency) },
            { label: "Net Income", value: fmtAmt(data.net_income, currency) }
          ]));
          const rev = (data.revenue || []).map((a) => ({ cells: [a.account_code, a.account_name, a.net_balance], isTotal: false }));
          rev.push({ cells: ["", "Total Revenue", data.total_revenue], isTotal: true });
          const revHeading = el("h3", "", "Revenue");
          revHeading.id = "section-" + sectionIdx + "-heading-0";
          wrap.appendChild(revHeading);
          wrap.appendChild(buildTable(["Code", "Account", "Amount (" + currency + ")"], [2], rev, revHeading.id));
          const exp = (data.expenses || []).map((a) => ({ cells: [a.account_code, a.account_name, a.net_balance], isTotal: false }));
          exp.push({ cells: ["", "Total Expenses", data.total_expenses], isTotal: true });
          const expHeading = el("h3", "", "Expenses");
          expHeading.id = "section-" + sectionIdx + "-heading-1";
          wrap.appendChild(expHeading);
          wrap.appendChild(buildTable(["Code", "Account", "Amount (" + currency + ")"], [2], exp, expHeading.id));
          return wrap;
        }

        if (section.report_type === "balance_sheet") {
          wrap.appendChild(renderKpis([
            { label: "Total Assets", value: fmtAmt(data.total_assets, currency) },
            { label: "Total Liabilities", value: fmtAmt(data.total_liabilities, currency) },
            { label: "Total Equity", value: fmtAmt(data.total_equity, currency) },
            { label: "Retained Earnings", value: fmtAmt(data.retained_earnings, currency) }
          ]));
          [["Assets", data.assets, data.total_assets], ["Liabilities", data.liabilities, data.total_liabilities], ["Equity", data.equity, data.total_equity]].forEach(([label, list, total], subIdx) => {
            const rows = (list || []).map((a) => ({ cells: [a.account_code, a.account_name, a.net_balance], isTotal: false }));
            rows.push({ cells: ["", "Total " + label, total], isTotal: true });
            const subHeading = el("h3", "", label);
            subHeading.id = "section-" + sectionIdx + "-heading-" + subIdx;
            wrap.appendChild(subHeading);
            wrap.appendChild(buildTable(["Code", "Account", "Balance (" + currency + ")"], [2], rows, subHeading.id));
          });
          return wrap;
        }

        if (section.report_type === "trial_balance") {
          wrap.appendChild(renderKpis([
            { label: "Total Debits", value: fmtAmt(data.total_debits, currency) },
            { label: "Total Credits", value: fmtAmt(data.total_credits, currency) },
            { label: "Balanced", value: data.is_balanced ? "Yes" : "No" }
          ]));
          const rows = (data.accounts || []).map((a) => ({ cells: [a.account_code, a.account_name, a.debit_balance, a.credit_balance, a.net_balance], isTotal: false }));
          rows.push({ cells: ["", "Totals", data.total_debits, data.total_credits, ""], isTotal: true });
          wrap.appendChild(buildTable(["Code", "Account", "Debit", "Credit", "Net"], [2, 3, 4], rows, headingId));
          return wrap;
        }

        if (section.report_type === "cash_flow") {
          wrap.appendChild(renderKpis([
            { label: "Operating", value: fmtAmt(data.total_operating, currency) },
            { label: "Investing", value: fmtAmt(data.total_investing, currency) },
            { label: "Financing", value: fmtAmt(data.total_financing, currency) },
            { label: "Closing Cash", value: fmtAmt(data.closing_cash, currency) }
          ]));
          [["Operating Activities", data.operating_activities, data.total_operating], ["Investing Activities", data.investing_activities, data.total_investing], ["Financing Activities", data.financing_activities, data.total_financing]].forEach(([label, list, total], subIdx) => {
            const rows = (list || []).map((item) => ({ cells: [item.code, item.description, item.amount], isTotal: !!item.is_subtotal }));
            rows.push({ cells: ["", "Total " + label, total], isTotal: true });
            const subHeading = el("h3", "", label);
            subHeading.id = "section-" + sectionIdx + "-heading-" + subIdx;
            wrap.appendChild(subHeading);
            wrap.appendChild(buildTable(["Code", "Line", "Amount (" + currency + ")"], [2], rows, subHeading.id));
          });
          return wrap;
        }

        wrap.appendChild(stateBox("error", "Unsupported report payload", "Cannot render report_type " + section.report_type, "unexpected_result"));
        return wrap;
      }

      async function boot() {
        const app = document.getElementById("app");
        let cfg;
        try {
          cfg = JSON.parse(document.getElementById("live-report-config").textContent || "");
        } catch (err) {
          renderFatal("Invalid live report configuration", String(err.message || err), "config_unreadable");
          return;
        }
        const cfgErr = validateConfig(cfg);
        if (cfgErr) {
          renderFatal("Invalid live report configuration", cfgErr, "config_invalid");
          return;
        }

        const currency = cfg.currency || "EUR";
        // Never render any company name before list_companies confirms access to tenant_id.
        const companyEl = el("div", "eyebrow", "Tehtu Accounts");
        const fetchedEl = el("div", "meta", "Connecting to Tehtu Accounts...");
        const refreshBtn = el("button", "", "Refresh");
        refreshBtn.type = "button";
        refreshBtn.disabled = true;
        const printBtn = el("button", "secondary", "Print / Save PDF");
        printBtn.type = "button";
        printBtn.addEventListener("click", () => {
          flushAllPendingTables();
          window.print();
        });

        const header = el("header");
        const left = el("div");
        left.appendChild(companyEl);
        left.appendChild(el("h1", "", cfg.title || "Live Financial Report"));
        left.appendChild(fetchedEl);
        const actions = el("div", "actions");
        actions.appendChild(refreshBtn);
        actions.appendChild(printBtn);
        header.appendChild(left);
        header.appendChild(actions);

        const sectionNodes = cfg.sections.map((sc, idx) => {
          const block = el("section", "report-block");
          block.setAttribute("aria-busy", "true");
          const headingId = "section-heading-" + idx;
          const h2 = el("h2", "", sc.heading || sc.report_type);
          h2.id = headingId;
          block.appendChild(h2);
          block.setAttribute("aria-labelledby", headingId);
          const body = el("div");
          body.appendChild(stateBox("", "Loading from Tehtu Accounts...", sc.period_label || ""));
          block.appendChild(body);
          return { sc, idx, headingId, block, body, key: null, unsub: null, gen: 0, loading: true, failed: false };
        });

        const announceCompletion = () => {
          if (sectionNodes.some((s) => s.loading)) return;
          const failures = sectionNodes.filter((s) => s.failed).length;
          announceStatus(failures === sectionNodes.length ? "Report update failed."
            : (failures ? "Report partially updated." : "Report updated."));
        };

        const replaceSection = (s, content, failed = true) => {
          replaceContent(s.body, content);
          s.loading = false;
          s.failed = failed;
          s.block.setAttribute("aria-busy", "false");
          announceCompletion();
        };

        const renderSectionError = (title, message, code) => {
          sectionNodes.forEach((s, idx) => {
            replaceContent(s.body, stateBox("error", title, message, code, idx === 0 ? undefined : { role: null }));
            s.loading = false;
            s.failed = true;
            s.block.setAttribute("aria-busy", "false");
          });
          announceCompletion();
        };

        const main = el("main");
        sectionNodes.forEach((s) => main.appendChild(s.block));
        (cfg.notes || []).forEach((n) => main.appendChild(stateBox("warn", "Note", n)));

        const footer = el("footer");
        footer.appendChild(el("span", "", "Live report fetched via the configured Tehtu Accounts connector."));
        footer.appendChild(el("span", "", "Currency: " + currency));

        app.replaceChildren(header, main, footer);
        announceStatus("Loading report from Tehtu Accounts...");

        let mcp = null;
        try {
          mcp = window.claude && typeof window.claude.use === "function" ? await window.claude.use("mcp") : null;
        } catch (err) {
          const d = describeError(err);
          renderSectionError(d.title, d.msg, d.code);
          return;
        }
        if (!mcp) {
          const d = describeError({ code: "mcp_unavailable" });
          renderSectionError(d.title, d.msg, d.code);
          return;
        }

        const watch = (tool, input, handler, shouldStart) =>
          Promise.resolve().then(() => {
            if (typeof shouldStart === "function" && !shouldStart()) return null;
            return mcp.watchTool(cfg.server, tool, input, handler);
          });
        let accessConfirmed = false;
        let refreshing = true;
        let invalidating = false;
        const LIST_COMPANIES_TOKEN = "list_companies";
        const pendingRefresh = new Set([LIST_COMPANIES_TOKEN, ...sectionNodes]);

        const finishRefresh = () => {
          pendingRefresh.clear();
          // Watch callbacks can settle before invalidate's promise does.
          if (invalidating) return;
          refreshing = false;
          refreshBtn.disabled = false;
        };

        const settleRefresh = (token) => {
          if (!refreshing) return;
          pendingRefresh.delete(token);
          if (pendingRefresh.size === 0) finishRefresh();
        };

        const sectionInput = (sc) => {
          const resolved = resolveDates(sc);
          const input = Object.assign({ tenant_id: cfg.tenant_id, report_type: sc.report_type }, resolved);
          return { resolved, input, key: JSON.stringify(input) };
        };

        const stopSection = (s) => {
          s.gen += 1;
          s.key = null;
          if (typeof s.unsub === "function") {
            try { s.unsub(); } catch { /* already unsubscribed */ }
            s.unsub = null;
          }
        };

        const stopStaleSections = () => {
          sectionNodes.forEach((s) => {
            if (sectionInput(s.sc).key !== s.key) stopSection(s);
          });
        };

        const stopReports = () => {
          sectionNodes.forEach(stopSection);
        };

        const syncReports = () => {
          if (!accessConfirmed) return;
          sectionNodes.forEach((s) => {
            const { resolved, input, key: nextKey } = sectionInput(s.sc);
            if (nextKey === s.key) return;
            stopSection(s);
            const gen = s.gen;
            s.key = nextKey;
            s.loading = true;
            s.failed = false;
            s.block.setAttribute("aria-busy", "true");
            watch("generate_report", input, (event) => {
              if (!accessConfirmed || s.gen !== gen) return;
              if (!event || typeof event !== "object") return;
              if (event.type === "error") {
                const d = describeError(event.error);
                replaceSection(s, stateBox("error", d.title, d.msg, d.code));
                settleRefresh(s);
                return;
              }
              if (event.type !== "data") return;
              if (event.result && event.result.isError) {
                const d = describeError({ code: "tool_error", message: JSON.stringify(event.result) });
                replaceSection(s, stateBox("error", d.title, d.msg, d.code));
                settleRefresh(s);
                return;
              }
              const payload = extractPayload(event.result);
              if (!payload || typeof payload !== "object") {
                replaceSection(s, stateBox("error", "Unexpected report response", "generate_report returned no readable JSON.", "unexpected_result"));
                settleRefresh(s);
                return;
              }
              fetchedEl.textContent = "Live data fetched: " + new Date().toISOString();
              replaceSection(s, renderReportPayload(s.sc, payload, currency, resolved, s.idx, s.headingId), false);
              settleRefresh(s);
            }, () => accessConfirmed && s.gen === gen).then((unsub) => {
              if (!accessConfirmed || s.gen !== gen) {
                if (typeof unsub === "function") {
                  try { unsub(); } catch { /* already unsubscribed */ }
                }
                return;
              }
              s.unsub = unsub;
            }).catch((err) => {
              if (!accessConfirmed || s.gen !== gen) return;
              s.key = null;
              const d = describeError(err);
              replaceSection(s, stateBox("error", d.title, d.msg, d.code));
              settleRefresh(s);
            });
          });
        };

        refreshBtn.addEventListener("click", () => {
          if (refreshing) return;
          refreshing = true;
          invalidating = true;
          refreshBtn.disabled = true;
          pendingRefresh.clear();
          pendingRefresh.add(LIST_COMPANIES_TOKEN);
          sectionNodes.forEach((s) => pendingRefresh.add(s));
          sectionNodes.forEach((s) => {
            s.loading = true;
            s.failed = false;
            s.block.setAttribute("aria-busy", "true");
          });
          announceStatus("Refreshing report from Tehtu Accounts...");
          fetchedEl.textContent = "Refreshing from Tehtu Accounts...";
          if (accessConfirmed) stopStaleSections();
          Promise.resolve().then(() => mcp.invalidate(cfg.server)).catch((err) => {
            const d = describeError(err);
            renderSectionError(d.title, d.msg, d.code);
            finishRefresh();
          }).finally(() => {
            invalidating = false;
            if (pendingRefresh.size === 0) finishRefresh();
          });
        });

        watch("list_companies", {}, (event) => {
          if (!event || typeof event !== "object") return;
          if (event.type === "error") {
            accessConfirmed = false;
            companyEl.textContent = "Tehtu Accounts";
            stopReports();
            const d = describeError(event.error);
            renderSectionError(d.title, d.msg, d.code);
            finishRefresh();
            return;
          }
          if (event.type !== "data") return;
          const companies = extractPayload(event.result);
          if (!Array.isArray(companies)) {
            accessConfirmed = false;
            companyEl.textContent = "Tehtu Accounts";
            stopReports();
            renderSectionError("Unexpected company list", "list_companies returned non-array data.", "unexpected_result");
            finishRefresh();
            return;
          }
          const matched = companies.find((c) => c && String(c.id).toLowerCase() === cfg.tenant_id.toLowerCase());
          if (!matched) {
            accessConfirmed = false;
            companyEl.textContent = "Tehtu Accounts";
            stopReports();
            const d = describeError({ code: "tenant_mismatch" });
            renderSectionError(d.title, d.msg, d.code);
            finishRefresh();
            return;
          }
          accessConfirmed = true;
          if (typeof matched.name === "string" && matched.name) companyEl.textContent = matched.name;
          syncReports();
          settleRefresh(LIST_COMPANIES_TOKEN);
        }).catch((err) => {
          accessConfirmed = false;
          companyEl.textContent = "Tehtu Accounts";
          stopReports();
          const d = describeError(err);
          renderSectionError(d.title, d.msg, d.code);
          finishRefresh();
        });
      }

      if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => boot().catch((e) => {
          renderFatal("Live report failed to start", String(e.message || e), "page_error");
        }));
      } else {
        boot().catch((e) => {
          renderFatal("Live report failed to start", String(e.message || e), "page_error");
        });
      }
    })();
  </script>
</body>
</html>
```
