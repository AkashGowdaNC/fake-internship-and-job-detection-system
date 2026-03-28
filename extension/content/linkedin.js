(function () {
  "use strict";

  // ── CSRF token for LinkedIn API auth ────────────────────────────────────────
  function getCSRFToken() {
    const match = document.cookie.match(/JSESSIONID="?([^";]+)/);
    return match ? match[1] : '';
  }

  function getHeaders() {
    return {
      'csrf-token': getCSRFToken(),
      'x-restli-protocol-version': '2.0.0',
      'accept': 'application/vnd.linkedin.normalized+json+2.1',
    };
  }

  // ── Extract email from any text ─────────────────────────────────────────────
  function extractEmail(text) {
    const m = text?.match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}/);
    return m ? m[0] : '';
  }

  // ── Find real HQ from all office locations ──────────────────────────────────
  function extractHQ(companyData) {
    const c = companyData;

    // Method 1: look for headquarter:true flag in grouped locations
    for (const group of (c.groupedLocationsByCountry || [])) {
      for (const loc of (group.locations || [])) {
        if (loc.headquarter === true) {
          return {
            country: group.localizedName || loc.country || '',
            city:    loc.city || '',
            address: loc.line1 || '',
          };
        }
      }
    }

    // Method 2: confirmedLocations with headquarter flag
    const hqLoc = (c.confirmedLocations || []).find(l => l.headquarter === true);
    if (hqLoc) {
      return {
        country: hqLoc.country || '',
        city:    hqLoc.city || '',
        address: hqLoc.line1 || '',
      };
    }

    // Method 3: top-level headquarter field
    if (c.headquarter) {
      return {
        country: c.headquarter.country || '',
        city:    c.headquarter.city || '',
        address: c.headquarter.line1 || '',
      };
    }

    // Fallback: first location
    const firstGroup = c.groupedLocationsByCountry?.[0];
    const firstLoc   = firstGroup?.locations?.[0];
    return {
      country: firstGroup?.localizedName || '',
      city:    firstLoc?.city || '',
      address: firstLoc?.line1 || '',
    };
  }

  // ── Fetch job posting from LinkedIn Voyager API ─────────────────────────────
  async function fetchJob(jobId) {
    const res = await fetch(
      `https://www.linkedin.com/voyager/api/jobs/jobPostings/${jobId}`,
      { headers: getHeaders(), credentials: 'include' }
    );
    if (!res.ok) throw new Error(`Job API returned ${res.status}`);
    return res.json();
  }

  // ── Fetch full company profile ──────────────────────────────────────────────
  async function fetchCompany(compId) {
    const res = await fetch(
      `https://www.linkedin.com/voyager/api/organization/companies/${compId}`,
      { headers: getHeaders(), credentials: 'include' }
    );
    if (!res.ok) throw new Error(`Company API returned ${res.status}`);
    return res.json();
  }

  // ── Main scraper ────────────────────────────────────────────────────────────
  async function scrapeLinkedIn() {
    const jobId = new URLSearchParams(window.location.search).get('currentJobId');
    if (!jobId) {
      console.log('[ShieldJob] No job ID in URL — skipping');
      return;
    }

    console.log('[ShieldJob] Job ID detected:', jobId);

    try {
      // ── Step 1: Fetch job data ──────────────────────────────
      const jobRaw  = await fetchJob(jobId);
      const jobData = jobRaw?.data;
      if (!jobData) {
        console.warn('[ShieldJob] No job data in API response');
        return;
      }

      const description = jobData.description?.text || '';

      // Extract company URN → ID
      // LinkedIn returns companyDetails as either:
      // { company: "urn:li:fs_normalized_company:XXXXX" }  (string)
      // { com.linkedin.voyager.jobs.JobPostingCompany: { company: "urn:..." } }  (object)
      let compURN = '';
      const compDetails = jobData.companyDetails;
      if (compDetails) {
        if (typeof compDetails.company === 'string') {
          compURN = compDetails.company;
        } else {
          // nested object — find key that holds company URN
          for (const key of Object.keys(compDetails)) {
            const val = compDetails[key];
            if (typeof val === 'object' && val?.company) {
              compURN = val.company;
              break;
            } else if (typeof val === 'string' && val.includes('urn:li:')) {
              compURN = val;
              break;
            }
          }
        }
      }

      const compId = compURN.split(':').pop();
      console.log('[ShieldJob] Company URN:', compURN, '| ID:', compId);

      // ── Step 2: Fetch company signals ───────────────────────
      let companySignals = {};
      let companyName    = jobData.title ? '' : 'Unknown';

      if (compId && !isNaN(compId)) {
        try {
          const compRaw  = await fetchCompany(compId);
          const c        = compRaw?.data || {};
          const hq       = extractHQ(c);

          companyName = c.name || '';

          // How old is the company (years since founded)
          const currentYear  = new Date().getFullYear();
          const foundedYear  = c.foundedOn?.year || null;
          const companyAgYrs = foundedYear ? currentYear - foundedYear : null;

          // How old is the LinkedIn page (days since created)
          const pageCreatedAt  = c.createdAt || null;
          const pageAgeDays    = pageCreatedAt
            ? Math.floor((Date.now() - pageCreatedAt) / (1000 * 60 * 60 * 24))
            : null;

          companySignals = {
            name:              c.name || '',
            staff_count:       c.staffCount || 0,
            staff_range:       c.staffCountRange
                                 ? `${c.staffCountRange.start}-${c.staffCountRange.end}`
                                 : '',
            founded_year:      foundedYear,
            company_age_years: companyAgYrs,
            company_type:      c.type || '',          // Privately Held, Public, etc.
            website:           c.companyPageUrl || c.url || '',
            tagline:           c.tagline || '',
            description_len:   (c.description || '').length,
            is_claimed:        !c.claimable,          // true = company has verified the page
            is_active:         c.active || false,
            page_created_at:   pageCreatedAt,
            page_age_days:     pageAgeDays,
            page_visitors_30d: c.pageVisitorsInLast30DaysCount || 0,
            email_domains:     c.emailDomainsAssociated || [],
            specialities:      c.specialities || [],
            hq_country:        hq.country,
            hq_city:           hq.city,
            hq_address:        hq.address,
            linkedin_url:      `https://www.linkedin.com/company/${compId}`,
            industries:        (c.industries || []).map(i => i?.localizedName || '').filter(Boolean),
          };

          console.log('[ShieldJob] ✅ Company signals extracted:', {
            name:        companyName,
            staff:       companySignals.staff_count,
            founded:     companySignals.founded_year,
            age_years:   companySignals.company_age_years,
            page_age_d:  companySignals.page_age_days,
            claimed:     companySignals.is_claimed,
            hq:          `${hq.city}, ${hq.country}`,
            website:     companySignals.website,
            domains:     companySignals.email_domains,
          });

        } catch (e) {
          console.warn('[ShieldJob] Company fetch failed:', e.message);
        }
      }

      // ── Step 3: Build full payload ──────────────────────────
      const payload = {
        platform:        'linkedin',
        url:             window.location.href,
        job_id:          jobId,
        title:           jobData.title || '',
        company:         companyName,
        company_id:      compId,
        location:        jobData.formattedLocation || '',
        description:     description,
        salary:          jobData.formattedSalaryDescription || '',
        experience:      jobData.formattedExperienceLevel || '',
        employment_type: jobData.formattedEmploymentStatus || '',
        industries:      jobData.formattedIndustries || '',
        contact_email:   extractEmail(description),
        listed_at:       jobData.originalListedAt || '',
        company_signals: companySignals,
      };

      if (!payload.title) {
        console.warn('[ShieldJob] No job title found — aborting');
        return;
      }

      console.log('[ShieldJob] 📦 Sending to backend:', {
        title:       payload.title,
        company:     payload.company,
        desc_chars:  payload.description.length,
        email:       payload.contact_email,
        salary:      payload.salary,
        hq:          `${companySignals.hq_city}, ${companySignals.hq_country}`,
        staff:       companySignals.staff_count,
        founded:     companySignals.founded_year,
      });

      analyzeJob(payload);

    } catch (err) {
      console.warn('[ShieldJob] Scrape error:', err.message);
    }
  }

  // ── Run on page load ────────────────────────────────────────────────────────
  scrapeLinkedIn();

  // ── Watch for SPA navigation (user clicks between jobs) ────────────────────
  let lastJobId = new URLSearchParams(window.location.search).get('currentJobId');
  new MutationObserver(debounce(() => {
    const currentJobId = new URLSearchParams(window.location.search).get('currentJobId');
    if (currentJobId && currentJobId !== lastJobId) {
      lastJobId = currentJobId;
      console.log('[ShieldJob] Job changed → re-scraping');
      scrapeLinkedIn();
    }
  }, 800)).observe(document.body, { childList: true, subtree: true });

})();