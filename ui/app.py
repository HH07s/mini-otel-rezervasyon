import tkinter as tk

from core.hesap import HesapServisi
from core.istatistik import IstatistikServisi
from core.otel import Otel
from core.veri_deposu import VeriDeposu
from core.yetki import YetkiServisi
from ui.admin.admin_paneli import AdminPaneli
from ui.admin_giris import AdminGiris
from ui.ana_ekran import AnaEkran
from ui.kampanyalar import KampanyalarSayfasi
from ui.musteri_giris import MusteriGiris
from ui.musteri_paneli import MusteriPaneli
from ui.ortak import (
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    RENK,
    buton_olustur,
    hover_bagla,
    stil_ayarla,
)


class App(tk.Tk):
    """Ana pencere ve site tarzı sayfa yöneticisi."""

    def __init__(self, otel=None, istatistik=None, yetki=None, hesap=None):
        super().__init__()
        self.title("Grand Horizon Resort & Spa — Online Rezervasyon")
        self.geometry("1280x800")
        self.minsize(1060, 680)
        self.configure(bg=RENK["acik_bg"])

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
        # Müşteri hesapları rezervasyonlarla aynı veri klasöründe tutulur
        self.hesap = hesap or HesapServisi(self.otel.depo)

        self.admin_girisli = False
        self.aktif_sayfa_adi = None
        self.sayfalar = {}

        self._build_nav()
        self._build_pages()
        self.musteri_oturumu_degisti()
        self.goster("musteri")

    def _build_nav(self):
        nav = tk.Frame(self, height=64, bg=RENK["beyaz"], padx=28)
        nav.pack(side=tk.TOP, fill=tk.X)
        nav.pack_propagate(False)

        # Sol: Tıklanabilir marka logosu (herhangi bir yerine tıklanınca ana sayfaya döner)
        logo_kutu = tk.Frame(nav, bg=RENK["beyaz"], cursor="hand2")
        logo_kutu.pack(side=tk.LEFT, fill=tk.Y)

        logo_parcalari = [
            ("✦", RENK["bronz"], ("Segoe UI", 13, "bold")),
            (" GRAND HORIZON", RENK["metin"], ("Segoe UI", 13, "bold")),
            ("  RESORT & SPA", RENK["ikincil"], ("Segoe UI", 9)),
        ]
        logo_kutu.bind("<Button-1>", lambda _e: self._logo_tiklandi())
        for metin, renk, fnt in logo_parcalari:
            lbl = tk.Label(
                logo_kutu,
                text=metin,
                bg=RENK["beyaz"],
                fg=renk,
                font=fnt,
                cursor="hand2",
            )
            lbl.pack(side=tk.LEFT)
            lbl.bind("<Button-1>", lambda _e: self._logo_tiklandi())

        # Üst bar altındaki ince 1px ayırıcı çizgi
        tk.Frame(self, height=1, bg=RENK["kenarlik"]).pack(side=tk.TOP, fill=tk.X)

        # Sağ üst gezinme menüsü
        self.sag_menu = tk.Frame(nav, bg=RENK["beyaz"])
        self.sag_menu.pack(side=tk.RIGHT, fill=tk.Y)

        self.btn_nav_kampanyalar = buton_olustur(
            self.sag_menu,
            text="Kampanyalar",
            command=lambda: self.goster("kampanyalar"),
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=12,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )

        # Çıkış yapılmış durum kontrolleri
        self.btn_nav_giris = buton_olustur(
            self.sag_menu,
            text="Giriş Yap",
            command=self.musteri_giris_ac,
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=12,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )
        self.btn_nav_kayit = buton_olustur(
            self.sag_menu,
            text="Kayıt Ol",
            command=self.musteri_kayit_ac,
            stil="birincil",
            padx=14,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )

        # Giriş yapılmış durum kontrolleri
        self.btn_nav_sorgu = buton_olustur(
            self.sag_menu,
            text="Rezervasyonlarım",
            command=self._rezervasyonlarima_git,
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=12,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )
        self.btn_nav_hesap = buton_olustur(
            self.sag_menu,
            text="• Misafir",
            command=self._rezervasyonlarima_git,
            stil="hayalet",
            bg=RENK["yuzey"],
            padx=12,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )
        hover_bagla(
            self.btn_nav_hesap,
            RENK["yuzey"],
            RENK["yuzey_hover"],
            normal_fg=RENK["metin"],
            hover_fg=RENK["metin"],
        )

        self.btn_nav_cikis = buton_olustur(
            self.sag_menu,
            text="Çıkış",
            command=self.musteri_cikis_yap,
            stil="hayalet",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            padx=10,
            pady=6,
            font=FONT_KUCUK,
        )
        hover_bagla(
            self.btn_nav_cikis,
            RENK["beyaz"],
            RENK["yuzey"],
            normal_fg=RENK["ikincil"],
            hover_fg=RENK["metin"],
        )

        self._nav_ayirici = tk.Frame(self.sag_menu, width=1, height=22, bg=RENK["kenarlik"])

        self.btn_nav_admin = buton_olustur(
            self.sag_menu,
            text="Yönetici Girişi",
            command=lambda: self.goster("admin"),
            stil="ikincil",
            padx=14,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )

        self._nav_elemanlari = (
            self.btn_nav_kampanyalar,
            self.btn_nav_giris,
            self.btn_nav_kayit,
            self.btn_nav_sorgu,
            self.btn_nav_hesap,
            self.btn_nav_cikis,
            self._nav_ayirici,
            self.btn_nav_admin,
        )

    def _nav_yerlesimini_guncelle(self, kullanici):
        """Oturum durumuna göre sağ menü öğelerini soldan sağa düzenli biçimde yerleştirir."""
        for eleman in self._nav_elemanlari:
            if eleman.winfo_manager():
                eleman.pack_forget()

        self.btn_nav_kampanyalar.pack(side=tk.LEFT, padx=(0, 6))

        if kullanici is None:
            self.btn_nav_giris.pack(side=tk.LEFT, padx=(0, 6))
            self.btn_nav_kayit.pack(side=tk.LEFT, padx=(0, 10))
        else:
            self.btn_nav_hesap.config(text=f"• {kullanici.ad}")
            self.btn_nav_sorgu.pack(side=tk.LEFT, padx=(0, 6))
            self.btn_nav_hesap.pack(side=tk.LEFT, padx=(0, 4))
            self.btn_nav_cikis.pack(side=tk.LEFT, padx=(0, 10))

        self._nav_ayirici.pack(side=tk.LEFT, padx=(2, 12))
        self.btn_nav_admin.pack(side=tk.LEFT)

    def _kampanya_nav_vurgusu_guncelle(self, sayfa_adi):
        if sayfa_adi == "kampanyalar":
            self.btn_nav_kampanyalar.config(bg=RENK["marka_acik"], fg=RENK["marka"])
            hover_bagla(
                self.btn_nav_kampanyalar,
                RENK["marka_acik"],
                RENK["marka_acik"],
                normal_fg=RENK["marka"],
                hover_fg=RENK["marka"],
            )
        else:
            self.btn_nav_kampanyalar.config(bg=RENK["beyaz"], fg=RENK["metin"])
            hover_bagla(
                self.btn_nav_kampanyalar,
                RENK["beyaz"],
                RENK["yuzey"],
                normal_fg=RENK["metin"],
                hover_fg=RENK["marka"],
            )

    # ------------------------------------------------------------------
    # Gezinme ve Müşteri Hesabı Yardımcıları
    # ------------------------------------------------------------------
    def _logo_tiklandi(self):
        if self.aktif_sayfa_adi != "musteri":
            self.goster("musteri")
        musteri = self.sayfalar.get("musteri")
        if musteri is None:
            return
        if hasattr(musteri, "arama_odakla"):
            musteri.arama_odakla()
        elif hasattr(musteri, "page_canvas"):
            musteri.page_canvas.yview_moveto(0)

    def musteri_giris_ac(self):
        self.goster("musteri_giris")
        giris_sayfasi = self.sayfalar.get("musteri_giris")
        if giris_sayfasi is not None and hasattr(giris_sayfasi, "giris_odakla"):
            giris_sayfasi.giris_odakla()

    def musteri_kayit_ac(self):
        self.goster("musteri_giris")
        giris_sayfasi = self.sayfalar.get("musteri_giris")
        if giris_sayfasi is not None and hasattr(giris_sayfasi, "kayit_odakla"):
            giris_sayfasi.kayit_odakla()

    def musteri_arama_ac(self):
        self.goster("musteri")
        musteri = self.sayfalar.get("musteri")
        if musteri is None:
            return
        if hasattr(musteri, "arama_odakla"):
            musteri.arama_odakla()
        elif hasattr(musteri, "kaydir_rezervasyon"):
            musteri.kaydir_rezervasyon()

    def _rezervasyonlarima_git(self):
        if self.aktif_sayfa_adi != "musteri":
            self.goster("musteri")
        musteri = self.sayfalar.get("musteri")
        if musteri is not None and hasattr(musteri, "kaydir_sorgula"):
            musteri.kaydir_sorgula()

    def musteri_cikis_yap(self):
        self.hesap.cikis_yap()
        self.musteri_oturumu_degisti()
        self.goster("musteri")

    def musteri_oturumu_degisti(self):
        """Giriş/çıkış sonrası üst menüyü ve müşteri panelini günceller."""
        kullanici = self.hesap.aktif_kullanici
        self._nav_yerlesimini_guncelle(kullanici)
        musteri = self.sayfalar.get("musteri")
        if musteri is not None:
            musteri.oturum_degisti()

    def _build_pages(self):
        konteyner = tk.Frame(self, bg=RENK["acik_bg"])
        konteyner.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        konteyner.grid_rowconfigure(0, weight=1)
        konteyner.grid_columnconfigure(0, weight=1)

        tanimlar = {
            "ana": AnaEkran,
            "musteri": MusteriPaneli,
            "kampanyalar": KampanyalarSayfasi,
            "admin_giris": AdminGiris,
            "musteri_giris": MusteriGiris,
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

        self._kampanya_nav_vurgusu_guncelle(sayfa_adi)

        if sayfa_adi in ("admin", "admin_giris"):
            if self.sag_menu.winfo_manager():
                self.sag_menu.pack_forget()
        else:
            if not self.sag_menu.winfo_manager():
                self.sag_menu.pack(side=tk.RIGHT, fill=tk.Y)
