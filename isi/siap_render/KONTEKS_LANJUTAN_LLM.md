# KONTEKS LANJUTAN LLM — Render W1–W13 dengan MCP

## Prompt singkat untuk sesi baru

Lanjutkan pekerjaan render dokumen W1 sampai W13 memakai MCP `handwriting-cnc-studio`. Raw text sudah selesai dan tervalidasi secara lokal; jangan mengulang penyusunan naskah dari nol. Baca seluruh dokumen handoff ini, `isi/siap_render/README.md`, dan `isi/siap_render/manifest.json`. Gunakan lampiran asli `KONTEKS_SESI_BARU.md` serta `mcp_client.py` untuk endpoint dan cara koneksi. Mulai dengan handshake MCP, lalu `get_writing_guide`, `get_settings`, dan pengukuran resmi W1. Jika berhasil, lanjutkan satu per satu sampai W13. SVG dan G-code harus tetap berada di server; hanya JSON dan preview PNG yang boleh disimpan lokal.

## 1. Tujuan pengguna

Pengguna meminta seluruh tugas pada repository `zahran-rzq/opto` dibuat menjadi tulisan tangan melalui remote MCP `handwriting-cnc-studio`.

Ketentuan pengguna:

- Selesaikan semua file W1 sampai W13.
- Gunakan generator MCP, dengan format yang rapi.
- Perhatikan setiap `\newpage` pada sumber.
- Teks yang terlalu panjang atau pendek harus disesuaikan.
- Gambar boleh ditambahkan bila perlu. Jika gambar tidak tersedia, beri placeholder dan catatan bahwa gambar harus ditambahkan.
- Kerjakan satu per satu agar tidak membuang penyimpanan.
- Jangan ambil SVG dari server; biarkan SVG dan G-code di server.
- Preview perlu diperiksa. Gunakan `regenerate_line` hanya jika benar-benar perlu dan hentikan setelah beberapa kali percobaan jika tidak membaik.
- Pastikan raw text benar dahulu agar proses server lebih singkat.
- Proyek/output di server harus bernama `opto`.

## 2. Branch dan lokasi

- Repository: `/home/user/opto`
- Branch aktif: `arena/98509546-opto`
- Jangan berpindah atau membuat branch lain.
- File sumber asli: `isi/W1.txt` sampai `isi/W13.txt`
- File sumber asli tidak diubah.
- Paket pekerjaan: `isi/siap_render/`

Pada akhir sesi sebelumnya, paket `isi/siap_render/` masih tercatat sebagai untracked files. Perubahan workspace tersimpan oleh Arena; tidak perlu commit hanya untuk menyimpan pekerjaan.

## 3. Pekerjaan yang sudah selesai

Raw text lengkap telah disiapkan:

- `isi/siap_render/W1.txt` sampai `W13.txt`: naskah gabungan untuk `render_document`.
- `isi/siap_render/W1/` sampai `W13/`: naskah per halaman untuk audit dan `measure_text`.
- `isi/siap_render/manifest.json`: urutan halaman, judul, jumlah halaman, dan pengaturan.
- `isi/siap_render/CATATAN_GAMBAR.txt`: daftar placeholder gambar.
- `isi/siap_render/mcp_runner.py`: runner pengukuran, render, dan preview PNG.
- `isi/siap_render/README.md`: dokumentasi paket dan cara penggunaan.
- `isi/siap_render/.gitignore`: mengabaikan `hasil_mcp/` dan `__pycache__/`.

Tidak ada token atau endpoint rahasia di dalam paket. Token hanya berada pada lampiran asli milik pengguna.

## 4. Jumlah halaman

| Dokumen | Halaman | Dokumen | Halaman |
|---|---:|---|---:|
| W1 | 3 | W8 | 3 |
| W2 | 3 | W9 | 9 |
| W3 | 4 | W10 | 4 |
| W4 | 3 | W11 | 5 |
| W5 | 2 | W12 | 5 |
| W6 | 3 | W13 | 5 |
| W7 | 3 | **Total** | **52** |

Penanganan batas halaman:

- `\newpage` terakhir yang hanya menghasilkan halaman kosong diabaikan.
- Bagian dengan dua topik panjang dipisahkan pada judul berikutnya.
- Tidak ada literal `\newpage` atau `---PAGE---` dalam naskah render.
- Setiap halaman direncanakan memenuhi tepat 21 slot.
- Naskah halaman digabung tanpa baris kosong tambahan pada batas halaman. Ini disengaja agar judul berikutnya mulai pada halaman baru setelah slot ke-21.
- Jangan menambah baris kosong pada batas halaman karena akan menggeser seluruh paginasi berikutnya.

## 5. Validasi raw text yang sudah dilakukan

Seluruh 52 halaman telah divalidasi tepat 21 baris menggunakan dua implementasi:

