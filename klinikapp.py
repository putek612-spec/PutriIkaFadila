import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

GREEN = "#087c42"
DARK = "#045a30"
MINT = "#e8f8e9"
PALE = "#f5fcf5"
WHITE = "#ffffff"
TEXT = "#173d2a"
MUTED = "#698173"

MEDICINES = [
    {"name":"Paracetamol", "category":"Analgesik", "price":2000, "icon":"💊"},
    {"name":"Vitamin C", "category":"Vitamin", "price":5000, "icon":"🍊"},
    {"name":"Antasida", "category":"Pencernaan", "price":7000, "icon":"🧴"},
    {"name":"OBH Combi", "category":"Batuk", "price":8000, "icon":"🧪"},
    {"name":"Bodrex", "category":"Analgesik", "price":6000, "icon":"💊"},
    {"name":"Masker Medis", "category":"Perawatan", "price":10000, "icon":"😷"},
    {"name":"Hand Sanitizer", "category":"Perawatan", "price":15000, "icon":"🧴"},
    {"name":"Vitamin B Kompleks", "category":"Vitamin", "price":9000, "icon":"🟠"},
    {"name":"Oralit", "category":"Pencernaan", "price":3000, "icon":"🥤"},
    {"name":"Termometer", "category":"Perawatan", "price":50000, "icon":"🌡"},
    {"name":"Minyak Kayu Putih", "category":"Perawatan", "price":12000, "icon":"🧴"},
    {"name":"Tablet Hisap", "category":"Analgesik", "price":5000, "icon":"🍬"},
]
DOCTORS = [
    ("dr. Anita Sari", "Dokter Umum", "4.9"),
    ("dr. Budi Santoso", "Dokter Umum", "4.8"),
    ("dr. Rina Marlina", "Dokter Anak", "4.9"),
    ("dr. Dedi Pratama", "Dokter Spesialis", "4.8"),
]

def money(n):
    return "Rp" + f"{n:,}".replace(",", ".")

class ClinicApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Klinik Sehat Mandiri")
        self.root.geometry("1180x760")
        self.root.minsize(920, 620)
        self.root.configure(bg=PALE)
        self.cart = {}
        self.receipts = []
        self.receipt_no = 1
        self.selected_doctor = tk.StringVar(value=DOCTORS[0][0])
        self.patient = tk.StringVar(value="Putri Ika Fadila")
        self.payment = tk.StringVar(value="Tunai")
        self.search = tk.StringVar()
        self.filter_category = tk.StringVar(value="Semua")
        self.build_shell()
        self.show_page("Beranda")

    def build_shell(self):
        sidebar = tk.Frame(self.root, bg=GREEN, width=205)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="✚", bg=GREEN, fg="#d6ffdf", font=("Arial", 38, "bold")).pack(pady=(25, 0))
        tk.Label(sidebar, text="Klinik\\nSehat Mandiri", bg=GREEN, fg=WHITE,
                 font=("Arial", 18, "bold"), justify="center").pack(pady=(2, 28))
        for name, symbol in [("Beranda","⌂"),("Obat-obatan","✚"),("Konsultasi Dokter","♙"),("Riwayat & Resi","▤"),("Profil Pasien","♧")]:
            tk.Button(sidebar, text=f"{symbol}   {name}", anchor="w", padx=16, pady=12,
                      bg=GREEN, fg=WHITE, activebackground="#c9f3cc", activeforeground=DARK,
                      relief="flat", bd=0, font=("Arial", 11, "bold"),
                      command=lambda n=name: self.show_page(n)).pack(fill="x", padx=10, pady=3)
        tk.Label(sidebar, text="Sehat Hari Ini,\\nBahagia Nanti ♥", bg=GREEN, fg="#d9ffdf",
                 font=("Arial", 10, "italic"), justify="center").pack(side="bottom", pady=24)

        self.content = tk.Frame(self.root, bg=PALE)
        self.content.pack(side="left", fill="both", expand=True)
        header = tk.Frame(self.content, bg=WHITE, padx=24, pady=17)
        header.pack(fill="x")
        tk.Label(header, text="Klinik Sehat Mandiri", bg=WHITE, fg=DARK,
                 font=("Arial", 19, "bold")).pack(side="left")
        tk.Label(header, text=datetime.now().strftime("%A, %d %B %Y"), bg=WHITE, fg=MUTED,
                 font=("Arial", 10)).pack(side="right")
        self.body = tk.Frame(self.content, bg=PALE, padx=22, pady=20)
        self.body.pack(fill="both", expand=True)

    def clear(self):
        for w in self.body.winfo_children():
            w.destroy()

    def title(self, heading, subtitle=""):
        tk.Label(self.body, text=heading, bg=PALE, fg=DARK, font=("Arial", 22, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(self.body, text=subtitle, bg=PALE, fg=MUTED, font=("Arial", 10)).pack(anchor="w", pady=(3, 16))

    def show_page(self, page):
        self.clear()
        if page == "Beranda": self.home()
        elif page == "Obat-obatan": self.medicine_page()
        elif page == "Konsultasi Dokter": self.consult_page()
        elif page == "Riwayat & Resi": self.history_page()
        else: self.profile_page()

    def home(self):
        self.title("Halo, Selamat Datang! 👋", "Pelayanan profesional untuk hidup lebih sehat")
        hero = tk.Frame(self.body, bg="#d9f5d2", padx=28, pady=24)
        hero.pack(fill="x", pady=(0, 18))
        tk.Label(hero, text="KLINIK TERPERCAYA", bg="#d9f5d2", fg=GREEN,
                 font=("Arial", 9, "bold")).pack(anchor="w")
        tk.Label(hero, text="Klinik Sehat Mandiri", bg="#d9f5d2", fg=DARK,
                 font=("Arial", 27, "bold")).pack(anchor="w", pady=(8, 2))
        tk.Label(hero, text="Pelayanan Profesional, Untuk Hidup Lebih Sehat", bg="#d9f5d2",
                 fg=TEXT, font=("Arial", 13)).pack(anchor="w", pady=(0, 14))
        tk.Button(hero, text="Konsultasi Sekarang  →", bg=GREEN, fg=WHITE, relief="flat",
                  padx=16, pady=10, font=("Arial", 10, "bold"),
                  command=lambda: self.show_page("Konsultasi Dokter")).pack(anchor="w")
        cards = tk.Frame(self.body, bg=PALE)
        cards.pack(fill="x", pady=4)
        for icon, name, desc, page in [
            ("💊","Obat-obatan","Katalog dan keranjang","Obat-obatan"),
            ("🩺","Konsultasi Dokter","Pilih dokter dan chat","Konsultasi Dokter"),
            ("🧾","Riwayat & Resi","Lihat dan cetak resi","Riwayat & Resi"),
        ]:
            c = tk.Frame(cards, bg=WHITE, padx=17, pady=20, highlightbackground="#d8eddd", highlightthickness=1)
            c.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Label(c, text=icon, bg=WHITE, font=("Arial", 27)).pack(anchor="w")
            tk.Label(c, text=name, bg=WHITE, fg=DARK, font=("Arial", 12, "bold")).pack(anchor="w", pady=(8, 3))
            tk.Label(c, text=desc, bg=WHITE, fg=MUTED, font=("Arial", 9)).pack(anchor="w")
            tk.Button(c, text="Buka →", command=lambda p=page: self.show_page(p),
                      bg=MINT, fg=GREEN, relief="flat", padx=10, pady=5).pack(anchor="w", pady=(12, 0))
        tip = tk.Frame(self.body, bg="#eff9eb", padx=18, pady=17)
        tip.pack(fill="x", pady=20)
        tk.Label(tip, text="♥  INFORMASI KESEHATAN", bg="#eff9eb", fg=GREEN,
                 font=("Arial", 12, "bold")).pack(anchor="w")
        tk.Label(tip, text="Jaga kesehatan dengan makanan bergizi, minum air yang cukup, dan istirahat teratur.",
                 bg="#eff9eb", fg=TEXT, font=("Arial", 11), wraplength=750).pack(anchor="w", pady=(8, 0))

    def medicine_page(self):
        self.title("Obat-obatan", "Pilih produk untuk ditambahkan ke keranjang.")
        top = tk.Frame(self.body, bg=PALE)
        top.pack(fill="x", pady=(0, 12))
        tk.Entry(top, textvariable=self.search, font=("Arial", 10), width=28).pack(side="left", ipady=7)
        self.search.trace_add("write", lambda *_: self.render_medicine_cards())
        combo = ttk.Combobox(top, textvariable=self.filter_category, values=["Semua","Analgesik","Vitamin","Pencernaan","Batuk","Perawatan"], state="readonly", width=18)
        combo.pack(side="left", padx=10, ipady=5)
        combo.bind("<<ComboboxSelected>>", lambda e: self.render_medicine_cards())
        area = tk.Frame(self.body, bg=PALE)
        area.pack(fill="both", expand=True)
        left = tk.Frame(area, bg=PALE)
        left.pack(side="left", fill="both", expand=True)
        self.med_canvas = tk.Canvas(left, bg=PALE, highlightthickness=0)
        scroll = ttk.Scrollbar(left, orient="vertical", command=self.med_canvas.yview)
        self.med_inner = tk.Frame(self.med_canvas, bg=PALE)
        self.med_inner.bind("<Configure>", lambda e: self.med_canvas.configure(scrollregion=self.med_canvas.bbox("all")))
        self.med_canvas.create_window((0,0), window=self.med_inner, anchor="nw")
        self.med_canvas.configure(yscrollcommand=scroll.set)
        self.med_canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        cart_panel = tk.Frame(area, bg=WHITE, width=260, padx=13, pady=13, highlightbackground="#d8eddd", highlightthickness=1)
        cart_panel.pack(side="right", fill="y", padx=(12,0))
        cart_panel.pack_propagate(False)
        tk.Label(cart_panel, text="🛒 Keranjang", bg=WHITE, fg=DARK, font=("Arial", 15, "bold")).pack(anchor="w")
        self.cart_box = tk.Frame(cart_panel, bg=WHITE)
        self.cart_box.pack(fill="both", expand=True, pady=8)
        self.cart_total_label = tk.Label(cart_panel, text="Total: Rp0", bg=WHITE, fg=GREEN, font=("Arial", 13, "bold"))
        self.cart_total_label.pack(anchor="w", pady=8)
        tk.Button(cart_panel, text="Buat Resi Pembayaran", bg=GREEN, fg=WHITE, relief="flat",
                  font=("Arial", 10, "bold"), pady=9, command=self.checkout).pack(fill="x")
        tk.Label(cart_panel, text="Obat tertentu memerlukan resep dokter.", bg=WHITE, fg=MUTED,
                 wraplength=220, font=("Arial", 8)).pack(anchor="w", pady=8)
        self.render_medicine_cards()
        self.render_cart()

    def render_medicine_cards(self):
        if not hasattr(self, "med_inner") or not self.med_inner.winfo_exists(): return
        for w in self.med_inner.winfo_children(): w.destroy()
        q = self.search.get().lower()
        cat = self.filter_category.get()
        filtered = [m for m in MEDICINES if (cat == "Semua" or m["category"] == cat) and (q in m["name"].lower() or q in m["category"].lower())]
        for idx, med in enumerate(filtered):
            r, c = divmod(idx, 2)
            card = tk.Frame(self.med_inner, bg=WHITE, padx=12, pady=12, highlightbackground="#d8eddd", highlightthickness=1)
            card.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
            tk.Label(card, text=med["icon"], bg=MINT, fg=GREEN, font=("Arial", 24), width=8, pady=6).pack(fill="x")
            tk.Label(card, text=med["name"], bg=WHITE, fg=DARK, font=("Arial", 11, "bold")).pack(pady=(7, 2))
            tk.Label(card, text=med["category"], bg=WHITE, fg=MUTED, font=("Arial", 9)).pack()
            tk.Label(card, text=money(med["price"]), bg=WHITE, fg=GREEN, font=("Arial", 11, "bold")).pack(pady=5)
            tk.Button(card, text="+ Tambah", bg=GREEN, fg=WHITE, relief="flat",
                      command=lambda m=med: self.add_cart(m)).pack(fill="x")
        self.med_inner.grid_columnconfigure(0, weight=1)
        self.med_inner.grid_columnconfigure(1, weight=1)

    def add_cart(self, med):
        self.cart[med["name"]] = self.cart.get(med["name"], 0) + 1
        self.render_cart()

    def render_cart(self):
        if not hasattr(self, "cart_box") or not self.cart_box.winfo_exists(): return
        for w in self.cart_box.winfo_children(): w.destroy()
        total = 0
        if not self.cart:
            tk.Label(self.cart_box, text="Keranjang masih kosong.", bg=WHITE, fg=MUTED,
                     wraplength=210).pack(anchor="w", pady=10)
        for name, qty in self.cart.items():
            med = next(m for m in MEDICINES if m["name"] == name)
            total += med["price"] * qty
            row = tk.Frame(self.cart_box, bg=WHITE)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=f"{name}\\n{qty} x {money(med['price'])}", bg=WHITE, fg=TEXT,
                     justify="left", font=("Arial", 9)).pack(side="left")
            tk.Button(row, text="−", bg="#ffe8e8", fg="#9b2424", relief="flat", width=2,
                      command=lambda n=name: self.remove_one(n)).pack(side="right")
        self.cart_total_label.config(text=f"Total: {money(total)}")

    def remove_one(self, name):
        if name in self.cart:
            self.cart[name] -= 1
            if self.cart[name] <= 0: del self.cart[name]
        self.render_cart()

    def checkout(self):
        if not self.cart:
            messagebox.showinfo("Keranjang kosong", "Tambahkan obat terlebih dahulu.")
            return
        items = []
        total = 0
        for name, qty in self.cart.items():
            med = next(m for m in MEDICINES if m["name"] == name)
            items.append((name, qty, med["price"]))
            total += qty * med["price"]
        rid = "RSM" + datetime.now().strftime("%Y%m%d") + f"{self.receipt_no:03d}"
        self.receipt_no += 1
        receipt = {"id":rid, "date":datetime.now().strftime("%d-%m-%Y %H:%M"), "patient":self.patient.get() or "Pasien Umum",
                   "doctor":"Pembelian Obat", "method":self.payment.get(), "items":items, "total":total}
        self.receipts.insert(0, receipt)
        self.cart.clear()
        self.render_cart()
        self.show_page("Riwayat & Resi")
        self.display_receipt(receipt)

    def consult_page(self):
        self.title("Konsultasi Dokter", "Pilih dokter dan tulis pesan untuk simulasi konsultasi.")
        split = tk.Frame(self.body, bg=PALE)
        split.pack(fill="both", expand=True)
        doctors = tk.Frame(split, bg=PALE, width=260)
        doctors.pack(side="left", fill="y", padx=(0, 14))
        doctors.pack_propagate(False)
        tk.Label(doctors, text="Daftar Dokter", bg=PALE, fg=DARK, font=("Arial", 14, "bold")).pack(anchor="w", pady=(0,8))
        for name, spec, rating in DOCTORS:
            tk.Radiobutton(doctors, text=f"👩‍⚕️ {name}\\n    {spec}  ⭐ {rating}", variable=self.selected_doctor,
                           value=name, bg=WHITE, fg=TEXT, selectcolor=MINT, anchor="w",
                           font=("Arial", 10), padx=8, pady=10, wraplength=230,
                           command=self.update_doctor_label).pack(fill="x", pady=4)
        chat = tk.Frame(split, bg=WHITE, padx=14, pady=14, highlightbackground="#d8eddd", highlightthickness=1)
        chat.pack(side="left", fill="both", expand=True)
        self.chat_title = tk.Label(chat, text=self.selected_doctor.get(), bg=WHITE, fg=DARK, font=("Arial", 15, "bold"))
        self.chat_title.pack(anchor="w")
        tk.Label(chat, text="● Status demo", bg=WHITE, fg=GREEN, font=("Arial", 9)).pack(anchor="w", pady=(2,8))
        self.chat_log = tk.Text(chat, height=14, wrap="word", state="normal", bg="#f5fcf5", relief="flat",
                                font=("Arial", 10), padx=10, pady=10)
        self.chat_log.pack(fill="both", expand=True)
        self.chat_log.insert("end", "Dokter: Halo! Selamat datang di konsultasi Klinik Sehat Mandiri. Apa keluhan yang ingin Anda sampaikan?\\n\\n")
        self.chat_log.config(state="disabled")
        bottom = tk.Frame(chat, bg=WHITE)
        bottom.pack(fill="x", pady=(10,0))
        self.chat_entry = tk.Entry(bottom, font=("Arial", 10))
        self.chat_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0,8))
        self.chat_entry.bind("<Return>", lambda e: self.send_chat())
        tk.Button(bottom, text="Kirim ➤", bg=GREEN, fg=WHITE, relief="flat", padx=15,
                  command=self.send_chat).pack(side="right")
        tk.Label(chat, text="Simulasi ini bukan layanan medis sungguhan. Untuk kondisi darurat, datang ke fasilitas kesehatan.",
                 bg=WHITE, fg=MUTED, font=("Arial", 8), wraplength=600).pack(anchor="w", pady=(8,0))

    def update_doctor_label(self):
        if hasattr(self, "chat_title") and self.chat_title.winfo_exists():
            self.chat_title.config(text=self.selected_doctor.get())

    def send_chat(self):
        msg = self.chat_entry.get().strip()
        if not msg: return
        self.chat_log.config(state="normal")
        self.chat_log.insert("end", f"Anda: {msg}\\n\\n")
        self.chat_log.insert("end", f"{self.selected_doctor.get()}: Terima kasih sudah menyampaikan keluhan. Sampaikan gejala dan riwayatnya kepada tenaga kesehatan. Ini hanya simulasi dan bukan diagnosis medis.\\n\\n")
        self.chat_log.config(state="disabled")
        self.chat_log.see("end")
        self.chat_entry.delete(0, "end")

    def profile_page(self):
        self.title("Profil Pasien", "Data ini digunakan untuk mencantumkan identitas pada resi.")
        form = tk.Frame(self.body, bg=WHITE, padx=24, pady=24, highlightbackground="#d8eddd", highlightthickness=1)
        form.pack(anchor="nw", fill="x")
        tk.Label(form, text="Nama Pasien", bg=WHITE, fg=TEXT, font=("Arial", 10, "bold")).pack(anchor="w")
        tk.Entry(form, textvariable=self.patient, font=("Arial", 11), width=45).pack(anchor="w", fill="x", pady=(5,15), ipady=7)
        tk.Label(form, text="Metode Pembayaran", bg=WHITE, fg=TEXT, font=("Arial", 10, "bold")).pack(anchor="w")
        ttk.Combobox(form, textvariable=self.payment, values=["Tunai","Transfer Bank","QRIS"], state="readonly").pack(anchor="w", fill="x", pady=(5,15), ipady=5)
        tk.Button(form, text="Simpan Profil", bg=GREEN, fg=WHITE, relief="flat", padx=18, pady=10,
                  command=lambda: messagebox.showinfo("Profil", "Profil berhasil disimpan selama aplikasi berjalan.")).pack(anchor="w")
        tk.Label(form, text="Catatan: versi demo ini belum menyimpan data ke database permanen.",
                 bg=WHITE, fg=MUTED, font=("Arial", 9)).pack(anchor="w", pady=(15,0))

    def history_page(self):
        self.title("Riwayat & Resi", "Pilih transaksi untuk melihat atau mencetak resi pembayaran.")
        if not self.receipts:
            tk.Label(self.body, text="Belum ada transaksi. Buka menu Obat-obatan dan buat resi terlebih dahulu.",
                     bg=WHITE, fg=MUTED, padx=18, pady=18, wraplength=700).pack(fill="x", anchor="w")
            return
        container = tk.Frame(self.body, bg=PALE)
        container.pack(fill="both", expand=True)
        left = tk.Frame(container, bg=PALE, width=290)
        left.pack(side="left", fill="y", padx=(0,14))
        left.pack_propagate(False)
        tk.Label(left, text="Transaksi", bg=PALE, fg=DARK, font=("Arial", 14, "bold")).pack(anchor="w", pady=(0,8))
        for r in self.receipts:
            tk.Button(left, text=f"{r['id']}\\n{money(r['total'])}  ·  {r['date']}", anchor="w",
                      bg=WHITE, fg=TEXT, relief="flat", padx=12, pady=10,
                      command=lambda rec=r: self.display_receipt(rec)).pack(fill="x", pady=4)
        self.receipt_frame = tk.Frame(container, bg=WHITE, padx=18, pady=18, highlightbackground="#9ecdaa", highlightthickness=1)
        self.receipt_frame.pack(side="left", fill="both", expand=True)
        self.display_receipt(self.receipts[0])

    def display_receipt(self, receipt):
        if not hasattr(self, "receipt_frame") or not self.receipt_frame.winfo_exists():
            # If called immediately after navigation, history_page creates the receipt frame.
            self.history_page()
            return
        for w in self.receipt_frame.winfo_children(): w.destroy()
        tk.Label(self.receipt_frame, text="✚ KLINIK SEHAT MANDIRI", bg=WHITE, fg=GREEN,
                 font=("Arial", 16, "bold")).pack()
        tk.Label(self.receipt_frame, text="RESI PEMBAYARAN", bg=WHITE, fg=TEXT,
                 font=("Arial", 12, "bold")).pack(pady=(4,12))
        meta = f"No. Resi : {receipt['id']}\\nTanggal : {receipt['date']}\\nNama Pasien : {receipt['patient']}\\nKeterangan : {receipt['doctor']}\\nMetode Bayar : {receipt['method']}"
        tk.Label(self.receipt_frame, text=meta, bg=WHITE, fg=TEXT, justify="left",
                 font=("Courier New", 9)).pack(anchor="w", pady=(0,12))
        table = tk.Frame(self.receipt_frame, bg=WHITE)
        table.pack(fill="x")
        tk.Label(table, text="Keterangan", bg=MINT, fg=DARK, font=("Arial", 9, "bold"), width=20, anchor="w").grid(row=0,column=0,sticky="ew")
        tk.Label(table, text="Jml", bg=MINT, fg=DARK, font=("Arial", 9, "bold"), width=4).grid(row=0,column=1,sticky="ew")
        tk.Label(table, text="Harga", bg=MINT, fg=DARK, font=("Arial", 9, "bold"), width=10).grid(row=0,column=2,sticky="ew")
        tk.Label(table, text="Total", bg=MINT, fg=DARK, font=("Arial", 9, "bold"), width=10).grid(row=0,column=3,sticky="ew")
        for i,(name,qty,price) in enumerate(receipt["items"], start=1):
            bg = WHITE if i%2 else "#f5fcf5"
            tk.Label(table, text=name, bg=bg, fg=TEXT, anchor="w", font=("Arial", 9), padx=4).grid(row=i,column=0,sticky="ew",pady=3)
            tk.Label(table, text=str(qty), bg=bg, fg=TEXT, font=("Arial", 9)).grid(row=i,column=1,sticky="ew")
            tk.Label(table, text=money(price), bg=bg, fg=TEXT, font=("Arial", 9)).grid(row=i,column=2,sticky="ew")
            tk.Label(table, text=money(price*qty), bg=bg, fg=TEXT, font=("Arial", 9)).grid(row=i,column=3,sticky="ew")
        tk.Label(self.receipt_frame, text=f"TOTAL PEMBAYARAN: {money(receipt['total'])}", bg=WHITE, fg=GREEN,
                 font=("Arial", 14, "bold")).pack(anchor="e", pady=14)
        tk.Label(self.receipt_frame, text="Terima kasih telah mempercayakan kesehatan Anda. ♥",
                 bg=WHITE, fg=MUTED, font=("Arial", 9, "italic"), wraplength=500).pack(pady=(0,12))
        tk.Button(self.receipt_frame, text="Cetak / Simpan PDF", bg=GREEN, fg=WHITE, relief="flat",
                  padx=14, pady=9, command=lambda r=receipt: self.print_receipt(r)).pack(anchor="e")

    def print_receipt(self, receipt):
        # Write a simple printable HTML receipt and open it in the default browser.
        import tempfile, webbrowser
        rows = "".join(f"<tr><td>{name}</td><td>{qty}</td><td>{money(price)}</td><td>{money(price*qty)}</td></tr>" for name,qty,price in receipt["items"])
        html = f"""<!doctype html><html><head><meta charset='utf-8'><title>Resi {receipt['id']}</title>
        <style>body{{font-family:Arial;max-width:700px;margin:35px auto;color:#183d2b}}h1,h2,p{{text-align:center}}h1{{color:#087c42}}table{{width:100%;border-collapse:collapse}}th,td{{padding:10px;border-bottom:1px solid #ccc;text-align:left}}.total{{text-align:right;font-size:20px;font-weight:bold;color:#087c42;margin-top:20px}}@media print{{button{{display:none}}}}</style></head><body>
        <h1>✚ Klinik Sehat Mandiri</h1><p>Sehat Hari Ini, Bahagia Nanti</p><hr><h2>RESI PEMBAYARAN</h2>
        <p style='text-align:left'>No. Resi: {receipt['id']}<br>Tanggal: {receipt['date']}<br>Nama Pasien: {receipt['patient']}<br>Keterangan: {receipt['doctor']}<br>Metode Bayar: {receipt['method']}</p>
        <table><tr><th>Keterangan</th><th>Jumlah</th><th>Harga</th><th>Total</th></tr>{rows}</table>
        <div class='total'>Total Pembayaran: {money(receipt['total'])}</div><p>Terima kasih telah mempercayakan kesehatan Anda. ♥</p><button onclick='window.print()'>Cetak / Simpan PDF</button></body></html>"""
        path = "resi_klinik.html"
        with open(path, "w", encoding="utf-8") as f: f.write(html)
        webbrowser.open("file://" + __import__("os").path.abspath(path))

if __name__ == "__main__":
    root = tk.Tk()
    app = ClinicApp(root)
    root.mainloop()
