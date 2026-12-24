// Pembantu bersama. textContent dipakai agar input warga tidak dijalankan sebagai HTML (anti XSS).
function el(tag, teks, kelas) {
  const e = document.createElement(tag);
  if (teks !== undefined) e.textContent = teks;
  if (kelas) e.className = kelas;
  return e;
}

async function api(url, opsi = {}) {
  const res = await fetch(url, {
    ...opsi,
    headers: { "Content-Type": "application/json", ...(opsi.headers || {}) },
  });
  const data = res.status === 204 ? {} : await res.json().catch(() => ({}));
  if (!res.ok) {
    const d = data.detail;
    const pesan = Array.isArray(d) ? d.map(x => `${x.loc.at(-1)}: ${x.msg}`).join("; ") : d;
    throw Object.assign(new Error(pesan || `Permintaan gagal (${res.status})`), { status: res.status });
  }
  return data;
}

// Modul 10: ukur FCP dan LCP langsung di browser
function tampilkanMetrik(id, ms) {
  const e = document.getElementById(id);
  if (e) e.textContent = `${Math.round(ms)} ms`;
}
if (window.PerformanceObserver) {
  new PerformanceObserver(list => {
    for (const p of list.getEntries())
      if (p.name === "first-contentful-paint") tampilkanMetrik("fcp", p.startTime);
  }).observe({ type: "paint", buffered: true });
  try {
    new PerformanceObserver(list => {
      tampilkanMetrik("lcp", list.getEntries().at(-1).startTime);
    }).observe({ type: "largest-contentful-paint", buffered: true });
  } catch (_) { /* browser tidak mendukung LCP */ }
}
