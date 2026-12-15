import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3, csv
from datetime import datetime
import os

DB_NAME = "kasir_umkm.db"
BG = "#F7F0E6"          # cream lembut
NAVY = "#652638"        # maroon utama
TEAL = "#652638"        # maroon untuk tombol utama
TEAL_LIGHT = "#E9D8CC"
WHITE = "#FFFCF6"
TEXT = "#35252A"
MUTED = "#806D69"
RED = "#7A293B"
BLUE = "#754052"
PURPLE = "#8A625E"
APP_DIR = os.path.dirname(os.path.abspath(__file__))
BANNER = os.path.join(APP_DIR, "banner_kasir.png")
PRODUCT_IMAGE_DIR = os.path.join(APP_DIR, "gambar_produk")
PRODUCT_IMAGES = {
    "Nasi Goreng": "nasi_goreng.png", "Mi Ayam": "mie_ayam.png",
    "Bakso": "bakso.png", "Sate Ayam": "sate_ayam.png",
    "Gorengan": "gorengan.png", "Pisang Goreng": "pisang_goreng.png",
    "Martabak Manis": "martabak.png", "Donat": "donat.png",
    "Risol": "risol.png", "Pastel": "pastel.png", "Klepon": "klepon.png",
    "Brownies": "brownies.png", "Es Teh": "es_teh.png",
    "Kopi Susu": "kopi_susu.png", "Jus Jeruk": "jus_jeruk.png",
    "Es Cokelat": "es_cokelat.png", "Kopi Sachet": "kopi.png",
    "Mi Instan": "mi.png", "Air Mineral": "air.png", "Roti Cokelat": "roti.png",
    "Teh Botol": "teh.png", "Biskuit": "biskuit.png"
}

def rupiah(value):
    return "Rp " + f"{int(value):,}".replace(",", ".")

