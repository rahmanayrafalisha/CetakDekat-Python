import csv
import os

FILE_DATA = os.path.join("data", "tempat_fotocopy.csv")

KOLOM = [
    "id",
    "nama",
    "kategori",
    "alamat",
    "kontak",
    "harga_hitam_putih",
    "harga_warna",
    "harga_cetak"
]


def baca_data():
    """Membaca data tempat fotocopy dari file CSV."""
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(FILE_DATA):
        simpan_data([])
        return []

    try:
        with open(FILE_DATA, "r", newline="", encoding="utf-8") as file:
            pembaca = csv.DictReader(file)

            if pembaca.fieldnames != KOLOM:
                raise ValueError("Format kolom CSV tidak sesuai.")

            return list(pembaca)

    except (OSError, csv.Error) as error:
        raise RuntimeError(f"Gagal membaca data: {error}")


def simpan_data(daftar_data):
    """Menyimpan data tempat fotocopy ke file CSV."""
    os.makedirs("data", exist_ok=True)

    try:
        with open(FILE_DATA, "w", newline="", encoding="utf-8") as file:
            penulis = csv.DictWriter(file, fieldnames=KOLOM)
            penulis.writeheader()
            penulis.writerows(daftar_data)

    except (OSError, csv.Error) as error:
        raise RuntimeError(f"Gagal menyimpan data: {error}")