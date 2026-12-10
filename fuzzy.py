"""SPK pemilihan warmindo dengan Fuzzy Tsukamoto."""
from itertools import product


def naik(x, a, b):
    """Derajat keanggotaan monoton naik dari 0 pada a ke 1 pada b."""
    return max(0.0, min(1.0, (x - a) / (b - a)))


def turun(x, a, b):
    """Derajat keanggotaan monoton turun dari 1 pada a ke 0 pada b."""
    return 1.0 - naik(x, a, b)


def fuzzifikasi(harga, jarak, fasilitas):
    return [
        {"murah": turun(harga, 5000, 30000), "mahal": naik(harga, 5000, 30000)},
        {"dekat": turun(jarak, 100, 5000), "jauh": naik(jarak, 100, 5000)},
        {"lengkap": naik(fasilitas, 0, 100), "kurang": turun(fasilitas, 0, 100)},
    ]


BAGUS = {"murah", "dekat", "lengkap"}

_GRAFIK_INPUT = (
    {
        "key": "harga",
        "label": "Harga",
        "unit": "Rp",
        "max": 30000,
        "batas": (5000, 30000),
        "baik": "murah",
        "buruk": "mahal",
        "fungsi_baik": turun,
        "fungsi_buruk": naik,
        "warna_baik": "#075d31",
        "warna_buruk": "#d91e26",
    },
    {
        "key": "jarak",
        "label": "Jarak",
        "unit": "m",
        "max": 5000,
        "batas": (100, 5000),
        "baik": "dekat",
        "buruk": "jauh",
        "fungsi_baik": turun,
        "fungsi_buruk": naik,
        "warna_baik": "#075d31",
        "warna_buruk": "#d91e26",
    },
    {
        "key": "fasilitas",
        "label": "Fasilitas",
        "unit": "poin",
        "max": 100,
        "batas": (0, 100),
        "baik": "lengkap",
        "buruk": "kurang",
        "fungsi_baik": naik,
        "fungsi_buruk": turun,
        "warna_baik": "#075d31",
        "warna_buruk": "#d91e26",
    },
)

_PLOT = {"left": 38, "right": 292, "top": 16, "bottom": 116}


def _format_input(value, unit):
    if unit == "Rp":
        return f"Rp{value:,.0f}".replace(",", ".")
    if unit == "m":
        return f"{value:,.0f} m".replace(",", ".")
    return f"{value:.2f} poin"


def _membership_formula(term, fungsi, a, b, unit, symbol="x"):
    batas_a = _format_input(a, unit)
    batas_b = _format_input(b, unit)
    if fungsi is naik:
        return (
            f"μ{term}({symbol}) = 0 jika {symbol} ≤ {batas_a}; "
            f"({symbol} − {batas_a}) / ({batas_b} − {batas_a}) jika di antaranya; "
            f"1 jika {symbol} ≥ {batas_b}"
        )
    return (
        f"μ{term}({symbol}) = 1 jika {symbol} ≤ {batas_a}; "
        f"({batas_b} − {symbol}) / ({batas_b} − {batas_a}) jika di antaranya; "
        f"0 jika {symbol} ≥ {batas_b}"
    )


def _buat_grafik(label, unit, batas, x_max, value, fungsi_baik, fungsi_buruk,
                 nama_baik, nama_buruk, warna_baik, warna_buruk, titik=None,
                 formula_baik="", formula_buruk=""):
    left = _PLOT["left"]
    right = _PLOT["right"]
    top = _PLOT["top"]
    bottom = _PLOT["bottom"]
    range_x = right - left
    range_y = bottom - top

    def x_pos(x):
        return left + (x / x_max) * range_x

    def y_pos(y):
        return bottom - y * range_y

    sample_points = sorted({0, batas[0], batas[1], x_max})
    baik_points = [(x_pos(x), y_pos(fungsi_baik(x, *batas))) for x in sample_points]
    buruk_points = [(x_pos(x), y_pos(fungsi_buruk(x, *batas))) for x in sample_points]

    def to_svg_points(points):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)

    marker_value = max(0, min(value, x_max))
    marker_x = x_pos(marker_value)
    point_values = titik or {
        nama_baik: fungsi_baik(value, *batas),
        nama_buruk: fungsi_buruk(value, *batas),
    }

    return {
        "label": label,
        "unit": unit,
        "domain_max": x_max,
        "threshold_a": batas[0],
        "threshold_b": batas[1],
        "x0_label": _format_input(0, unit),
        "threshold_a_label": _format_input(batas[0], unit),
        "threshold_b_label": _format_input(batas[1], unit),
        "x_max_label": _format_input(x_max, unit),
        "formula_baik": formula_baik,
        "formula_buruk": formula_buruk,
        "input_label": _format_input(value, unit),
        "outside_domain": value > x_max,
        "marker_x": f"{marker_x:.1f}",
        "left": left,
        "right": right,
        "top": top,
        "bottom": bottom,
        "baik": {
            "label": nama_baik,
            "color": warna_baik,
            "points": to_svg_points(baik_points),
            "marker_y": f"{y_pos(point_values[nama_baik]):.1f}",
            "membership": point_values[nama_baik],
            "membership_label": f"{point_values[nama_baik]:.3f}",
        },
        "buruk": {
            "label": nama_buruk,
            "color": warna_buruk,
            "points": to_svg_points(buruk_points),
            "marker_y": f"{y_pos(point_values[nama_buruk]):.1f}",
            "membership": point_values[nama_buruk],
            "membership_label": f"{point_values[nama_buruk]:.3f}",
        },
    }


