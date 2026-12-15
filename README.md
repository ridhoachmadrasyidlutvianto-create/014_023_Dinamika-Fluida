[README.md](https://github.com/user-attachments/files/36361703/README.md)
# Fisika Terapan — Pemodelan dan Simulasi Dinamika Fluida

**Judul:** Pemodelan dan Simulasi Pengosongan Air pada Tangki Silinder Berdasarkan Hukum Torricelli dan Persamaan Kontinuitas Menggunakan Python.

Repository ini berisi **laporan dinamika fluida yang berdiri sendiri**. Laporan dinamika rotasi bilah kipas milik anggota kelompok merupakan dokumen dan proyek terpisah; keduanya tidak digabung.

## Identitas

- Ridho Achmad Rasyid Lutvianto — NRP 2042261014
- Adit Darma Rezky Yulianto — NRP 2042261023
- Kelas : C
- Dosen pengampu: Ahmad Radhy, S.Si., M.Si.
- Mata kuliah: Fisika Terapan
- Departemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember

## Tujuan proyek

Mempelajari mekanika fluida melalui fenomena pengosongan air dari tangki silinder vertikal terbuka dengan satu orifis pada bagian bawah. Model utama menghubungkan tekanan hidrostatika, Bernoulli, Hukum Torricelli, persamaan kontinuitas, dan persamaan diferensial pengosongan.

**Jenis penelitian:** pemodelan matematis dan simulasi numerik. Angka pada tabel dan grafik merupakan hasil simulasi Python dan sensor virtual; bukan hasil eksperimen fisik kelompok. Dataset eksperimen sekunder tidak digunakan sebagai data utama.

## Struktur repository

```text
fisika-terapan-dinamika-fluida/
├── AGENTS.md
├── README.md
├── requirements.txt
├── python/
│   ├── main.py                 # UI Tkinter, alur aplikasi, ekspor
│   ├── physics.py              # persamaan fisika, solusi analitis, Euler, RK4
│   └── analysis.py             # sensor virtual, regresi, ketidakpastian, data
├── tests/
│   └── test_project.py
├── output/
│   ├── ringkasan_hasil.json
│   └── data/                   # CSV dan DAT hasil Python
├── gnuplot/
│   └── plots.gp                # grafik formal dari data DAT
├── report/
│   ├── main.tex                # sumber laporan LaTeX
│   ├── main.pdf                # draf laporan hasil kompilasi
│   └── figures/                # PDF gambar yang dipakai naskah
├── docs/
│   ├── ASUMSI_DAN_BATAS_MODEL.md
│   ├── HASIL_UTAMA.md
│   ├── PANDUAN_PRESENTASI.md
│   ├── PEMETAAN_RUBRIK_AH.md
│   ├── STATUS_PENGUJIAN.md
│   ├── PANDUAN_GITHUB.md
│   └── REFERENSI_DAN_SUMBER.md
└── dist/
    └── overleaf_upload.zip
```

## Model dan parameter acuan

Persamaan utama:

\[
 p_g=\rho gh,\qquad v=\sqrt{2gh},\qquad Q=C_dA_0\sqrt{2gh},
\]
\[
 A_t\frac{dh}{dt}=-Q,\qquad \frac{dh}{dt}=-k\sqrt{h},
 \quad k=\frac{C_dA_0}{A_t}\sqrt{2g}.
\]

Solusi analitis selama air masih tersisa:

\[
 h(t)=\left[\max\left(0,\sqrt{h_0}-\frac{kt}{2}\right)\right]^2,
 \qquad t_{\mathrm{kosong}}=\frac{2\sqrt{h_0}}{k}.
\]

Baseline simulasi mengacu pada contoh K-6 modul:

| Parameter | Nilai |
|---|---:|
| Diameter dalam tangki, \(D_t\) | 300 mm |
| Diameter orifis, \(d_0\) | 10 mm |
| Tinggi awal, \(h_0\) | 600 mm |
| Koefisien debit, \(C_d\) | 0,62 |
| Rapat massa air, \(\rho\) | 998 kg/m³ |
| Gravitasi, \(g\) | 9,81 m/s² |

Dua variasi satu-faktor-pada-satu-waktu:

1. Diameter orifis: 8, 10, dan 12 mm (parameter lain tetap pada baseline).
2. Tinggi awal air: 400, 500, dan 600 mm (parameter lain tetap pada baseline).

Parameter tersebut adalah masukan simulasi, bukan hasil pengukuran tangki aktual.

## Menjalankan aplikasi Python (Windows)

Python 3.10 atau lebih baru direkomendasikan. Tkinter biasanya tersedia bersama installer resmi Python.

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py python\main.py
```

Untuk mengekspor data CSV, DAT, dan JSON tanpa membuka UI:

```powershell
py python\main.py --export
```

Untuk pemeriksaan mandiri:

```powershell
py python\main.py --self-test
py -m unittest discover -s tests -v
```

## Membuat grafik dengan Gnuplot

Pasang Gnuplot dengan terminal `pdfcairo`. Jalankan dari folder `gnuplot`:

```powershell
cd gnuplot
gnuplot plots.gp
cd ..
```

Skrip membaca data dari `output/data/` dan menulis grafik PDF ke `report/figures/`.

**Catatan status:** PDF gambar yang saat ini ada di `report/figures/` merupakan pratinjau dari data yang sama, bukan hasil render Gnuplot. Skrip Gnuplot telah disediakan tetapi belum dapat dijalankan pada lingkungan pembuat paket karena executable Gnuplot tidak tersedia. Jalankan skrip tersebut sebelum menyatakan grafik formal telah dihasilkan oleh Gnuplot.

## Membuka laporan di Overleaf

- Sumber LaTeX: `report/main.tex`.
- Compiler: **pdfLaTeX**.
- Paket siap unggah: `dist/overleaf_upload.zip`.

Pada Overleaf pilih **New Project → Upload Project**, lalu unggah ZIP tersebut. `main.tex` berada di root arsip dan gambar berada di folder `figures/`.

## Pengujian terakhir

- Self-test Python: 9 pemeriksaan lulus.
- Unit test: 9 tes lulus.
- Ekspor data Python: berhasil.
- Kompilasi pdfLaTeX: berhasil, 12 halaman.
- Inspeksi visual PDF: 12 halaman diperiksa.
- Gnuplot: belum dijalankan pada lingkungan pembuat paket.

Lihat `docs/STATUS_PENGUJIAN.md` untuk batas pengujian dan status yang lebih rinci.

## Batasan dan integritas akademik

- Tangki diasumsikan terbuka, berpenampang tetap, berisi air takmampat dengan rapat massa konstan.
- Bernoulli diterapkan secara kuasi-tunak pada keadaan sesaat.
- Koefisien debit dianggap konstan pada rentang simulasi.
- Sensor dan noise adalah virtual; tidak mewakili sertifikat kalibrasi sensor fisik.
- Euler/RK4 dibandingkan dengan solusi analitis untuk **verifikasi numerik**, bukan validasi terhadap tangki nyata.
- Tidak ada eksperimen fisik kelompok yang diklaim.
- Kontribusi penulis dalam naskah harus diperiksa dan disesuaikan dengan pekerjaan yang benar-benar dilakukan masing-masing anggota.

