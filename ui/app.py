import tkinter as tk

from core.istatistik import IstatistikServisi
from core.otel import Otel
from core.veri_deposu import VeriDeposu
from core.yetki import YetkiServisi
from ui.admin.admin_paneli import AdminPaneli
from ui.admin_giris import AdminGiris
from ui.ana_ekran import AnaEkran
from ui.musteri_paneli import MusteriPaneli
from ui.ortak import RENK, stil_ayarla


class App(tk.Tk):
    """Ana pencere ve sayfa yöneticisi."""

    def __init__(self, otel=None, istatistik=None, yetki=None):
        super().__init__()
        self.title("Grand Horizon — Mini Otel Rezervasyon Sistemi (3D)")
        self.geometry("1280x780")
        self.minsize(1040, 660)
        self.configure(bg=RENK["koyu_bg"])

        stil_ayarla(self)

        # Servisleri hazırla (main.py üzerinden gelmediyse varsayılan oluştur)
        if otel is None or istatistik is None or yetki is None:
            depo = VeriDeposu()
            self.otel = otel or Otel(depo)
            self.istatistik = istatistik or IstatistikServisi(self.otel)
            self.yetki = yetki or YetkiServisi(depo)
        else:
            self.otel = otel
            self.istatistik = istatistik
            self.yetki = yetki

        self.admin_girisli = False
        self.aktif_sayfa_adi = None
        self.sayfalar = {}

        self._build_nav()
        self._build_pages()
        self.goster("musteri")

    def _build_nav(self):
        nav = tk.Frame(self, height=50, bg=RENK["koyu_bg"], padx=16)
        nav.pack(side=tk.TOP, fill=tk.X)
        nav.pack_propagate(False)

        tk.Label(
            nav,
            text="✦ GRAND HORIZON HOTEL",
            bg=RENK["koyu_bg"],
            fg=RENK["altin_parlak"],
            font=("Segoe UI", 12, "bold"),
        ).pack(side=tk.LEFT)

        tk.Label(
            nav,
            text="  |  3D Rezervasyon & Yönetim Uygulaması",
            bg=RENK["koyu_bg"],
            fg="#94A3B8",
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT)

        self.btn_nav_admin = tk.Button(
            nav,
            text="🔐 Yönetici Paneli",
            command=lambda: self.goster("admin"),
            bg=RENK["kart_koyu"],
            fg="#F8FAFC",
            activebackground="#475569",
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=5,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.btn_nav_admin.pack(side=tk.RIGHT, pady=8)

    def _build_pages(self):
        konteyner = tk.Frame(self, bg=RENK["koyu_bg"])
        konteyner.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        konteyner.grid_rowconfigure(0, weight=1)
        konteyner.grid_columnconfigure(0, weight=1)

        tanimlar = {
            "ana": AnaEkran,
            "musteri": MusteriPaneli,
            "admin_giris": AdminGiris,
            "admin": AdminPaneli,
        }
        for ad, sinif in tanimlar.items():
            sayfa = sinif(konteyner, self)
            sayfa.grid(row=0, column=0, sticky="nsew")
            self.sayfalar[ad] = sayfa

    def goster(self, sayfa_adi):
        if sayfa_adi == "admin" and not self.admin_girisli:
            sayfa_adi = "admin_giris"

        if self.aktif_sayfa_adi and self.aktif_sayfa_adi != sayfa_adi:
            onceki = self.sayfalar.get(self.aktif_sayfa_adi)
            if onceki is not None:
                onceki.gizlendi()

        self.aktif_sayfa_adi = sayfa_adi
        hedef = self.sayfalar[sayfa_adi]
        hedef.tkraise()
        hedef.yenile()

        # Üst menü buton görünürlüğü
        if sayfa_adi in ("admin", "admin_giris"):
            if self.btn_nav_admin.winfo_manager():
                self.btn_nav_admin.pack_forget()
        else:
            if not self.btn_nav_admin.winfo_manager():
                self.btn_nav_admin.pack(side=tk.RIGHT, pady=8)