class KasirApp:
    def __init__(self, root):
        self.root = root
        self.root.title("KasirKu UMKM | Maroon & Cream")
        self.root.geometry("1150x760")
        self.root.minsize(940, 650)
        self.root.configure(bg=BG)
        self.conn = sqlite3.connect(DB_NAME)
        self.conn.row_factory = sqlite3.Row
        self.cart = []
        self.current_user = None
        self.setup_db()
        self.setup_style()
        self.show_login()

    def setup_db(self):
        cur = self.conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, password TEXT NOT NULL, role TEXT DEFAULT 'Admin')""")
        cur.execute("""CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, price INTEGER NOT NULL, stock INTEGER NOT NULL DEFAULT 0)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT NOT NULL, cashier TEXT NOT NULL, total INTEGER NOT NULL, paid INTEGER NOT NULL, change_amount INTEGER NOT NULL)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS transaction_items(id INTEGER PRIMARY KEY AUTOINCREMENT, transaction_id INTEGER, product_name TEXT, qty INTEGER, price INTEGER, subtotal INTEGER)""")
        if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            cur.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)", ("admin", "admin123", "Admin"))
        # Contoh produk UMKM berupa makanan/minuman siap saji, bukan hanya produk saset.
        default_products = [
            ("Nasi Goreng", 15000, 20), ("Mi Ayam", 12000, 20), ("Bakso", 13000, 20),
            ("Sate Ayam", 18000, 20), ("Gorengan", 2000, 50), ("Pisang Goreng", 3000, 40),
            ("Martabak Manis", 15000, 15), ("Donat", 4000, 30), ("Risol", 2500, 30),
            ("Pastel", 3000, 30), ("Klepon", 3000, 25), ("Brownies", 5000, 20),
            ("Es Teh", 5000, 30), ("Kopi Susu", 10000, 25), ("Jus Jeruk", 8000, 20),
            ("Es Cokelat", 10000, 20), ("Kopi Sachet", 2500, 40), ("Mi Instan", 3500, 35),
            ("Air Mineral", 4000, 25), ("Roti Cokelat", 5000, 20), ("Teh Botol", 5000, 18),
            ("Biskuit", 7000, 14)
        ]
        existing_names = {row[0] for row in cur.execute("SELECT name FROM products").fetchall()}
        for product in default_products:
            if product[0] not in existing_names:
                cur.execute("INSERT INTO products(name,price,stock) VALUES(?,?,?)", product)
        self.conn.commit()

    def setup_style(self):
        style = ttk.Style()
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure("Treeview", background=WHITE, fieldbackground=WHITE, foreground=TEXT,
                        rowheight=32, font=("Segoe UI", 10), borderwidth=0)
        style.configure("Treeview.Heading", background="#E5D4C5", foreground=NAVY,
                        font=("Segoe UI", 10, "bold"), padding=9)
        style.map("Treeview", background=[("selected", TEAL_LIGHT)], foreground=[("selected", NAVY)])
        style.configure("TCombobox", padding=7)

    def clear(self):
        for w in self.root.winfo_children(): w.destroy()

    def btn(self, parent, text, command, bg=NAVY, fg=WHITE, **kw):
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                         activebackground=bg, activeforeground=fg, relief="flat",
                         cursor="hand2", font=("Segoe UI", 10, "bold"), padx=14, pady=9,
                         bd=0, **kw)

    def show_login(self):
        self.clear()
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(fill="both", expand=True)
        # Decorative top image banner
        try:
            self.login_banner = tk.PhotoImage(file=BANNER)
            banner = tk.Label(outer, image=self.login_banner, bg=BG, bd=0)
            banner.pack(fill="x", padx=25, pady=(22, 6))
        except Exception:
            banner = tk.Frame(outer, bg=NAVY, height=180)
            banner.pack(fill="x", padx=25, pady=(22, 6))
            tk.Label(banner, text="KasirKu UMKM", font=("Segoe UI", 28, "bold"), bg=NAVY, fg=WHITE).pack(pady=50)
        content = tk.Frame(outer, bg=BG)
        content.pack(fill="both", expand=True, padx=25, pady=(8,22))
        side = tk.Frame(content, bg=NAVY, padx=28, pady=26)
        side.pack(side="left", fill="both", expand=True, padx=(0,14))
        tk.Label(side, text="SELAMAT DATANG", font=("Segoe UI", 11, "bold"), bg=NAVY, fg="#E8D7C7").pack(anchor="w")
        tk.Label(side, text="Kelola usaha\nlebih praktis.", font=("Segoe UI", 27, "bold"),
                 bg=NAVY, fg=WHITE, justify="left").pack(anchor="w", pady=(12,10))
        tk.Label(side, text="Catat transaksi, pantau stok, dan lihat omzet\nharian dalam satu aplikasi sederhana.",
                 font=("Segoe UI", 11), bg=NAVY, fg="#F8E7EC", justify="left").pack(anchor="w")
        badges = tk.Frame(side, bg=NAVY)
        badges.pack(anchor="w", pady=(24,0))
        for label in ["Kasir", "Stok", "Laporan"]:
            tk.Label(badges, text=label, font=("Segoe UI", 10, "bold"), bg="#7A3A4B", fg=WHITE,
                     padx=12, pady=8).pack(side="left", padx=(0,8))
        card = tk.Frame(content, bg=WHITE, padx=30, pady=26, highlightbackground="#DCC8B8", highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=(14,0))
        tk.Label(card, text="Masuk akun", font=("Segoe UI", 22, "bold"), bg=WHITE, fg=NAVY).pack(anchor="w")
        tk.Label(card, text="Silakan login untuk mulai bertransaksi.", font=("Segoe UI", 10),
                 bg=WHITE, fg=MUTED).pack(anchor="w", pady=(5,20))
        tk.Label(card, text="USERNAME", font=("Segoe UI", 9, "bold"), bg=WHITE, fg=TEXT).pack(anchor="w")
        username = tk.Entry(card, font=("Segoe UI", 11), relief="flat", bd=0, bg="#F7F0E6",
                            highlightthickness=1, highlightbackground="#DCC8B8")
        username.pack(fill="x", ipady=10, pady=(6,15)); username.insert(0,"admin")
        tk.Label(card, text="PASSWORD", font=("Segoe UI", 9, "bold"), bg=WHITE, fg=TEXT).pack(anchor="w")
        password = tk.Entry(card, font=("Segoe UI", 11), relief="flat", bd=0, bg="#F7F0E6",
                            highlightthickness=1, highlightbackground="#DCC8B8", show="•")
        password.pack(fill="x", ipady=10, pady=(6,7))
        show_var=tk.BooleanVar(value=False)
        tk.Checkbutton(card,text="Tampilkan password",variable=show_var,
                       command=lambda:password.config(show="" if show_var.get() else "•"),
                       bg=WHITE,fg=MUTED,activebackground=WHITE,font=("Segoe UI",9)).pack(anchor="w")
        def login(event=None):
            row=self.conn.execute("SELECT username FROM users WHERE username=? AND password=?",
                                  (username.get().strip(),password.get())).fetchone()
            if row:
                self.current_user=row["username"]; self.show_dashboard()
            else: messagebox.showerror("Login gagal","Username atau password tidak sesuai.")
        self.btn(card,"MASUK  →",login).pack(fill="x",pady=(19,12),ipady=3)
        tk.Label(card,text="Akun demo: admin  •  admin123",font=("Segoe UI",9),bg=WHITE,fg=MUTED).pack(anchor="w")
        username.bind("<Return>",login); password.bind("<Return>",login); username.focus_set()

    def header(self, title="Dashboard"):
        top=tk.Frame(self.root,bg=NAVY,height=72); top.pack(fill="x"); top.pack_propagate(False)
        tk.Label(top,text="KasirKu UMKM",font=("Segoe UI",19,"bold"),bg=NAVY,fg=WHITE).pack(side="left",padx=24)
        tk.Label(top,text=title,font=("Segoe UI",10,"bold"),bg=NAVY,fg="#E8D7C7").pack(side="left",padx=18)
        tk.Label(top,text=f"Kasir: {self.current_user}",font=("Segoe UI",10),bg=NAVY,fg=WHITE).pack(side="right",padx=22)
        nav=tk.Frame(self.root,bg=WHITE,padx=18,pady=11); nav.pack(fill="x")
        self.btn(nav,"🧾  Transaksi Kasir",self.show_dashboard).pack(side="left",padx=(0,7))
        self.btn(nav,"📦  Kelola Produk",self.show_products,bg="#E9DCCF",fg=NAVY).pack(side="left",padx=7)
        self.btn(nav,"📊  Riwayat & Laporan",self.show_history,bg="#E9DCCF",fg=NAVY).pack(side="left",padx=7)
        self.btn(nav,"Keluar",self.logout,bg="#8A6572").pack(side="right")

    def stat_card(self,parent,title,value,desc,accent):
        c=tk.Frame(parent,bg=WHITE,padx=16,pady=13,highlightbackground="#DCC8B8",highlightthickness=1)
        tk.Label(c,text=title,font=("Segoe UI",9,"bold"),bg=WHITE,fg=MUTED).pack(anchor="w")
        tk.Label(c,text=value,font=("Segoe UI",19,"bold"),bg=WHITE,fg=accent).pack(anchor="w",pady=3)
        tk.Label(c,text=desc,font=("Segoe UI",9),bg=WHITE,fg=MUTED).pack(anchor="w")
        return c

    def scrollable_content(self, parent, bg=BG, padx=22, pady=17):
        """Area isi halaman yang bisa digulir dengan mouse atau scrollbar."""
        wrapper = tk.Frame(parent, bg=bg)
        wrapper.pack(fill="both", expand=True)
        canvas = tk.Canvas(wrapper, bg=bg, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(canvas, bg=bg, padx=padx, pady=pady)
        window_id = canvas.create_window((0, 0), window=inner, anchor="nw")
        def update_scrollregion(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
        def fit_width(event):
            canvas.itemconfigure(window_id, width=event.width)
        inner.bind("<Configure>", update_scrollregion)
        canvas.bind("<Configure>", fit_width)
        self._active_scroll_canvas = canvas
        if not getattr(self, "_scroll_bindings_set", False):
            self.root.bind_all("<MouseWheel>", self._scroll_wheel)
            self.root.bind_all("<Button-4>", self._scroll_wheel)
            self.root.bind_all("<Button-5>", self._scroll_wheel)
            self._scroll_bindings_set = True
        return inner

    def _scroll_wheel(self, event):
        # Cari canvas yang membungkus widget di bawah pointer, supaya scroll
        # tetap berfungsi walau pointer berada di atas kartu, tabel, atau entry.
        widget = getattr(event, "widget", None)
        canvas = None
        while widget is not None:
            if isinstance(widget, tk.Canvas):
                canvas = widget
                break
            try:
                widget = widget.master
            except Exception:
                widget = None
        if canvas is None:
            canvas = getattr(self, "_active_scroll_canvas", None)
        if canvas is None:
            return
        try:
            if not canvas.winfo_exists():
                return
            if getattr(event, "delta", 0):
                amount = -1 * int(event.delta / 120)
                if amount == 0:
                    amount = -1 if event.delta > 0 else 1
                canvas.yview_scroll(amount, "units")
            elif getattr(event, "num", None) == 4:
                canvas.yview_scroll(-1, "units")
            elif getattr(event, "num", None) == 5:
                canvas.yview_scroll(1, "units")
        except tk.TclError:
            pass

    def show_dashboard(self):
        self.clear(); self.header("Dashboard Penjualan")
        content=self.scrollable_content(self.root, bg=BG, padx=22, pady=17)
        tk.Label(content,text="Dashboard Penjualan",font=("Segoe UI",22,"bold"),bg=BG,fg=NAVY).pack(anchor="w")
        tk.Label(content,text="Kelola transaksi harian UMKM dengan lebih rapi.",font=("Segoe UI",10),bg=BG,fg=MUTED).pack(anchor="w",pady=(3,13))
        today=datetime.now().strftime("%Y-%m-%d")
        sales=self.conn.execute("SELECT COALESCE(SUM(total),0),COUNT(*) FROM transactions WHERE date LIKE ?",(today+"%",)).fetchone()
        count=self.conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        stats=tk.Frame(content,bg=BG); stats.pack(fill="x",pady=(0,14))
        self.stat_card(stats,"OMZET HARI INI",rupiah(sales[0]),"Total penjualan hari ini",TEAL).pack(side="left",fill="x",expand=True,padx=(0,7))
        self.stat_card(stats,"TRANSAKSI",str(sales[1]),"Struk tersimpan hari ini",BLUE).pack(side="left",fill="x",expand=True,padx=7)
        self.stat_card(stats,"PRODUK AKTIF",str(count),"Jenis produk terdaftar",PURPLE).pack(side="left",fill="x",expand=True,padx=(7,0))
        body=tk.Frame(content,bg=BG); body.pack(fill="both",expand=True)
        left=tk.Frame(body,bg=WHITE,padx=16,pady=15,highlightbackground="#DCC8B8",highlightthickness=1)
        left.pack(side="left",fill="both",expand=True,padx=(0,8))
        right=tk.Frame(body,bg=WHITE,padx=16,pady=15,highlightbackground="#DCC8B8",highlightthickness=1)
        right.pack(side="left",fill="both",expand=True,padx=(8,0))
        tk.Label(left,text="Pilih Produk",font=("Segoe UI",14,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w")
        products=self.conn.execute("SELECT * FROM products ORDER BY name").fetchall()
        self.product_map={f'{p["name"]} — {rupiah(p["price"])} | Stok {p["stock"]}':p for p in products}
        self.product_var=tk.StringVar()
        self.product_combo=ttk.Combobox(left,textvariable=self.product_var,values=list(self.product_map.keys()),state="readonly",font=("Segoe UI",10))
        self.product_combo.pack(fill="x",pady=(11,8),ipady=5)
        preview=tk.Frame(left,bg="#F7F0E6",highlightbackground="#DCC8B8",highlightthickness=1)
        preview.pack(fill="x",pady=(0,10))
        self.product_image_label=tk.Label(preview,bg="#F7F0E6",text="Pilih produk untuk melihat gambar",fg=MUTED,font=("Segoe UI",9))
        self.product_image_label.pack(pady=(7,2))
        self.product_detail_label=tk.Label(preview,bg="#F7F0E6",text="Foto produk • harga • stok",fg=NAVY,font=("Segoe UI",10,"bold"))
        self.product_detail_label.pack(pady=(0,7))
        self.product_combo.bind("<<ComboboxSelected>>", self.show_product_preview)
        row=tk.Frame(left,bg=WHITE); row.pack(fill="x")
        tk.Label(row,text="Jumlah",font=("Segoe UI",10,"bold"),bg=WHITE,fg=TEXT).pack(side="left")
        self.qty_var=tk.StringVar(value="1")
        tk.Spinbox(row,from_=1,to=999,textvariable=self.qty_var,width=6,font=("Segoe UI",10),relief="solid",bd=1).pack(side="left",padx=10,ipady=4)
        self.btn(row,"＋ Tambahkan",self.add_to_cart).pack(side="right")
        tk.Label(left,text="Stok otomatis berkurang setelah pembayaran.",font=("Segoe UI",9),bg=WHITE,fg=MUTED).pack(anchor="w",pady=(16,0))
        tk.Label(right,text="Keranjang Belanja",font=("Segoe UI",14,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w")
        cols=("produk","qty","harga","subtotal")
        self.cart_tree=ttk.Treeview(right,columns=cols,show="headings",height=6)
        for c,l,w in [("produk","Produk",160),("qty","Qty",45),("harga","Harga",90),("subtotal","Subtotal",100)]:
            self.cart_tree.heading(c,text=l); self.cart_tree.column(c,width=w,anchor="w" if c=="produk" else "center")
        self.cart_tree.pack(fill="both",expand=True,pady=(10,8))
        actions=tk.Frame(right,bg=WHITE); actions.pack(fill="x")
        self.btn(actions,"Hapus item",self.remove_cart_item,bg="#E9DCCF",fg=RED).pack(side="left")
        self.total_label=tk.Label(actions,text="Total: Rp 0",font=("Segoe UI",15,"bold"),bg=WHITE,fg=NAVY)
        self.total_label.pack(side="right")
        pay=tk.Frame(right,bg=WHITE); pay.pack(fill="x",pady=(12,0))
        tk.Label(pay,text="Uang dibayar (Rp)",font=("Segoe UI",10,"bold"),bg=WHITE,fg=TEXT).pack(anchor="w")
        self.paid_var=tk.StringVar()
        tk.Entry(pay,textvariable=self.paid_var,font=("Segoe UI",11),relief="flat",bd=0,bg="#F7F0E6",
                 highlightthickness=1,highlightbackground="#DCC8B8").pack(fill="x",ipady=8,pady=(5,9))
        self.btn(pay,"✓  Proses Pembayaran",self.checkout).pack(fill="x")
        self.refresh_cart()

    def show_product_preview(self, event=None):
        key = self.product_var.get()
        product = self.product_map.get(key)
        if not product:
            return
        name = product["name"]
        filename = PRODUCT_IMAGES.get(name, "produk_umum.png")
        path = os.path.join(PRODUCT_IMAGE_DIR, filename)
        try:
            # Gambar PNG disimpan di folder gambar_produk, sehingga aplikasi bisa berjalan offline.
            photo = tk.PhotoImage(file=path)
            factor = max(1, (max(photo.width(), photo.height()) + 219) // 220)
            if factor > 1:
                photo = photo.subsample(factor, factor)
            self.selected_product_photo = photo
            self.product_image_label.config(image=self.selected_product_photo, text="")
        except Exception:
            self.product_image_label.config(image="", text="Gambar belum tersedia")
        self.product_detail_label.config(
            text=f"{name}  •  {rupiah(product['price'])}  •  Stok: {product['stock']}"
        )

    def add_to_cart(self):
        key=self.product_var.get()
        if not key or key not in self.product_map:
            messagebox.showwarning("Pilih produk","Silakan pilih produk terlebih dahulu."); return
        try:
            qty=int(self.qty_var.get())
            if qty<1: raise ValueError
        except ValueError:
            messagebox.showwarning("Jumlah tidak valid","Jumlah harus bilangan bulat minimal 1."); return
        p=self.product_map[key]
        existing=next((x for x in self.cart if x["id"]==p["id"]),None)
        already=existing["qty"] if existing else 0
        if qty+already>p["stock"]:
            messagebox.showwarning("Stok tidak cukup",f"Stok {p['name']} tersedia {p['stock']}."); return
        if existing: existing["qty"]+=qty
        else: self.cart.append({"id":p["id"],"name":p["name"],"price":p["price"],"qty":qty})
        self.refresh_cart()

    def refresh_cart(self):
        if not hasattr(self,"cart_tree") or not self.cart_tree.winfo_exists(): return
        for i in self.cart_tree.get_children(): self.cart_tree.delete(i)
        total=0
        for x in self.cart:
            sub=x["price"]*x["qty"]; total+=sub
            self.cart_tree.insert("","end",iid=str(x["id"]),values=(x["name"],x["qty"],rupiah(x["price"]),rupiah(sub)))
        self.total_label.config(text="Total: "+rupiah(total))

    def remove_cart_item(self):
        sel=self.cart_tree.selection()
        if not sel: messagebox.showinfo("Pilih item","Pilih item yang ingin dihapus."); return
        pid=int(sel[0]); self.cart=[x for x in self.cart if x["id"]!=pid]; self.refresh_cart()

    def checkout(self):
        if not self.cart:
            messagebox.showwarning("Keranjang kosong", "Tambahkan produk sebelum membayar.")
            return
        total = sum(x["price"] * x["qty"] for x in self.cart)
        try:
            paid = int(self.paid_var.get().replace(".", "").replace(",", "").replace("Rp", "").strip())
        except ValueError:
            messagebox.showwarning("Pembayaran belum valid", "Masukkan angka, contoh: 50000.")
            return
        if paid < total:
            messagebox.showwarning("Uang kurang", "Nominal pembayaran lebih kecil dari total.")
            return

        change = paid - total
        now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO transactions(date,cashier,total,paid,change_amount) VALUES(?,?,?,?,?)",
            (now, self.current_user, total, paid, change)
        )
        tid = cur.lastrowid
        purchased_items = [dict(item) for item in self.cart]
        for item in purchased_items:
            subtotal = item["price"] * item["qty"]
            cur.execute(
                "INSERT INTO transaction_items(transaction_id,product_name,qty,price,subtotal) VALUES(?,?,?,?,?)",
                (tid, item["name"], item["qty"], item["price"], subtotal)
            )
            cur.execute("UPDATE products SET stock=stock-? WHERE id=?", (item["qty"], item["id"]))
        self.conn.commit()

        width = 40
        receipt_lines = [
            "=" * width,
            "KASIR UMKM".center(width),
            "STRUK PEMBELIAN".center(width),
            "=" * width,
            f"No Transaksi : {tid}",
            f"Tanggal      : {now}",
            f"Kasir        : {self.current_user}",
            "=" * width,
            "DAFTAR BELANJA",
            "-" * width,
        ]
        for item in purchased_items:
            subtotal = item["price"] * item["qty"]
            receipt_lines.append(item["name"])
            receipt_lines.append(f"{rupiah(item['price'])} x {item['qty']} = {rupiah(subtotal)}")
        receipt_lines += [
            "=" * width,
            f"TOTAL       : {rupiah(total)}",
            f"UANG BAYAR  : {rupiah(paid)}",
            f"KEMBALIAN   : {rupiah(change)}",
            "=" * width,
            "TERIMA KASIH".center(width),
            "SELAMAT DATANG KEMBALI".center(width),
            "=" * width,
        ]
        receipt_text = "\n".join(receipt_lines)

        self.cart.clear()
        self.show_dashboard()
        self.show_receipt(receipt_text, tid)

    def show_receipt(self, receipt_text, transaction_id):
        win = tk.Toplevel(self.root)
        win.title(f"Resi Pembelian #{transaction_id}")
        win.geometry("520x700")
        win.minsize(420, 520)
        win.configure(bg=BG)
        win.transient(self.root)

        tk.Label(
            win, text="TRANSAKSI BERHASIL", font=("Segoe UI", 17, "bold"),
            bg=BG, fg=NAVY, pady=14
        ).pack(fill="x")

        receipt_frame = tk.Frame(win, bg=BG)
        receipt_frame.pack(fill="both", expand=True, padx=18, pady=(0, 10))
        receipt_scroll = ttk.Scrollbar(receipt_frame, orient="vertical")
        area = tk.Text(
            receipt_frame, font=("Consolas", 10), bg=WHITE, fg=TEXT,
            relief="flat", padx=18, pady=15, wrap="word", height=25, width=44,
            yscrollcommand=receipt_scroll.set, spacing1=2, spacing3=2
        )
        receipt_scroll.config(command=area.yview)
        area.pack(side="left", fill="both", expand=True)
        receipt_scroll.pack(side="right", fill="y")
        area.insert("1.0", receipt_text)
        area.config(state="disabled")

        # Simpan salinan resi agar bisa dibuka kembali atau dicetak.
        receipt_path = os.path.join(APP_DIR, f"resi_transaksi_{transaction_id}.txt")
        with open(receipt_path, "w", encoding="utf-8") as f:
            f.write(receipt_text)

        buttons = tk.Frame(win, bg=BG)
        buttons.pack(fill="x", padx=18, pady=(0, 16))

        def print_receipt():
            try:
                if os.name == "nt":
                    os.startfile(receipt_path, "print")
                else:
                    messagebox.showinfo(
                        "Cetak Resi",
                        f"File resi tersimpan di:\\n{receipt_path}\\n\\nBuka file tersebut lalu pilih Print.",
                        parent=win
                    )
            except Exception as exc:
                messagebox.showerror(
                    "Tidak dapat mencetak",
                    f"Resi sudah disimpan di:\\n{receipt_path}\\n\\n{exc}",
                    parent=win
                )

        def open_receipt():
            try:
                if os.name == "nt":
                    os.startfile(receipt_path)
                else:
                    messagebox.showinfo("File Resi", f"Resi tersimpan di:\\n{receipt_path}", parent=win)
            except Exception as exc:
                messagebox.showerror("Gagal membuka resi", str(exc), parent=win)

        self.btn(buttons, "CETAK RESI", print_receipt, bg=MAROON).pack(fill="x", pady=(0, 7))
        self.btn(buttons, "BUKA FILE RESI", open_receipt, bg=MAROON).pack(fill="x", pady=(0, 7))
        self.btn(buttons, "TUTUP", win.destroy, bg=NAVY).pack(fill="x")

    def show_products(self):
        self.clear(); self.header("Kelola Produk")
        main=self.scrollable_content(self.root, bg=BG, padx=24, pady=18)
        tk.Label(main,text="Data Produk",font=("Segoe UI",22,"bold"),bg=BG,fg=NAVY).pack(anchor="w")
        tk.Label(main,text="Atur nama produk, harga jual, dan jumlah stok.",font=("Segoe UI",10),bg=BG,fg=MUTED).pack(anchor="w",pady=(3,14))
        form=tk.Frame(main,bg=WHITE,padx=14,pady=14,highlightbackground="#DCC8B8",highlightthickness=1); form.pack(fill="x",pady=(0,13))
        self.p_name=tk.StringVar(); self.p_price=tk.StringVar(); self.p_stock=tk.StringVar()
        for label,var in [("Nama produk",self.p_name),("Harga (angka)",self.p_price),("Stok",self.p_stock)]:
            f=tk.Frame(form,bg=WHITE); f.pack(side="left",fill="x",expand=True,padx=(0,10))
            tk.Label(f,text=label,bg=WHITE,fg=TEXT,font=("Segoe UI",9,"bold")).pack(anchor="w")
            tk.Entry(f,textvariable=var,font=("Segoe UI",10),relief="flat",bd=0,bg="#F7F0E6",highlightthickness=1,highlightbackground="#DCC8B8").pack(fill="x",ipady=8,pady=(5,0))
        actions=tk.Frame(form,bg=WHITE); actions.pack(side="left",pady=(15,0))
        self.btn(actions,"Tambah",self.add_product).pack(side="left",padx=3)
        self.btn(actions,"Ubah pilihan",self.update_product,bg=BLUE).pack(side="left",padx=3)
        self.btn(actions,"Hapus",self.delete_product,bg="#E9DCCF",fg=RED).pack(side="left",padx=3)
        self.btn(actions,"Kosongkan",self.clear_product_form,bg="#E9DCCF",fg=NAVY).pack(side="left",padx=3)
        self.products_tree=ttk.Treeview(main,columns=("id","name","price","stock"),show="headings")
        for c,l,w in [("id","ID",70),("name","Nama Produk",450),("price","Harga",220),("stock","Stok",150)]:
            self.products_tree.heading(c,text=l); self.products_tree.column(c,width=w,anchor="w" if c=="name" else "center")
        self.products_tree.pack(fill="both",expand=True); self.products_tree.bind("<<TreeviewSelect>>",self.select_product)
        self.refresh_products()

    def refresh_products(self):
        for i in self.products_tree.get_children(): self.products_tree.delete(i)
        for p in self.conn.execute("SELECT * FROM products ORDER BY id"):
            self.products_tree.insert("","end",values=(p["id"],p["name"],rupiah(p["price"]),p["stock"]))

    def select_product(self,event=None):
        sel=self.products_tree.selection()
        if not sel:return
        v=self.products_tree.item(sel[0],"values"); self.p_name.set(v[1]); self.p_price.set(v[2].replace("Rp ","").replace(".","")); self.p_stock.set(str(v[3]))

    def clear_product_form(self):
        self.p_name.set(""); self.p_price.set(""); self.p_stock.set("")
        if self.products_tree.selection(): self.products_tree.selection_remove(self.products_tree.selection())

    def product_values(self):
        name=self.p_name.get().strip()
        try:
            price=int(self.p_price.get().replace(".","").replace(",","")); stock=int(self.p_stock.get())
            if not name or price<0 or stock<0: raise ValueError
            return name,price,stock
        except ValueError:
            messagebox.showwarning("Data tidak valid","Isi nama, harga angka, dan stok 0 atau lebih."); return None

    def add_product(self):
        v=self.product_values()
        if not v:return
        self.conn.execute("INSERT INTO products(name,price,stock) VALUES(?,?,?)",v); self.conn.commit()
        self.refresh_products(); self.clear_product_form(); messagebox.showinfo("Berhasil","Produk ditambahkan.")

    def update_product(self):
        sel=self.products_tree.selection()
        if not sel: messagebox.showinfo("Pilih produk","Pilih produk di tabel terlebih dahulu."); return
        v=self.product_values()
        if not v:return
        pid=int(self.products_tree.item(sel[0],"values")[0])
        self.conn.execute("UPDATE products SET name=?,price=?,stock=? WHERE id=?",(*v,pid)); self.conn.commit()
        self.refresh_products(); self.clear_product_form(); messagebox.showinfo("Berhasil","Data produk diperbarui.")

    def delete_product(self):
        sel=self.products_tree.selection()
        if not sel: messagebox.showinfo("Pilih produk","Pilih produk yang ingin dihapus."); return
        v=self.products_tree.item(sel[0],"values")
        if messagebox.askyesno("Konfirmasi",f"Hapus produk '{v[1]}'?"):
            self.conn.execute("DELETE FROM products WHERE id=?",(int(v[0]),)); self.conn.commit()
            self.refresh_products(); self.clear_product_form()

    def show_history(self):
        self.clear(); self.header("Riwayat & Laporan")
        main=self.scrollable_content(self.root, bg=BG, padx=24, pady=18)
        tk.Label(main,text="Riwayat Transaksi",font=("Segoe UI",22,"bold"),bg=BG,fg=NAVY).pack(anchor="w")
        tk.Label(main,text="Pantau transaksi dan ekspor laporan penjualan.",font=("Segoe UI",10),bg=BG,fg=MUTED).pack(anchor="w",pady=(3,14))
        summary=self.conn.execute("SELECT COUNT(*),COALESCE(SUM(total),0) FROM transactions").fetchone()
        bar=tk.Frame(main,bg=WHITE,padx=15,pady=12,highlightbackground="#DCC8B8",highlightthickness=1); bar.pack(fill="x",pady=(0,12))
        tk.Label(bar,text=f"Total transaksi: {summary[0]}",font=("Segoe UI",11,"bold"),bg=WHITE,fg=NAVY).pack(side="left")
        tk.Label(bar,text=f"Total omzet: {rupiah(summary[1])}",font=("Segoe UI",11,"bold"),bg=WHITE,fg=NAVY).pack(side="left",padx=28)
        self.btn(bar,"⬇ Ekspor CSV",self.export_csv).pack(side="right")
        self.history_tree=ttk.Treeview(main,columns=("id","date","cashier","total","paid","change"),show="headings")
        for c,l,w in [("id","No.",65),("date","Tanggal & Waktu",240),("cashier","Kasir",150),("total","Total",170),("paid","Dibayar",170),("change","Kembalian",170)]:
            self.history_tree.heading(c,text=l); self.history_tree.column(c,width=w,anchor="w" if c in ("date","cashier") else "center")
        self.history_tree.pack(fill="both",expand=True)
        for t in self.conn.execute("SELECT * FROM transactions ORDER BY id DESC"):
            self.history_tree.insert("","end",values=(t["id"],t["date"],t["cashier"],rupiah(t["total"]),rupiah(t["paid"]),rupiah(t["change_amount"])))

    def export_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")],initialfile="laporan_kasir_umkm.csv")
        if not path:return
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f); w.writerow(["No Transaksi","Tanggal","Kasir","Total","Dibayar","Kembalian"])
            for t in self.conn.execute("SELECT * FROM transactions ORDER BY id DESC"):
                w.writerow([t["id"],t["date"],t["cashier"],t["total"],t["paid"],t["change_amount"]])
        messagebox.showinfo("Ekspor berhasil",f"Laporan disimpan di:\n{path}")

    def logout(self):
        if messagebox.askyesno("Keluar","Yakin ingin keluar dari akun?"):
            self.cart.clear(); self.current_user=None; self.show_login()

if __name__ == "__main__":
    root=tk.Tk()
    app=KasirApp(root)
    def close_app():
        try: app.conn.close()
        except Exception: pass
        root.destroy()
    root.protocol("WM_DELETE_WINDOW",close_app)
    root.mainloop()
