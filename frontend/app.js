// Server frontend: SSR, halaman CSR, file statis, proxy API, dan WebSocket.
import { createServer, request as httpRequest } from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";
import express from "express";
import { createRealtime, pengambilStatistik, terimaEvent } from "../websocket-server/realtime.js";

const SRC = path.join(path.dirname(fileURLToPath(import.meta.url)), "src");
const HALAMAN = {
  "/": ["beranda", "Buat Laporan"],
  "/lacak": ["lacak", "Lacak Laporan"],
  "/csr": ["csr", "Data Publik (CSR)"],
  "/monitoring": ["monitoring", "Monitoring"],
  "/admin": ["admin", "Panel Petugas"],
};

export function createApp({ apiUrl, internalKey = "", trustProxy = false, interval = 5000 }) {
  const app = express();
  const server = createServer(app);
  const ambilStatistik = pengambilStatistik(apiUrl, internalKey);
  const realtime = createRealtime(server, { ambilStatistik, interval });

  app.disable("x-powered-by");
  if (trustProxy) app.set("trust proxy", 1);
  app.set("view engine", "ejs");
  app.set("views", [path.join(SRC, "pages"), path.join(SRC, "components")]);
  app.use((req, res, next) => {
    res.set({ "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
      "Referrer-Policy": "same-origin" });
    next();
  });
  app.use("/static", express.static(path.join(SRC, "styles")),
    express.static(path.join(SRC, "services")));

  app.post("/internal/event", (req, res) => terimaEvent(req, res, realtime, internalKey));

  // Semua permintaan API diteruskan ke FastAPI (satu asal, jadi cookie aman)
  app.use(["/api", "/docs", "/openapi.json"], (req, res) => {
    const tujuan = new URL(apiUrl);
    const headers = { ...req.headers, "x-forwarded-for": req.ip, "x-forwarded-proto": req.protocol };
    delete headers["x-internal-key"];
    const terusan = httpRequest({
      host: tujuan.hostname, port: tujuan.port, method: req.method,
      path: req.originalUrl, headers,
    }, jawab => {
      res.writeHead(jawab.statusCode, jawab.headers);
      jawab.pipe(res);
    });
    terusan.on("error", () => {
      if (!res.headersSent) res.status(502).json({ detail: "Layanan API sedang tidak tersedia." });
    });
    req.pipe(terusan);
  });

  for (const [url, [aktif, judul]] of Object.entries(HALAMAN)) {
    app.get(url, (req, res) => res.render(aktif, { aktif, judul }));
  }

  // SSR: data diambil di server, HTML sudah lengkap saat tiba di browser
  app.get("/ssr", async (req, res) => {
    const rekap = await ambilStatistik().catch(() => null);
    res.status(rekap ? 200 : 503).render("ssr", { aktif: "ssr", judul: "Data Publik (SSR)", rekap });
  });

  app.use((req, res) => res.status(404).send("Halaman tidak ditemukan."));
  return { app, server, realtime };
}
