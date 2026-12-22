let token = "";
let lihatArsip = false;
const pesan = document.getElementById("pesan");
const dialog = document.getElementById("lihat");
const LANJUT = { DITERIMA: ["DIPROSES", "DITOLAK"], DIPROSES: ["SELESAI", "DITOLAK"], SELESAI: [], DITOLAK: [] };
const admin = (url, opsi = {}) => api(url, { ...opsi, headers: { "X-Admin-Token": token } });
let alamatFoto = [];

function tombol(teks, aksi, kelas) {
  const b = el("button", teks, kelas);
  b.type = "button";
  b.onclick = async () => {
    try { await aksi(); } catch (err) { pesan.textContent = err.message; }
  };
  return b;
}

// Foto diambil dengan fetch karena tag <img> tidak bisa mengirim token
async function muatFoto(kode, wadah) {
  const res = await fetch(`/api/admin/laporan/${kode}/foto`, { headers: { "X-Admin-Token": token } });
  if (!res.ok) return wadah.append(el("p", "Foto gagal dimuat.", "redup"));
  const url = URL.createObjectURL(await res.blob());
  alamatFoto.push(url);
  const img = el("img");
  img.src = url;
  img.alt = `Foto bukti ${kode}`;
  const b = tombol("", () => { dialog.querySelector("img").src = url; dialog.showModal(); }, "bukti");
  b.setAttribute("aria-label", "Perbesar foto bukti");
  b.append(img);
  wadah.append(b);
}

function kartu(l) {
  const k = el("section", undefined, "kartu");
  const wadah = el("div");
  k.append(el("span", l.status, `label ${l.status}`), el("h2", l.judul),
    el("p", `${l.kode} · ${l.kategori} · ${l.prioritas} · analisis: ${l.sumber_analisis}`, "redup"),
    el("p", l.isi), el("p", `${l.lokasi} · ${l.nama} (${l.kontak})`), wadah);
  if (l.ada_foto) muatFoto(l.kode, wadah);
  else wadah.append(el("p", "Tanpa foto bukti.", "redup"));

  const aksi = el("div", undefined, "baris");
  if (LANJUT[l.status].length) {
    const catatan = el("input");
    catatan.placeholder = "Catatan tindak lanjut";
    catatan.setAttribute("aria-label", "Catatan tindak lanjut");
    aksi.append(catatan, ...LANJUT[l.status].map(s => tombol(s, async () => {
      await admin(`/api/admin/laporan/${l.kode}`, {
        method: "PATCH", body: JSON.stringify({ status: s, catatan: catatan.value }),
      });
      pesan.textContent = `${l.kode} diubah ke ${s}.`;
      await muat();
    })));
  } else {
    aksi.append(tombol(l.diarsipkan ? "Pulihkan dari arsip" : "Arsipkan", async () => {
      await admin(`/api/admin/laporan/${l.kode}/arsip`, {
        method: "PATCH", body: JSON.stringify({ diarsipkan: !l.diarsipkan }),
      });
      pesan.textContent = `${l.kode} ${l.diarsipkan ? "dipulihkan" : "diarsipkan"}.`;
      await muat();
    }, "kedua"));
  }
  k.append(aksi);
  return k;
}

async function muat() {
  const data = await admin("/api/admin/laporan");
  document.getElementById("panel").hidden = false;
  document.getElementById("n-aktif").textContent = `(${data.filter(l => !l.diarsipkan).length})`;
  document.getElementById("n-arsip").textContent = `(${data.filter(l => l.diarsipkan).length})`;
  alamatFoto.forEach(URL.revokeObjectURL);
  alamatFoto = [];
  const tampil = data.filter(l => l.diarsipkan === lihatArsip);
  const daftar = document.getElementById("daftar");
  daftar.replaceChildren(...tampil.map(kartu));
  if (!tampil.length) daftar.append(el("p", lihatArsip ? "Arsip masih kosong." : "Tidak ada laporan aktif.", "redup"));
}

for (const b of document.querySelectorAll(".tab button")) {
  b.addEventListener("click", async () => {
    lihatArsip = b.dataset.arsip === "1";
    document.querySelectorAll(".tab button").forEach(x => x.setAttribute("aria-pressed", x === b));
    try { await muat(); } catch (err) { pesan.textContent = err.message; }
  });
}

document.getElementById("form-token").addEventListener("submit", async e => {
  e.preventDefault();
  token = new FormData(e.target).get("token");
  try { await muat(); pesan.textContent = "Berhasil masuk."; }
  catch (err) { pesan.textContent = err.message; }
});

document.getElementById("simulasi").addEventListener("change", async e => {
  try {
    await admin("/api/admin/simulasi-ai", { method: "POST", body: JSON.stringify({ mode: e.target.value }) });
    pesan.textContent = `Mode AI: ${e.target.value}`;
  } catch (err) { pesan.textContent = err.message; }
});
