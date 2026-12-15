import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bansos.db")

# Bobot contoh akademik, bukan bobot resmi pemerintah. Total = 100%.
BOBOT = {
    "Umur": 0.10,
    "Pekerjaan": 0.15,
    "Pendapatan": 0.20,
    "Status Perkawinan": 0.05,
    "Kondisi Rumah": 0.15,
    "Pendidikan": 0.05,
    "Disabilitas": 0.10,
    "Aset": 0.10,
    "Jumlah Tanggungan": 0.10,
}

PILIHAN = {
    "Pekerjaan": [
        "Tidak bekerja", "Petani", "Buruh harian", "Wiraswasta kecil",
        "Karyawan swasta", "PNS/TNI/Polri"
    ],
    "Status Perkawinan": ["Belum menikah", "Menikah", "Cerai hidup", "Cerai mati"],
    "Kondisi Rumah": ["Sangat tidak layak", "Kurang layak", "Cukup layak", "Layak"],
    "Pendidikan": ["Tidak sekolah", "SD", "SMP", "SMA/SMK", "Perguruan tinggi"],
    "Disabilitas": ["Ya", "Tidak"],
    "Kepemilikan Aset": ["Tidak ada", "Sedikit", "Sedang", "Banyak"],
}

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS calon (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL,
                umur INTEGER NOT NULL,
                pekerjaan TEXT NOT NULL,
                pendapatan INTEGER NOT NULL,
                perkawinan TEXT NOT NULL,
                rumah TEXT NOT NULL,
                pendidikan TEXT NOT NULL,
                disabilitas TEXT NOT NULL,
                aset TEXT NOT NULL,
                tanggungan INTEGER NOT NULL
            )
        """)

def angka_indonesia(teks, nama_field):
    # Menerima angka biasa atau format seperti "Rp 1.000.000".
    bersih = str(teks).strip().lower().replace("rp", "").replace(" ", "")
    bersih = bersih.replace(".", "").replace(",", "")
    if not bersih:
        raise ValueError(f"{nama_field} harus diisi dengan angka.")
    try:
        nilai = int(bersih)
    except ValueError:
        raise ValueError(f"{nama_field} harus berupa angka. Contoh: 1000000")
    if nilai < 0:
        raise ValueError(f"{nama_field} tidak boleh negatif.")
    return nilai

def skor_umur(umur):
    if umur < 18: return 3
    if umur <= 59: return 2
    return 5

def skor_pekerjaan(pekerjaan):
    return {
        "Tidak bekerja": 5, "Petani": 4, "Buruh harian": 4,
        "Wiraswasta kecil": 3, "Karyawan swasta": 2, "PNS/TNI/Polri": 1
    }.get(pekerjaan, 1)

def skor_pendapatan(pendapatan):
    if pendapatan < 500_000: return 5
    if pendapatan < 1_000_000: return 4
    if pendapatan < 2_000_000: return 3
    if pendapatan < 3_500_000: return 2
    return 1

def skor_perkawinan(status):
    return {"Belum menikah": 2, "Menikah": 3, "Cerai hidup": 4, "Cerai mati": 5}.get(status, 1)

def skor_rumah(rumah):
    return {"Sangat tidak layak": 5, "Kurang layak": 4, "Cukup layak": 2, "Layak": 1}.get(rumah, 1)

def skor_pendidikan(pendidikan):
    return {"Tidak sekolah": 5, "SD": 4, "SMP": 3, "SMA/SMK": 2, "Perguruan tinggi": 1}.get(pendidikan, 1)

def skor_disabilitas(disabilitas):
    return 5 if disabilitas == "Ya" else 1

def skor_aset(aset):
    return {"Tidak ada": 5, "Sedikit": 4, "Sedang": 2, "Banyak": 1}.get(aset, 1)

def skor_tanggungan(jumlah):
    if jumlah == 0: return 1
    if jumlah == 1: return 2
    if jumlah == 2: return 3
    if jumlah <= 4: return 4
    return 5

def rupiah(n):
    return "Rp " + f"{int(n):,}".replace(",", ".")

class AplikasiBansos:
    def __init__(self, root):
        self.root = root
        self.root.title("SPK BANSOS - Tema Toska")
        self.root.geometry("1360x850")
        self.root.minsize(1100, 700)
        self.root.configure(bg="#e8f5f2")
        self.vars = {}
        self.entries = {}
        self.combos = {}
        self.bangun_ui()
        self.muat_data()

    def bangun_ui(self):
        header = tk.Frame(self.root, bg="#123c46", height=90)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="SPK BANTUAN SOSIAL", font=("Segoe UI", 23, "bold"),
                 fg="white", bg="#123c46").pack(pady=(13, 0))
        tk.Label(header, text="Sistem Pendukung Keputusan Metode SAW",
                 font=("Segoe UI", 11), fg="#cdeee8", bg="#123c46").pack()

        main = tk.Frame(self.root, bg="#e8f5f2")
        main.pack(fill="both", expand=True, padx=22, pady=15)

        # Form panel
        form = tk.LabelFrame(main, text=" FORM DATA CALON PENERIMA ",
                             font=("Segoe UI", 11, "bold"), bg="#f5fbfa",
                             fg="#174e4f", padx=15, pady=12, bd=1, relief="groove")
        form.pack(fill="x", pady=(0, 12))

        field_defs = [
            ("Nama Lengkap", "entry"),
            ("Umur (tahun)", "entry"),
            ("Pekerjaan", "combo"),
            ("Pendapatan per bulan (Rp)", "entry"),
            ("Status Perkawinan", "combo"),
            ("Kondisi Rumah", "combo"),
            ("Pendidikan", "combo"),
            ("Disabilitas", "combo"),
            ("Kepemilikan Aset", "combo"),
            ("Jumlah Tanggungan", "entry"),
        ]
        for idx, (label, tipe) in enumerate(field_defs):
            row, col = divmod(idx, 4)
            cell = tk.Frame(form, bg="#f5fbfa")
            cell.grid(row=row, column=col, sticky="ew", padx=8, pady=7)
            tk.Label(cell, text=label, font=("Segoe UI", 9, "bold"),
                     bg="#f5fbfa", fg="#234448").pack(anchor="w", pady=(0, 5))
            var = tk.StringVar()
            self.vars[label] = var
            if tipe == "combo":
                key = label
                if label == "Pekerjaan":
                    values = PILIHAN["Pekerjaan"]
                elif label == "Status Perkawinan":
                    values = PILIHAN["Status Perkawinan"]
                elif label == "Kondisi Rumah":
                    values = PILIHAN["Kondisi Rumah"]
                elif label == "Pendidikan":
                    values = PILIHAN["Pendidikan"]
                elif label == "Disabilitas":
                    values = PILIHAN["Disabilitas"]
                else:
                    values = PILIHAN["Kepemilikan Aset"]
                widget = ttk.Combobox(cell, textvariable=var, values=values, state="readonly", width=24)
                widget.current(0)
                self.combos[label] = widget
            else:
                widget = ttk.Entry(cell, textvariable=var, width=27)
                if label == "Pendapatan per bulan (Rp)":
                    var.set("1000000")
                elif label == "Umur (tahun)":
                    var.set("30")
                elif label == "Jumlah Tanggungan":
                    var.set("0")
                self.entries[label] = widget
            widget.pack(fill="x", ipady=3)

        for c in range(4):
            form.grid_columnconfigure(c, weight=1)

        buttons = tk.Frame(form, bg="#f5fbfa")
        buttons.grid(row=3, column=0, columnspan=4, sticky="w", padx=8, pady=(8, 0))
        self.tombol(buttons, "SIMPAN DATA", "#159a8c", self.simpan, 14).pack(side="left", padx=(0, 10))
        self.tombol(buttons, "RESET", "#426b72", self.reset_form, 10).pack(side="left", padx=(0, 10))
        self.tombol(buttons, "HAPUS DATA", "#d45d68", self.hapus_data, 12).pack(side="left", padx=(0, 10))

        # Data table
        data_panel = tk.Frame(main, bg="#e8f5f2")
        data_panel.pack(fill="both", expand=True)
        tk.Label(data_panel, text="DATA CALON PENERIMA BANTUAN",
                 font=("Segoe UI", 12, "bold"), bg="#e8f5f2", fg="#174e4f").pack(anchor="w", pady=(0, 7))
        table_frame = tk.Frame(data_panel, bg="white", bd=1, relief="solid")
        table_frame.pack(fill="both", expand=True)
        columns = ("id", "nama", "umur", "pekerjaan", "pendapatan", "perkawinan",
                   "rumah", "pendidikan", "disabilitas", "aset", "tanggungan")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8, selectmode="browse")
        headings = {
            "id":"ID", "nama":"Nama", "umur":"Umur", "pekerjaan":"Pekerjaan",
            "pendapatan":"Pendapatan", "perkawinan":"Perkawinan", "rumah":"Kondisi Rumah",
            "pendidikan":"Pendidikan", "disabilitas":"Disabilitas", "aset":"Aset",
            "tanggungan":"Tanggungan"
        }
        widths = {"id":45, "nama":150, "umur":65, "pekerjaan":135, "pendapatan":130,
                  "perkawinan":120, "rumah":135, "pendidikan":105, "disabilitas":90,
                  "aset":105, "tanggungan":90}
        for c in columns:
            self.tree.heading(c, text=headings[c])
            self.tree.column(c, width=widths[c], minwidth=60, anchor="center")
        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Process SAW
        self.tombol(main, "PROSES PERHITUNGAN SAW", "#177e89", self.proses_saw, 30).pack(fill="x", pady=12, ipady=5)

        result_panel = tk.Frame(main, bg="#e8f5f2")
        result_panel.pack(fill="both", expand=True)
        tk.Label(result_panel, text="HASIL PERANGKINGAN PENERIMA BANTUAN",
                 font=("Segoe UI", 12, "bold"), bg="#e8f5f2", fg="#174e4f").pack(anchor="w", pady=(0, 7))
        result_frame = tk.Frame(result_panel, bg="white", bd=1, relief="solid")
        result_frame.pack(fill="both", expand=True)
        self.rank_tree = ttk.Treeview(result_frame, columns=("rank", "nama", "nilai", "status"),
                                      show="headings", height=5)
        for c, title, width in [
            ("rank", "Ranking", 100), ("nama", "Nama Penerima", 360),
            ("nilai", "Nilai SAW", 180), ("status", "Keterangan", 360)
        ]:
            self.rank_tree.heading(c, text=title)
            self.rank_tree.column(c, width=width, anchor="center")
        self.rank_tree.pack(fill="both", expand=True)

        bottom = tk.Frame(main, bg="#e8f5f2")
        bottom.pack(fill="x", pady=(8, 0))
        self.tombol(bottom, "EKSPOR HASIL CSV", "#426b72", self.ekspor_csv, 18).pack(side="left")
        tk.Label(bottom, text="Catatan: hasil hanya rekomendasi verifikasi, bukan keputusan otomatis.",
                 font=("Segoe UI", 8), fg="#557174", bg="#e8f5f2").pack(side="right")

    def tombol(self, parent, teks, warna, command, width):
        return tk.Button(parent, text=teks, command=command, width=width,
                         bg=warna, fg="white", activebackground=warna,
                         activeforeground="white", relief="flat", bd=0,
                         font=("Segoe UI", 9, "bold"), cursor="hand2", padx=10, pady=8)

    def ambil_form(self):
        nama = self.vars["Nama Lengkap"].get().strip()
        if not nama:
            raise ValueError("Nama lengkap wajib diisi.")
        umur = angka_indonesia(self.vars["Umur (tahun)"].get(), "Umur")
        pendapatan = angka_indonesia(self.vars["Pendapatan per bulan (Rp)"].get(), "Pendapatan")
        tanggungan = angka_indonesia(self.vars["Jumlah Tanggungan"].get(), "Jumlah tanggungan")
        if umur > 120:
            raise ValueError("Umur maksimal 120 tahun.")
        return (
            nama, umur, self.vars["Pekerjaan"].get(), pendapatan,
            self.vars["Status Perkawinan"].get(), self.vars["Kondisi Rumah"].get(),
            self.vars["Pendidikan"].get(), self.vars["Disabilitas"].get(),
            self.vars["Kepemilikan Aset"].get(), tanggungan
        )

    def simpan(self):
        try:
            data = self.ambil_form()
            with sqlite3.connect(DB_PATH) as con:
                con.execute("""INSERT INTO calon
                    (nama, umur, pekerjaan, pendapatan, perkawinan, rumah, pendidikan, disabilitas, aset, tanggungan)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", data)
            self.muat_data()
            self.reset_form(keep_message=True)
            messagebox.showinfo("Berhasil", "Data calon penerima berhasil disimpan.")
        except ValueError as e:
            messagebox.showerror("Kesalahan", str(e))
        except sqlite3.Error as e:
            messagebox.showerror("Kesalahan Database", str(e))

    def muat_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        with sqlite3.connect(DB_PATH) as con:
            rows = con.execute("SELECT id,nama,umur,pekerjaan,pendapatan,perkawinan,rumah,pendidikan,disabilitas,aset,tanggungan FROM calon ORDER BY id").fetchall()
        for row in rows:
            tampilan = list(row)
            tampilan[4] = rupiah(tampilan[4])
            self.tree.insert("", "end", values=tampilan)

    def reset_form(self, keep_message=False):
        for label, var in self.vars.items():
            if label in self.combos:
                self.combos[label].current(0)
            elif label == "Umur (tahun)":
                var.set("30")
            elif label == "Pendapatan per bulan (Rp)":
                var.set("1000000")
            elif label == "Jumlah Tanggungan":
                var.set("0")
            else:
                var.set("")

    def hapus_data(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Pilih data", "Pilih satu baris calon pada tabel data terlebih dahulu.")
            return
        item = self.tree.item(selected[0])
        calon_id = item["values"][0]
        if messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus data yang dipilih?"):
            with sqlite3.connect(DB_PATH) as con:
                con.execute("DELETE FROM calon WHERE id = ?", (calon_id,))
            self.muat_data()
            self.proses_saw(silent=True)

    def hitung_nilai(self, row):
        nama, umur, pekerjaan, pendapatan, perkawinan, rumah, pendidikan, disabilitas, aset, tanggungan = row
        # Skala kebutuhan 1-5: nilai lebih tinggi berarti kebutuhan terindikasi lebih tinggi.
        nilai = {
            "Umur": skor_umur(umur),
            "Pekerjaan": skor_pekerjaan(pekerjaan),
            "Pendapatan": skor_pendapatan(pendapatan),
            "Status Perkawinan": skor_perkawinan(perkawinan),
            "Kondisi Rumah": skor_rumah(rumah),
            "Pendidikan": skor_pendidikan(pendidikan),
            "Disabilitas": skor_disabilitas(disabilitas),
            "Aset": skor_aset(aset),
            "Jumlah Tanggungan": skor_tanggungan(tanggungan),
        }
        total = sum((nilai[k] / 5.0) * BOBOT[k] for k in BOBOT)
        return round(total, 4)

    def proses_saw(self, silent=False):
        for item in self.rank_tree.get_children():
            self.rank_tree.delete(item)
        with sqlite3.connect(DB_PATH) as con:
            rows = con.execute("SELECT nama,umur,pekerjaan,pendapatan,perkawinan,rumah,pendidikan,disabilitas,aset,tanggungan FROM calon").fetchall()
        if not rows:
            if not silent:
                messagebox.showwarning("Data kosong", "Masukkan data calon penerima terlebih dahulu.")
            return
        hasil = []
        for row in rows:
            nilai = self.hitung_nilai(row)
            hasil.append((row[0], nilai))
        hasil.sort(key=lambda x: x[1], reverse=True)
        for i, (nama, nilai) in enumerate(hasil, 1):
            keterangan = "Prioritas verifikasi lebih tinggi" if i == 1 else "Perlu verifikasi sesuai kondisi"
            self.rank_tree.insert("", "end", values=(i, nama, f"{nilai:.4f}", keterangan))
        if not silent:
            messagebox.showinfo("Selesai", "Perhitungan SAW selesai. Hasil merupakan urutan prioritas verifikasi.")

    def ekspor_csv(self):
        with sqlite3.connect(DB_PATH) as con:
            rows = con.execute("SELECT id,nama,umur,pekerjaan,pendapatan,perkawinan,rumah,pendidikan,disabilitas,aset,tanggungan FROM calon ORDER BY id").fetchall()
        if not rows:
            messagebox.showwarning("Data kosong", "Belum ada data untuk diekspor.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="data_bansos.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Nama", "Umur", "Pekerjaan", "Pendapatan", "Status Perkawinan", "Kondisi Rumah", "Pendidikan", "Disabilitas", "Kepemilikan Aset", "Jumlah Tanggungan"])
            writer.writerows(rows)
        messagebox.showinfo("Berhasil", f"Data berhasil diekspor ke:\n{path}")

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = AplikasiBansos(root)
    root.mainloop()
