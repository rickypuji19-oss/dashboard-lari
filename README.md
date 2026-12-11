# Dashboard Lari (PWA)

Alamat: https://rickypuji19-oss.github.io/dashboard-lari/

# Memasang Dashboard Lari di layar utama HP

Folder ini sudah berisi semuanya: `index.html` (dashboard), ikon, `manifest.webmanifest`, dan `sw.js` (agar bisa dibuka tanpa sinyal).

## Langkah 1. Taruh di internet (pilih satu)

**Netlify (paling mudah, tanpa GitHub)**
1. Buka app.netlify.com, buat akun gratis.
2. Menu "Sites", lalu seret dan lepas seluruh isi folder ini ke kotak "Drag and drop your site folder here".
3. Tunggu sebentar. Kamu dapat alamat seperti `nama-acak.netlify.app`. Ubah namanya di "Site configuration" bila mau.

**GitHub Pages**
1. Buat repositori publik baru, unggah semua file di folder ini.
2. Settings, Pages, Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
3. Alamatnya `https://namamu.github.io/nama-repo/`.

Catatan: alamat bersifat publik bagi siapa saja yang tahu. Data lari bawaan ikut di dalam file. Kalau tidak mau data lari terlihat orang lain, gunakan Netlify dengan perlindungan kata sandi (fitur berbayar) atau jangan bagikan alamatnya.

## Langkah 2. Pasang di layar utama

- **Android (Chrome):** buka alamatnya, menu titik tiga, "Tambahkan ke layar utama" atau "Instal aplikasi".
- **iPhone (Safari):** buka alamatnya, tombol Bagikan, "Tambah ke Layar Utama". Harus lewat Safari.

## Memperbarui data

Setiap lari baru yang saya masukkan lewat chat berarti file `index.html` baru. Unggah ulang foldernya (Netlify: seret dan lepas lagi ke halaman Deploys). Aplikasi di HP mengambil versi baru saat dibuka dengan sinyal.

## Hal yang perlu diketahui

- Catatan yang kamu ketik di HP tersimpan hanya di HP itu. Laptop dan HP punya penyimpanan terpisah.
- Menghapus data situs di pengaturan browser menghapus catatan itu juga.
- Penarikan otomatis dari Garmin belum ada. Itu tahap berikutnya (Garmin Personal API dan satu fungsi kecil yang menyimpan kuncimu).
