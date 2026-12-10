import math
import os
import re

from flask import Flask, render_template, request, send_from_directory

from fuzzy import hitung_detail

app = Flask(__name__)

BATAS = {"harga": (1, 100000), "jarak": (0, 10000), "fasilitas": (0, 100)}


@app.route("/style.css", methods=["GET"])
def stylesheet():
    return send_from_directory(os.path.join(app.root_path, "public"), "style.css")


def parse_harga(value):
    nilai = re.sub(r"(?i)^rp", "", value.strip()).replace(" ", "")
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", nilai):
        return int(re.sub(r"[.,]", "", nilai))

    angka = nilai.replace(",", ".")
    try:
        jumlah = float(angka)
    except ValueError as exc:
        raise ValueError("Harga harus berupa angka.") from exc
    if not math.isfinite(jumlah) or not jumlah.is_integer():
        raise ValueError("Harga harus berupa angka bulat.")
    return int(jumlah)


@app.route("/", methods=["GET", "POST"])
def index():
    data = []
    hasil = None
    error = None
    error_details = []
    field_errors = []

    if request.method == "POST":
        names = request.form.getlist("nama[]")
        prices = request.form.getlist("harga[]")
        distances = request.form.getlist("jarak[]")
        facilities = request.form.getlist("fasilitas[]")
        counts = {len(names), len(prices), len(distances), len(facilities)}
        row_count = max(len(names), len(prices), len(distances), len(facilities))

        data = [
            {
                "nama": names[i] if i < len(names) else "",
                "harga": prices[i] if i < len(prices) else "",
                "jarak": distances[i] if i < len(distances) else "",
                "fasilitas": facilities[i] if i < len(facilities) else "",
            }
            for i in range(row_count)
        ]
        field_errors = [{} for _ in data]

        if not names:
            error = "Belum ada warmindo untuk dibandingkan."
            error_details.append("Tekan “Tambah warmindo” lalu isi nama, harga, jarak, dan fasilitas.")
        elif len(counts) != 1:
            error = "Jumlah isian tiap kolom tidak sama."
            error_details.append("Periksa kembali nama, harga, jarak, dan fasilitas pada setiap warmindo.")
        else:
            for i, warmindo in enumerate(data):
                warmindo["nama"] = warmindo["nama"].strip()
                identitas = f"Warmindo {i + 1}"
                if warmindo["nama"]:
                    identitas += f" ({warmindo['nama']})"

                if not warmindo["nama"]:
                    field_errors[i]["nama"] = "Isi nama warmindo ini."
                    error_details.append(f"{identitas}: nama belum diisi.")

                try:
                    warmindo["harga"] = parse_harga(warmindo["harga"])
                except ValueError:
                    field_errors[i]["harga"] = "Contoh yang benar: 12000 atau 12.000."
                    error_details.append(f"{identitas}: harga harus berupa angka bulat, misalnya 12000 atau 12.000.")

                try:
                    warmindo["jarak"] = float(warmindo["jarak"].replace(",", "."))
                    if not math.isfinite(warmindo["jarak"]):
                        raise ValueError
                except ValueError:
                    field_errors[i]["jarak"] = "Isi jarak dalam meter, misalnya 750."
                    error_details.append(f"{identitas}: jarak harus berupa angka dalam meter, misalnya 750.")

                try:
                    warmindo["fasilitas"] = int(warmindo["fasilitas"])
                except ValueError:
                    field_errors[i]["fasilitas"] = "Isi angka bulat dari 0 sampai 100."
                    error_details.append(f"{identitas}: fasilitas harus berupa angka bulat dari 0 sampai 100.")

                for key, (bawah, atas) in BATAS.items():
                    if key in field_errors[i]:
                        continue
                    nilai = warmindo[key]
                    if not bawah <= nilai <= atas:
                        rentang = {
                            "harga": "Rp1 sampai Rp100.000",
                            "jarak": "0 sampai 10.000 meter",
                            "fasilitas": "0 sampai 100",
                        }[key]
                        field_errors[i][key] = f"Nilai harus {rentang}."
                        label = {"harga": "harga", "jarak": "jarak", "fasilitas": "fasilitas"}[key]
                        error_details.append(f"{identitas}: {label} di luar batas ({rentang}).")

        if error_details:
            if error is None:
                error = "Ada isian yang perlu diperbaiki."
            return render_template(
                "index.html",
                data=data,
                hasil=None,
                batas=BATAS,
                error=error,
                error_details=error_details,
                field_errors=field_errors,
            ), 400

        hasil = []
        for warmindo in data:
            detail = hitung_detail(
                warmindo["harga"],
                warmindo["jarak"],
                warmindo["fasilitas"],
            )
            hasil.append({**warmindo, **detail})
        hasil.sort(key=lambda warmindo: warmindo["skor"], reverse=True)
    return render_template(
        "index.html",
        data=data,
        hasil=hasil,
        batas=BATAS,
        error=error,
        error_details=error_details,
        field_errors=field_errors,
    )


if __name__ == "__main__":
    app.run(debug=True)
