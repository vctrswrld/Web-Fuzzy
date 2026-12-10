# Teman Makan — SPK Pemilihan Warmindo

Aplikasi web untuk membandingkan warmindo berdasarkan harga, jarak, dan fasilitas. Rekomendasi dihitung menggunakan metode Fuzzy Tsukamoto.

## Fitur

- Tambah dan hapus warmindo dari formulir.
- Isi harga, jarak dari kampus, dan nilai fasilitas.
- Masukkan harga sebagai `12000`, `12.000`, atau `12,000`.
- Lihat konversi jarak dari meter ke kilometer.
- Validasi menandai kolom yang salah dan menjelaskan cara memperbaikinya.
- Tampilkan peringkat warmindo beserta skor rekomendasi.
- Buka rincian per warmindo untuk melihat kurva keanggotaan, nilai fuzzy input, tabel aturan aktif, dan defuzzifikasi.

## Teknologi

- Python dan Flask
- HTML, CSS, dan JavaScript tanpa framework frontend
- Metode Fuzzy Tsukamoto

## Menjalankan secara lokal

Gunakan Python yang tersedia di komputer, lalu jalankan perintah berikut dari folder proyek melalui PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Buka [http://127.0.0.1:5000](http://127.0.0.1:5000).

## Cara menggunakan

1. Tekan **Tambah warmindo**.
2. Isi nama, harga per porsi, jarak dalam meter, dan fasilitas.
3. Tambahkan warmindo lain untuk dibandingkan.
4. Tekan **Hitung rekomendasi** untuk melihat urutan dan skor.

Rentang input:

| Kriteria | Rentang |
| --- | ---: |
| Harga | Rp1–Rp100.000 |
| Jarak | 0–10.000 meter |
| Fasilitas | 0–100 |

Data yang dimasukkan hanya dipakai untuk perhitungan saat formulir dikirim; aplikasi belum menyimpan daftar warmindo secara permanen.

## Ringkasan metode

Setiap kriteria difuzzifikasi menjadi dua himpunan:

- Harga: **murah** dan **mahal**, dengan batas transisi Rp5.000–Rp30.000.
- Jarak: **dekat** dan **jauh**, dengan batas transisi 100–5.000 meter.
- Fasilitas: **lengkap** dan **kurang**, pada rentang 0–100.

Sistem mengevaluasi delapan kombinasi aturan. Operator AND menggunakan nilai minimum; aturan dengan minimal dua kondisi baik menghasilkan rekomendasi tinggi. Untuk konsekuen Tsukamoto, fungsi output monoton memakai `μtinggi(z) = z / 100` dan `μrendah(z) = 1 − z / 100`, sehingga `z` diperoleh dari invers fungsi sesuai nilai α. Skor akhir dihitung dengan rata-rata berbobot `Σ(α × z) / Σα`.

Pada hasil, rincian setiap warmindo menampilkan empat grafik: kurva harga, jarak, fasilitas, dan output rekomendasi. Tabel pertama memperlihatkan derajat keanggotaan input, sedangkan tabel inferensi menampilkan aturan aktif, keputusan, α, nilai Z, dan α × Z. Skor akhir ditunjukkan sebagai `Σ(α × Z) / Σα`. Kurva, aturan, dan angka rinci disajikan agar proses rekomendasi dapat diperiksa; aturan “minimal dua kondisi baik” merupakan rule base yang dipakai aplikasi.

## Struktur proyek

```text
.
├── app.py
├── fuzzy.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── public/
    └── style.css
```

`app.py` menangani route, validasi input, dan rendering halaman. `fuzzy.py` berisi fungsi keanggotaan serta perhitungan skor. Template Jinja berada di `templates/`, sedangkan stylesheet berada di `public/`.

## Deploy ke Vercel

Proyek ini menggunakan Flask instance bernama `app` di `app.py` dan dependency Flask di `requirements.txt`, sehingga bisa dideteksi sebagai aplikasi Flask oleh Vercel.

1. Push folder proyek ke repository Git.
2. Import repository tersebut di Vercel.
3. Biarkan Vercel mendeteksi aplikasi Python; untuk setup dasar tidak perlu Build Command khusus atau `vercel.json`.
4. Deploy.

File frontend statis disimpan di `public/`, sesuai pola Vercel. Route `/style.css` juga menyajikan file itu saat aplikasi dijalankan secara lokal.

Referensi: [Deploy a Flask app on Vercel](https://vercel.com/docs/frameworks/backend/flask).
