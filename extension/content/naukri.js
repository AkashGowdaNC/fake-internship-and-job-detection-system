(function () {
  "use strict";

  function extractEmail(text) {
    const m = text?.match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}/);
    return m ? m[0] : '';
  }

  function scrapeNaukri() {
    const get = (sel) => document.querySelector(sel)?.innerText?.trim() || "";

    const title   = get("h1");
    const company = get('[class*="jd-header-comp-name"]');

    if (!title || !company) {
      console.log("[ShieldJob] Naukri: title/company not found yet — retrying...");
      return false;
    }

    const descEl      = document.querySelector('[class*="job-desc-container"]') ||
                        document.querySelector('[class*="job-desc"]') ||
                        document.querySelector('#job_description');
    const description = descEl?.innerText?.trim() || "";

    const salaryEls = [...document.querySelectorAll('[class*="salary"], [class*="Salary"]')];
    const salary    = salaryEls.find(el => {
      const t = el.innerText?.trim();
      return t && (t.includes("Lac") || t.includes("₹") || t.includes("PA"));
    })?.innerText?.trim() || "";

    const jobData = {
      platform:        "naukri",
      url:             window.location.href,
      job_id:          window.location.pathname.split("-").pop() || Date.now().toString(),
      title,
      company,
      location:        get('[class*="location"]') || get('[class*="loc"]'),
      description,
      salary,
      contact_email:   extractEmail(description),
      company_url:     document.querySelector('[class*="comp-name"] a')?.href || "",
      company_signals: {},
    };

    console.log("[ShieldJob] Naukri scraped:", {
      title:       jobData.title,
      company:     jobData.company,
      desc_length: jobData.description.length,
      salary:      jobData.salary,
    });

    analyzeJob(jobData);
    return true;
  }

  // Retry with delay — Naukri loads content dynamically
  function scrapeWithRetry(attempts) {
    if (attempts <= 0) {
      console.warn("[ShieldJob] Naukri: max retries reached");
      return;
    }
    const success = scrapeNaukri();
    if (!success) {
      setTimeout(() => scrapeWithRetry(attempts - 1), 1500);
    }
  }

  // Initial run after short delay
  setTimeout(() => scrapeWithRetry(5), 2000);

  // Watch for navigation
  let lastUrl = location.href;
  new MutationObserver(debounce(() => {
    if (location.href !== lastUrl) {
      lastUrl = location.href;
      setTimeout(() => scrapeWithRetry(5), 2000);
    }
  }, 800)).observe(document.body, { childList: true, subtree: true });

})();