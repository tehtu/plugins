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
    button.secondary { border-color: var(--border); color: var(--text); font-weight: 500; }
    button:disabled { opacity: 0.5; cursor: default; }
    button:hover:not(:disabled) { background: var(--accent-soft); }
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
    .kpi-value { font-size: 18px; font-weight: 700; font-family: var(--mono); font-variant-numeric: tabular-nums; }
    section.report-block { padding: 18px 28px 22px; border-bottom: 1px solid var(--border); }
    h2 { font-size: 16px; margin: 0 0 4px; }
    h3 { font-size: 13px; color: var(--muted); margin: 14px 0 6px; text-transform: uppercase; letter-spacing: 0.03em; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; margin-bottom: 12px; }
    th, td { padding: 7px 10px; border-bottom: 1px solid var(--border); text-align: left; }
    th { font-size: 12px; font-weight: 600; color: var(--muted); background: var(--bg); }
    th.num, td.num { text-align: right; font-family: var(--mono); font-variant-numeric: tabular-nums; white-space: nowrap; }
    tr.total td { font-weight: 700; background: var(--accent-soft); border-top: 2px solid var(--border); }
    footer {
      padding: 14px 28px;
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
      .actions { display: none; }
    }
  </style>
</head>
<body>
  <div class="shell" id="app" aria-live="polite">
    <div class="state">Loading live Tehtu Accounts report...</div>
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

      function el(tag, className, text) {
        const node = document.createElement(tag);
        if (className) node.className = className;
        if (text !== undefined && text !== null) node.textContent = String(text);
        return node;
      }

      function stateBox(kind, title, message, code) {
        const box = el("div", "state" + (kind ? " " + kind : ""));
        box.appendChild(el("strong", "", title));
        if (message) box.appendChild(el("div", "", message));
        if (code) box.appendChild(el("div", "state-code", "Code: " + code));
        return box;
      }

      // Parse JSON while preserving exact decimal digits of numeric values as strings
      // so large ledger amounts (e.g. 100000000000000000.01) never lose precision.
      function parseExactJson(text) {
        let out = "";
        let i = 0;
        const n = text.length;
        while (i < n) {
          const ch = text[i];
          if (ch === '"') {
            let j = i + 1;
            while (j < n) {
              if (text[j] === "\\") { j += 2; continue; }
              if (text[j] === '"') { j += 1; break; }
              j += 1;
            }
            out += text.slice(i, j);
            i = j;
            continue;
          }
          if (ch === "-" || (ch >= "0" && ch <= "9")) {
            let j = i;
            if (text[j] === "-") j += 1;
            while (j < n && text[j] >= "0" && text[j] <= "9") j += 1;
            if (j < n && text[j] === ".") {
              j += 1;
              while (j < n && text[j] >= "0" && text[j] <= "9") j += 1;
            }
            if (j < n && (text[j] === "e" || text[j] === "E")) {
              j += 1;
              if (j < n && (text[j] === "+" || text[j] === "-")) j += 1;
              while (j < n && text[j] >= "0" && text[j] <= "9") j += 1;
            }
            out += '"' + text.slice(i, j) + '"';
            i = j;
            continue;
          }
          out += ch;
          i += 1;
        }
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

      function buildTable(columns, numericIdx, rows) {
        const numeric = new Set(numericIdx);
        const table = el("table");
        const thead = el("thead");
        const hr = el("tr");
        columns.forEach((c, i) => hr.appendChild(el("th", numeric.has(i) ? "num" : "", c)));
        thead.appendChild(hr);
        table.appendChild(thead);
        const tbody = el("tbody");
        rows.forEach((row) => {
          const tr = el("tr", row.isTotal ? "total" : "");
          row.cells.forEach((cell, i) => tr.appendChild(el("td", numeric.has(i) ? "num" : "", cell)));
          tbody.appendChild(tr);
        });
        table.appendChild(tbody);
        return table;
      }

      function renderKpis(items) {
        const grid = el("div", "kpis");
        items.forEach((item) => {
          const card = el("div", "kpi");
          card.appendChild(el("div", "kpi-label", item.label));
          card.appendChild(el("div", "kpi-value", item.value));
          grid.appendChild(card);
        });
        return grid;
      }

      function fmtAmt(v, currency) {
        return String(v === undefined || v === null ? "0.00" : v) + " " + currency;
      }

      function renderReportPayload(section, data, currency, resolved) {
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
          wrap.appendChild(el("h3", "", "Revenue"));
          wrap.appendChild(buildTable(["Code", "Account", "Amount (" + currency + ")"], [2], rev));
          const exp = (data.expenses || []).map((a) => ({ cells: [a.account_code, a.account_name, a.net_balance], isTotal: false }));
          exp.push({ cells: ["", "Total Expenses", data.total_expenses], isTotal: true });
          wrap.appendChild(el("h3", "", "Expenses"));
          wrap.appendChild(buildTable(["Code", "Account", "Amount (" + currency + ")"], [2], exp));
          return wrap;
        }

        if (section.report_type === "balance_sheet") {
          wrap.appendChild(renderKpis([
            { label: "Total Assets", value: fmtAmt(data.total_assets, currency) },
            { label: "Total Liabilities", value: fmtAmt(data.total_liabilities, currency) },
            { label: "Total Equity", value: fmtAmt(data.total_equity, currency) },
            { label: "Retained Earnings", value: fmtAmt(data.retained_earnings, currency) }
          ]));
          [["Assets", data.assets, data.total_assets], ["Liabilities", data.liabilities, data.total_liabilities], ["Equity", data.equity, data.total_equity]].forEach(([label, list, total]) => {
            const rows = (list || []).map((a) => ({ cells: [a.account_code, a.account_name, a.net_balance], isTotal: false }));
            rows.push({ cells: ["", "Total " + label, total], isTotal: true });
            wrap.appendChild(el("h3", "", label));
            wrap.appendChild(buildTable(["Code", "Account", "Balance (" + currency + ")"], [2], rows));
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
          wrap.appendChild(buildTable(["Code", "Account", "Debit", "Credit", "Net"], [2, 3, 4], rows));
          return wrap;
        }

        if (section.report_type === "cash_flow") {
          wrap.appendChild(renderKpis([
            { label: "Operating", value: fmtAmt(data.total_operating, currency) },
            { label: "Investing", value: fmtAmt(data.total_investing, currency) },
            { label: "Financing", value: fmtAmt(data.total_financing, currency) },
            { label: "Closing Cash", value: fmtAmt(data.closing_cash, currency) }
          ]));
          [["Operating Activities", data.operating_activities, data.total_operating], ["Investing Activities", data.investing_activities, data.total_investing], ["Financing Activities", data.financing_activities, data.total_financing]].forEach(([label, list, total]) => {
            const rows = (list || []).map((item) => ({ cells: [item.code, item.description, item.amount], isTotal: !!item.is_subtotal }));
            rows.push({ cells: ["", "Total " + label, total], isTotal: true });
            wrap.appendChild(el("h3", "", label));
            wrap.appendChild(buildTable(["Code", "Line", "Amount (" + currency + ")"], [2], rows));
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
          app.replaceChildren(stateBox("error", "Invalid live report configuration", String(err.message || err), "config_unreadable"));
          return;
        }
        const cfgErr = validateConfig(cfg);
        if (cfgErr) {
          app.replaceChildren(stateBox("error", "Invalid live report configuration", cfgErr, "config_invalid"));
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
        printBtn.addEventListener("click", () => window.print());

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

        const sectionNodes = cfg.sections.map((sc) => {
          const block = el("section", "report-block");
          block.appendChild(el("h2", "", sc.heading || sc.report_type));
          const body = el("div");
          body.appendChild(stateBox("", "Loading from Tehtu Accounts...", sc.period_label || ""));
          block.appendChild(body);
          return { sc, block, body, key: null, unsub: null, gen: 0 };
        });

        const footer = el("footer");
        footer.appendChild(el("span", "", "Live report fetched via the configured Tehtu Accounts connector."));
        footer.appendChild(el("span", "", "Currency: " + currency));

        app.replaceChildren(header, ...sectionNodes.map((s) => s.block), footer);
        (cfg.notes || []).forEach((n) => app.insertBefore(stateBox("warn", "Note", n), footer));

        let mcp = null;
        try {
          mcp = window.claude && typeof window.claude.use === "function" ? await window.claude.use("mcp") : null;
        } catch (err) {
          const d = describeError(err);
          sectionNodes.forEach((s) => s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code)));
          return;
        }
        if (!mcp) {
          const d = describeError({ code: "mcp_unavailable" });
          sectionNodes.forEach((s) => s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code)));
          return;
        }

        const watch = (tool, input, handler, shouldStart) =>
          Promise.resolve().then(() => {
            if (typeof shouldStart === "function" && !shouldStart()) return null;
            return mcp.watchTool(cfg.server, tool, input, handler);
          });
        let accessConfirmed = false;

        const stopSection = (s) => {
          s.gen += 1;
          s.key = null;
          if (typeof s.unsub === "function") {
            try { s.unsub(); } catch { /* already unsubscribed */ }
            s.unsub = null;
          }
        };

        const stopReports = () => {
          sectionNodes.forEach(stopSection);
        };

        const syncReports = () => {
          if (!accessConfirmed) return;
          sectionNodes.forEach((s) => {
            const resolved = resolveDates(s.sc);
            const input = Object.assign({ tenant_id: cfg.tenant_id, report_type: s.sc.report_type }, resolved);
            const nextKey = JSON.stringify(input);
            if (nextKey === s.key) return;
            stopSection(s);
            const gen = s.gen;
            s.key = nextKey;
            watch("generate_report", input, (event) => {
              if (!accessConfirmed || s.gen !== gen) return;
              if (!event || typeof event !== "object") return;
              if (event.type === "error") {
                const d = describeError(event.error);
                s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code));
                return;
              }
              if (event.type !== "data") return;
              if (event.result && event.result.isError) {
                const d = describeError({ code: "tool_error", message: JSON.stringify(event.result) });
                s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code));
                return;
              }
              const payload = extractPayload(event.result);
              if (!payload || typeof payload !== "object") {
                s.body.replaceChildren(stateBox("error", "Unexpected report response", "generate_report returned no readable JSON.", "unexpected_result"));
                return;
              }
              fetchedEl.textContent = "Live data fetched: " + new Date().toISOString();
              s.body.replaceChildren(renderReportPayload(s.sc, payload, currency, resolved));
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
              s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code));
            });
          });
        };

        refreshBtn.disabled = false;
        refreshBtn.addEventListener("click", () => {
          fetchedEl.textContent = "Refreshing from Tehtu Accounts...";
          if (accessConfirmed) syncReports();
          Promise.resolve().then(() => mcp.invalidate(cfg.server)).catch((err) => {
            const d = describeError(err);
            sectionNodes.forEach((s) => s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code)));
          });
        });

        watch("list_companies", {}, (event) => {
          if (!event || typeof event !== "object") return;
          if (event.type === "error") {
            accessConfirmed = false;
            companyEl.textContent = "Tehtu Accounts";
            stopReports();
            const d = describeError(event.error);
            sectionNodes.forEach((s) => s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code)));
            return;
          }
          if (event.type !== "data") return;
          const companies = extractPayload(event.result);
          if (!Array.isArray(companies)) {
            accessConfirmed = false;
            companyEl.textContent = "Tehtu Accounts";
            stopReports();
            sectionNodes.forEach((s) => s.body.replaceChildren(stateBox("error", "Unexpected company list", "list_companies returned non-array data.", "unexpected_result")));
            return;
          }
          const matched = companies.find((c) => c && String(c.id).toLowerCase() === cfg.tenant_id.toLowerCase());
          if (!matched) {
            accessConfirmed = false;
            companyEl.textContent = "Tehtu Accounts";
            stopReports();
            const d = describeError({ code: "tenant_mismatch" });
            sectionNodes.forEach((s) => s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code)));
            return;
          }
          accessConfirmed = true;
          if (typeof matched.name === "string" && matched.name) companyEl.textContent = matched.name;
          syncReports();
        }).catch((err) => {
          accessConfirmed = false;
          companyEl.textContent = "Tehtu Accounts";
          stopReports();
          const d = describeError(err);
          sectionNodes.forEach((s) => s.body.replaceChildren(stateBox("error", d.title, d.msg, d.code)));
        });
      }

      if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => boot().catch((e) => {
          document.getElementById("app").replaceChildren(stateBox("error", "Live report failed to start", String(e.message || e), "page_error"));
        }));
      } else {
        boot().catch((e) => {
          document.getElementById("app").replaceChildren(stateBox("error", "Live report failed to start", String(e.message || e), "page_error"));
        });
      }
    })();
  </script>
</body>
</html>
```
