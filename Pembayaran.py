import tkinter as tk
from tkinter import messagebox


class AplikasiPembayaran:
    def __init__(self, root):
        self.root = root
        self.root.title("Pembayaran")
        self.root.geometry("600x480")
        self.root.configure(bg="#f2f2f2")
        self.root.resizable(False, False)

        self.total = 17248

        tk.Label(
            root, text="PEMBAYARAN",
            font=("Arial", 18, "bold"),
            bg="#f2f2f2", fg="#333333"
        ).pack(pady=15)

        frame = tk.Frame(root, bg="white", padx=25, pady=20)
        frame.pack(padx=20, fill="both", expand=True)

        tk.Label(
            frame, text="Total Belanja:",
            font=("Arial", 12), bg="white"
        ).grid(row=0, column=0, sticky="w", pady=10)

        tk.Label(
            frame, text="Rp 17.248",
            font=("Arial", 20, "bold"),
            bg="white", fg="#176B45"
        ).grid(row=0, column=1, sticky="e", pady=10)

        tk.Label(
            frame, text="Tunai (Rp):",
            font=("Arial", 11), bg="white"
        ).grid(row=1, column=0, sticky="w", pady=8)

        self.tunai = tk.Entry(frame, font=("Arial", 12))
        self.tunai.grid(row=1, column=1, sticky="ew", pady=8)
        self.tunai.insert(0, "20000")

        tk.Label(
            frame, text="Kredit (Rp):",
            font=("Arial", 11), bg="white"
        ).grid(row=2, column=0, sticky="w", pady=8)

        self.kredit = tk.Entry(frame, font=("Arial", 12))
        self.kredit.grid(row=2, column=1, sticky="ew", pady=8)
        self.kredit.insert(0, "0")

        tk.Label(
            frame, text="Kartu Debit (Rp):",
            font=("Arial", 11), bg="white"
        ).grid(row=3, column=0, sticky="w", pady=8)

        self.debit = tk.Entry(frame, font=("Arial", 12))
        self.debit.grid(row=3, column=1, sticky="ew", pady=8)
        self.debit.insert(0, "0")

        tk.Label(
            frame, text="Kartu Kredit (Rp):",
            font=("Arial", 11), bg="white"
        ).grid(row=4, column=0, sticky="w", pady=8)

        self.kartu_kredit = tk.Entry(frame, font=("Arial", 12))
        self.kartu_kredit.grid(
            row=4, column=1, sticky="ew", pady=8
        )
        self.kartu_kredit.insert(0, "0")

        tk.Label(
            frame, text="Total Bayar:",
            font=("Arial", 12, "bold"), bg="white"
        ).grid(row=5, column=0, sticky="w", pady=12)

        self.total_bayar = tk.Label(
            frame, text="Rp 20.000",
            font=("Arial", 13, "bold"),
            bg="#e1e8e4", fg="#176B45"
        )
        self.total_bayar.grid(
            row=5, column=1, sticky="ew", pady=12
        )

        tk.Label(
            frame, text="Kembalian:",
            font=("Arial", 12, "bold"), bg="white"
        ).grid(row=6, column=0, sticky="w", pady=8)

        self.kembalian = tk.Label(
            frame, text="Rp 2.752",
            font=("Arial", 13, "bold"),
            bg="#e1e8e4", fg="#176B45"
        )
        self.kembalian.grid(
            row=6, column=1, sticky="ew", pady=8
        )

        tombol = tk.Frame(frame, bg="white")
        tombol.grid(
            row=7, column=0, columnspan=2, pady=20
        )

        tk.Button(
            tombol, text="Hitung",
            width=12, bg="#176B45", fg="white",
            command=self.hitung
        ).pack(side="left", padx=5)

        tk.Button(
            tombol, text="Simpan",
            width=12, command=self.simpan
        ).pack(side="left", padx=5)

        tk.Button(
            tombol, text="Batal",
            width=12, command=self.root.destroy
        ).pack(side="left", padx=5)

        frame.columnconfigure(1, weight=1)

    def ambil_nilai(self, entry):
        teks = entry.get().strip()
        nilai = int(teks) if teks else 0

        if nilai < 0:
            raise ValueError("Pembayaran tidak boleh negatif.")

        return nilai

    def hitung(self):
        try:
            tunai = self.ambil_nilai(self.tunai)
            kredit = self.ambil_nilai(self.kredit)
            debit = self.ambil_nilai(self.debit)
            kartu_kredit = self.ambil_nilai(
                self.kartu_kredit
            )

            total_bayar = tunai + kredit + debit + kartu_kredit

            self.total_bayar.config(
                text=f"Rp {total_bayar:,}".replace(",", ".")
            )

            if total_bayar >= self.total:
                kembali = total_bayar - self.total
                self.kembalian.config(
                    text=f"Rp {kembali:,}".replace(",", ".")
                )
            else:
                kurang = self.total - total_bayar
                self.kembalian.config(
                    text="Kurang Rp "
                    + f"{kurang:,}".replace(",", ".")
                )

        except ValueError:
            messagebox.showerror(
                "Kesalahan",
                "Masukkan angka pembayaran yang valid."
            )

    def simpan(self):
        try:
            total_bayar = sum([
                self.ambil_nilai(self.tunai),
                self.ambil_nilai(self.kredit),
                self.ambil_nilai(self.debit),
                self.ambil_nilai(self.kartu_kredit)
            ])

            if total_bayar < self.total:
                messagebox.showwarning(
                    "Pembayaran",
                    "Pembayaran belum mencukupi."
                )
                return

            self.hitung()
            messagebox.showinfo(
                "Berhasil",
                "Transaksi pembayaran berhasil disimpan."
            )

        except ValueError:
            messagebox.showerror(
                "Kesalahan",
                "Masukkan angka pembayaran yang valid."
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiPembayaran(root)
    root.mainloop()