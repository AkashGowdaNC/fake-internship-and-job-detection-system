const BACKEND_URL = "http://localhost:5000/analyze";

async function analyzeJob(jobData) {
  console.log("[ShieldJob] Sending to backend:", jobData);
  try {
    const result = await chrome.runtime.sendMessage({
      type: "ANALYZE_JOB",
      data: jobData,
    });
    if (!result) throw new Error("No response from background");
    console.log("[ShieldJob] Result:", result);
    chrome.storage.local.set({ lastResult: { url: jobData.url, result, ts: Date.now() } });
    injectBadge(result, jobData.job_id);
  } catch (err) {
    console.warn("[ShieldJob] Error:", err.message);
  }
}

function injectBadge(result, jobId) {
  const existing = document.getElementById("shieldjob-badge");
  if (existing) existing.remove();

  const colors = {
    real:       { bg: "#e6f4ea", border: "#34a853", text: "#1e7e34", label: "✓ Likely Real" },
    suspicious: { bg: "#fef9e7", border: "#f9ab00", text: "#b45309", label: "⚠ Suspicious" },
    fake:       { bg: "#fce8e6", border: "#ea4335", text: "#c5221f", label: "✗ Likely Fake" },
  };
  const c = colors[result.verdict] || colors.suspicious;

  const badge = document.createElement("div");
  badge.id = "shieldjob-badge";
  badge.style.cssText = `
    position: fixed; bottom: 24px; right: 24px; z-index: 99999;
    background: ${c.bg}; border: 2px solid ${c.border}; color: ${c.text};
    border-radius: 12px; padding: 12px 16px; font-family: sans-serif;
    font-size: 13px; font-weight: 600; box-shadow: 0 4px 16px rgba(0,0,0,0.15);
    max-width: 260px; line-height: 1.5;
  `;
  badge.innerHTML = `
    <div style="font-size:15px;margin-bottom:4px;">${c.label}</div>
    <div style="font-weight:400;font-size:12px;">${result.top_reason}</div>
    <div style="font-weight:400;font-size:11px;margin-top:4px;opacity:0.7;">Risk: ${Math.round(result.score * 100)}%</div>
    <div style="margin-top:10px;">
      <a href="http://localhost:5000/report?job_id=${jobId}"
         target="_blank"
         style="display:inline-block;font-size:11px;font-weight:600;
                color:${c.text};border:1.5px solid ${c.border};
                padding:4px 10px;border-radius:6px;text-decoration:none;
                background:white;">
        Get More Details →
      </a>
    </div>
  `;
  document.body.appendChild(badge);
}

function debounce(fn, delay) {
  let timer;
  return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), delay); };
}