1. Estimator Python selama penyusunan.
2. Pemeriksaan silang dengan algoritma JavaScript dari repository pengguna `zahran-rzq/handwriting-synthesis-formating`, file `app.js`.

Parameter formatter tersebut:

- `boxWidth = 503`
- `FONT_WIDTH = 14.4`
- maksimum 72 karakter per baris
- lebar karakter berbeda; misalnya `i`, `j`, `l` lebih sempit dan `m`, `w` lebih lebar
- 21 baris per halaman

Hasil validasi silang terakhir:

```json
{
  "pages": 52,
  "exact": 52,
  "errors": []
}
```

Pemeriksaan lain yang sudah lulus:

- Tidak ada karakter di luar set yang didukung pada naskah render.
- Tidak ada kata lebih dari 72 karakter.
- Tidak ada kapital Q, X, Z yang diketahui bermasalah pada generator.
- Judul memakai `[CENTER]`.
- Isi memakai `[JUSTIFY]`.
- Rumus ditulis dengan teks yang dapat dirender, misalnya `theta`, `lambda`, `sama dengan`, dan `per`.
- Paragraf inti telah diperiksa agar definisi, prinsip kerja, dan kesimpulan tidak hilang akibat pemangkasan.
- Ukuran paket sekitar 349 KB tanpa preview.

Validasi lokal ini tidak menggantikan `measure_text` MCP. Belum ada satu pun hasil `measure_text` resmi yang berhasil diperoleh.

## 6. Placeholder gambar

Ada enam halaman dengan placeholder dan catatan gambar:

1. W8 halaman 2 — skema image intensifier berbasis photocathode.
2. W9 halaman 2 — detektor scintillation berbasis PMT.
3. W9 halaman 4 — sistem PLTS atap.
4. W9 halaman 6 — penerima serat optik berbasis PIN photodiode.
5. W9 halaman 8 — sistem LIDAR berbasis APD.
6. W13 halaman 5 — sistem deteksi gas multispektral.

Detail ilustrasi yang harus digambar tersedia di `CATATAN_GAMBAR.txt` dan langsung pada halaman terkait. Jangan menghapus placeholder kecuali menggantinya dengan gambar yang sesuai dan menghitung ulang paginasi.

## 7. Pengaturan render

`manifest.json` memakai:

```json
{
  "paper_size": "A4",
  "orientation": "portrait",
  "num_lines_per_page": 21,
  "text_scale": 0.6,
  "align_mode": "justify",
  "style_id": "10"
}
```

`mcp_runner.py` juga menambahkan:

```json
{
  "reflow_paragraphs": false,
  "auto_wrap": true
}
```

Output server yang diinginkan:

- `output_dir`: `opto`
- `base_name`: `W1`, `W2`, dan seterusnya
- lokasi server: `export/opto/`
- `save`: `true`
- `preview`: `false` pada render awal, kemudian panggil `preview_page` per halaman
- lebar preview runner: 1000 piksel

## 8. Kendala yang belum terselesaikan

Render belum pernah berhasil dimulai karena koneksi dari sandbox ke MCP selalu gagal pada TLS sebelum HTTP.

Percobaan yang sudah dilakukan:

- `python3 mcp_client.py init`
- POST `initialize` menggunakan `curl`
- variasi IPv4, TLS 1.2, dan HTTP/1.1
- pengulangan pada sesi berikutnya, termasuk tiga kali retry `curl`

Error yang berulang:

```text
urllib.error.URLError: TLS/SSL connection has been closed (EOF)
curl: (35) OpenSSL SSL_connect: SSL_ERROR_SYSCALL
HTTP 000
```

Pemeriksaan eksternal melalui tool pengambil halaman menunjukkan root server aktif:

```json
{"ok": true, "server": "handwriting-cnc-studio", "version": "1.0.0"}
```

Kesimpulan sementara: server aktif, tetapi jalur HTTPS langsung dari sandbox terhalang. Kegagalan terjadi sebelum token atau isi request diproses. Ini bukan server yang sekadar lambat.

Akibatnya:

- `initialize` belum berhasil dari sandbox.
- `get_writing_guide` belum berhasil dipanggil.
- `get_settings` belum berhasil dipanggil.
- `measure_text` resmi belum pernah berhasil.
- `render_document` belum pernah berhasil.
- Tidak ada `render_id` atau hasil preview yang boleh diklaim sudah ada.

Jangan mengulang seluruh diagnosis panjang jika lingkungan baru tetap mengalami error yang sama. Cukup konfirmasi handshake dan lanjutkan jika akses sudah tersedia.

## 9. Cara melanjutkan

### A. Lampiran yang harus diminta dari pengguna

Minta pengguna melampirkan kembali:

- `KONTEKS_SESI_BARU.md`
- `mcp_client.py`

