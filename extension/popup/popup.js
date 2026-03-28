chrome.storage.local.get("lastResult", ({ lastResult }) => {
  const el = document.getElementById("result");
  if (!lastResult) { el.textContent = "No job page detected yet."; return; }

  const r = lastResult.result;
  const colors = { real: "#34a853", suspicious: "#f9ab00", fake: "#ea4335" };
  const labels = { real: "✓ Likely Real", suspicious: "⚠ Suspicious", fake: "✗ Likely Fake" };

  el.innerHTML = `
    <div class="label" style="color:${colors[r.verdict]}">${labels[r.verdict]}</div>
    <div style="margin-top:6px;">${r.top_reason}</div>
    <div style="margin-top:6px;color:#888;font-size:11px;">Risk score: ${Math.round(r.score * 100)}%</div>
    <div style="margin-top:4px;color:#888;font-size:11px;">Platform: ${r.platform}</div>
  `;
});