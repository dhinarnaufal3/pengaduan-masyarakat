import { createServer } from "node:http";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import WebSocket from "ws";
import { createApp } from "../app.js";

const REKAP = {
  total: 1, per_status: { DITERIMA: 1 }, per_kategori: { KEBERSIHAN: 1 },
  terbaru: [{ tanggal: "2026-12-23", kategori: "KEBERSIHAN", prioritas: "RENDAH",
    instansi: "<script>x</script>", status: "DITERIMA" }],
};
let api, web, alamat, hidup = true;

const dengar = server => new Promise(ok => server.listen(0, "127.0.0.1", () => ok(server.address().port)));

beforeAll(async () => {
  api = createServer((req, res) => {
    res.writeHead(hidup ? 200 : 500, { "Content-Type": "application/json" });
    res.end(JSON.stringify(req.url === "/api/statistik" ? REKAP
      : { kunci: req.headers["x-internal-key"] ?? null }));
  });
  const port = await dengar(api);
  web = createApp({ apiUrl: `http://127.0.0.1:${port}`, internalKey: "rahasia", interval: 100 });
  alamat = `127.0.0.1:${await dengar(web.server)}`;
});

afterAll(() => {
  web.realtime.tutup();
  web.server.close();
  api.close();
});

const ambil = (url, opsi) => fetch(`http://${alamat}${url}`, opsi);

function klien() {
  const ws = new WebSocket(`ws://${alamat}/ws`);
  const masuk = [];
  ws.on("message", m => masuk.push(JSON.parse(m)));
  const tunggu = async (syarat) => {
    for (let i = 0; i < 100; i++) {
      const p = masuk.find(syarat);
      if (p) return p;
      await new Promise(r => setTimeout(r, 20));
    }
    throw new Error("pesan tidak diterima");
  };
  return { ws, masuk, tunggu };
}

describe("SSR dan CSR", () => {
  it("SSR sudah berisi data dan aman dari XSS", async () => {
    const html = await (await ambil("/ssr")).text();
    expect(html).toContain("KEBERSIHAN");
    expect(html).not.toContain("<script>x");
  });

  it("CSR mengirim kerangka tanpa data", async () => {
    const html = await (await ambil("/csr")).text();
    expect(html).not.toContain("KEBERSIHAN");
    expect(html).toContain("Memuat");
  });

  it.each(["/", "/lacak", "/monitoring", "/admin"])("halaman %s terbuka", async url => {
    expect((await ambil(url)).status).toBe(200);
  });

  it("SSR tetap menjawab saat API gagal", async () => {
    hidup = false;
    expect((await ambil("/ssr")).status).toBe(503);
    hidup = true;
  });

  it("proxy membuang header internal dari luar", async () => {
    const d = await (await ambil("/api/x", { headers: { "X-Internal-Key": "palsu" } })).json();
    expect(d.kunci).toBeNull();
  });
});

describe("WebSocket", () => {
  it("menghitung pengguna online, push berkala, dan pesan bertimestamp", async () => {
    const a = klien();
    await a.tunggu(p => p.type === "online" && p.jumlah === 1);
    const b = klien();
    await a.tunggu(p => p.type === "online" && p.jumlah === 2);
    await a.tunggu(p => p.type === "tick" && p.data.total === 1);
    await b.tunggu(p => p.type === "tick");
    b.ws.send(JSON.stringify({ aksi: "segarkan" }));
    const p = await a.tunggu(x => x.type === "pesan" && x.teks.includes("diperbarui"));
    expect(p.teks).toMatch(/^\[\d\d:\d\d:\d\d\] Pengguna-2: /);
    a.masuk.length = 0;
    b.ws.close();
    await a.tunggu(x => x.type === "online" && x.jumlah === 1);
    a.ws.close();
  });

  it("event internal wajib memakai kunci", async () => {
    const isi = JSON.stringify({ type: "laporan_baru", kategori: "KEAMANAN", prioritas: "TINGGI" });
    expect((await ambil("/internal/event", { method: "POST", body: isi })).status).toBe(403);
    const a = klien();
    await a.tunggu(p => p.type === "halo");
    const r = await ambil("/internal/event", { method: "POST", body: isi, headers: { "X-Internal-Key": "rahasia" } });
    expect(r.status).toBe(204);
    await a.tunggu(p => p.type === "laporan_baru");
    a.ws.close();
  });
});
