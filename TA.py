import csv
import os
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

NAMA_FILE = "stok_kedaluwarsa.csv"
JENIS_LIST = ["Bahan Makanan", "Minuman", "Obat / Vitamin", "Bumbu & Stok"]


# [Modul 6 - OOP: Class & Object]
class ItemBarang:
    def __init__(self, nama: str, jenis: str, jumlah: int, tgl_exp: date):
        # [Modul 1 - Variabel & Tipe Data]
        self.nama = nama
        self.jenis = jenis
        self.jumlah = jumlah
        self.tgl_exp = tgl_exp

    def hitung_sisa_hari(self, hari_ini: date) -> int:
        return (self.tgl_exp - hari_ini).days

    # [Modul 2 - Pengkondisian]
    def tentukan_status(self, hari_ini: date) -> str:
        sisa = self.hitung_sisa_hari(hari_ini)
        if sisa < 0:
            return "Kedaluwarsa"
        elif sisa <= 3:
            return "Segera Habis"
        else:
            return "Aman"


class AplikasiKedaluwarsa:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Pemantau Masa Kedaluwarsa Barang")
        self.root.geometry("800x530")
        self.root.resizable(False, False)

        # [Modul 4 - Array / List]
        self.daftar_barang: list[ItemBarang] = []

        self._bangun_gui()
        self.muat_csv()
        self.perbarui_tampilan()

    # [Modul 7 - GUI]
    def _bangun_gui(self):
        tk.Label(
            self.root,
            text="PEMANTAU MASA KEDALUWARSA BARANG",
            font=("Arial", 14, "bold"),
        ).pack(pady=(12, 6))

        # Frame Input
        frame_input = tk.LabelFrame(self.root, text="Tambah Barang", padx=10, pady=8)
        frame_input.pack(fill="x", padx=15, pady=5)

        tk.Label(frame_input, text="Nama Barang:").grid(row=0, column=0, sticky="w", padx=4)
        self.entry_nama = tk.Entry(frame_input, width=22)
        self.entry_nama.grid(row=0, column=1, padx=4)

        tk.Label(frame_input, text="Jenis:").grid(row=0, column=2, sticky="w", padx=4)
        self.combo_jenis = ttk.Combobox(
            frame_input, values=JENIS_LIST, state="readonly", width=16
        )
        self.combo_jenis.current(0)
        self.combo_jenis.grid(row=0, column=3, padx=4)

        tk.Label(frame_input, text="Jumlah:").grid(row=0, column=4, sticky="w", padx=4)
        self.entry_jumlah = tk.Entry(frame_input, width=8)
        self.entry_jumlah.insert(0, "1")
        self.entry_jumlah.grid(row=0, column=5, padx=4)

        tk.Label(frame_input, text="Exp (YYYY-MM-DD):").grid(row=0, column=6, sticky="w", padx=4)
        self.entry_exp = tk.Entry(frame_input, width=12)
        self.entry_exp.insert(0, "2026-12-01")
        self.entry_exp.grid(row=0, column=7, padx=4)

        tk.Button(
            frame_input,
            text="Simpan",
            command=self.tambah_barang,
            bg="#1565c0",
            fg="white",
            width=9,
        ).grid(row=0, column=8, padx=(6, 0))

        # Frame Aksi
        frame_aksi = tk.Frame(self.root)
        frame_aksi.pack(fill="x", padx=15, pady=5)

        tk.Button(
            frame_aksi,
            text="Hapus Item Terpilih",
            command=self.hapus_terpilih,
            bg="#c62828",
            fg="white",
        ).pack(side="right", padx=2)

        tk.Button(
            frame_aksi,
            text="Hapus Semua",
            command=self.hapus_semua,
        ).pack(side="right", padx=2)

        # Tabel
        kolom = ("nama", "jenis", "jumlah", "exp", "sisa", "status")
        self.tabel = ttk.Treeview(self.root, columns=kolom, show="headings", height=12)
        self.tabel.heading("nama", text="Nama Barang")
        self.tabel.heading("jenis", text="Jenis")
        self.tabel.heading("jumlah", text="Jumlah")
        self.tabel.heading("exp", text="Tgl Kedaluwarsa")
        self.tabel.heading("sisa", text="Sisa Waktu")
        self.tabel.heading("status", text="Status")

        self.tabel.column("nama", width=210)
        self.tabel.column("jenis", width=130, anchor="center")
        self.tabel.column("jumlah", width=70, anchor="center")
        self.tabel.column("exp", width=120, anchor="center")
        self.tabel.column("sisa", width=110, anchor="center")
        self.tabel.column("status", width=125, anchor="center")
        self.tabel.pack(fill="x", padx=15, pady=5)

        # Frame Ringkasan
        frame_rekap = tk.LabelFrame(self.root, text="Ringkasan Kondisi Barang", padx=12, pady=8)
        frame_rekap.pack(fill="x", padx=15, pady=5)

        self.label_ringkasan = tk.Label(
            frame_rekap,
            text="Total Item: 0 | Aman: 0 | Segera Habis (<=3 hari): 0 | Kedaluwarsa: 0",
            font=("Arial", 10, "bold"),
        )
        self.label_ringkasan.pack(anchor="w")

    # [Modul 5 - Function / Method & Modul 2 - Pengkondisian]
    def tambah_barang(self):
        nama = self.entry_nama.get().strip()
        jenis = self.combo_jenis.get().strip()
        jumlah_teks = self.entry_jumlah.get().strip()
        exp_teks = self.entry_exp.get().strip()

        if not nama:
            messagebox.showwarning("Peringatan", "Nama barang tidak boleh kosong.")
            return

        try:
            jumlah = int(jumlah_teks)
            if jumlah <= 0:
                messagebox.showwarning("Peringatan", "Jumlah harus lebih dari 0.")
                return
        except ValueError:
            messagebox.showerror("Input Salah", "Jumlah harus berupa bilangan bulat.")
            return

        try:
            tgl_exp = datetime.strptime(exp_teks, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Format Tanggal Salah", "Gunakan format YYYY-MM-DD, contoh: 2026-12-01")
            return

        barang = ItemBarang(nama, jenis, jumlah, tgl_exp)
        self.daftar_barang.append(barang)
        self.simpan_csv()

        self.entry_nama.delete(0, tk.END)
        self.perbarui_tampilan()

    def hapus_terpilih(self):
        terpilih = self.tabel.selection()
        if not terpilih:
            messagebox.showinfo("Info", "Pilih barang yang ingin dihapus terlebih dahulu.")
            return
        idx = self.tabel.index(terpilih[0])
        self.daftar_barang.pop(idx)
        self.simpan_csv()
        self.perbarui_tampilan()

    def hapus_semua(self):
        if not self.daftar_barang:
            return
        if messagebox.askyesno("Konfirmasi", "Hapus semua data barang?"):
            self.daftar_barang.clear()
            self.simpan_csv()
            self.perbarui_tampilan()

    # [Modul 3 - Perulangan]
    def perbarui_tampilan(self):
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)

        hari_ini = date.today()
        jml_aman = 0
        jml_segera = 0
        jml_exp = 0

        for item in self.daftar_barang:
            sisa = item.hitung_sisa_hari(hari_ini)
            status = item.tentukan_status(hari_ini)

            if status == "Kedaluwarsa":
                jml_exp += 1
                teks_sisa = f"Lewat {abs(sisa)} hari"
            elif status == "Segera Habis":
                jml_segera += 1
                teks_sisa = f"{sisa} hari lagi"
            else:
                jml_aman += 1
                teks_sisa = f"{sisa} hari lagi"

            self.tabel.insert(
                "",
                "end",
                values=(
                    item.nama,
                    item.jenis,
                    item.jumlah,
                    item.tgl_exp.strftime("%Y-%m-%d"),
                    teks_sisa,
                    status,
                ),
            )

        self.label_ringkasan.config(
            text=(
                f"Total Item: {len(self.daftar_barang)} | "
                f"Aman: {jml_aman} | "
                f"Segera Habis (<=3 hari): {jml_segera} | "
                f"Kedaluwarsa: {jml_exp}"
            )
        )

    def simpan_csv(self):
        with open(NAMA_FILE, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["nama", "jenis", "jumlah", "tgl_exp"])
            for item in self.daftar_barang:
                writer.writerow([item.nama, item.jenis, item.jumlah, item.tgl_exp.strftime("%Y-%m-%d")])

    def muat_csv(self):
        if not os.path.exists(NAMA_FILE):
            return
        with open(NAMA_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    nama = row["nama"].strip()
                    jenis = row["jenis"].strip()
                    jumlah = int(row["jumlah"])
                    tgl_exp = datetime.strptime(row["tgl_exp"].strip(), "%Y-%m-%d").date()
                    if nama and jumlah > 0:
                        self.daftar_barang.append(ItemBarang(nama, jenis, jumlah, tgl_exp))
                except (KeyError, ValueError, TypeError):
                    continue


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiKedaluwarsa(root)
    root.mainloop()