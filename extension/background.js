const BACKEND_URL = "http://localhost:5000/analyze";

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === "ANALYZE_JOB") {

    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 25000); // 25 second timeout

    fetch(BACKEND_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(msg.data),
      signal: controller.signal,
    })
      .then(res => res.json())
      .then(result => {
        clearTimeout(timeout);
        sendResponse(result);
      })
      .catch(err => {
        clearTimeout(timeout);
        console.error("[ShieldJob BG] Fetch failed:", err.message);
        sendResponse(null);
      });

    return true; // keep channel open
  }

  if (msg.type === "OPEN_POPUP") {
    chrome.action.openPopup();
  }
});