def _grafik_output(skor):
    return _buat_grafik(
        label="Output rekomendasi",
        unit="poin",
        batas=(0, 100),
        x_max=100,
        value=skor,
        fungsi_baik=naik,
        fungsi_buruk=turun,
        nama_baik="tinggi",
        nama_buruk="rendah",
        warna_baik="#075d31",
        warna_buruk="#d91e26",
        formula_baik=_membership_formula("tinggi", naik, 0, 100, "poin", "z"),
        formula_buruk=_membership_formula("rendah", turun, 0, 100, "poin", "z"),
    )


def hitung_detail(harga, jarak, fasilitas):
    """Hitung skor beserta data keanggotaan, aturan aktif, dan kurva."""
    nilai_input = {"harga": harga, "jarak": jarak, "fasilitas": fasilitas}
    himpunan = fuzzifikasi(harga, jarak, fasilitas)
    aturan_aktif = []
    total_alpha = 0.0
    total_alpha_z = 0.0

    for nomor, aturan in enumerate(product(*(h.items() for h in himpunan)), start=1):
        alpha = min(derajat for _, derajat in aturan)
        jumlah_bagus = sum(nama in BAGUS for nama, _ in aturan)
        tinggi = jumlah_bagus >= 2
        keputusan = "Tinggi" if tinggi else "Rendah"
        z = alpha * 100 if tinggi else 100 - alpha * 100
        alpha_z = alpha * z
        nama_kondisi = {
            "murah": "Harga murah",
            "mahal": "Harga mahal",
            "dekat": "Jarak dekat",
            "jauh": "Jarak jauh",
            "lengkap": "Fasilitas lengkap",
            "kurang": "Fasilitas kurang",
        }
        kondisi = " ∧ ".join(nama_kondisi[nama] for nama, _ in aturan)
        detail = {
            "nomor": f"R{nomor}",
            "kondisi": kondisi,
            "keputusan": keputusan,
            "alpha": alpha,
            "z": z,
            "alpha_z": alpha_z,
            "aktif": alpha > 0,
        }

        if alpha > 0:
            aturan_aktif.append(detail)
        total_alpha += alpha
        total_alpha_z += alpha_z

    skor = total_alpha_z / total_alpha if total_alpha else 0.0
    derajat = [
        {
            "label": config["label"],
            "input": nilai_input[config["key"]],
            "unit": config["unit"],
            "baik_label": config["baik"],
            "baik": himpunan[index][config["baik"]],
            "baik_text": f"{himpunan[index][config['baik']]:.3f}",
            "buruk_label": config["buruk"],
            "buruk": himpunan[index][config["buruk"]],
            "buruk_text": f"{himpunan[index][config['buruk']]:.3f}",
        }
        for index, config in enumerate(_GRAFIK_INPUT)
    ]
    grafik = [
        _buat_grafik(
            label=config["label"],
            unit=config["unit"],
            batas=config["batas"],
            x_max=config["max"],
            value=nilai_input[config["key"]],
            fungsi_baik=config["fungsi_baik"],
            fungsi_buruk=config["fungsi_buruk"],
            nama_baik=config["baik"],
            nama_buruk=config["buruk"],
            warna_baik=config["warna_baik"],
            warna_buruk=config["warna_buruk"],
            formula_baik=_membership_formula(
                config["baik"], config["fungsi_baik"], *config["batas"], config["unit"]
            ),
            formula_buruk=_membership_formula(
                config["buruk"], config["fungsi_buruk"], *config["batas"], config["unit"]
            ),
        )
        for config in _GRAFIK_INPUT
    ]
    grafik.append(_grafik_output(skor))

    return {
        "skor": skor,
        "derajat": derajat,
        "aturan": aturan_aktif,
        "total_alpha": total_alpha,
        "total_alpha_z": total_alpha_z,
        "jumlah_aturan": 8,
        "grafik": grafik,
    }


def hitung_skor(harga, jarak, fasilitas):
    return hitung_detail(harga, jarak, fasilitas)["skor"]
