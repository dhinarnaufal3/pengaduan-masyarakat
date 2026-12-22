document.getElementById("form-lacak").addEventListener("submit", async e => {
  e.preventDefault();
  const hasil = document.getElementById("hasil");
  hasil.replaceChildren();
  const kode = new FormData(e.target).get("kode").trim();
  try {
    const d = await api(`/api/laporan/${encodeURIComponent(kode)}`);
    const kartu = el("section", undefined, "kartu");
    const urut = el("ol", undefined, "linimasa");
    for (const r of d.riwayat) {
      const li = el("li");
      li.append(el("span", r.status, `label ${r.status}`), el("p", r.catatan),
        el("small", new Date(r.waktu).toLocaleString("id-ID")));
      urut.append(li);
    }
    kartu.append(el("h2", d.judul), el("p", `${d.kategori} · prioritas ${d.prioritas} · ${d.instansi}`), urut);
    hasil.append(kartu);
  } catch (err) {
    hasil.append(el("p", err.message, "galat"));
  }
});
