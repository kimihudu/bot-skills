// Capture helper for jobs/workshops-courses — run inside the studio origin
// (bra.happyhandspottery.ca or vau.happyhandspottery.ca) in a real browser.
//
// 1. Define the helpers (evaluate this file's content once):
//      window.hhCapture = ...; window.hhCapState = ...
// 2. Kick off a capture for the product URLs collected from the listing page:
//      hhCapture(urls)          // returns 'started', fetches 4 at a time
// 3. Poll until finished (browser eval has a short timeout, so never await):
//      JSON.parse(hhCapState()).finished
// 4. Read results in chunks of 10:
//      JSON.parse(hhCapState()).results.slice(i, i+10)
//
// Each record: {url, status, name, price_spans, short}
//   price_spans = ["$75.00", "$67.50"]  (regular, sale; one value if no sale)
//   short = "Skill Level: Beginner Age: 16+ | 1-Day workshop Sat | 04:00 PM – 6:00 PM Date: Jan 2nd, 2027"

(function () {
  window.hhCapture = function (urls) {
    window.__hhCap = { done: 0, total: urls.length, results: [], finished: false };
    const one = async (u) => {
      try {
        const r = await fetch(u);
        const h = await r.text();
        const d = new DOMParser().parseFromString(h, 'text/html');
        const h1 = d.querySelector('h1')?.textContent.replace(/\s+/g, ' ').trim() || '';
        const pdiv = d.querySelector('.line-through')?.parentElement;
        let spans = pdiv ? [...pdiv.querySelectorAll('span')].map(s => s.textContent.trim()) : [];
        if (!spans.length) {
          const h1p = d.querySelector('h1')?.parentElement?.parentElement;
          spans = h1p ? [...h1p.querySelectorAll('span')].map(s => s.textContent.trim()).filter(t => /\$/.test(t)) : [];
        }
        const short = d.querySelector('.hh-product-short-description')?.innerText.replace(/\s+/g, ' ').trim() || '';
        return { url: u, status: r.status, name: h1, price_spans: spans, short };
      } catch (e) {
        return { url: u, error: String(e) };
      }
    };
    let i = 0;
    const worker = async () => {
      while (i < urls.length) {
        const res = await one(urls[i++]);
        window.__hhCap.results.push(res);
        window.__hhCap.done++;
      }
    };
    Promise.all([worker(), worker(), worker(), worker()])
      .then(() => { window.__hhCap.finished = true; });
    return 'started';
  };
  window.hhCapState = function () {
    return JSON.stringify(window.__hhCap || { done: 0, total: 0, results: [], finished: false });
  };
})();
