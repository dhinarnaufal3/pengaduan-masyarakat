// WebSocket: jumlah pengguna online, pesan bertimestamp, dan server push berkala.
import { timingSafeEqual } from "node:crypto";
import { WebSocketServer } from "ws";

export const PESAN_AKSI = {
  pantau: "Sedang memantau dashboard.",
  segarkan: "Data berhasil diperbarui.",
};

export function jam(tanggal = new Date()) {
  return tanggal.toLocaleTimeString("en-GB", { timeZone: "Asia/Makassar", hour12: false });
}

export function kunciCocok(diterima, kunci) {
  const a = Buffer.from(String(diterima ?? ""));
  const b = Buffer.from(kunci ?? "");
  return b.length > 0 && a.length === b.length && timingSafeEqual(a, b);
}

export function createRealtime(server, { ambilStatistik = async () => null, interval = 5000 } = {}) {
  const wss = new WebSocketServer({ server, path: "/ws", maxPayload: 256 });
  const riwayat = [];
  let nomor = 0;

  function siarkan(pesan) {
    const teks = JSON.stringify(pesan);
    for (const ws of wss.clients) if (ws.readyState === ws.OPEN) ws.send(teks);
  }

  function catat(pengirim, isi) {
    const teks = `[${jam()}] ${pengirim}: ${isi}`;
    riwayat.push(teks);
    if (riwayat.length > 30) riwayat.shift();
    siarkan({ type: "pesan", teks });
  }

  const kirimOnline = () => siarkan({ type: "online", jumlah: wss.clients.size });

  wss.on("connection", ws => {
    const nama = `Pengguna-${++nomor}`;
    let terakhir = 0;
    ws.send(JSON.stringify({ type: "halo", nama, riwayat }));
    kirimOnline();
    catat(nama, "Terhubung.");
    ambilStatistik().then(data => data && ws.send(JSON.stringify({ type: "statistik", data })))
      .catch(() => {});

    // Klien hanya boleh memilih pesan yang sudah disediakan (tidak ada teks bebas)
    ws.on("message", mentah => {
      try {
        const { aksi } = JSON.parse(mentah);
        if (Object.hasOwn(PESAN_AKSI, aksi) && Date.now() - terakhir > 1000) {
          terakhir = Date.now();
          catat(nama, PESAN_AKSI[aksi]);
        }
      } catch { /* pesan rusak diabaikan */ }
    });
    ws.on("error", () => {});
    ws.on("close", () => {
      kirimOnline();
      catat(nama, "Keluar.");
    });
  });

  // Server push setiap 5 detik tanpa diminta klien
  const timer = setInterval(async () => {
    if (!wss.clients.size) return;
    const data = await ambilStatistik().catch(() => null);
    siarkan({ type: "tick", waktu: new Date().toISOString(), online: wss.clients.size, data });
  }, interval);

  /** Kejadian yang dikirim backend Python. */
  function terima(pesan) {
    if (pesan.type === "laporan_baru") {
      siarkan(pesan);
      catat("Sistem", `Laporan baru masuk (${pesan.kategori}, prioritas ${pesan.prioritas}).`);
    } else if (pesan.type === "statistik") {
      siarkan(pesan);
      catat("Sistem", "Data berhasil diperbarui.");
    }
  }

  function tutup() {
    clearInterval(timer);
    for (const ws of wss.clients) ws.terminate();
    wss.close();
  }

  return { terima, tutup, wss };
}

/** Handler POST /internal/event, hanya menerima pemanggil yang tahu INTERNAL_KEY. */
export function terimaEvent(req, res, realtime, kunci) {
  if (!kunciCocok(req.headers["x-internal-key"], kunci)) return res.writeHead(403).end();
  let isi = "";
  req.on("data", c => {
    isi += c;
    if (isi.length > 20_000) req.destroy();
  });
  req.on("end", () => {
    try {
      realtime.terima(JSON.parse(isi));
      res.writeHead(204).end();
    } catch {
      res.writeHead(400).end();
    }
  });
}

export function pengambilStatistik(apiUrl, kunci) {
  return async () => {
    const res = await fetch(`${apiUrl}/api/statistik`, {
      headers: { "X-Internal-Key": kunci }, signal: AbortSignal.timeout(4000),
    });
    return res.ok ? res.json() : null;
  };
}
