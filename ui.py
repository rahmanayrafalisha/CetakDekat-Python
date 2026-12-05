import tkinter as tk
from tkinter import ttk, messagebox

from models import TempatFotocopy
from storage import baca_data, simpan_data
from services import cari_data, urutkan_data, filter_data, hitung_total
from validasi import validasi_teks, validasi_angka


class CetakDekatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CetakDekat")
        self.root.geometry("1050x650")
        self.root.configure(bg="#FCEEF3")

        self.daftar_data = baca_data()
        self.urutan_aktif = False

        self.buat_tampilan()
        self.tampilkan_data()

    def buat_tampilan(self):
        header = tk.Frame(self.root, bg="#B9DDF2", pady=15)
        header.pack(fill="x")

        tk.Label(
            header,
            text="CETAKDEKAT",
            font=("Arial", 22, "bold"),
            bg="#B9DDF2",
            fg="#477DA8"
        ).pack()

        tk.Label(
            header,
            text="Katalog Tempat Fotocopy dan Cetak",
            font=("Arial", 10),
            bg="#B9DDF2",
            fg="#477DA8"
        ).pack()

        utama = tk.Frame(self.root, bg="#FCEEF3", padx=20, pady=15)
        utama.pack(fill="both", expand=True)

        # Pencarian
        bagian_cari = tk.Frame(utama, bg="#FCEEF3")
        bagian_cari.pack(fill="x", pady=5)

        tk.Label(
            bagian_cari,
            text="Cari Tempat:",
            bg="#FCEEF3",
            fg="#477DA8",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        self.input_cari = tk.Entry(
            bagian_cari,
            font=("Arial", 10),
            width=30
        )
        self.input_cari.pack(side="left", padx=8)

        tk.Button(
            bagian_cari,
            text="Cari",
            command=self.cari,
            bg="#B9DDF2",
            fg="#477DA8",
            width=10
        ).pack(side="left")

        tk.Button(
            bagian_cari,
            text="Reset",
            command=self.reset_cari,
            bg="#F4C6D7",
            fg="#477DA8",
            width=10
        ).pack(side="left", padx=5)

        # Penyaringan kategori
        bagian_filter = tk.Frame(utama, bg="#FCEEF3")
        bagian_filter.pack(fill="x", pady=8)

        tk.Label(
            bagian_filter,
            text="Filter Kategori:",
            bg="#FCEEF3",
            fg="#477DA8",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        daftar_kategori = sorted(set(
            data["kategori"] for data in self.daftar_data
        ))

        self.pilihan_filter = ttk.Combobox(
            bagian_filter,
            values=["Semua Kategori"] + daftar_kategori,
            state="readonly",
            width=25
        )
        self.pilihan_filter.set("Semua Kategori")
        self.pilihan_filter.pack(side="left", padx=8)

        tk.Button(
            bagian_filter,
            text="Terapkan Filter",
            command=self.terapkan_filter,
            bg="#B9DDF2",
            fg="#477DA8",
            width=15
        ).pack(side="left")

        tk.Button(
            bagian_filter,
            text="Reset Filter",
            command=self.reset_filter,
            bg="#F4C6D7",
            fg="#477DA8",
            width=12
        ).pack(side="left", padx=5)

        # Pengurutan
        bagian_urut = tk.Frame(utama, bg="#FCEEF3")
        bagian_urut.pack(fill="x", pady=8)

        tk.Label(
            bagian_urut,
            text="Urutkan berdasarkan:",
            bg="#FCEEF3",
            fg="#477DA8"
        ).pack(side="left")

        self.pilihan_urut = ttk.Combobox(
            bagian_urut,
            values=[
                "Nama",
                "Harga Hitam Putih",
                "Harga Warna",
                "Harga Cetak"
            ],
            state="readonly",
            width=22
        )
        self.pilihan_urut.set("Nama")
        self.pilihan_urut.pack(side="left", padx=8)

        tk.Button(
            bagian_urut,
            text="Urutkan",
            command=self.urutkan,
            bg="#B9DDF2",
            fg="#477DA8",
            width=10
        ).pack(side="left")

        # Judul tabel
        tk.Label(
            utama,
            text="Daftar Tempat Fotocopy",
            font=("Arial", 14, "bold"),
            bg="#FCEEF3",
            fg="#477DA8"
        ).pack(anchor="w", pady=(10, 5))

        # Tabel data
        bagian_tabel = tk.Frame(utama)
        bagian_tabel.pack(fill="both", expand=True)

        kolom = (
            "id", "nama", "kategori", "alamat",
            "kontak", "harga_hitam_putih",
            "harga_warna", "harga_cetak"
        )

        self.tabel = ttk.Treeview(
            bagian_tabel,
            columns=kolom,
            show="headings",
            height=12
        )

        judul_kolom = {
            "id": "ID",
            "nama": "Nama Tempat",
            "kategori": "Kategori",
            "alamat": "Alamat",
            "kontak": "Kontak",
            "harga_hitam_putih": "Hitam Putih",
            "harga_warna": "Warna",
            "harga_cetak": "Cetak"
        }

        for kolom_id, judul in judul_kolom.items():
            self.tabel.heading(kolom_id, text=judul)
            self.tabel.column(kolom_id, width=110, anchor="center")

        self.tabel.column("nama", width=140)
        self.tabel.column("alamat", width=170)

        scroll = ttk.Scrollbar(
            bagian_tabel,
            orient="vertical",
            command=self.tabel.yview
        )
        self.tabel.configure(yscrollcommand=scroll.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # Tombol fitur
        bagian_tombol = tk.Frame(utama, bg="#FCEEF3")
        bagian_tombol.pack(fill="x", pady=15)

        tombol = [
            ("Tambah Data", self.tambah_data, "#B9DDF2"),
            ("Ubah Data", self.ubah_data, "#F4C6D7"),
            ("Hapus Data", self.hapus_data, "#F4C6D7"),
            ("Hitung Biaya", self.hitung_biaya, "#B9DDF2")
        ]

        for teks, perintah, warna in tombol:
            tk.Button(
                bagian_tombol,
                text=teks,
                command=perintah,
                bg=warna,
                fg="#477DA8",
                font=("Arial", 10, "bold"),
                width=16,
                pady=7
            ).pack(side="left", padx=5)

    def tampilkan_data(self, data=None):
        for item in self.tabel.get_children():
            self.tabel.delete(item)

        if data is None:
            data = self.daftar_data

        for tempat in data:
            self.tabel.insert(
                "",
                "end",
                values=(
                    tempat["id"],
                    tempat["nama"],
                    tempat["kategori"],
                    tempat["alamat"],
                    tempat["kontak"],
                    tempat["harga_hitam_putih"],
                    tempat["harga_warna"],
                    tempat["harga_cetak"]
                )
            )

    # Menggabungkan pencarian, filter, dan pengurutan
    def perbarui_tampilan(self):
        hasil = self.daftar_data

        kategori = self.pilihan_filter.get()

        if kategori != "Semua Kategori":
            hasil = filter_data(hasil, kategori=kategori)

        kata_kunci = self.input_cari.get().strip()

        if kata_kunci:
            hasil = cari_data(hasil, kata_kunci)

        if self.urutan_aktif:
            pilihan = self.pilihan_urut.get()

            kolom = {
                "Nama": "nama",
                "Harga Hitam Putih": "harga_hitam_putih",
                "Harga Warna": "harga_warna",
                "Harga Cetak": "harga_cetak"
            }

            hasil = urutkan_data(hasil, kolom[pilihan])

        self.tampilkan_data(hasil)

    def cari(self):
        self.perbarui_tampilan()

    def reset_cari(self):
        self.input_cari.delete(0, tk.END)
        self.perbarui_tampilan()

    def terapkan_filter(self):
        self.perbarui_tampilan()

    def reset_filter(self):
        self.pilihan_filter.set("Semua Kategori")
        self.perbarui_tampilan()

    def urutkan(self):
        self.urutan_aktif = True
        self.perbarui_tampilan()

    def simpan_dan_tampilkan(self):
        simpan_data(self.daftar_data)

        daftar_kategori = sorted(set(
            data["kategori"] for data in self.daftar_data
        ))

        self.pilihan_filter["values"] = (
            ["Semua Kategori"] + daftar_kategori
        )

        if self.pilihan_filter.get() not in self.pilihan_filter["values"]:
            self.pilihan_filter.set("Semua Kategori")

        self.perbarui_tampilan()

    def buat_form(self, judul, data_lama=None):
        form = tk.Toplevel(self.root)
        form.title(judul)
        form.geometry("520x560")
        form.configure(bg="#FCEEF3")
        form.resizable(False, False)

        tk.Label(
            form,
            text=judul,
            font=("Arial", 16, "bold"),
            bg="#FCEEF3",
            fg="#477DA8"
        ).pack(pady=15)

        daftar_field = [
            ("Nama Tempat", "nama"),
            ("Kategori", "kategori"),
            ("Alamat", "alamat"),
            ("Kontak", "kontak"),
            ("Harga Hitam Putih", "harga_hitam_putih"),
            ("Harga Warna", "harga_warna"),
            ("Harga Cetak", "harga_cetak")
        ]

        input_data = {}

        for label, field in daftar_field:
            tk.Label(
                form,
                text=label,
                bg="#FCEEF3",
                fg="#477DA8",
                anchor="w"
            ).pack(fill="x", padx=35, pady=(7, 2))

            entry = tk.Entry(form, font=("Arial", 11))
            entry.pack(fill="x", padx=35, ipady=5)

            if data_lama:
                entry.insert(0, str(data_lama[field]))

            input_data[field] = entry

        def simpan():
            try:
                data_baru = {}

                for field in ["nama", "kategori", "alamat", "kontak"]:
                    data_baru[field] = validasi_teks(
                        input_data[field].get(),
                        field.replace("_", " ").title()
                    )

                for field in [
                    "harga_hitam_putih",
                    "harga_warna",
                    "harga_cetak"
                ]:
                    data_baru[field] = validasi_angka(
                        input_data[field].get(),
                        field.replace("_", " ").title()
                    )

                if data_lama:
                    data_baru["id"] = data_lama["id"]

                    for tempat in self.daftar_data:
                        if tempat["id"] == data_lama["id"]:
                            tempat.update(data_baru)
                            break
                else:
                    nomor_baru = max(
                        [int(item["id"]) for item in self.daftar_data],
                        default=0
                    ) + 1

                    objek = TempatFotocopy(
                        nomor_baru,
                        data_baru["nama"],
                        data_baru["kategori"],
                        data_baru["alamat"],
                        data_baru["kontak"],
                        data_baru["harga_hitam_putih"],
                        data_baru["harga_warna"],
                        data_baru["harga_cetak"]
                    )

                    self.daftar_data.append(objek.ke_dict())

                self.simpan_dan_tampilkan()
                form.destroy()

                messagebox.showinfo(
                    "Berhasil",
                    "Data berhasil disimpan."
                )

            except ValueError as error:
                messagebox.showerror("Input Tidak Valid", str(error))

        tk.Button(
            form,
            text="Simpan",
            command=simpan,
            bg="#B9DDF2",
            fg="#477DA8",
            font=("Arial", 10, "bold"),
            width=18,
            pady=7
        ).pack(pady=20)

    def tambah_data(self):
        self.buat_form("Tambah Tempat Fotocopy")

    def ubah_data(self):
        pilihan = self.tabel.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih data yang ingin diubah."
            )
            return

        id_data = self.tabel.item(pilihan[0])["values"][0]

        data_lama = next(
            (item for item in self.daftar_data
             if item["id"] == str(id_data)),
            None
        )

        if data_lama:
            self.buat_form("Ubah Tempat Fotocopy", data_lama)

    def hapus_data(self):
        pilihan = self.tabel.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih data yang ingin dihapus."
            )
            return

        id_data = str(self.tabel.item(pilihan[0])["values"][0])

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            "Yakin ingin menghapus data ini?"
        )

        if konfirmasi:
            self.daftar_data = [
                item for item in self.daftar_data
                if item["id"] != id_data
            ]

            self.simpan_dan_tampilkan()

            messagebox.showinfo(
                "Berhasil",
                "Data berhasil dihapus."
            )

    def hitung_biaya(self):
        pilihan = self.tabel.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih tempat fotocopy terlebih dahulu."
            )
            return

        id_data = str(self.tabel.item(pilihan[0])["values"][0])

        tempat = next(
            (item for item in self.daftar_data
             if item["id"] == id_data),
            None
        )

        if not tempat:
            return

        form = tk.Toplevel(self.root)
        form.title("Hitung Biaya")
        form.geometry("420x400")
        form.configure(bg="#FCEEF3")
        form.resizable(False, False)

        tk.Label(
            form,
            text="Hitung Biaya Fotocopy",
            font=("Arial", 16, "bold"),
            bg="#FCEEF3",
            fg="#477DA8"
        ).pack(pady=15)

        tk.Label(
            form,
            text="Tempat: " + tempat["nama"],
            bg="#FCEEF3",
            fg="#477DA8"
        ).pack(pady=5)

        tk.Label(
            form,
            text="Pilih Layanan",
            bg="#FCEEF3",
            fg="#477DA8"
        ).pack(pady=5)

        layanan = ttk.Combobox(
            form,
            values=["Hitam Putih", "Warna", "Cetak"],
            state="readonly",
            width=25
        )
        layanan.pack(pady=5)
        layanan.set("Hitam Putih")

        tk.Label(
            form,
            text="Jumlah Lembar",
            bg="#FCEEF3",
            fg="#477DA8"
        ).pack(pady=5)

        jumlah = tk.Entry(form, width=28)
        jumlah.pack(pady=5)

        label_harga = tk.Label(
            form,
            text="Harga per lembar: Rp0",
            bg="#FCEEF3",
            fg="#477DA8"
        )
        label_harga.pack(pady=10)

        label_total = tk.Label(
            form,
            text="Total Biaya: Rp0",
            font=("Arial", 14, "bold"),
            bg="#DDEFFC",
            fg="#477DA8",
            padx=15,
            pady=12
        )
        label_total.pack(pady=15)

        def perbarui_total(event=None):
            jenis = layanan.get()

            kolom_harga = {
                "Hitam Putih": "harga_hitam_putih",
                "Warna": "harga_warna",
                "Cetak": "harga_cetak"
            }

            harga = int(tempat[kolom_harga[jenis]])

            label_harga.config(
                text=f"Harga per lembar: Rp{harga:,}".replace(",", ".")
            )

            try:
                banyak = int(jumlah.get())

                if banyak > 0:
                    total = hitung_total(harga, banyak)
                    label_total.config(
                        text=f"Total Biaya: Rp{total:,}".replace(",", ".")
                    )
                else:
                    label_total.config(text="Total Biaya: Rp0")

            except ValueError:
                label_total.config(text="Total Biaya: Rp0")

        layanan.bind("<<ComboboxSelected>>", perbarui_total)
        jumlah.bind("<KeyRelease>", perbarui_total)

        tk.Button(
            form,
            text="Tutup",
            command=form.destroy,
            bg="#F4C6D7",
            fg="#477DA8",
            width=15,
            pady=6
        ).pack(pady=10)

        perbarui_total()