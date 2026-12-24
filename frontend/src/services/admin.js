const $ = id => document.getElementById(id);
const pesan = $("pesan");
const dialog = $("lihat");
const isi = $("isi");
const LANJUT = { DITERIMA: ["DIPROSES", "DITOLAK"], DIPROSES: ["SELESAI", "DITOLAK"], SELESAI: [], DITOLAK: [] };
let saya = null;
let tab = "dashboard";

const kirim = (url, method, data) => api(url, { method, ...(data && { body: JSON.stringify(data) }) });

async function aman(aksi) {
  try {
    await aksi();
  } catch (err) {
    if (err.status === 401) keLogin();
    pesan.textContent = err.message;
  }
}

function tombol(teks, aksi, kelas) {
  const b = el("button", teks, kelas);
  b.type = "button";
  b.onclick = () => aman(aksi);
  return b;
}

function input(label, nilai = "", opsi = {}) {
  const l = el("label", label);
  const i = document.createElement(opsi.tag || "input");
  Object.assign(i, opsi.atribut || {});
  if (opsi.pilihan) i.append(...opsi.pilihan.map(p => Object.assign(el("option", p), { value: p })));
  i.value = nilai;
  l.append(i);
  return [l, i];
}

function tabel(judul, baris) {
  const t = el("table");
  const kepala = el("tr");
  kepala.append(...judul.map(j => el("th", j)));
  t.append(kepala, ...baris.map(sel => {
    const tr = el("tr");
    tr.append(...sel.map(s => {
      const td = el("td");
      td.append(s instanceof Node ? s : String(s ?? "-"));
      return td;
    }));
    return tr;
  }));
  const wadah = el("div", undefined, "gulir");
  wadah.append(t);
  return wadah;
}

function angka(daftar) {
  const g = el("div", undefined, "angka");
  g.append(...daftar.map(([nilai, nama]) => {
    const k = el("div", undefined, "kartu");
    k.append(el("b", nilai), nama);
    return k;
  }));
  return g;
}

function fotoBukti(kode) {
  const b = el("button", undefined, "bukti");
  b.type = "button";
  b.setAttribute("aria-label", "Perbesar foto bukti");
  const img = el("img");
  img.src = `/api/admin/laporan/${kode}/foto`;
  img.alt = `Foto bukti ${kode}`;
  img.loading = "lazy";
  b.onclick = () => { dialog.querySelector("img").src = img.src; dialog.showModal(); };
  b.append(img);
  return b;
}

// ---------- Detail satu laporan ----------
async function isiDetail(wadah, kode) {
  const [d, kategori] = await Promise.all([
    api(`/api/admin/laporan/${kode}`), api("/api/admin/kategori")]);
  const urut = el("ol", undefined, "linimasa");
  for (const r of d.riwayat) {
    urut.append(el("li", `${new Date(r.waktu).toLocaleString("id-ID")} · ${r.status} · ${r.catatan}`));
  }
  const nilai = d.evaluasi.map(e => el("p",
    `Grade ${e.grade} · kemiripan ${e.similarity_score} · ${e.notes} (${e.sumber}${e.dari_cadangan ? ", cadangan" : ""})`));
  wadah.replaceChildren(el("h2", "Riwayat status"), urut, el("h2", "Penilaian AI"),
    ...(nilai.length ? nilai : [el("p", "Belum dinilai.", "redup")]),
    tombol("Nilai dengan AI", async () => {
      await kirim(`/api/admin/laporan/${kode}/evaluasi`, "POST");
      await isiDetail(wadah, kode);
    }, "kedua kecil"));

  if (LANJUT[d.status].length) {
    const [l1, judul] = input("Judul", d.judul);
    const [l2, teks] = input("Isi", d.isi, { tag: "textarea", atribut: { rows: 4 } });
    const [l3, lokasi] = input("Lokasi", d.lokasi);
    const [l4, kat] = input("Kategori", d.kategori, { tag: "select", pilihan: kategori.map(k => k.kode) });
    const [l5, pri] = input("Prioritas", d.prioritas, { tag: "select", pilihan: ["RENDAH", "SEDANG", "TINGGI"] });
    wadah.append(el("h2", "Ubah data"), l1, l2, l3, l4, l5, tombol("Simpan perubahan", async () => {
      await kirim(`/api/admin/laporan/${kode}`, "PUT", {
        judul: judul.value, isi: teks.value, lokasi: lokasi.value, kategori: kat.value, prioritas: pri.value,
      });
      pesan.textContent = `${kode} diperbarui.`;
      await muat();
    }, "kecil"));
  }
}

