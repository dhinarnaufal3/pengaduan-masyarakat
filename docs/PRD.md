# Project Requirement Document — SuaraWarga

## 1. Nama aplikasi
SuaraWarga, sistem pengaduan masyarakat.

## 2. Latar belakang
Warga sering melaporkan jalan rusak, sampah, gangguan keamanan, atau pelayanan lambat lewat
jalur yang tidak tercatat. Akibatnya laporan sulit diteruskan dan sulit dilacak.

## 3. Permasalahan
1. Laporan tidak terdata dan bisa dilaporkan berulang.
2. Warga tidak tahu perkembangan laporannya.
3. Petugas harus memilah sendiri instansi tujuan.
4. Publik tidak punya gambaran rekap penanganan.

## 4. Tujuan pengembangan
Menyediakan satu tempat untuk mengirim, mengelompokkan, menindaklanjuti, melacak, dan merekap
pengaduan.

## 5. Target pengguna
| Peran | Kebutuhan |
|---|---|
| Warga | Melapor tanpa akun, menyertakan foto, melacak dengan kode tiket |
| Petugas | Login, menindaklanjuti, mengarsipkan, menilai kelengkapan, mengekspor |
| Admin | Semua hak petugas, ditambah akun, kategori, hapus data, audit log |

## 6. Functional Requirements
| Kode | Kebutuhan |
|---|---|
| FR-01 | Warga mengirim laporan (nama, nomor HP, judul, lokasi, isi, foto opsional) |
| FR-02 | Sistem membuat kode tiket dari UUID |
| FR-03 | Sistem menentukan kategori, prioritas, dan instansi secara otomatis |
| FR-04 | Laporan yang sangat mirip di lokasi sama dan masih ditangani ditolak |
| FR-05 | Warga melacak status dan riwayat tanpa melihat data pribadi |
| FR-06 | Login dan logout untuk Admin dan Petugas |
| FR-07 | CRUD laporan, kategori, dan akun sesuai peran |
| FR-08 | Status: DITERIMA → DIPROSES → SELESAI, atau DITOLAK |
| FR-09 | Arsip dan pemulihan untuk laporan yang sudah berakhir |
| FR-10 | Penilaian kelengkapan laporan (GradingSummary) |
| FR-11 | Retry dan fallback saat layanan AI gagal |
| FR-12 | Dashboard, ekspor CSV/JSON, halaman data publik SSR dan CSR |
| FR-13 | Monitoring real-time: pengguna online, pesan, server push 5 detik |
| FR-14 | Audit log ke database dan file JSON |

## 7. Non-Functional Requirements
| Kode | Kebutuhan |
|---|---|
| NFR-01 | Keamanan: password di-hash (scrypt), cookie HttpOnly dan SameSite=Strict, otorisasi per peran |
| NFR-02 | Privasi: nama, kontak, dan foto tidak tampil di halaman publik; kode tiket tidak masuk log |
| NFR-03 | Keandalan: gangguan AI atau monitoring tidak menggagalkan pengiriman laporan |
| NFR-04 | Portabilitas: berjalan dengan Docker di lokal dan Railway |
| NFR-05 | Responsif di layar ponsel |
| NFR-06 | Pengujian otomatis lewat GitHub Actions |

## 8. Ruang lingkup
Pengaduan warga, tindak lanjut petugas, rekap publik, monitoring, dan administrasi dasar.

## 9. Batasan sistem
- Warga tidak memiliki akun; kode tiket adalah satu-satunya kunci pelacakan.
- Penilaian AI bersifat simulasi (MockAIEvaluator); klasifikasi bawaan memakai kata kunci.
- Foto maksimal 2 MB (JPG, PNG, WEBP).
- Jumlah pengguna online dan batas percobaan login disimpan di memori (satu instance).
- Tidak ada notifikasi SMS atau email.

## 10. Alasan memilih PostgreSQL
Data pengaduan saling berelasi (laporan, riwayat, foto, kategori, akun) sehingga butuh
Foreign Key, transaksi, dan constraint. PostgreSQL mendukung semuanya, aman untuk banyak
penulis sekaligus, dan tersedia sebagai layanan di Railway.

## 11. Risiko keamanan dan mitigasi
| Risiko | Mitigasi |
|---|---|
| SQL Injection | Semua query lewat SQLAlchemy ORM |
| XSS dari teks warga | `textContent` di browser, escaping EJS di server |
| Tebak password | Hash scrypt, maksimal 5 percobaan per 5 menit |
| Pencurian sesi / CSRF | Cookie HttpOnly, Secure, SameSite=Strict; token disimpan sebagai hash |
| Unggahan berbahaya | Jenis file diperiksa dari isinya, ukuran dibatasi, `nosniff` |
| Kebocoran rahasia | `.env` tidak di-commit, rahasia tidak ditulis ke log |
| Rumus berbahaya di CSV | Sel yang diawali `=`, `+`, `-`, `@` diberi tanda kutip |
