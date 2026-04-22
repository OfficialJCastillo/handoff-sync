from fastapi.responses import HTMLResponse


def render_demo_ui() -> HTMLResponse:
    return HTMLResponse(
        """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>handoff-sync demo UI</title>
  <style>
    :root {
      --bg: #eef1f8;
      --panel: #fcfcff;
      --ink: #182136;
      --muted: #5c667e;
      --accent: #315fdd;
      --accent-soft: #dde6ff;
      --border: #ccd5ea;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Avenir Next", "Segoe UI", sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(49, 95, 221, 0.14), transparent 24%),
        linear-gradient(180deg, #f8faff 0%, var(--bg) 100%);
    }
    main {
      max-width: 1120px;
      margin: 0 auto;
      padding: 44px 20px 60px;
    }
    .eyebrow {
      color: var(--accent);
      font-weight: 800;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      font-size: 0.8rem;
    }
    h1 {
      margin: 8px 0 10px;
      font-size: clamp(2.4rem, 4vw, 4rem);
      line-height: 0.96;
      max-width: 9ch;
    }
    .subtitle {
      max-width: 64ch;
      color: var(--muted);
      line-height: 1.5;
      margin-bottom: 28px;
    }
    .layout {
      display: grid;
      gap: 20px;
      grid-template-columns: minmax(320px, 400px) minmax(0, 1fr);
    }
    .panel {
      background: rgba(252, 252, 255, 0.96);
      border: 1px solid var(--border);
      border-radius: 24px;
      padding: 24px;
      box-shadow: 0 18px 36px rgba(24, 33, 54, 0.08);
    }
    label {
      display: grid;
      gap: 8px;
      margin-bottom: 14px;
      font-weight: 700;
      font-size: 0.92rem;
    }
    textarea, input, select {
      width: 100%;
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 14px 16px;
      font: inherit;
      background: white;
      color: var(--ink);
    }
    textarea { min-height: 150px; resize: vertical; }
    .button-row {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      margin-top: 10px;
    }
    button {
      border: 0;
      border-radius: 999px;
      padding: 13px 18px;
      background: linear-gradient(135deg, #315fdd 0%, #4b57c7 100%);
      color: white;
      font: inherit;
      font-weight: 800;
      cursor: pointer;
    }
    button.secondary {
      background: white;
      color: var(--ink);
      border: 1px solid var(--border);
    }
    .status {
      min-height: 1.2rem;
      margin-top: 12px;
      color: var(--muted);
    }
    .status.error { color: #a0224b; }
    .placeholder {
      border: 1px dashed var(--border);
      border-radius: 18px;
      padding: 20px;
      color: var(--muted);
      background: rgba(255, 255, 255, 0.55);
      line-height: 1.5;
    }
    .section-divider {
      border-top: 1px solid var(--border);
      margin: 22px 0;
    }
    .result-grid {
      display: grid;
      gap: 16px;
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .card {
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 18px;
      background: linear-gradient(180deg, var(--panel) 0%, #f1f5ff 100%);
    }
    .card.full { grid-column: 1 / -1; }
    .badge-row {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }
    .badge {
      background: var(--accent-soft);
      color: #203f93;
      padding: 8px 12px;
      border-radius: 999px;
      font-size: 0.9rem;
      font-weight: 700;
    }
    h2, h3 { margin-top: 0; }
    ul { margin: 0; padding-left: 20px; }
    li { margin-bottom: 8px; line-height: 1.45; }
    pre {
      margin: 0;
      white-space: pre-wrap;
      word-break: break-word;
      font-family: "SFMono-Regular", "Menlo", monospace;
      font-size: 0.88rem;
      line-height: 1.45;
    }
    @media (max-width: 920px) {
      .layout, .result-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <main>
    <div class="eyebrow">Deterministic routing after triage</div>
    <h1>handoff-sync demo UI</h1>
    <p class="subtitle">
      Preview where structured work gets sent next. This demo normalizes downstream payloads for queues,
      issues, tickets, and notifications before any real integration is turned on.
    </p>

    <section class="layout">
      <form class="panel" id="handoff-form">
        <label>
          Title
          <input id="title" value="Customer outage needs engineering escalation" />
        </label>
        <label>
          Details
          <textarea id="details">Billing customers are blocked and support needs a routed handoff into the incident response channel immediately.</textarea>
        </label>
        <label>
          Category
          <select id="category">
            <option value="incident">incident</option>
            <option value="bug_report">bug_report</option>
            <option value="customer_escalation">customer_escalation</option>
            <option value="access_request">access_request</option>
            <option value="vendor_request">vendor_request</option>
            <option value="general_operations">general_operations</option>
          </select>
        </label>
        <label>
          Priority
          <select id="priority">
            <option value="critical">critical</option>
            <option value="high">high</option>
            <option value="medium">medium</option>
            <option value="normal">normal</option>
          </select>
        </label>
        <label>
          Owner
          <input id="owner" value="support_lead" />
        </label>
        <label>
          Tags
          <input id="tags" value="customer, billing, escalation" />
        </label>
        <label>
          Destination hint
          <input id="destination_hint" placeholder="optional, e.g. github" />
        </label>

        <div class="button-row">
          <button type="button" data-mode="preview">Preview handoff</button>
          <button type="button" class="secondary" data-mode="route">Simulate route</button>
        </div>
        <p class="status" id="status" aria-live="polite"></p>
      </form>

      <section class="panel">
        <h2>Handoff decision</h2>
        <div id="results" class="placeholder">
          Preview a handoff to see the selected destination, target payload, warnings, and routing rationale.
        </div>
        <div class="section-divider"></div>
        <h2>Routing rules</h2>
        <div id="rules" class="placeholder">
          Loading active routing rules, adapter contracts, and dry-run behavior from <code>GET /handoff/rules</code>.
        </div>
      </section>
    </section>
  </main>

  <script>
    const statusNode = document.getElementById("status");
    const resultNode = document.getElementById("results");
    const rulesNode = document.getElementById("rules");
    const buttons = document.querySelectorAll("[data-mode]");

    function escapeHtml(value) {
      return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
    }

    function payload() {
      return {
        title: document.getElementById("title").value,
        details: document.getElementById("details").value,
        category: document.getElementById("category").value,
        priority: document.getElementById("priority").value,
        owner: document.getElementById("owner").value,
        tags: document.getElementById("tags").value
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
        destination_hint: document.getElementById("destination_hint").value || null,
      };
    }

    function renderList(items) {
      if (!items || items.length === 0) {
        return "<p>No items returned.</p>";
      }
      return `<ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>`;
    }

    function renderDecision(data) {
      resultNode.className = "result-grid";
      resultNode.innerHTML = `
        <section class="card full">
          <div class="badge-row">
            <span class="badge">Destination: ${escapeHtml(data.destination)}</span>
            <span class="badge">Adapter: ${escapeHtml(data.adapter)}</span>
            <span class="badge">Target: ${escapeHtml(data.target)}</span>
            <span class="badge">Rule: ${escapeHtml(data.matched_rule_id)}</span>
            <span class="badge">Mode: ${escapeHtml(data.delivery_mode)}</span>
          </div>
          <p>${escapeHtml(data.rationale)}</p>
          <p><strong>Adapter behavior:</strong> ${escapeHtml(data.adapter_behavior)}</p>
          ${data.dispatch_id ? `<p><strong>Dispatch ID:</strong> ${escapeHtml(data.dispatch_id)}</p>` : ""}
          ${data.status ? `<p><strong>Status:</strong> ${escapeHtml(data.status)}</p>` : ""}
        </section>
        <section class="card">
          <h3>Warnings</h3>
          ${renderList(data.warnings.map(escapeHtml))}
        </section>
        <section class="card">
          <h3>Missing fields</h3>
          ${renderList(data.missing_fields.map(escapeHtml))}
        </section>
        <section class="card full">
          <h3>Routing rationale</h3>
          ${renderList(data.routing_rationale.map(escapeHtml))}
        </section>
        <section class="card full">
          <h3>Generated payload</h3>
          <pre>${escapeHtml(JSON.stringify(data.payload, null, 2))}</pre>
        </section>
      `;
    }

    function renderRules(data) {
      const ruleItems = data.rules.map((rule) => `
        <strong>${escapeHtml(rule.rule_id)}</strong>
        routes to ${escapeHtml(rule.destination)} through ${escapeHtml(rule.adapter)}
        when ${escapeHtml(rule.when)}. Required fields: ${escapeHtml(rule.required_fields.join(", "))}.
      `);
      const adapterItems = data.adapter_contracts.map((contract) => `
        <strong>${escapeHtml(contract.adapter)}</strong>: ${escapeHtml(contract.behavior)}
      `);
      const modes = data.delivery_modes.map(escapeHtml);

      rulesNode.className = "result-grid";
      rulesNode.innerHTML = `
        <section class="card">
          <h3>Delivery modes</h3>
          ${renderList(modes)}
        </section>
        <section class="card">
          <h3>Adapter contracts</h3>
          ${renderList(adapterItems)}
        </section>
        <section class="card full">
          <h3>Routing rules</h3>
          ${renderList(ruleItems)}
        </section>
      `;
    }

    async function loadRules() {
      const response = await fetch("/handoff/rules");
      const data = await response.json();
      if (!response.ok) {
        throw new Error("Unable to load handoff rules.");
      }
      renderRules(data);
    }

    async function submit(mode) {
      statusNode.className = "status";
      statusNode.textContent = mode === "route" ? "Simulating handoff..." : "Previewing handoff...";
      buttons.forEach((button) => { button.disabled = true; });
      try {
        const response = await fetch(mode === "route" ? "/handoff/route" : "/handoff/preview", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload()),
        });
        const data = await response.json();
        if (!response.ok) {
          throw new Error(typeof data.detail === "string" ? data.detail : "Request failed.");
        }
        renderDecision(data);
        statusNode.textContent = mode === "route" ? "Simulated route completed." : "Preview generated.";
      } catch (error) {
        resultNode.className = "placeholder";
        resultNode.textContent = "Unable to generate a handoff decision. Check the input fields and try again.";
        statusNode.className = "status error";
        statusNode.textContent = error.message;
      } finally {
        buttons.forEach((button) => { button.disabled = false; });
      }
    }

    buttons.forEach((button) => {
      button.addEventListener("click", () => submit(button.dataset.mode));
    });

    loadRules().catch((error) => {
      rulesNode.className = "placeholder";
      rulesNode.textContent = error.message;
    });
  </script>
</body>
</html>
        """
    )