function kartu(l) {
  const k = el("section", undefined, "kartu");
  k.append(el("span", l.status, `label ${l.status}`), el("h2", l.judul),
    el("p", `${l.kode} · ${l.kategori} · ${l.prioritas} · analisis: ${l.sumber_analisis}`, "redup"),
    el("p", l.isi), el("p", `${l.lokasi} · ${l.nama} (${l.kontak})`));
  k.append(l.ada_foto ? fotoBukti(l.kode) : el("p", "Tanpa foto bukti.", "redup"));

  const aksi = el("div", undefined, "baris");
  if (LANJUT[l.status].length) {
    const catatan = el("input");
    catatan.placeholder = "Catatan tindak lanjut";
    catatan.setAttribute("aria-label", "Catatan tindak lanjut");
    aksi.append(catatan, ...LANJUT[l.status].map(s => tombol(s, async () => {
      await kirim(`/api/admin/laporan/${l.kode}`, "PATCH", { status: s, catatan: catatan.value });
      pesan.textContent = `${l.kode} diubah ke ${s}.`;
      await muat();
    })));
  } else {
    aksi.append(tombol(l.diarsipkan ? "Pulihkan dari arsip" : "Arsipkan", async () => {
      await kirim(`/api/admin/laporan/${l.kode}/arsip`, "PATCH", { diarsipkan: !l.diarsipkan });
      pesan.textContent = `${l.kode} ${l.diarsipkan ? "dipulihkan" : "diarsipkan"}.`;
      await muat();
    }, "kedua"));
  }
  if (saya.role === "ADMIN") {
    aksi.append(tombol("Hapus", async () => {
      if (!confirm(`Hapus permanen ${l.kode}?`)) return;
      await kirim(`/api/admin/laporan/${l.kode}`, "DELETE");
      pesan.textContent = `${l.kode} dihapus.`;
      await muat();
    }, "bahaya"));
  }

  const rinci = el("details");
  const badan = el("div");
  rinci.append(el("summary", "Detail lengkap"), badan);
  rinci.addEventListener("toggle", () => { if (rinci.open) aman(() => isiDetail(badan, l.kode)); });
  k.append(aksi, rinci);
  return k;
}

// ---------- Tab ----------
const TAB = {
  async dashboard(data) {
    const hitung = s => data.filter(l => l.status === s).length;
    const bagian = [angka([[data.length, "Total laporan"],
      ...["DITERIMA", "DIPROSES", "SELESAI", "DITOLAK"].map(s => [hitung(s), s]),
      [data.filter(l => l.prioritas === "TINGGI").length, "Prioritas tinggi"]])];

    const ekspor = el("div", undefined, "kartu");
    ekspor.append(el("h2", "Laporan"));
    for (const f of ["csv", "json"]) {
      const a = el("a", `Unduh ${f.toUpperCase()}`);
      a.href = `/api/admin/ekspor?format=${f}`;
      ekspor.append(a, " ");
    }
    bagian.push(ekspor);

    if (saya.role === "ADMIN") {
      const [l, pilih] = input("Simulasi AI (untuk demo retry dan fallback)", (await api("/api/monitoring")).mode_ai,
        { tag: "select", pilihan: ["normal", "tidak_stabil", "mati", "json_rusak"] });
      pilih.onchange = () => aman(async () => {
        await kirim("/api/admin/simulasi-ai", "POST", { mode: pilih.value });
        pesan.textContent = `Mode AI: ${pilih.value}`;
      });
      const k = el("div", undefined, "kartu");
      k.append(l);
      bagian.push(k);
    }
    return bagian;
  },

  async aktif(data) {
    const tampil = data.filter(l => !l.diarsipkan);
    return tampil.length ? tampil.map(kartu) : [el("p", "Tidak ada laporan aktif.", "redup")];
  },

  async arsip(data) {
    const tampil = data.filter(l => l.diarsipkan);
    return tampil.length ? tampil.map(kartu) : [el("p", "Arsip masih kosong.", "redup")];
  },

  async kategori() {
    const daftar = await api("/api/admin/kategori");
    const admin = saya.role === "ADMIN";
    const baris = daftar.map(k => {
      if (!admin) return [k.kode, k.instansi];
      const i = Object.assign(el("input"), { value: k.instansi });
      i.setAttribute("aria-label", `Instansi ${k.kode}`);
      const aksi = el("div", undefined, "baris");
      aksi.append(tombol("Simpan", async () => {
        await kirim(`/api/admin/kategori/${k.id}`, "PUT", { instansi: i.value });
        pesan.textContent = `${k.kode} disimpan.`;
      }, "kecil"), tombol("Hapus", async () => {
        if (!confirm(`Hapus kategori ${k.kode}?`)) return;
        await kirim(`/api/admin/kategori/${k.id}`, "DELETE");
        await muat();
      }, "bahaya kecil"));
      return [k.kode, i, aksi];
    });
    const bagian = [tabel(admin ? ["Kode", "Instansi", "Aksi"] : ["Kode", "Instansi"], baris)];
    if (admin) {
      const form = el("div", undefined, "kartu");
      const [l1, kode] = input("Kode (huruf besar)", "");
      const [l2, instansi] = input("Instansi", "");
      form.append(el("h2", "Tambah kategori"), l1, l2, tombol("Tambah", async () => {
        await kirim("/api/admin/kategori", "POST", { kode: kode.value, instansi: instansi.value });
        await muat();
      }));
      bagian.push(form);
    }
    return bagian;
  },

  async akun() {
    const daftar = await api("/api/admin/users");
    const baris = daftar.map(u => {
      const nama = Object.assign(el("input"), { value: u.nama });
      const [, role] = input("", u.role, { tag: "select", pilihan: ["ADMIN", "PETUGAS"] });
      const aktif = Object.assign(el("input"), { type: "checkbox", checked: u.aktif });
      const sandi = Object.assign(el("input"), { type: "password", placeholder: "Tidak diubah", autocomplete: "new-password" });
      nama.setAttribute("aria-label", "Nama");
      role.setAttribute("aria-label", "Peran");
      aktif.setAttribute("aria-label", "Aktif");
      sandi.setAttribute("aria-label", "Password baru");
      const aksi = el("div", undefined, "baris");
      aksi.append(tombol("Simpan", async () => {
        await kirim(`/api/admin/users/${u.id}`, "PUT", {
          nama: nama.value, role: role.value, aktif: aktif.checked, ...(sandi.value && { password: sandi.value }),
        });
        pesan.textContent = `Akun ${u.username} disimpan.`;
      }, "kecil"), tombol("Hapus", async () => {
        if (!confirm(`Hapus akun ${u.username}?`)) return;
        await kirim(`/api/admin/users/${u.id}`, "DELETE");
        await muat();
      }, "bahaya kecil"));
      return [u.username, nama, role, aktif, sandi, aksi];
    });
    const form = el("div", undefined, "kartu");
    const [l1, username] = input("Username", "");
    const [l2, nama] = input("Nama", "");
    const [l3, sandi] = input("Password (minimal 8)", "", { atribut: { type: "password", autocomplete: "new-password" } });
    const [l4, role] = input("Peran", "PETUGAS", { tag: "select", pilihan: ["PETUGAS", "ADMIN"] });
    form.append(el("h2", "Tambah akun"), l1, l2, l3, l4, tombol("Tambah", async () => {
      await kirim("/api/admin/users", "POST",
        { username: username.value, nama: nama.value, password: sandi.value, role: role.value });
      pesan.textContent = "Akun dibuat.";
      await muat();
    }));
    return [tabel(["Username", "Nama", "Peran", "Aktif", "Password baru", "Aksi"], baris), form];
  },

  async audit() {
    const d = await api("/api/admin/audit?limit=100");
    const r = d.ringkasan;
    return [
      angka([[r.total_request, "Total request"], [r.ip_unik, "IP unik"],
        ...Object.entries(r.frekuensi_status).map(([s, n]) => [n, `Status ${s}`])]),
      el("h2", "Endpoint per status"),
      tabel(["Status", "Endpoint"], Object.entries(r.endpoint_per_status).map(([s, e]) => [s, e.join(", ")])),
      el("h2", "Riwayat aktivitas (100 terbaru)"),
      tabel(["Waktu", "IP", "Method", "Endpoint", "Status", "ID akun"], d.riwayat.map(x =>
        [new Date(x.waktu).toLocaleString("id-ID"), x.ip_address, x.method, x.endpoint, x.status_code, x.user_id])),
    ];
  },
};

