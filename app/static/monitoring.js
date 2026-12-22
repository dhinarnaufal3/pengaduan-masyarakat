const $ = id => document.getElementById(id);

function statistik(r) {
  $("total").textContent = r.total;
  const maks = Math.max(1, ...Object.values(r.per_kategori));
  $("kategori").replaceChildren(...Object.entries(r.per_kategori).map(([nama, n]) => {
    const baris = el("div", undefined, "batang");
    const bar = el("i");
    bar.style.width = `${(n / maks) * 100}%`;
    baris.append(el("span", `${nama} (${n})`), bar);
    return baris;
  }));
}

async function muatLog() {
  try {
    const m = await api("/api/monitoring");
    $("request").textContent = m.total_request;
    $("unik").textContent = m.pengunjung_unik;
    $("mode").textContent = m.mode_ai;
    $("status").textContent = Object.entries(m.frekuensi_status)
      .map(([s, n]) => `${s}: ${n} request  ${m.endpoint_per_status[s].join(", ")}`).join("\n");
    $("kejadian").textContent = m.kejadian.map(k => JSON.stringify(k)).join("\n") || "Belum ada kejadian.";
  } catch (_) { /* dicoba lagi pada tick berikutnya */ }
}

let kosong = true;
function sambung() {
  // wss dipakai otomatis saat situs berjalan di HTTPS
  const ws = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`);
  ws.onopen = () => { $("koneksi").textContent = "Terhubung lewat WebSocket."; muatLog(); };
  ws.onclose = () => { $("koneksi").textContent = "Terputus. Menyambung ulang…"; setTimeout(sambung, 3000); };
  ws.onmessage = e => {
    const p = JSON.parse(e.data);
    if (p.type === "online") $("online").textContent = p.jumlah;
    if (p.type === "statistik") { statistik(p.data); muatLog(); }
    if (p.type === "tick") { $("koneksi").textContent = `Server push terakhir: ${new Date(p.waktu).toLocaleTimeString("id-ID")}`; muatLog(); }
    if (p.type === "laporan_baru") {
      if (kosong) { $("masuk").replaceChildren(); kosong = false; }
      $("masuk").prepend(el("li", `${new Date().toLocaleTimeString("id-ID")} · ${p.kategori} · prioritas ${p.prioritas}`));
    }
  };
}
sambung();
// Tetap tampilkan data walaupun WebSocket belum tersambung
api("/api/statistik").then(statistik).catch(() => {});
muatLog();
