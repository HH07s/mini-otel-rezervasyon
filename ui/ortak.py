import tkinter as tk
from tkinter import ttk

# Lüks Butik Otel Tema Renkleri (Royal Gold & Marble uyumlu)
RENK = {
    "koyu_bg": "#0F172A",
    "panel_bg": "#1E293B",
    "kart_koyu": "#334155",
    "altin": "#C9A25B",
    "altin_parlak": "#D4AF5A",
    "altin_yazi": "#FEF3C7",
    "acik_bg": "#F8F6F1",
    "beyaz": "#FFFFFF",
    "kenarlik": "#E2DDD5",
    "metin": "#1E293B",
    "ikincil": "#64748B",
    "musait": "#10B981",
    "musait_bg": "#D1FAE5",
    "dolu": "#DC2626",
    "dolu_bg": "#FEE2E2",
    "yetersiz": "#64748B",
    "yetersiz_bg": "#E2E8F0",
    "mavi": "#0284C7",
    "mor": "#7C3AED",
}

FONT_BASLIK = ("Segoe UI", 14, "bold")
FONT_ALT_BASLIK = ("Segoe UI", 11, "bold")
FONT_NORMAL = ("Segoe UI", 10)
FONT_KALIN = ("Segoe UI", 10, "bold")
FONT_KUCUK = ("Segoe UI", 9)


def stil_ayarla(root):
    """Uygulama genelindeki ttk bileşen stillerini yapılandırır."""
    stil = ttk.Style(root)
    try:
        stil.theme_use("clam")
    except tk.TclError:
        pass

    stil.configure(
        "Treeview",
        background=RENK["beyaz"],
        foreground=RENK["metin"],
        fieldbackground=RENK["beyaz"],
        rowheight=28,
        font=("Segoe UI", 9),
        borderwidth=0,
    )
    stil.configure(
        "Treeview.Heading",
        background=RENK["panel_bg"],
        foreground="#F8FAFC",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        padding=(6, 6),
    )
    stil.map(
        "Treeview",
        background=[("selected", RENK["altin"])],
        foreground=[("selected", "#0F172A")],
    )
    stil.map(
        "Treeview.Heading",
        background=[("active", RENK["kart_koyu"])],
    )

    stil.configure(
        "TCombobox",
        fieldbackground=RENK["beyaz"],
        background=RENK["beyaz"],
        foreground=RENK["metin"],
        padding=4,
    )
    stil.configure(
        "Otel.Horizontal.TProgressbar",
        troughcolor="#E2E8F0",
        background=RENK["altin"],
        thickness=20,
    )


class Sayfa(tk.Frame):
    """Tüm ekranların türediği ortak taban sınıf."""

    def __init__(self, ebeveyn, app, **kwargs):
        super().__init__(ebeveyn, **kwargs)
        self.app = app

    def yenile(self):
        """Sayfa öne getirildiğinde verileri tazeler."""
        pass

    def gizlendi(self):
        """Sayfadan çıkıldığında arka plan animasyonlarını durdurmak için kullanılır."""
        pass


class Tablo(tk.Frame):
    """Dikey kaydırma çubuklu, string iid tabanlı güvenli Treeview tablosu."""

    def __init__(self, ebeveyn, sutunlar, genislikler=None, yukseklik=10):
        super().__init__(ebeveyn, bg=RENK["beyaz"], bd=1, relief=tk.SOLID)

        sutun_idleri = [c[0] for c in sutunlar]
        self.tree = ttk.Treeview(
            self,
            columns=sutun_idleri,
            show="headings",
            selectmode="browse",
            height=yukseklik,
        )

        for idx, (cid, baslik) in enumerate(sutunlar):
            self.tree.heading(cid, text=baslik)
            gen = genislikler[idx] if genislikler and idx < len(genislikler) else 100
            anchor = "center" if gen <= 95 else "w"
            self.tree.column(cid, width=gen, minwidth=50, anchor=anchor)

        kaydirma = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=kaydirma.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        kaydirma.pack(side=tk.RIGHT, fill=tk.Y)

    def temizle(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def doldur(self, satirlar):
        """satirlar: [(iid, (deger1, deger2, ...)), ...]"""
        self.temizle()
        for iid, degerler in satirlar:
            self.tree.insert("", tk.END, iid=str(iid), values=degerler)

    def secili_id(self):
        """Seçili satırın string iid değerini döndürür; yoksa None."""
        secim = self.tree.selection()
        return str(secim[0]) if secim else None

    def secili_degerler(self):
        secim = self.tree.selection()
        if not secim:
            return None
        return self.tree.item(secim[0]).get("values")

    def secim_bagla(self, callback):
        self.tree.bind("<<TreeviewSelect>>", lambda _e: callback())


def form_alani(ebeveyn, etiket, satir, varsayilan="", gizli=False, bg=RENK["beyaz"]):
    """Etiket + Entry çifti oluşturur ve Entry widget'ını döndürür."""
    tk.Label(
        ebeveyn,
        text=etiket,
        bg=bg,
        fg=RENK["metin"],
        font=FONT_KUCUK,
        anchor="w",
    ).grid(row=satir, column=0, sticky="w", padx=(0, 8), pady=4)

    girdi = tk.Entry(
        ebeveyn,
        font=FONT_NORMAL,
        bg="#FFFFFF",
        fg=RENK["metin"],
        relief=tk.SOLID,
        bd=1,
        show="*" if gizli else "",
    )
    if varsayilan:
        girdi.insert(0, str(varsayilan))
    girdi.grid(row=satir, column=1, sticky="ew", pady=4, ipady=3)
    ebeveyn.grid_columnconfigure(1, weight=1)
    return girdi


def kart_olustur(ebeveyn, baslik, deger="0", renk=RENK["altin"]):
    """Yönetici özet ve istatistik ekranları için KPI kartı oluşturur; değer Label'ını döner."""
    kart = tk.Frame(
        ebeveyn,
        bg=RENK["beyaz"],
        highlightbackground=RENK["kenarlik"],
        highlightthickness=1,
        padx=14,
        pady=12,
    )
    serit = tk.Frame(kart, bg=renk, height=4)
    serit.pack(fill=tk.X, side=tk.TOP, pady=(0, 8))

    tk.Label(
        kart,
        text=baslik,
        bg=RENK["beyaz"],
        fg=RENK["ikincil"],
        font=("Segoe UI", 9, "bold"),
        anchor="w",
    ).pack(fill=tk.X)

    deger_lbl = tk.Label(
        kart,
        text=str(deger),
        bg=RENK["beyaz"],
        fg=RENK["metin"],
        font=("Segoe UI", 17, "bold"),
        anchor="w",
    )
    deger_lbl.pack(fill=tk.X, pady=(4, 0))
    return kart, deger_lbl
