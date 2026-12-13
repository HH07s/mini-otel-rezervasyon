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
    """Ana pencere ve site tarzı sayfa yöneticisi."""

    def __init__(self, otel=None, istatistik=None, yetki=None):
        super().__init__()
        self.title("Grand Horizon Resort & Spa — Online Rezervasyon")
        self.geometry("1280x800")
        self.minsize(1060, 680)
        self.configure(bg=RENK["koyu_bg"])

        stil_ayarla(self)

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
        nav = tk.Frame(self, height=56, bg=RENK["koyu_bg"], padx=22)
        nav.pack(side=tk.TOP, fill=tk.X)
        nav.pack_propagate(False)

        tk.Label(
            nav,
            text="✦ GRAND HORIZON",
            bg=RENK["koyu_bg"],
            fg=RENK["altin_parlak"],
            font=("Segoe UI", 13, "bold"),
        ).pack(side=tk.LEFT)

        tk.Label(
            nav,
            text="  Resort & Spa",
            bg=RENK["koyu_bg"],
            fg="#94A3B8",
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT)

        # Sağ üstteki site gezinme ve giriş seçenekleri
        self.sag_menu = tk.Frame(nav, bg=RENK["koyu_bg"])
        self.sag_menu.pack(side=tk.RIGHT, fill=tk.Y)

        self.btn_nav_admin = tk.Button(
            self.sag_menu,
            text="🔐 Yönetici Girişi",
            command=lambda: self.goster("admin"),
            bg=RENK["altin"],
            fg="#0F172A",
            activebackground=RENK["altin_parlak"],
            relief=tk.FLAT,
            padx=14,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.btn_nav_admin.pack(side=tk.RIGHT, pady=10)

        self.btn_nav_sorgu = tk.Button(
            self.sag_menu,
            text="Sorgula / İptal",
            command=lambda: self.sayfalar["musteri"].kaydir_sorgula(),
            bg=RENK["koyu_bg"],
            fg="#E2E8F0",
            activebackground=RENK["panel_bg"],
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.btn_nav_sorgu.pack(side=tk.RIGHT, padx=(0, 6), pady=10)

        self.btn_nav_rez = tk.Button(
            self.sag_menu,
            text="Rezervasyon",
            command=lambda: self.sayfalar["musteri"].kaydir_rezervasyon(),
            bg=RENK["koyu_bg"],
            fg="#E2E8F0",
            activebackground=RENK["panel_bg"],
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.btn_nav_rez.pack(side=tk.RIGHT, padx=(0, 4), pady=10)

        self.btn_nav_galeri = tk.Button(
            self.sag_menu,
            text="Otelimizi Gez",
            command=lambda: self.sayfalar["musteri"].kaydir_galeri(),
            bg=RENK["koyu_bg"],
            fg="#E2E8F0",
            activebackground=RENK["panel_bg"],
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.btn_nav_galeri.pack(side=tk.RIGHT, padx=(0, 4), pady=10)

        self.btn_nav_asistan = tk.Button(
            self.sag_menu,
            text="✦ Otel Asistanı",
            command=self._asistan_ac_kapat,
            bg=RENK["panel_bg"],
            fg=RENK["altin_yazi"],
            activebackground=RENK["kart_koyu"],
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.btn_nav_asistan.pack(side=tk.RIGHT, padx=(0, 6), pady=10)

    def _asistan_ac_kapat(self):
        if self.aktif_sayfa_adi != "musteri":
            self.goster("musteri")
        musteri = self.sayfalar.get("musteri")
        if musteri is not None and hasattr(musteri, "asistani_ac_kapat"):
            musteri.asistani_ac_kapat()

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

        if sayfa_adi in ("admin", "admin_giris"):
            if self.sag_menu.winfo_manager():
                self.sag_menu.pack_forget()
        else:
            if not self.sag_menu.winfo_manager():
                self.sag_menu.pack(side=tk.RIGHT, fill=tk.Y)
