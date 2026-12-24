import path from "node:path";
import { fileURLToPath } from "node:url";
import dotenv from "dotenv";
import { createApp } from "./app.js";

const akar = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
dotenv.config({ path: path.join(akar, ".env"), quiet: true });

const PORT = Number(process.env.PORT || 3000);
const { server } = createApp({
  apiUrl: process.env.API_URL || "http://127.0.0.1:8000",
  internalKey: process.env.INTERNAL_KEY || "",
  trustProxy: process.env.TRUST_PROXY === "1",
});
server.listen(PORT, "0.0.0.0", () => console.log(`Buka http://127.0.0.1:${PORT}`));
