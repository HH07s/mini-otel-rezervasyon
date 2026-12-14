"""Ana uygulama penceresi (App) ve sayfalar arası geçiş.

Üst menü çubuğunu kurar, tüm sayfaları (müşteri vitrini, giriş ekranları, yönetici paneli,
kampanyalar) aynı pencerede üst üste oluşturur ve goster() ile istenen sayfayı öne getirir.
Dil (TR/EN) ve gece modu tercihleri de buradan yönetilir.
"""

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
    aktif_dil,
    buton_olustur,
    dil_uygula,
    gece_modu_mu,
    hover_bagla,
    stil_ayarla,
    t,
    tema_uygula,
)

# Program açılışında, logoya basınca ve yönetici çıkışında gösterilen sayfa.
# Ayrı bir seçim ekranı yerine otelin kapak/galeri görsellerinin olduğu müşteri
# vitrini kullanılır (ui/ana_ekran.py artık hiçbir yerden açılmıyor).
ANA_SAYFA = "musteri"


class App(tk.Tk):
    """Ana pencere ve site tarzı sayfa yöneticisi."""

    def __init__(self, otel=None, istatistik=None, yetki=None, hesap=None):
        """Pencereyi ayarlar, servisleri saklar, menüyü ve sayfaları oluşturur.

        otel, istatistik ve yetki main.py'de bir kez oluşturulup bütün sayfalarla paylaşılır.
        """
        super().__init__()
        self.title(t("pencere_baslik"))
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
        self._ayarlar_acik = False
        self._ayarlar_anim_id = None
        self._ayarlar_hedef_w = 196

        self._build_nav()
        self._build_pages()
        self.musteri_oturumu_degisti()
        # Yönerge: program açılınca kullanıcıyı ana giriş ekranı karşılar.
        # Ana giriş ekranı olarak otelin görsellerinin olduğu müşteri vitrini
        # kullanılır: üst menüden Giriş Yap / Kayıt Ol ile müşteri hesabına,
        # "Yönetici Girişi" ile yönetici giriş ekranına geçilir.
        self.ana_sayfaya_don()

    def _build_nav(self):
        """Üst menü çubuğunu kurar: logo, sayfa bağlantıları, hesap düğmeleri ve ayarlar çekmecesi.
        """
        nav = tk.Frame(self, height=64, bg=RENK["beyaz"], padx=28)
        nav.pack(side=tk.TOP, fill=tk.X)
        nav.pack_propagate(False)
        self._nav_bar = nav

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
        self._nav_cizgi = tk.Frame(self, height=1, bg=RENK["kenarlik"])
        self._nav_cizgi.pack(side=tk.TOP, fill=tk.X)

        # Sağ üst gezinme menüsü
        self.sag_menu = tk.Frame(nav, bg=RENK["beyaz"])
        self.sag_menu.pack(side=tk.RIGHT, fill=tk.Y)

        self.btn_nav_kampanyalar = buton_olustur(
            self.sag_menu,
            text=t("nav_kampanyalar"),
            command=lambda: self.goster("kampanyalar"),
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=12,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )

        # Kampanyalar'ın sağına yerleşen Ayarlar (⚙) + yana doğru kayarak açılan tercihler çekmecesi
        self.ayarlar_kapsayici = tk.Frame(self.sag_menu, bg=RENK["beyaz"])
        self.btn_nav_ayarlar = buton_olustur(
            self.ayarlar_kapsayici,
            text="⚙",
            command=self.ayarlar_ac_kapat,
            stil="ikincil",
            padx=9,
            pady=5,
            font=FONT_KUCUK_KALIN,
        )
        self.btn_nav_ayarlar.pack(side=tk.LEFT)

        baslangic_w = self._ayarlar_hedef_w if self._ayarlar_acik else 0
        self.ayarlar_cekmece = tk.Frame(
            self.ayarlar_kapsayici,
            height=34,
            width=baslangic_w,
            bg=RENK["yuzey"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
        )
        self.ayarlar_cekmece.pack_propagate(False)

        cekmece_ic = tk.Frame(self.ayarlar_cekmece, bg=RENK["yuzey"])
        cekmece_ic.pack(fill=tk.BOTH, expand=True, padx=4, pady=2)

        tema_etiket = f"☀ {t('nav_gunduz')}" if gece_modu_mu() else f"☾ {t('nav_gece')}"
        self.btn_nav_tema = buton_olustur(
            cekmece_ic,
            text=tema_etiket,
            command=self.tema_degistir,
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=8,
            pady=3,
            font=FONT_KUCUK_KALIN,
        )
        self.btn_nav_tema.pack(side=tk.LEFT, padx=(0, 4))

        dil_etiket = "TR • ₺" if aktif_dil() == "en" else "EN • $"
        self.btn_nav_dil = buton_olustur(
            cekmece_ic,
            text=dil_etiket,
            command=self.dil_degistir,
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=8,
            pady=3,
            font=FONT_KUCUK_KALIN,
        )
        self.btn_nav_dil.pack(side=tk.LEFT)

        if self._ayarlar_acik:
            self.ayarlar_cekmece.pack(side=tk.LEFT, padx=(6, 0))

        # Çıkış yapılmış durum kontrolleri
        self.btn_nav_giris = buton_olustur(
            self.sag_menu,
            text=t("nav_giris"),
            command=self.musteri_giris_ac,
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=12,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )
        self.btn_nav_kayit = buton_olustur(
            self.sag_menu,
            text=t("nav_kayit"),
            command=self.musteri_kayit_ac,
            stil="birincil",
            padx=14,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )

        # Giriş yapılmış durum kontrolleri
        self.btn_nav_sorgu = buton_olustur(
            self.sag_menu,
            text=t("nav_sorgu"),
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
            text=t("nav_cikis"),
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
            text=t("nav_admin"),
            command=lambda: self.goster("admin"),
            stil="ikincil",
            padx=14,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )

        self._nav_elemanlari = (
            self.btn_nav_kampanyalar,
            self.ayarlar_kapsayici,
            self.btn_nav_giris,
            self.btn_nav_kayit,
            self.btn_nav_sorgu,
            self.btn_nav_hesap,
            self.btn_nav_cikis,
            self._nav_ayirici,
            self.btn_nav_admin,
        )

    def ayarlar_ac_kapat(self):
        """Sağ üstteki tercih çekmecesini yana doğru kayarak açar veya kapatır."""
        self._ayarlar_acik = not self._ayarlar_acik
        if self._ayarlar_anim_id is not None:
            try:
                self.after_cancel(self._ayarlar_anim_id)
            except tk.TclError:
                pass
            self._ayarlar_anim_id = None

        hedef = self._ayarlar_hedef_w if self._ayarlar_acik else 0
        try:
            baslangic = int(self.ayarlar_cekmece.cget("width"))
        except (tk.TclError, ValueError):
            baslangic = 0

        if self._ayarlar_acik and not self.ayarlar_cekmece.winfo_manager():
            self.ayarlar_cekmece.configure(width=0)
            self.ayarlar_cekmece.pack(side=tk.LEFT, padx=(6, 0))
            baslangic = 0

        adimlar = 10

        def _adim(i):
            """Ayarlar çekmecesini bir animasyon adımı kadar açar ya da kapatır."""
            try:
                if not self.ayarlar_cekmece.winfo_exists():
                    self._ayarlar_anim_id = None
                    return
                if i >= adimlar:
                    self.ayarlar_cekmece.configure(width=hedef)
                    if not self._ayarlar_acik and self.ayarlar_cekmece.winfo_manager():
                        self.ayarlar_cekmece.pack_forget()
                    self._ayarlar_anim_id = None
                    return
                oran = i / adimlar
                ease = 1.0 - (1.0 - oran) ** 3
                gen = int(round(baslangic + (hedef - baslangic) * ease))
                self.ayarlar_cekmece.configure(width=max(0, gen))
                self._ayarlar_anim_id = self.after(14, lambda: _adim(i + 1))
            except tk.TclError:
                self._ayarlar_anim_id = None

        _adim(1)

    def _nav_yerlesimini_guncelle(self, kullanici):
        """Oturum durumuna göre sağ menü öğelerini soldan sağa düzenli biçimde yerleştirir."""
        for eleman in self._nav_elemanlari:
            if eleman.winfo_manager():
                eleman.pack_forget()

        if self.aktif_sayfa_adi in ("admin", "admin_giris"):
            self.ayarlar_kapsayici.pack(side=tk.LEFT)
            return

        self.btn_nav_kampanyalar.pack(side=tk.LEFT, padx=(0, 6))
        self.ayarlar_kapsayici.pack(side=tk.LEFT, padx=(0, 10))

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
        """Kampanyalar sayfası açıkken menüdeki bağlantıyı vurgulu gösterir."""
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
    def ana_sayfaya_don(self):
        """Ana sayfa = müşteri vitrini; sayfayı en üste (kapak görsellerine) kaydırır."""
        if self.aktif_sayfa_adi != ANA_SAYFA:
            self.goster(ANA_SAYFA)
        sayfa = self.sayfalar.get(ANA_SAYFA)
        if sayfa is not None and hasattr(sayfa, "page_canvas"):
            sayfa.page_canvas.yview_moveto(0)

    def _logo_tiklandi(self):
        # Logo her sayfadan ana sayfaya döner (yönerge: müşteri panelinden
        # ana sayfaya geri dönülebilmeli).
        self.ana_sayfaya_don()

    def musteri_giris_ac(self):
        """Müşteri giriş sayfasını açar ve giriş formuna odaklanır."""
        self.goster("musteri_giris")
        giris_sayfasi = self.sayfalar.get("musteri_giris")
        if giris_sayfasi is not None and hasattr(giris_sayfasi, "giris_odakla"):
            giris_sayfasi.giris_odakla()

    def musteri_kayit_ac(self):
        """Müşteri giriş sayfasını açar ve kayıt formuna odaklanır."""
        self.goster("musteri_giris")
        giris_sayfasi = self.sayfalar.get("musteri_giris")
        if giris_sayfasi is not None and hasattr(giris_sayfasi, "kayit_odakla"):
            giris_sayfasi.kayit_odakla()

    def musteri_arama_ac(self):
        """Müşteri vitrinine geçip oda arama kartına odaklanır."""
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
        """Müşterinin oturumunu kapatır, menüyü günceller ve vitrine döner."""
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
        """Tüm sayfaları aynı hücrede üst üste oluşturur; görünür olan goster() ile seçilir."""
        konteyner = tk.Frame(self, bg=RENK["acik_bg"])
        konteyner.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        konteyner.grid_rowconfigure(0, weight=1)
        konteyner.grid_columnconfigure(0, weight=1)
        self._sayfa_konteyner = konteyner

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

    def _arayuzu_yeniden_kur(self):
        """Tema veya dil değişikliği sonrası aktif sayfa ve form durumlarını koruyarak arayüzü yeniler."""
        if self._ayarlar_anim_id is not None:
            try:
                self.after_cancel(self._ayarlar_anim_id)
            except tk.TclError:
                pass
            self._ayarlar_anim_id = None

        aktif_sayfa = self.aktif_sayfa_adi or "musteri"
        eski_admin = self.sayfalar.get("admin")
        admin_alt = eski_admin.aktif_sayfa if eski_admin is not None else "ozet"
        eski_ist = eski_admin.sayfalar.get("istatistik") if eski_admin is not None else None
        ist_gorunum = getattr(eski_ist, "_aktif_gorunum", "genel") if eski_ist is not None else "genel"

        eski_musteri = self.sayfalar.get("musteri")
        musteri_durum = None
        if eski_musteri is not None:
            musteri_durum = {
                "giris": eski_musteri.giris_var.get(),
                "cikis": eski_musteri.cikis_var.get(),
                "kisi": eski_musteri.kisi_var.get(),
                "calisma_acik": eski_musteri._calisma_alani_acik,
                "aktif_sekme": eski_musteri.aktif_sekme,
            }

        for sayfa in self.sayfalar.values():
            try:
                sayfa.gizlendi()
            except tk.TclError:
                pass

        for widget in (
            getattr(self, "_nav_bar", None),
            getattr(self, "_nav_cizgi", None),
            getattr(self, "_sayfa_konteyner", None),
        ):
            if widget is not None:
                try:
                    widget.destroy()
                except tk.TclError:
                    pass

        self.sayfalar = {}
        self.aktif_sayfa_adi = None

        self.title(t("pencere_baslik"))
        self.configure(bg=RENK["acik_bg"])
        stil_ayarla(self)

        self._build_nav()
        self._build_pages()
        self.musteri_oturumu_degisti()

        yeni_musteri = self.sayfalar.get("musteri")
        if yeni_musteri is not None and musteri_durum is not None:
            yeni_musteri.giris_var.set(musteri_durum["giris"])
            yeni_musteri.cikis_var.set(musteri_durum["cikis"])
            yeni_musteri.kisi_var.set(musteri_durum["kisi"])
            yeni_musteri._gun_sayisini_guncelle()
            if musteri_durum["calisma_acik"]:
                yeni_musteri._calisma_alanini_ac(musteri_durum["aktif_sekme"])

        yeni_admin = self.sayfalar.get("admin")
        if yeni_admin is not None:
            yeni_admin.aktif_sayfa = admin_alt
            yeni_ist = yeni_admin.sayfalar.get("istatistik")
            if yeni_ist is not None:
                yeni_ist._aktif_gorunum = ist_gorunum

        self.goster(aktif_sayfa)

    def tema_degistir(self):
        """Gündüz ve Gece modu arasında geçiş yapar."""
        tema_uygula(not gece_modu_mu())
        self._arayuzu_yeniden_kur()

    def dil_degistir(self):
        """Türkçe (₺) ve İngilizce ($) arasında dil ve para birimi geçişi yapar."""
        yeni_dil = "en" if aktif_dil() == "tr" else "tr"
        dil_uygula(yeni_dil)
        self._arayuzu_yeniden_kur()

    def goster(self, sayfa_adi):
        """Adı verilen sayfayı öne getirir ve yenile() metodunu çağırır.

        Yönetici girişi yapılmadan yönetici paneli istenirse giriş ekranı açılır.
        """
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

        self._nav_yerlesimini_guncelle(self.hesap.aktif_kullanici)
        self._kampanya_nav_vurgusu_guncelle(sayfa_adi)