async function muat() {
  const data = await api("/api/admin/laporan");
  $("n-aktif").textContent = `(${data.filter(l => !l.diarsipkan).length})`;
  $("n-arsip").textContent = `(${data.filter(l => l.diarsipkan).length})`;
  isi.replaceChildren(...await TAB[tab](data));
}

function keLogin() {
  saya = null;
  isi.replaceChildren();
  $("panel").hidden = true;
  $("form-login").hidden = false;
}

async function masuk(user) {
  saya = user;
  tab = "dashboard";
  $("form-login").hidden = true;
  $("panel").hidden = false;
  $("siapa").textContent = `Masuk sebagai ${user.nama} (${user.role})`;
  for (const b of document.querySelectorAll(".tab button")) {
    b.hidden = b.hasAttribute("data-admin") && user.role !== "ADMIN";
    b.setAttribute("aria-pressed", b.dataset.tab === tab);
  }
  await muat();
}

for (const b of document.querySelectorAll(".tab button")) {
  b.addEventListener("click", () => aman(async () => {
    tab = b.dataset.tab;
    pesan.textContent = "";
    document.querySelectorAll(".tab button").forEach(x => x.setAttribute("aria-pressed", x === b));
    await muat();
  }));
}

$("form-login").addEventListener("submit", e => {
  e.preventDefault();
  aman(async () => {
    const user = await kirim("/api/auth/login", "POST", Object.fromEntries(new FormData(e.target)));
    e.target.reset();
    pesan.textContent = "Berhasil masuk.";
    await masuk(user);
  });
});

$("keluar").addEventListener("click", () => aman(async () => {
  await kirim("/api/auth/logout", "POST");
  keLogin();
  pesan.textContent = "Sudah keluar.";
}));

// Sesi yang masih berlaku dipakai lagi setelah halaman dimuat ulang
api("/api/auth/me").then(u => aman(() => masuk(u))).catch(() => {});
