const form = document.getElementById("form-laporan");
const hasil = document.getElementById("hasil");

const pilih = document.getElementById("foto");
const pratinjau = document.getElementById("pratinjau");
let foto = null;

function hapusFoto() {
  foto = null;
  pilih.value = "";
  pratinjau.hidden = true;
}
pratinjau.querySelector("button").addEventListener("click", hapusFoto);

// Gambar diperkecil di browser: hemat kuota, dan data lokasi (EXIF) ikut terbuang
async function perkecil(berkas) {
  const gambar = await createImageBitmap(berkas);
  const skala = Math.min(1, 1280 / Math.max(gambar.width, gambar.height));
  const kanvas = document.createElement("canvas");
  kanvas.width = Math.round(gambar.width * skala);
  kanvas.height = Math.round(gambar.height * skala);
  const k = kanvas.getContext("2d");
  k.fillStyle = "#fff";
  k.fillRect(0, 0, kanvas.width, kanvas.height);
  k.drawImage(gambar, 0, 0, kanvas.width, kanvas.height);
  return kanvas.toDataURL("image/jpeg", 0.8);
}

let memproses = Promise.resolve();
pilih.addEventListener("change", () => {
  const berkas = pilih.files[0];
  if (!berkas) return hapusFoto();
  memproses = perkecil(berkas).then(url => {
    foto = url;
    pratinjau.querySelector("img").src = url;
    pratinjau.hidden = false;
  }).catch(() => {
    hapusFoto();
    hasil.replaceChildren(el("p", "Foto tidak bisa dibaca. Pakai JPG, PNG, atau WEBP.", "galat"));
  });
});

form.addEventListener("submit", async e => {
  e.preventDefault();
  const tombol = form.querySelector("button");
  tombol.disabled = true;
  tombol.textContent = "Mengirim…";
  hasil.replaceChildren();
  try {
    await memproses;
    const d = await api("/api/laporan", {
      method: "POST", body: JSON.stringify({ ...Object.fromEntries(new FormData(form)), ...(foto && { foto }) }),
    });
    const kotak = el("div", undefined, "sukses");
    kotak.append(el("p", "Laporan terkirim. Simpan kode tiket ini:"), el("strong", d.kode, "tiket"),
      el("p", `${d.kategori} · prioritas ${d.prioritas} · diteruskan ke ${d.instansi}`),
      el("p", `Dianalisis oleh: ${d.sumber_analisis}`, "redup"));
    hasil.append(kotak);
    form.reset();
    hapusFoto();
  } catch (err) {
    hasil.append(el("p", err.message, "galat"));
  } finally {
    tombol.disabled = false;
    tombol.textContent = "Kirim laporan";
  }
});
