"""SPK pemilihan warmindo dengan Fuzzy Tsukamoto."""
from itertools import product


def naik(x, a, b):
    """0 sampai a, naik, lalu 1 mulai b."""
    return max(0.0, min(1.0, (x - a) / (b - a)))


def turun(x, a, b):
    """1 sampai a, turun, lalu 0 mulai b."""
    return 1.0 - naik(x, a, b)


def fuzzifikasi(harga, jarak, fasilitas):
    return [
        {"murah": turun(harga, 5000, 30000), "mahal": naik(harga, 5000, 30000)},
        {"dekat": turun(jarak, 100, 5000), "jauh": naik(jarak, 100, 5000)},
        {"lengkap": naik(fasilitas, 0, 100), "kurang": turun(fasilitas, 0, 100)},
    ]


BAGUS = {"murah", "dekat", "lengkap"}


def hitung_skor(harga, jarak, fasilitas):
    total_alpha = total_alpha_z = 0.0
    # 2 x 2 x 2 = 8 aturan
    for aturan in product(*(h.items() for h in fuzzifikasi(harga, jarak, fasilitas))):
        alpha = min(derajat for _, derajat in aturan)       # operator AND
        jumlah_bagus = sum(nama in BAGUS for nama, _ in aturan)
        # Minimal 2 kondisi bagus -> rekomendasi TINGGI, selain itu RENDAH.
        # Tsukamoto: z dicari balik dari alpha pada kurva monoton 0..100
        z = alpha * 100 if jumlah_bagus >= 2 else 100 - alpha * 100
        total_alpha += alpha
        total_alpha_z += alpha * z
    return total_alpha_z / total_alpha          # defuzzifikasi: rata-rata berbobot
