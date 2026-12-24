(async () => {
  const angka = document.getElementById("angka");
  try {
    const r = await api("/api/statistik");
    const kartu = (nilai, nama) => {
      const k = el("div", undefined, "kartu");
      k.append(el("b", nilai), document.createTextNode(nama));
      return k;
    };
    angka.replaceChildren(kartu(r.total, "Total laporan"),
      ...["Diterima", "Diproses", "Selesai", "Ditolak"].map(s => kartu(r.per_status[s.toUpperCase()] || 0, s)));
    const tbody = document.getElementById("daftar");
    for (const l of r.terbaru) {
      const tr = el("tr");
      for (const v of [l.tanggal, l.kategori, l.prioritas, l.instansi]) tr.append(el("td", v));
      const td = el("td");
      td.append(el("span", l.status, `label ${l.status}`));
      tr.append(td);
      tbody.append(tr);
    }
    if (!r.terbaru.length) {
      const td = el("td", "Belum ada laporan.");
      td.colSpan = 5;
      tbody.append(el("tr"));
      tbody.firstChild.append(td);
    }
  } catch (err) {
    angka.replaceChildren(el("p", err.message, "galat"));
  }
})();
