# Paket Siap Render W1–W13

Paket ini disiapkan untuk proyek MCP `opto` dengan format A4 portrait, 21 baris per halaman, skala teks 0,6, rata kanan-kiri, dan style 10.

## Isi paket

- `W1.txt` sampai `W13.txt`: naskah gabungan yang dikirim ke `render_document`.
- `W1/` sampai `W13/`: naskah per halaman untuk audit dan `measure_text`.
- `manifest.json`: urutan halaman, judul, jumlah halaman, dan pengaturan render.
- `CATATAN_GAMBAR.txt`: daftar enam placeholder gambar dan ilustrasi yang harus disediakan.
- `mcp_runner.py`: pengukuran resmi, render, dan pengambilan preview PNG tanpa mengunduh SVG/G-code.

Naskah asli di `isi/W1.txt` sampai `isi/W13.txt` tidak diubah.

## Jumlah halaman

| Dokumen | Halaman | Dokumen | Halaman |
|---|---:|---|---:|
| W1 | 3 | W8 | 3 |
| W2 | 3 | W9 | 9 |
| W3 | 4 | W10 | 4 |
| W4 | 3 | W11 | 5 |
| W5 | 2 | W12 | 5 |
| W6 | 3 | W13 | 5 |
| W7 | 3 | **Total** | **52** |

`\newpage` terakhir yang menghasilkan halaman kosong diabaikan. Bagian yang memuat dua topik panjang dipisahkan pada judul berikutnya. Penanda `\newpage` tidak dikirim literal ke MCP. Setiap halaman direncanakan memenuhi tepat 21 slot, lalu halaman-halaman tersebut digabung tanpa baris kosong tambahan agar judul berikutnya tetap mulai pada halaman baru.

## Pemeriksaan raw text

- Seluruh 52 halaman tepat 21 baris berdasarkan algoritma lebar huruf pada repository `handwriting-synthesis-formating` dan batas 72 karakter.
- Tidak ada karakter di luar set yang didukung, kata lebih dari 72 karakter, atau kapital Q/X/Z yang bermasalah.
- Judul memakai `[CENTER]`; isi memakai `[JUSTIFY]`.
- Rumus ditulis dengan karakter yang didukung, misalnya `theta`, `lambda`, `sama dengan`, dan `per`.
- Pemangkasan dilakukan per kalimat. Paragraf inti pada bagian yang mudah kehilangan mekanisme kerja telah ditulis ulang secara ringkas.
- Enam halaman memakai placeholder bergaya `Tempat gambar ... Catatan: harus ada gambar ...` sesuai instruksi pengguna.

Pemeriksaan lokal tidak menggantikan `measure_text` pada server. Hasil resmi tetap harus berstatus `exact` dan bebas `orphan_paragraphs` sebelum render.

## Menjalankan MCP

Endpoint/token tidak disalin ke paket ini. Gunakan file `mcp_client.py` yang telah diberikan pengguna.

Ukur seluruh dokumen terlebih dahulu:

```bash
python3 isi/siap_render/mcp_runner.py \
  --client /path/ke/mcp_client.py \
  --measure-only
```

Jika seluruh pengukuran berstatus `exact`, render:

```bash
python3 isi/siap_render/mcp_runner.py \
  --client /path/ke/mcp_client.py \
  --render
```

Untuk mencoba satu dokumen:

```bash
python3 isi/siap_render/mcp_runner.py \
  --client /path/ke/mcp_client.py \
  --render --only W1
```

Runner menjalankan `get_writing_guide`, `get_settings`, `measure_text`, `render_document`, dan `preview_page` secara berurutan. Hasil pengukuran serta preview disimpan di `isi/siap_render/hasil_mcp/`. SVG dan G-code tetap berada di `export/opto/` pada server. Perbaikan dengan `regenerate_line` dilakukan hanya setelah preview diperiksa.

## Status pengerjaan

Raw text, manifest, validasi lokal, catatan gambar, dan runner telah selesai. Render server belum berhasil dijalankan dari sandbox karena koneksi HTTPS ke MCP terputus pada TLS (`SSL_ERROR_SYSCALL` / TLS EOF) sebelum respons HTTP diterima. Server terkonfirmasi aktif melalui pemeriksaan eksternal. Tidak ada hasil render yang diklaim berhasil sebelum runner memperoleh respons resmi dari MCP.