Dokumen handoff ini sengaja tidak memuat URL bertoken. Jangan meminta token melalui chat dan jangan menulisnya ke file yang akan dipublikasikan.

### B. Coba handshake

Gunakan client asli:

```bash
python3 /path/ke/mcp_client.py init
```

Jika berhasil, ikuti instruksi resmi server:

1. `get_writing_guide`
2. `get_settings` dengan `output_dir` `opto`
3. `measure_text`
4. `render_document`
5. `preview_page`
6. `regenerate_line` hanya bila perlu

### C. Gunakan runner yang sudah ada

Pengukuran semua dokumen:

```bash
python3 isi/siap_render/mcp_runner.py \
  --client /path/ke/mcp_client.py \
  --measure-only
```

Mencoba W1 sampai render:

```bash
python3 isi/siap_render/mcp_runner.py \
  --client /path/ke/mcp_client.py \
  --render --only W1
```

Render semua dokumen setelah pengukuran berhasil:

```bash
python3 isi/siap_render/mcp_runner.py \
  --client /path/ke/mcp_client.py \
  --render
```

Perilaku runner:

- Memuat endpoint dari client eksternal; token tidak disalin.
- Menjalankan guide dan settings terlebih dahulu.
- Mengukur setiap halaman dengan `target_pages = 1`.
- Mengukur naskah gabungan dengan jumlah halaman dokumen.
- Menghentikan render jika ada status selain `exact` atau ada `orphan_paragraphs`.
- Menyimpan hasil ke `isi/siap_render/hasil_mcp/`.
- Mengambil preview PNG saja, bukan SVG/G-code.
- Memiliki retry untuk error transien.

Sintaks runner sudah diperiksa dengan `py_compile`, tetapi integrasi MCP belum dapat diuji karena kendala jaringan. Perbaiki runner jika schema response aktual berbeda.

### D. Jika hasil measure belum exact

Baca:

`isi/siap_render/hasil_mcp/measurements.json`

Gunakan `status`, `line_delta`, `hint`, `orphan_paragraphs`, serta rekomendasi jumlah karakter dari server. Sesuaikan naskah per halaman secara semantik:

- `too_short`: tambah kalimat relevan, bukan baris kosong.
- `too_long`: ringkas kalimat tanpa menghilangkan definisi atau mekanisme utama.
- `orphan_paragraphs`: seimbangkan akhir paragraf.
- Jangan memotong kata atau menambahkan pengulangan hanya untuk mengisi kertas.

Penting: setelah mengubah satu halaman, sinkronkan perubahan pada dua tempat:

1. `Wn/halaman_XX.txt`
2. bagian yang sama dalam naskah gabungan `Wn.txt`

Jangan menambah pemisah halaman literal. Ukur ulang halaman yang berubah dan naskah gabungannya. File per halaman serta file gabungan adalah sumber kerja utama; script persiapan sementara di `.work/` tidak persisten dan tidak boleh diandalkan.

### E. Setelah render

- Simpan `render_id` dan response JSON.
- Ambil preview setiap halaman.
- Periksa teks terpotong, scribble, baris bertumpuk, judul salah halaman, dan placeholder.
- Gunakan nomor baris merah pada preview untuk `regenerate_line`.
- Hentikan setelah beberapa kali regenerasi jika tidak membaik, sesuai instruksi pengguna.
- Jangan mengunduh SVG atau G-code.
- Catat nama file akhir di server karena server dapat menambahkan suffix dan tidak menimpa file lama.
- Perbarui bagian status pada `README.md` setelah render benar-benar berhasil.

## 10. Hal yang tidak perlu dikerjakan ulang

- Tidak perlu membaca dan meringkas ulang seluruh W1–W13 dari nol.
- Tidak perlu memperbaiki raw text yang sudah lulus validasi lokal kecuali `measure_text` resmi menunjukkan masalah.
- Tidak perlu mencari source generator lain; repository `handwriting-synthesis-formating` hanya formatter teks, bukan mesin SVG MCP.
- Tidak perlu membuat placeholder baru tanpa kebutuhan.
- Tidak perlu mengubah naskah asli `isi/W1.txt` sampai `isi/W13.txt`.
- Jangan mengklaim keberhasilan render berdasarkan validasi lokal.

## 11. Hasil akhir yang harus dilaporkan kepada pengguna

Untuk setiap W1–W13, laporkan:

- status pengukuran resmi dan jumlah halaman;
- `base_name` dan `render_id` jika tersedia;
- lokasi hasil di `export/opto/` pada server;
- preview yang sudah diperiksa;
- baris yang diregenerasi, jika ada;
- placeholder gambar yang masih perlu diganti;
- kendala nyata jika ada dokumen yang belum selesai.

Jangan menyebut seluruh tugas selesai sebelum semua dokumen benar-benar berhasil diukur dan dirender oleh MCP.
