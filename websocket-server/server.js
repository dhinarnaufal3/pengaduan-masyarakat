// Menjalankan server WebSocket sendirian (opsional). Di aplikasi utama, modul
// realtime.js dipasang pada server frontend agar cukup satu domain.
import { createServer } from "node:http";
import { createRealtime, pengambilStatistik, terimaEvent } from "./realtime.js";

const PORT = Number(process.env.WS_PORT || 3001);
const API_URL = process.env.API_URL || "http://127.0.0.1:8000";
const KUNCI = process.env.INTERNAL_KEY || "";

let realtime;
const server = createServer((req, res) => {
  if (req.method === "POST" && req.url === "/internal/event") {
    return terimaEvent(req, res, realtime, KUNCI);
  }
  res.writeHead(404).end();
});
realtime = createRealtime(server, { ambilStatistik: pengambilStatistik(API_URL, KUNCI) });
server.listen(PORT, () => console.log(`WebSocket di ws://127.0.0.1:${PORT}/ws`));
