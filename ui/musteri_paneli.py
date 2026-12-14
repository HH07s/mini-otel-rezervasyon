"""Müşteri vitrini (MusteriPaneli): programın açılış sayfası.

Yukarıdan aşağıya: kayan kapak görselleri ve oda arama kartı, hızlı erişim çubuğu,
rezervasyon çalışma alanı (3D kat planı, Rezervasyonlarım, Tüm Odalar sekmeleri),
otel temaları, misafir yorumları, sıkça sorulan sorular ve alt bilgi bölümü.
Sağ alttaki düğme yapay zekâ asistanını açar.
"""

import os
import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.chatbot_panel import ChatbotPanel
from ui.ceviriler import SSS_EN, TEMALAR_CEVIRI
from ui.galeri import HeroBanner
from ui.ortak import (
    FONT_ALT_BASLIK,
    FONT_BASLIK,
    FONT_ETIKET,
    FONT_KALIN,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Buton,
    OdaGaleri,
    Sayfa,
    Tablo,
    TakvimSecici,
    aktif_dil,
    buton_olustur,
    canvas_kaydir,
    durum_metni,
    gece_modu_mu,
    girdi_olustur,
    hover_bagla,
    kart_cerceve,
    mousewheel_birimi,
    oda_tipi_metni,
    para_formatla,
    t,
    tarih_uzun_formatla,
    touchpad_olayi_mi,
)
from ui.sahne3d import HotelViewport3D

OTEL_TEMALARI = [
    (
        "plaj",
        "Denize Sıfır\nPlaj",
        "Özel mavi bayraklı kumsal, ahşap iskele ve kişiye özel cabana alanlarıyla gün boyu deniz keyfi.",
        None,
    ),
    (
        "havuz",
        "Sonsuzluk\nHavuzu",
        "Akdeniz ufkuna uzanan ısıtmalı sonsuzluk havuzu ve sakin güneşlenme terası.",
        None,
    ),
    (
        "spa",
        "Spa &\nWellness",
        "Geleneksel Türk hamamı, sauna, buhar odası ve uzman terapistlerle aromaterapi ritüelleri.",
        None,
    ),
    (
        "balayi",
        "Balayı\nSuitleri",
        "Panoramik deniz manzaralı suit odalar, özel karşılama ikramları ve romantik akşam detayları.",
        "Suit",
    ),
    (
        "aile",
        "Aile\nDostu",
        "Geniş yaşam alanlı aile odaları, güvenli çocuk havuzu ve aile boyu konforlu tatil deneyimi.",
        "Aile Odası",
    ),
    (
        "gurme",
        "Gurme\nRestoran",
        "Mevsimsel Ege ve Akdeniz lezzetleri, taze deniz ürünleri ve özenle hazırlanan açık büfe.",
        None,
    ),
    (
        "teras",
        "Panoramik\nTeras",
        "Gün batımında kesintisiz deniz manzarası eşliğinde imza kokteyller ve dingin lounge atmosferi.",
        None,
    ),
    (
        "doga",
        "Doğa &\nHuzur",
        "Zeytin ve çam ağaçları arasında yürüyüş yolları, sakin bahçe köşeleri ve yenileyici atmosfer.",
        None,
    ),
    (
        "erken",
        "Erken\nRezervasyon",
        "Tatilini önceden planlayan misafirlerimiz için sezon boyunca geçerli avantajlı kampanyalar.",
        "kampanyalar",
    ),
    (
        "concierge",
        "7/24\nConcierge",
        "Özel havalimanı transferi, tekne turu organizasyonu ve kesintisiz resepsiyon desteği.",
        None,
    ),
]

def _sss_sorulari():
    """Sıkça sorulan soruları ve cevaplarını aktif dile göre döndürür."""
    if aktif_dil() == "en":
        return SSS_EN
    return [
        (
            "Grand Horizon Resort & Spa'da nasıl oda rezervasyonu yapabilirim?",
            "Sayfanın üst kısmındaki arama kartından giriş-çıkış tarihlerinizi ve kişi sayınızı seçip "
            "'Oda Bul' butonuna tıklayın. Açılan interaktif 3D kat planı üzerinden müsait odaları "
            "inceleyip dilediğiniz odayı seçtikten sonra misafir hesabınızla rezervasyonu tamamlayabilirsiniz.",
        ),
        (
            "Giriş (check-in) ve çıkış (check-out) saatleri nedir?",
            "Otelimizde standart giriş (check-in) saati 14:00, çıkış (check-out) saati ise 12:00'dir. "
            "Erken giriş veya geç çıkış talepleriniz için 7/24 açık resepsiyonumuzla iletişime geçebilirsiniz.",
        ),
        (
            "Rezervasyonumu ücretsiz iptal edebilir miyim?",
            "Evet. Giriş yaptığınız hesabınız üzerinden 'Rezervasyonlarım' sekmesine geçerek "
            "çıkış tarihi henüz dolmamış aktif rezervasyonlarınızı tek tıkla iptal edebilirsiniz.",
        ),
        (
            "Bir hesapla aynı anda kaç rezervasyon yapabilirim?",
            f"Tüm misafirlerimize adil erişim sağlamak amacıyla tek bir müşteri hesabında aynı anda "
            f"en fazla {config.HESAP_BASINA_AKTIF_REZ_SINIRI} aktif rezervasyon bulundurulabilir.",
        ),
        (
            "Hangi oda tipleri ve kapasiteler bulunuyor?",
            "Otelimizde Tek Kişilik, Çift Kişilik, Aile Odası ve Suit kategorilerinde farklı manzara "
            "ve kapasite seçenekleri yer almaktadır. Tüm odaların gecelik fiyatlarını ve fotoğraflarını "
            "'Tüm Odalar' sekmesinden inceleyebilirsiniz.",
        ),
        (
            "Otelde spa, plaj ve havalimanı transferi gibi olanaklar var mı?",
            "Mavi bayraklı özel plajımız, ısıtmalı sonsuzluk havuzumuz, Spa & Wellness merkezimiz ve "
            "gurme restoranımız konaklamanıza eşlik eder. Özel havalimanı transferi ve tekne turları "
            "7/24 Concierge ekibimiz tarafından organize edilir.",
        ),
        (
            "Ödeme ve kişisel bilgilerimin güvenliği nasıl sağlanıyor?",
            "Hesap şifreleriniz güvenli özetleme (hash) yöntemiyle saklanır; rezervasyonlarınız yalnızca "
            "hesap sahibinin oturumu üzerinden görüntülenebilir ve yönetilebilir.",
        ),
    ]


class _DesenTuvali(tk.Canvas):
    """Müşteri paneli için arka plan rengine yakın, göz yormayan tekrarlı geometrik desen tuvali."""

    def __init__(self, ebeveyn, adim=64, **kwargs):
        """Tuvali hazırlar; boyutu değiştikçe deseni yeniden çizer."""
        super().__init__(
            ebeveyn,
            bg=RENK["acik_bg"],
            highlightthickness=0,
            bd=0,
            **kwargs,
        )
        self._adim = adim
        self._son_boyut = (0, 0)
        self.bind("<Configure>", self._desen_yenile, add="+")

    def _desen_yenile(self, event):
        w, h = event.width, event.height
        if w < 2 or h < 2 or (w, h) == self._son_boyut:
            return
        self._son_boyut = (w, h)
        self.desen_ciz(w, h)

    def desen_ciz(self, w, h):
        """Tuvalin tamamına çapraz çizgi ve noktalardan oluşan deseni çizer."""
        self.delete("desen")
        adim = self._adim
        cizgi_renk = RENK["desen_cizgi"]
        nokta_renk = RENK["desen_nokta"]

        bas_x = -((h // adim) + 1) * adim
        for x in range(bas_x, w + adim, adim):
            self.create_line(x, 0, x + h, h, fill=cizgi_renk, width=1, tags="desen")
        for x in range(0, w + h + adim, adim):
            self.create_line(x, 0, x - h, h, fill=cizgi_renk, width=1, tags="desen")

        yari = adim // 2
        for gy in range(0, h + adim, yari):
            bas = 0 if (gy % adim) == 0 else yari
            for gx in range(bas, w + adim, adim):
                self.create_polygon(
                    gx,
                    gy - 3,
                    gx + 3,
                    gy,
                    gx,
                    gy + 3,
                    gx - 3,
                    gy,
                    fill=nokta_renk,
                    outline="",
                    tags="desen",
                )
        self.tag_lower("desen")


def _arkaplan_deseni_ekle(ebeveyn):
    """Kapsayıcı çerçevenin en altına tam oturan tekrarlı desen katmanı yerleştirir."""
    tuval = _DesenTuvali(ebeveyn)
    tuval.place(x=0, y=0, relwidth=1, relheight=1)
    tk.Misc.lower(tuval)
    return tuval


class MusteriPaneli(Sayfa):
    """Grand Horizon Resort & Spa'nın müşteri vitrini (programın açılış sayfası):
    1) Üst bölüm: kayan kapak görselleri, 'Oda Bul' arama kartı ve açılır rezervasyon alanı
    2) Orta bölüm: 2x5 Otel Temaları & Ayrıcalıklar ve misafir yorumları
    3) Alt bölüm: tıklanınca açılan Sıkça Sorulan Sorular, alt bilgi ve yapay zekâ asistanı
    """

    def __init__(self, ebeveyn, app):
        """Seçim ve animasyon durum değişkenlerini hazırlar, sayfayı kurar."""
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])

        self.secili_oda = None
        self.aktif_giris = None
        self.aktif_cikis = None
        self.aktif_kisi = 2
        self.aktif_sekme = "rez"
        self.sorgulanan_rez = None

        self._calisma_alani_acik = False
        self._cekmece_acik = False
        self._chatbot_acik = False
        self._acik_takvim = None
        self._scroll_anim_id = None
        self._arama_vurgu_id = None

        self._secili_tema_slug = None
        self._tema_kartlari = {}
        self._tema_ikon_gorselleri = {}
        self._yorum_gorseller = []
        self._yorum_kart_listesi = []
        self._yorum_nokta_idleri = []
        self._yorum_gap = 16
        self._yorum_kart_w = 340
        self._yorum_index = 0
        self._yorum_sayfa_sayisi = 1
        self._yorum_offset_x = 0.0
        self._yorum_anim_id = None
        self._yorum_oto_id = None
        self._yorum_hover_duraklat = False
        self._yorum_formu_acik = False
        self._secili_puan = 5
        self._yildiz_btnleri = []
        self._uygun_yorum_rezleri = []
        self._yorum_rez_haritasi = {}
        self._sss_ogeleri = []
        self._sarilan_etiketler = []

        self._build_ui()
        self.bind("<Destroy>", self._on_destroy)

    # ------------------------------------------------------------------
    # Ana Sayfa Kurulumu
    # ------------------------------------------------------------------
    def _build_ui(self):
        """Kaydırılabilir sayfayı ve üstten alta tüm bölümleri sırayla kurar."""
        self.page_canvas = tk.Canvas(self, bg=RENK["acik_bg"], highlightthickness=0)
        self.vbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.page_canvas.yview)
        self.page_canvas.configure(yscrollcommand=self.vbar.set)

        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.page_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.icerik = tk.Frame(self.page_canvas, bg=RENK["acik_bg"])
        self.icerik_win = self.page_canvas.create_window((0, 0), window=self.icerik, anchor="nw")
        _arkaplan_deseni_ekle(self.icerik)

        self.icerik.bind("<Configure>", self._on_icerik_configure)
        self.page_canvas.bind("<Configure>", self._on_canvas_configure)

        # Bölüm A1: Kayan kapak görselleri + üzerindeki arama kartı
        self.hero = HeroBanner(
            self.icerik,
            arama_karti_olustur=self._build_arama_karti,
        )
        self.hero.pack(fill=tk.X)

        # Bölüm A2: Minimal Hızlı Erişim Sekme Çubuğu
        self._build_hizli_erisim_bari()

        # Bölüm A3: Genişleyebilir Rezervasyon Çalışma Alanı (Başlangıçta gizli!)
        self.rez_bolumu = self._build_calisma_alani()

        # Bölüm B: Otel Temaları & Ayrıcalıklar
        self.temalar_bolumu = self._build_temalar_bolumu()
        self.temalar_bolumu.pack(fill=tk.X)

        # Bölüm B2: Misafir Deneyimleri & Yorumları (Sola Kayan Blog Kartları)
        self.yorumlar_bolumu = self._build_yorumlar_bolumu()
        self.yorumlar_bolumu.pack(fill=tk.X, pady=(18, 22))

        # Bölüm C: Sıkça Sorulan Sorular
        self.sss_bolumu = self._build_sss_bolumu()
        self.sss_bolumu.pack(fill=tk.X)

        # Bölüm D: Otel künyesi ve yasal bilgiler (alt bilgi)
        self.footer_bolumu = self._build_footer_bolumu()
        self.footer_bolumu.pack(fill=tk.X, pady=(16, 0))

        # Fare tekerleği ile kaydırma
        self.page_canvas.bind_all("<MouseWheel>", self._on_global_mousewheel)
        self.page_canvas.bind_all("<Button-4>", self._on_global_mousewheel)
        self.page_canvas.bind_all("<Button-5>", self._on_global_mousewheel)
        # macOS trackpad (Tk 9) MouseWheel yerine TouchpadScroll gönderir (Tk 8.6'da yok)
        try:
            self.page_canvas.bind_all("<TouchpadScroll>", self._on_global_mousewheel)
        except tk.TclError:
            pass

        # Sağ altta sabit duran yapay zekâ asistanı düğmesi
        self.btn_asistan_fab = buton_olustur(
            self,
            text=t("asistan_ac"),
            command=self.asistani_ac_kapat,
            stil="birincil",
            padx=18,
            pady=10,
            font=FONT_KALIN,
        )
        self.btn_asistan_fab.place(relx=1.0, rely=1.0, x=-24, y=-20, anchor="se")

        self.chatbot_panel = None
        self.bind("<Configure>", self._on_musteri_configure)

    # ------------------------------------------------------------------
    # Bölüm A: Arama kartı, hızlı erişim çubuğu ve rezervasyon çalışma alanı
    # ------------------------------------------------------------------
    def _build_arama_karti(self, ebeveyn):
        """Kapak üzerindeki oda arama kartını kurar.

        Giriş/çıkış tarihi (açılır takvimli), gece sayısı, kişi sayısı ve 'Oda Bul' düğmesi
        bu kartta bulunur.
        """
        self.arama_karti = tk.Frame(
            ebeveyn,
            bg=RENK["beyaz"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=22,
            pady=16,
        )

        # Üst başlık satırı
        ust = tk.Frame(self.arama_karti, bg=RENK["beyaz"])
        ust.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            ust,
            text=t("arama_baslik"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(side=tk.LEFT)

        tk.Label(
            ust,
            text=t("arama_alt"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="e",
        ).pack(side=tk.RIGHT)

        # Tek yatay 4 sütunlu arama ızgarası
        izgara = tk.Frame(self.arama_karti, bg=RENK["beyaz"])
        izgara.pack(fill=tk.X)

        izgara.grid_columnconfigure(0, weight=2)
        izgara.grid_columnconfigure(1, weight=3)
        izgara.grid_columnconfigure(2, weight=2)
        izgara.grid_columnconfigure(3, weight=2)

        yarin = date.today() + timedelta(days=1)
        iki_gun_sonra = yarin + timedelta(days=2)

        # Sütun 0: Giriş Tarihi + Açılır Takvim Butonu
        tk.Label(
            izgara,
            text=t("giris_tarihi"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 4))

        giris_kutu = tk.Frame(izgara, bg=RENK["beyaz"])
        giris_kutu.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        giris_kutu.grid_columnconfigure(0, weight=1)

        self.giris_var = tk.StringVar(value=yarin.strftime(config.EKRAN_TARIH_FORMATI))
        self.giris_entry = girdi_olustur(giris_kutu, textvariable=self.giris_var, width=12)
        self.giris_entry.grid(row=0, column=0, sticky="ew", ipady=6)

        self.btn_giris_takvim = buton_olustur(
            giris_kutu,
            text="📅",
            command=lambda: self._takvim_ac("giris"),
            stil="ikincil",
            padx=7,
            pady=4,
            font=FONT_KUCUK,
        )
        self.btn_giris_takvim.grid(row=0, column=1, padx=(4, 0))

        # Sütun 1: Çıkış tarihi + açılır takvim düğmesi + gece sayısı etiketi
        tk.Label(
            izgara,
            text=t("cikis_tarihi"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).grid(row=0, column=1, sticky="w", padx=(0, 10), pady=(0, 4))

        cikis_kutu = tk.Frame(izgara, bg=RENK["beyaz"])
        cikis_kutu.grid(row=1, column=1, sticky="ew", padx=(0, 10))
        cikis_kutu.grid_columnconfigure(0, weight=1)

        self.cikis_var = tk.StringVar(value=iki_gun_sonra.strftime(config.EKRAN_TARIH_FORMATI))
        self.cikis_entry = girdi_olustur(cikis_kutu, textvariable=self.cikis_var, width=12)
        self.cikis_entry.grid(row=0, column=0, sticky="ew", ipady=6)

        self.btn_cikis_takvim = buton_olustur(
            cikis_kutu,
            text="📅",
            command=lambda: self._takvim_ac("cikis"),
            stil="ikincil",
            padx=7,
            pady=4,
            font=FONT_KUCUK,
        )
        self.btn_cikis_takvim.grid(row=0, column=1, padx=(4, 0))

        self.gece_lbl = tk.Label(
            cikis_kutu,
            text=t("gece_cogul", n=2),
            bg=RENK["marka_acik"],
            fg=RENK["marka"],
            font=FONT_KUCUK_KALIN,
            padx=10,
            pady=5,
        )
        self.gece_lbl.grid(row=0, column=2, sticky="e", padx=(8, 0))

        # Sütun 2: Kişi Sayısı
        tk.Label(
            izgara,
            text=t("kisi_sayisi"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).grid(row=0, column=2, sticky="w", padx=(0, 10), pady=(0, 4))

        self.kisi_var = tk.StringVar(value="2")
        self.kisi_spin = tk.Spinbox(
            izgara,
            from_=1,
            to=self._en_buyuk_kapasite(),
            textvariable=self.kisi_var,
            width=8,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=RENK["kenarlik_koyu"],
            highlightcolor=RENK["marka"],
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            buttonbackground=RENK["yuzey"],
            insertbackground=RENK["marka"],
            font=FONT_NORMAL,
        )
        self.kisi_spin.grid(row=1, column=2, sticky="ew", padx=(0, 10), ipady=6)

        # Sütun 3: Birincil "Oda Bul" Butonu
        self.btn_oda_bul = buton_olustur(
            izgara,
            text=t("oda_bul"),
            command=self.oda_bul_tiklandi,
            stil="birincil",
            pady=9,
            font=FONT_KALIN,
        )
        self.btn_oda_bul.grid(row=1, column=3, sticky="ew")

        # Bağlamalar
        for entry in (self.giris_entry, self.cikis_entry):
            entry.bind("<KeyRelease>", lambda _e: self._gun_sayisini_guncelle())
            entry.bind("<FocusOut>", lambda _e: self._gun_sayisini_guncelle())
            entry.bind("<Return>", lambda _e: self.oda_bul_tiklandi())
        self.kisi_spin.bind("<Return>", lambda _e: self.oda_bul_tiklandi())

        return self.arama_karti

    def _build_hizli_erisim_bari(self):
        """Rezervasyon Yap, Rezervasyonlarım ve Tüm Odalar kısayollarının olduğu çubuğu kurar."""
        dis_bar = tk.Frame(self.icerik, bg=RENK["beyaz"])
        dis_bar.pack(fill=tk.X)

        ic_bar = tk.Frame(dis_bar, bg=RENK["beyaz"], padx=48, pady=10)
        ic_bar.pack(fill=tk.X)
        ic_bar.grid_columnconfigure(0, weight=1)
        ic_bar.grid_columnconfigure(1, weight=0)
        ic_bar.grid_columnconfigure(2, weight=1)

        pill_kutu = tk.Frame(ic_bar, bg=RENK["beyaz"])
        pill_kutu.grid(row=0, column=1)

        self.sekme_btnleri = {}
        for key, etiket in (
            ("rez", t("sekme_rez")),
            ("sorgu", t("sekme_sorgu")),
            ("odalar", t("sekme_odalar")),
        ):
            btn = buton_olustur(
                pill_kutu,
                text=etiket,
                command=lambda k=key: self._hizli_sekme_tiklandi(k),
                stil="hayalet",
                bg=RENK["yuzey"],
                padx=16,
                pady=7,
                font=FONT_KUCUK_KALIN,
            )
            btn.pack(side=tk.LEFT, padx=4)
            self.sekme_btnleri[key] = btn

        sag_kutu = tk.Frame(ic_bar, bg=RENK["beyaz"])
        sag_kutu.grid(row=0, column=2, sticky="e")

        self.btn_panel_gizle = buton_olustur(
            sag_kutu,
            text=t("paneli_gizle"),
            command=self._calisma_alanini_kapat,
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=12,
            pady=6,
            font=FONT_KUCUK_KALIN,
        )
        # Başlangıçta çalışma alanı gizli olduğu için gizle butonu gösterilmez
        tk.Frame(dis_bar, bg=RENK["kenarlik"], height=1).pack(fill=tk.X)
        self._sekme_butonlarini_guncelle()

    def _build_calisma_alani(self):
        """Arama yapılınca açılan, sekmeli rezervasyon çalışma alanını kurar (başta gizli)."""
        bolum = tk.Frame(self.icerik, bg=RENK["acik_bg"])
        _arkaplan_deseni_ekle(bolum)

        self.merkez_kart = kart_cerceve(bolum, padx=24, pady=20)
        self.merkez_kart.pack(fill=tk.X, padx=48, pady=24)

        self.sekme_icerik = tk.Frame(self.merkez_kart, bg=RENK["beyaz"])
        self.sekme_icerik.pack(fill=tk.BOTH, expand=True)

        self.sekme_frameleri = {
            "rez": self._build_rez_sekmesi(self.sekme_icerik),
            "sorgu": self._build_sorgu_sekmesi(self.sekme_icerik),
            "odalar": self._build_odalar_sekmesi(self.sekme_icerik),
        }
        self._sekme_degistir("rez")
        return bolum

    def _build_rez_sekmesi(self, ebeveyn):
        """Rezervasyon Yap sekmesini kurar.

        Üstte arama özeti, ortada 3D kat planı, yanda seçili oda/ücret kartı ve misafir
        bilgileriyle onay kartı bulunur.
        """
        frame = tk.Frame(ebeveyn, bg=RENK["beyaz"])

        # Üst özet şeridi
        ozet_serit = kart_cerceve(
            frame,
            bg=RENK["yuzey"],
            padx=16,
            pady=12,
            kenar_renk=RENK["kenarlik"],
        )
        ozet_serit.pack(fill=tk.X, pady=(0, 14))

        self.rez_ozet_serit_lbl = tk.Label(
            ozet_serit,
            text=t("ozet_bos"),
            bg=RENK["yuzey"],
            fg=RENK["metin"],
            font=FONT_KALIN,
            anchor="w",
        )
        self.rez_ozet_serit_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        buton_olustur(
            ozet_serit,
            text=t("kapat"),
            command=self._calisma_alanini_kapat,
            stil="hayalet",
            bg=RENK["yuzey"],
            padx=12,
            pady=5,
        ).pack(side=tk.RIGHT, padx=(8, 0))

        buton_olustur(
            ozet_serit,
            text=t("oda_bul"),
            command=self.oda_bul_tiklandi,
            stil="ikincil",
            padx=14,
            pady=5,
        ).pack(side=tk.RIGHT)

        # 3D İnteraktif Kat Planı Konteyneri
        self.kat_plani_cekmece = tk.Frame(
            frame,
            bg=RENK["koyu_bg"],
            highlightbackground=RENK["marka"],
            highlightthickness=1,
        )
        cekmece_ust = tk.Frame(self.kat_plani_cekmece, bg=RENK["koyu_bg"], padx=14, pady=9)
        cekmece_ust.pack(fill=tk.X)

        self.cekmece_baslik_lbl = tk.Label(
            cekmece_ust,
            text=t("kat_plani_bilgi"),
            bg=RENK["koyu_bg"],
            fg=RENK["bronz_acik"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        )
        self.cekmece_baslik_lbl.pack(side=tk.LEFT)

        vp_kutu = tk.Frame(self.kat_plani_cekmece, height=460, bg=RENK["koyu_bg"])
        vp_kutu.pack(fill=tk.X, expand=False)
        vp_kutu.pack_propagate(False)

        self.viewport = HotelViewport3D(
            vp_kutu,
            self.app.otel,
            on_room_selected=self._oda_secildi,
            allow_exterior=False,
        )
        self.viewport.pack(fill=tk.BOTH, expand=True)
        self.viewport.durdur()

        # Kart 1: Seçili Oda ve Ücret Özeti
        self.ozet_kart = kart_cerceve(frame, padx=20, pady=16)
        self.ozet_kart.pack(fill=tk.X, pady=(14, 14))

        tk.Label(
            self.ozet_kart,
            text="1. Seçili Oda ve Ücret Özeti",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 10))

        ozet_govde = tk.Frame(self.ozet_kart, bg=RENK["beyaz"])
        ozet_govde.pack(fill=tk.X)

        self.ozet_galeri = OdaGaleri(ozet_govde, genislik=200, yukseklik=125, bg=RENK["beyaz"], kucult=2)

        self.secim_durum_lbl = tk.Label(
            ozet_govde,
            text=t("oda_sec_ipucu"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            justify=tk.LEFT,
            font=FONT_NORMAL,
            anchor="w",
        )
        self.secim_durum_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.btn_oda_degistir = buton_olustur(
            ozet_govde,
            text=t("oda_degistir"),
            command=self.oda_bul_tiklandi,
            stil="ikincil",
            padx=14,
            pady=6,
        )

        # Kart 2: Misafir Bilgileri & Onay
        misafir_kart = kart_cerceve(frame, padx=20, pady=16)
        misafir_kart.pack(fill=tk.X)

        tk.Label(
            misafir_kart,
            text=t("rez_bilgileri"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 10))

        misafir_izgara = tk.Frame(misafir_kart, bg=RENK["beyaz"])
        misafir_izgara.pack(fill=tk.X)
        for c in range(3):
            misafir_izgara.grid_columnconfigure(c, weight=1)

        for col, baslik in enumerate((t("ad"), t("soyad"), t("telefon"))):
            tk.Label(
                misafir_izgara,
                text=baslik,
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=FONT_ETIKET,
                anchor="w",
            ).grid(row=0, column=col, sticky="w", padx=6)

        self.ad_entry = girdi_olustur(misafir_izgara, readonly=True)
        self.ad_entry.grid(row=1, column=0, sticky="ew", padx=6, pady=(4, 0), ipady=5)

        self.soyad_entry = girdi_olustur(misafir_izgara, readonly=True)
        self.soyad_entry.grid(row=1, column=1, sticky="ew", padx=6, pady=(4, 0), ipady=5)

        self.tel_entry = girdi_olustur(misafir_izgara, readonly=True)
        self.tel_entry.grid(row=1, column=2, sticky="ew", padx=6, pady=(4, 0), ipady=5)

        self.hesap_bilgi_lbl = tk.Label(
            misafir_izgara,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
            justify=tk.LEFT,
        )
        self.hesap_bilgi_lbl.grid(row=2, column=0, columnspan=2, sticky="w", padx=6, pady=(12, 0))

        self.btn_hesaba_git = buton_olustur(
            misafir_izgara,
            text=t("hesap_giris_btn"),
            command=lambda: self.app.goster("musteri_giris"),
            stil="koyu",
            padx=14,
            pady=6,
        )
        self.btn_hesaba_git.grid(row=2, column=2, sticky="e", padx=6, pady=(12, 0))

        self.btn_tamamla = buton_olustur(
            misafir_kart,
            text=t("rez_tamamla"),
            command=self._rezervasyon_tamamla,
            stil="birincil",
            pady=11,
            font=FONT_KALIN,
        )
        self.btn_tamamla.pack(fill=tk.X, pady=(14, 0))

        return frame

    def _build_sorgu_sekmesi(self, ebeveyn):
        """Rezervasyonlarım sekmesini kurar.

        Giriş yapılmamışsa giriş/kayıt çağrısı, giriş yapılmışsa rezervasyon numarasıyla
        sorgulama kutusu, hesabın rezervasyon tablosu, detay kartı ve iptal düğmesi gösterilir.
        """
        frame = tk.Frame(ebeveyn, bg=RENK["beyaz"])

        # a) Giriş yapılmamışken gösterilen beyaz kart
        self.rezlerim_girissiz = kart_cerceve(frame, bg=RENK["yuzey"], padx=24, pady=28)
        tk.Label(
            self.rezlerim_girissiz,
            text=t("sorgu_giris_uyari"),
            bg=RENK["yuzey"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
        ).pack()
        tk.Label(
            self.rezlerim_girissiz,
            text=t("hesap_giris_uyari"),
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
        ).pack(pady=(6, 14))
        buton_olustur(
            self.rezlerim_girissiz,
            text=t("hesap_giris_btn"),
            command=lambda: self.app.goster("musteri_giris"),
            stil="birincil",
            padx=20,
            pady=8,
            font=FONT_KALIN,
        ).pack()

        # b) Giriş yapılmışken: rezervasyon tablosu + detay kartı + iptal
        self.rezlerim_girisli = tk.Frame(frame, bg=RENK["beyaz"])

        self.rezlerim_baslik_lbl = tk.Label(
            self.rezlerim_girisli,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        )
        self.rezlerim_baslik_lbl.pack(fill=tk.X, pady=(0, 10))

        # Rezervasyon numarasıyla sorgulama (yönerge: "rezervasyon numarası üzerinden
        # sorgulayabilmeli"). Bulunan kayıt tabloda seçilir ve detayı aşağıda gösterilir.
        sorgu_satir = tk.Frame(self.rezlerim_girisli, bg=RENK["beyaz"])
        sorgu_satir.pack(fill=tk.X, pady=(0, 10))
        tk.Label(
            sorgu_satir,
            text=t("sorgu_no_etiket"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))
        self.sorgu_entry = girdi_olustur(sorgu_satir, width=16)
        self.sorgu_entry.pack(side=tk.LEFT, ipady=5)
        self.sorgu_entry.bind("<Return>", lambda _e: self._rez_no_ile_sorgula())
        buton_olustur(
            sorgu_satir,
            text=t("sorgu_no_btn"),
            command=self._rez_no_ile_sorgula,
            stil="birincil",
            padx=16,
            pady=5,
            font=FONT_KALIN,
        ).pack(side=tk.LEFT, padx=(8, 0))

        self.rez_tablo = Tablo(
            self.rezlerim_girisli,
            sutunlar=[
                ("no", t("sorgu_sutun_no")),
                ("oda", t("sorgu_sutun_oda")),
                ("giris", t("sorgu_sutun_giris")),
                ("cikis", t("sorgu_sutun_cikis")),
                ("kisi", t("kisi_sayisi").title()),
                ("toplam", t("sorgu_sutun_toplam")),
                ("durum", t("sorgu_sutun_durum")),
            ],
            genislikler=[90, 150, 100, 100, 60, 110, 80],
            yukseklik=6,
        )
        self.rez_tablo.pack(fill=tk.X)
        self.rez_tablo.secim_bagla(self._rez_secildi)

        detay_kart = kart_cerceve(self.rezlerim_girisli, bg=RENK["yuzey"], padx=18, pady=14)
        detay_kart.pack(fill=tk.X, pady=(12, 12))

        self.sorgu_detay_lbl = tk.Label(
            detay_kart,
            text=t("oda_sec_ipucu"),
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            justify=tk.LEFT,
            font=FONT_NORMAL,
            anchor="w",
        )
        self.sorgu_detay_lbl.pack(fill=tk.X)

        self.btn_iptal = buton_olustur(
            self.rezlerim_girisli,
            text=t("sorgu_iptal"),
            command=self._rez_iptal_et,
            stil="tehlike",
            pady=10,
            font=FONT_KALIN,
            state=tk.DISABLED,
        )
        self.btn_iptal.pack(fill=tk.X)

        return frame

    def _build_odalar_sekmesi(self, ebeveyn):
        """Tüm Odalar sekmesini kurar: tip filtresi, oda tablosu ve oda görselleri."""
        frame = tk.Frame(ebeveyn, bg=RENK["beyaz"])

        ust = tk.Frame(frame, bg=RENK["beyaz"])
        ust.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            ust,
            text=t("odalar_filtre"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 10))

        self._tip_etiket_to_kod = {t("tumu"): None}
        self._tip_kod_to_etiket = {}
        tip_etiketleri = [t("tumu")]
        for kod in config.ODA_TIPLERI:
            et = oda_tipi_metni(kod)
            self._tip_etiket_to_kod[et] = kod
            self._tip_kod_to_etiket[kod] = et
            tip_etiketleri.append(et)

        self.tip_var = tk.StringVar(value=t("tumu"))
        self.tip_combo = ttk.Combobox(
            ust,
            textvariable=self.tip_var,
            values=tip_etiketleri,
            state="readonly",
            width=22,
        )
        self.tip_combo.pack(side=tk.LEFT)
        self.tip_combo.bind("<<ComboboxSelected>>", lambda _e: self._oda_tablosunu_doldur())

        govde = tk.Frame(frame, bg=RENK["beyaz"])
        govde.pack(fill=tk.BOTH, expand=True)

        detay_kart = kart_cerceve(govde, bg=RENK["beyaz"], padx=16, pady=14)
        detay_kart.pack(side=tk.RIGHT, fill=tk.Y, padx=(18, 0))

        tk.Label(
            detay_kart,
            text=t("sekme_odalar"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 8))

        self.oda_galeri = OdaGaleri(detay_kart, bg=RENK["beyaz"])
        self.oda_galeri.pack()

        self.oda_bilgi_lbl = tk.Label(
            detay_kart,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KALIN,
            justify=tk.LEFT,
            anchor="w",
        )
        self.oda_bilgi_lbl.pack(fill=tk.X, pady=(12, 0))

        self.oda_tablo = Tablo(
            govde,
            sutunlar=[
                ("no", t("odalar_sutun_no")),
                ("tip", t("odalar_sutun_tip")),
                ("kapasite", t("odalar_sutun_kapasite")),
                ("fiyat", t("odalar_sutun_fiyat")),
            ],
            genislikler=[70, 130, 90, 110],
            yukseklik=12,
        )
        self.oda_tablo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.oda_tablo.secim_bagla(self._tablodan_oda_secildi)

        return frame

    # ------------------------------------------------------------------
    # Bölüm B: Otel Temaları & Ayrıcalıklar (2x5 Grid + Detay Kartı)
    # ------------------------------------------------------------------
    def _build_temalar_bolumu(self):
        """Otel Temaları & Ayrıcalıklar bölümünü (2x5 ikon ve detay kartı) kurar."""
        bolum = tk.Frame(self.icerik, bg=RENK["acik_bg"])
        _arkaplan_deseni_ekle(bolum)

        self.tema_canvas = _DesenTuvali(bolum, height=368)
        self.tema_canvas.pack(fill=tk.X)

        self._tema_baslik_id = self.tema_canvas.create_text(
            600,
            40,
            text=t("temalar_baslik"),
            fill=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            tags="tema_baslik",
        )
        self._tema_alt_baslik_id = self.tema_canvas.create_text(
            600,
            70,
            text=t("temalar_alt"),
            fill=RENK["ikincil"],
            font=FONT_NORMAL,
            tags="tema_baslik",
        )

        tema_en = TEMALAR_CEVIRI.get("en", {})
        for slug, baslik, aciklama, hedef in OTEL_TEMALARI:
            if aktif_dil() == "en" and slug in tema_en:
                baslik, aciklama = tema_en[slug]
            grp_tag = f"tema_grp_{slug}"

            daire_id = self.tema_canvas.create_oval(
                5,
                5,
                63,
                63,
                fill=RENK["beyaz"],
                outline=RENK["kenarlik"],
                width=1.5,
                tags=(grp_tag,),
            )

            onceki_idler = set(self.tema_canvas.find_all())
            self._tema_ikonu_ciz(self.tema_canvas, slug)
            for iid in self.tema_canvas.find_all():
                if iid not in onceki_idler:
                    self.tema_canvas.addtag_withtag(grp_tag, iid)

            etiket_id = self.tema_canvas.create_text(
                34,
                88,
                text=baslik,
                fill=RENK["metin"],
                font=FONT_KUCUK_KALIN,
                justify=tk.CENTER,
                tags=(grp_tag,),
            )

            self._tema_kartlari[slug] = {
                "canvas": self.tema_canvas,
                "daire_id": daire_id,
                "etiket_id": etiket_id,
                "grp_tag": grp_tag,
                "pos": [0.0, 0.0],
                "baslik": baslik,
                "aciklama": aciklama,
                "hedef": hedef,
            }

            self.tema_canvas.tag_bind(grp_tag, "<Button-1>", lambda _e, s=slug: self._tema_secildi(s))
            self.tema_canvas.tag_bind(grp_tag, "<Enter>", lambda _e, s=slug: self._tema_hover(s, True))
            self.tema_canvas.tag_bind(grp_tag, "<Leave>", lambda _e, s=slug: self._tema_hover(s, False))

        self.tema_canvas.bind("<Configure>", self._tema_yerlesim_guncelle, add="+")

        # Satır içi Tema Detay Kartı (başlangıçta gizli)
        self.tema_detay_kart = kart_cerceve(bolum, padx=0, pady=0)
        detay_ic = tk.Frame(self.tema_detay_kart, bg=RENK["beyaz"])
        detay_ic.pack(fill=tk.X)

        tk.Frame(detay_ic, bg=RENK["marka"], width=4).pack(side=tk.LEFT, fill=tk.Y)

        metin_kutu = tk.Frame(detay_ic, bg=RENK["beyaz"], padx=20, pady=16)
        metin_kutu.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.tema_detay_baslik = tk.Label(
            metin_kutu,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        )
        self.tema_detay_baslik.pack(fill=tk.X)

        self.tema_detay_aciklama = tk.Label(
            metin_kutu,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_NORMAL,
            anchor="w",
            justify=tk.LEFT,
            wraplength=640,
        )
        self.tema_detay_aciklama.pack(fill=tk.X, pady=(4, 0))
        self._sarilan_etiketler.append((self.tema_detay_aciklama, 420))

        eylem_kutu = tk.Frame(detay_ic, bg=RENK["beyaz"], padx=16, pady=16)
        eylem_kutu.pack(side=tk.RIGHT)

        self.tema_detay_cta = buton_olustur(
            eylem_kutu,
            text="Bu Deneyim İçin Oda Ara",
            command=self.arama_odakla,
            stil="birincil",
            padx=16,
            pady=8,
        )
        self.tema_detay_cta.pack(side=tk.LEFT, padx=(0, 8))

        buton_olustur(
            eylem_kutu,
            text="✕",
            command=self._tema_detay_gizle,
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=8,
            pady=6,
        ).pack(side=tk.LEFT)

        return bolum

    def _tema_yerlesim_guncelle(self, event):
        """Pencere genişliğine göre tema ikonlarını ve başlıkları yeniden konumlar."""
        w = max(600, event.width)
        self.tema_canvas.coords(self._tema_baslik_id, w * 0.5, 40)
        self.tema_canvas.coords(self._tema_alt_baslik_id, w * 0.5, 70)

        alan_w = min(1160, max(560, w - 96))
        bas_x = (w - alan_w) * 0.5
        sutun_w = alan_w / 5.0

        for idx, (slug, *_rest) in enumerate(OTEL_TEMALARI):
            bilgi = self._tema_kartlari.get(slug)
            if not bilgi:
                continue
            satir = idx // 5
            sutun = idx % 5
            hedef_x = bas_x + (sutun + 0.5) * sutun_w - 34.0
            hedef_y = 108.0 if satir == 0 else 234.0
            dx = hedef_x - bilgi["pos"][0]
            dy = hedef_y - bilgi["pos"][1]
            if abs(dx) > 0.01 or abs(dy) > 0.01:
                self.tema_canvas.move(bilgi["grp_tag"], dx, dy)
                bilgi["pos"] = [hedef_x, hedef_y]

    def _tema_ikonu_ciz(self, canvas, slug):
        # Kenar yumuşatmalı hazır ikonlar (gece modunda koyu zemine uygun renkli sürüm).
        # Dosya yoksa aşağıdaki canvas çizimine düşülür.
        ikon_klasoru = os.path.join(config.PROJE_KLASORU, "assets", "icons")
        if gece_modu_mu():
            ikon_klasoru = os.path.join(ikon_klasoru, "gece")
        ikon_yolu = os.path.join(ikon_klasoru, f"{slug}.png")
        if os.path.exists(ikon_yolu):
            try:
                img = tk.PhotoImage(file=ikon_yolu)
                self._tema_ikon_gorselleri[slug] = img
                canvas.create_image(34, 34, image=img)
                return
            except tk.TclError:
                pass

        z = RENK["marka"]
        b = RENK["marka_yumusak"] if gece_modu_mu() else RENK["bronz"]

        if slug == "plaj":
            canvas.create_arc(22, 18, 36, 32, start=0, extent=180, style=tk.ARC, outline=b, width=1.8)
            canvas.create_line(29, 15, 29, 17, fill=b, width=1.6)
            canvas.create_line(20, 21, 22, 22, fill=b, width=1.6)
            canvas.create_line(38, 21, 36, 22, fill=b, width=1.6)
            canvas.create_line(18, 34, 24, 31, 30, 34, 36, 31, 42, 34, 48, 31, smooth=True, fill=z, width=1.8)
            canvas.create_line(20, 41, 26, 38, 32, 41, 38, 38, 44, 41, 49, 39, smooth=True, fill=z, width=1.8)
        elif slug == "havuz":
            canvas.create_oval(20, 26, 34, 38, outline=z, width=1.8)
            canvas.create_oval(34, 26, 48, 38, outline=z, width=1.8)
            canvas.create_line(22, 44, 28, 42, 34, 44, 40, 42, 46, 44, smooth=True, fill=b, width=1.8)
        elif slug == "spa":
            canvas.create_oval(29, 19, 39, 41, outline=z, width=1.8)
            canvas.create_oval(21, 25, 34, 42, outline=z, width=1.7)
            canvas.create_oval(34, 25, 47, 42, outline=z, width=1.7)
            canvas.create_line(22, 45, 46, 45, fill=b, width=1.8)
        elif slug == "balayi":
            canvas.create_oval(21, 29, 36, 44, outline=b, width=1.8)
            canvas.create_oval(32, 29, 47, 44, outline=b, width=1.8)
            canvas.create_polygon(34, 17, 37, 21, 34, 25, 31, 21, fill="", outline=z, width=1.7)
        elif slug == "aile":
            canvas.create_line(19, 31, 34, 19, 49, 31, fill=z, width=1.9)
            canvas.create_line(23, 30, 23, 46, 45, 46, 45, 30, fill=z, width=1.8)
            canvas.create_oval(27, 32, 33, 38, outline=b, width=1.6)
            canvas.create_oval(35, 34, 40, 39, outline=b, width=1.6)
        elif slug == "gurme":
            canvas.create_arc(20, 24, 48, 50, start=0, extent=180, style=tk.ARC, outline=z, width=1.9)
            canvas.create_line(18, 38, 50, 38, fill=z, width=1.9)
            canvas.create_oval(32, 20, 36, 24, outline=b, width=1.7)
            canvas.create_line(22, 43, 46, 43, fill=b, width=1.8)
        elif slug == "teras":
            canvas.create_arc(25, 20, 43, 38, start=0, extent=180, style=tk.ARC, outline=b, width=1.8)
            canvas.create_line(18, 32, 50, 32, fill=z, width=1.8)
            canvas.create_line(20, 38, 48, 38, fill=z, width=1.6)
            canvas.create_line(22, 32, 22, 44, fill=z, width=1.6)
            canvas.create_line(34, 32, 34, 44, fill=z, width=1.6)
            canvas.create_line(46, 32, 46, 44, fill=z, width=1.6)
        elif slug == "doga":
            canvas.create_arc(21, 19, 46, 45, start=300, extent=150, style=tk.ARC, outline=z, width=1.8)
            canvas.create_arc(22, 19, 47, 45, start=120, extent=150, style=tk.ARC, outline=z, width=1.8)
            canvas.create_line(23, 45, 43, 23, fill=b, width=1.7)
        elif slug == "erken":
            canvas.create_rectangle(21, 22, 47, 45, outline=z, width=1.8)
            canvas.create_line(21, 28, 47, 28, fill=z, width=1.6)
            canvas.create_line(28, 19, 28, 24, fill=z, width=1.8)
            canvas.create_line(40, 19, 40, 24, fill=z, width=1.8)
            canvas.create_line(34, 32, 34, 41, fill=b, width=1.7)
            canvas.create_line(29, 36, 39, 36, fill=b, width=1.7)
        elif slug == "concierge":
            canvas.create_arc(21, 24, 47, 48, start=0, extent=180, style=tk.ARC, outline=z, width=1.9)
            canvas.create_line(19, 38, 49, 38, fill=z, width=1.9)
            canvas.create_line(23, 43, 45, 43, fill=b, width=1.8)
            canvas.create_line(34, 20, 34, 24, fill=b, width=1.9)
            canvas.create_line(30, 20, 38, 20, fill=b, width=1.8)

    def _tema_gorunumunu_guncelle(self, slug, aktif_mi):
        """Tema ikonunu seçili/fare üstünde ya da normal görünüme getirir."""
        bilgi = self._tema_kartlari.get(slug)
        if not bilgi:
            return
        tuval = bilgi["canvas"]
        if aktif_mi:
            tuval.itemconfigure(
                bilgi["daire_id"], fill=RENK["marka_acik"], outline=RENK["marka"]
            )
            tuval.itemconfigure(bilgi["etiket_id"], fill=RENK["marka"])
        else:
            tuval.itemconfigure(
                bilgi["daire_id"], fill=RENK["beyaz"], outline=RENK["kenarlik"]
            )
            tuval.itemconfigure(bilgi["etiket_id"], fill=RENK["metin"])

    def _tema_hover(self, slug, giris):
        try:
            self.tema_canvas.configure(cursor="hand2" if giris else "")
        except tk.TclError:
            pass
        if not giris and self._secili_tema_slug == slug:
            return
        self._tema_gorunumunu_guncelle(slug, giris or self._secili_tema_slug == slug)

    def _tema_secildi(self, slug):
        """Tıklanan temanın açıklamasını ve ilgili düğmeyi detay kartında gösterir."""
        if self._secili_tema_slug == slug and self.tema_detay_kart.winfo_manager():
            self._tema_detay_gizle()
            return

        onceki = self._secili_tema_slug
        self._secili_tema_slug = slug
        if onceki and onceki != slug:
            self._tema_gorunumunu_guncelle(onceki, False)
        self._tema_gorunumunu_guncelle(slug, True)

        bilgi = self._tema_kartlari[slug]
        baslik_duz = bilgi["baslik"].replace("\n", " ")
        hedef = bilgi["hedef"]

        self.tema_detay_baslik.config(text=baslik_duz)
        self.tema_detay_aciklama.config(text=bilgi["aciklama"])

        if hedef in config.ODA_TIPLERI:
            cta_metin = t("tema_cta_suit") if hedef == "Suit" else t("tema_cta_aile")
            cta_komut = lambda tip=hedef: self.kaydir_odalar(oda_tipi=tip)
        elif hedef == "kampanyalar":
            cta_metin = t("tema_cta_kampanya")
            cta_komut = self._kampanyalara_git
        else:
            cta_metin = t("tema_cta_ara")
            cta_komut = self.arama_odakla

        self.tema_detay_cta.config(text=cta_metin, command=cta_komut)

        if not self.tema_detay_kart.winfo_manager():
            self.tema_detay_kart.pack(fill=tk.X, padx=48, pady=(0, 22))
        self.after_idle(self._on_icerik_configure)

    def _kampanyalara_git(self):
        if "kampanyalar" in getattr(self.app, "sayfalar", {}):
            self.app.goster("kampanyalar")
        else:
            self.arama_odakla()

    def _tema_detay_gizle(self):
        onceki = self._secili_tema_slug
        self._secili_tema_slug = None
        if onceki:
            self._tema_gorunumunu_guncelle(onceki, False)
        if self.tema_detay_kart.winfo_manager():
            self.tema_detay_kart.pack_forget()
        self.after_idle(self._on_icerik_configure)

    # ------------------------------------------------------------------
    # Bölüm B2: Misafir Deneyimleri & Yorumları (Sola Kayan Blog Karuseli)
    # ------------------------------------------------------------------
    def _build_yorumlar_bolumu(self):
        """Misafir yorumları bölümünü kurar: kayan yorum kartları, sayfa noktaları ve yorum formu.
        """
        bolum = tk.Frame(self.icerik, bg=RENK["acik_bg"])
        _arkaplan_deseni_ekle(bolum)

        self.yorum_ic = tk.Frame(bolum, bg=RENK["acik_bg"])
        self.yorum_ic.pack(anchor="center", padx=48, pady=(12, 10))
        _arkaplan_deseni_ekle(self.yorum_ic)

        ust_canvas = _DesenTuvali(self.yorum_ic, height=62)
        ust_canvas.pack(fill=tk.X, pady=(0, 14))

        ust_canvas.create_text(
            0,
            16,
            text=t("yorumlar_baslik"),
            fill=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        )
        ust_canvas.create_text(
            0,
            44,
            text=t("yorumlar_alt"),
            fill=RENK["ikincil"],
            font=FONT_NORMAL,
            anchor="w",
        )

        ok_kutu = tk.Frame(ust_canvas, bg=RENK["acik_bg"])
        self.btn_yorum_yaz = buton_olustur(
            ok_kutu,
            text=t("yorum_yaz_btn"),
            command=self._yorum_formu_ac_kapat,
            stil="birincil",
            padx=12,
            pady=5,
            font=FONT_KUCUK_KALIN,
        )

        self._yorum_sol_ok_btn = buton_olustur(
            ok_kutu,
            text="‹",
            command=lambda: self._yorum_kaydir(-1),
            stil="ikincil",
            padx=12,
            pady=5,
            font=FONT_BASLIK,
        )
        self._yorum_sol_ok_btn.pack(side=tk.LEFT, padx=(0, 6))

        buton_olustur(
            ok_kutu,
            text="›",
            command=lambda: self._yorum_kaydir(1),
            stil="ikincil",
            padx=12,
            pady=5,
            font=FONT_BASLIK,
        ).pack(side=tk.LEFT)

        ok_win = ust_canvas.create_window(1166, 31, window=ok_kutu, anchor="e")
        ust_canvas.bind(
            "<Configure>",
            lambda e: ust_canvas.coords(ok_win, max(120, e.width), 31),
            add="+",
        )

        self.yorum_viewport = tk.Canvas(
            self.yorum_ic,
            width=1166,
            height=348,
            bg=RENK["acik_bg"],
            highlightthickness=0,
        )
        self.yorum_viewport.pack(anchor="center")

        self.yorum_strip = tk.Frame(self.yorum_viewport, bg=RENK["acik_bg"])
        _arkaplan_deseni_ekle(self.yorum_strip)
        self._yorum_strip_win = self.yorum_viewport.create_window(
            (0, 0), window=self.yorum_strip, anchor="nw"
        )

        # Sayfa noktaları (dinamik sayıda oluşturulur)
        self.yorum_nokta_canvas = _DesenTuvali(self.yorum_ic, height=22)
        self.yorum_nokta_canvas.pack(fill=tk.X, pady=(8, 0))
        self.yorum_nokta_canvas.bind(
            "<Configure>",
            lambda _e: self._yorum_noktalari_guncelle(),
            add="+",
        )

        # Yalnızca otel ziyaretini tamamlamış hesaplar için açılan yorum yazma formu
        self.yorum_form_kart = kart_cerceve(self.yorum_ic, padx=22, pady=18)

        tk.Label(
            self.yorum_form_kart,
            text=t("yorum_form_baslik"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X)
        tk.Label(
            self.yorum_form_kart,
            text=t("yorum_form_alt"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 12))

        ust_bilgi = tk.Frame(self.yorum_form_kart, bg=RENK["beyaz"])
        ust_bilgi.pack(fill=tk.X, pady=(0, 10))
        ust_bilgi.grid_columnconfigure(0, weight=2)
        ust_bilgi.grid_columnconfigure(1, weight=3)
        ust_bilgi.grid_columnconfigure(2, weight=2)

        tk.Label(
            ust_bilgi,
            text=t("yorum_ad_soyad"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=(0, 10))
        self.yorum_ad_entry = girdi_olustur(ust_bilgi, readonly=True)
        self.yorum_ad_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10), ipady=5)

        tk.Label(
            ust_bilgi,
            text=t("yorum_oda_tur"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).grid(row=0, column=1, sticky="w", padx=(0, 10))
        self.yorum_konaklama_var = tk.StringVar()
        self.yorum_konaklama_combo = ttk.Combobox(
            ust_bilgi,
            textvariable=self.yorum_konaklama_var,
            state="readonly",
            font=FONT_NORMAL,
        )
        self.yorum_konaklama_combo.grid(row=1, column=1, sticky="ew", padx=(0, 10), ipady=3)

        tk.Label(
            ust_bilgi,
            text=t("yorum_puan"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).grid(row=0, column=2, sticky="w")
        yildiz_kutu = tk.Frame(ust_bilgi, bg=RENK["beyaz"])
        yildiz_kutu.grid(row=1, column=2, sticky="w")

        self._yildiz_btnleri = []
        for idx in range(1, 6):
            yb = Buton(
                yildiz_kutu,
                text="★",
                command=lambda p=idx: self._yorum_puan_sec(p),
                bg=RENK["beyaz"],
                fg=RENK["bronz"],
                activebackground=RENK["yuzey"],
                activeforeground=RENK["bronz"],
                relief=tk.FLAT,
                bd=0,
                padx=3,
                pady=2,
                font=("Segoe UI", 14, "bold"),
                cursor="hand2",
            )
            yb.pack(side=tk.LEFT)
            self._yildiz_btnleri.append(yb)
        self.yorum_puan_lbl = tk.Label(
            yildiz_kutu,
            text="5 / 5",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
            padx=6,
        )
        self.yorum_puan_lbl.pack(side=tk.LEFT)
        self._yorum_puan_sec(5)

        tk.Label(
            self.yorum_form_kart,
            text=t("yorum_metin"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X, pady=(4, 4))

        self.yorum_metin_text = tk.Text(
            self.yorum_form_kart,
            height=3,
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            insertbackground=RENK["marka"],
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=RENK["kenarlik_koyu"],
            highlightcolor=RENK["marka"],
            font=FONT_NORMAL,
            wrap=tk.WORD,
            padx=8,
            pady=6,
        )
        self.yorum_metin_text.pack(fill=tk.X)

        form_alt = tk.Frame(self.yorum_form_kart, bg=RENK["beyaz"])
        form_alt.pack(fill=tk.X, pady=(10, 0))
        buton_olustur(
            form_alt,
            text=t("yorum_yayinla"),
            command=self._yorum_yayinla,
            stil="birincil",
            padx=16,
            pady=6,
        ).pack(side=tk.RIGHT)
        buton_olustur(
            form_alt,
            text=t("yorum_vazgec"),
            command=lambda: self._yorum_formu_ac_kapat(zorla=False),
            stil="ikincil",
            padx=14,
            pady=6,
        ).pack(side=tk.RIGHT, padx=(0, 8))

        self._yorumlari_yeniden_ciz()
        return bolum

    def _yorumlari_yeniden_ciz(self):
        """Yorum kartlarını güncel yorumlarla yeniden oluşturur."""
        for cocuk in self.yorum_strip.winfo_children():
            if isinstance(cocuk, _DesenTuvali):
                continue
            cocuk.destroy()
        self._yorum_gorseller.clear()
        self._yorum_kart_listesi.clear()

        yorumlar = getattr(self.app.otel, "yorumlar", [])
        if not yorumlar:
            tk.Label(
                self.yorum_strip,
                text=t("yorum_bos_liste"),
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=FONT_NORMAL,
                padx=24,
                pady=20,
            ).pack(side=tk.LEFT)

        for y in yorumlar:
            baslik = y.get("yorum", "")
            oda_tipi = y.get("oda_tipi", "Çift Kişilik")
            tag1 = oda_tipi_metni(oda_tipi)
            ham_etiket = y.get("etiket", "Doğrulanmış Misafir")
            tag2 = t("yorum_dogrulanmis") if ham_etiket in ("Doğrulanmış Misafir", "Misafir Yorumu", "Misafir Deneyimi") else ham_etiket
            yazar = y.get("yazar", "Misafir")
            bas_harfler = y.get("bas_harfler") or (yazar[:2].upper())
            tarih = tarih_uzun_formatla(y.get("tarih", ""))
            try:
                puan = f"{float(y.get('puan', 5)):.1f}"
            except (ValueError, TypeError):
                puan = "5.0"
            adaylar = y.get("gorsel") or ["assets/gallery/big_01.png"]

            kart = tk.Frame(
                self.yorum_strip,
                width=self._yorum_kart_w,
                height=342,
                bg=RENK["beyaz"],
                highlightthickness=1,
                highlightbackground=RENK["kenarlik"],
            )
            kart.pack(side=tk.LEFT, padx=(0, self._yorum_gap))
            kart.pack_propagate(False)

            foto_canvas = tk.Canvas(
                kart,
                height=154,
                bg=RENK["panel_bg"],
                highlightthickness=0,
            )
            foto_canvas.pack(fill=tk.X)

            gorsel = self._yorum_gorsel_yukle(adaylar)
            if gorsel is not None:
                self._yorum_gorseller.append(gorsel)
                foto_id = foto_canvas.create_image(
                    self._yorum_kart_w * 0.5, 77, image=gorsel, anchor=tk.CENTER
                )
                foto_canvas.bind(
                    "<Configure>",
                    lambda e, c=foto_canvas, fid=foto_id: c.coords(fid, e.width * 0.5, e.height * 0.5),
                )
            else:
                ph_t1 = foto_canvas.create_text(
                    self._yorum_kart_w * 0.5,
                    66,
                    text="✦  GRAND HORIZON  ✦",
                    fill=RENK["bronz_acik"],
                    font=FONT_ETIKET,
                )
                ph_t2 = foto_canvas.create_text(
                    self._yorum_kart_w * 0.5,
                    90,
                    text=tag1,
                    fill="#FFFFFF",
                    font=FONT_ALT_BASLIK,
                )
                foto_canvas.bind(
                    "<Configure>",
                    lambda e, c=foto_canvas, a=ph_t1, b=ph_t2: (
                        c.coords(a, e.width * 0.5, e.height * 0.5 - 12),
                        c.coords(b, e.width * 0.5, e.height * 0.5 + 12),
                    ),
                )

            govde = tk.Frame(kart, bg=RENK["beyaz"], padx=16, pady=12)
            govde.pack(fill=tk.BOTH, expand=True)

            etiket_satir = tk.Frame(govde, bg=RENK["beyaz"])
            etiket_satir.pack(fill=tk.X)

            tk.Label(
                etiket_satir,
                text=tag1,
                bg=RENK["bronz_bg"],
                fg=RENK["bronz_hover"],
                font=FONT_ETIKET,
                padx=8,
                pady=3,
            ).pack(side=tk.LEFT, padx=(0, 6))

            tk.Label(
                etiket_satir,
                text=tag2,
                bg=RENK["marka_acik"],
                fg=RENK["marka"],
                font=FONT_ETIKET,
                padx=8,
                pady=3,
            ).pack(side=tk.LEFT)

            baslik_lbl = tk.Label(
                govde,
                text=baslik,
                bg=RENK["beyaz"],
                fg=RENK["metin"],
                font=FONT_ALT_BASLIK,
                justify=tk.LEFT,
                anchor="nw",
                wraplength=max(210, self._yorum_kart_w - 32),
            )
            baslik_lbl.pack(fill=tk.X, pady=(10, 0))

            alt = tk.Frame(kart, bg=RENK["beyaz"], padx=16)
            alt.pack(side=tk.BOTTOM, fill=tk.X)

            tk.Frame(alt, bg=RENK["kenarlik"], height=1).pack(fill=tk.X)

            yazar_satir = tk.Frame(alt, bg=RENK["beyaz"], pady=10)
            yazar_satir.pack(fill=tk.X)

            avatar = tk.Canvas(
                yazar_satir,
                width=30,
                height=30,
                bg=RENK["beyaz"],
                highlightthickness=0,
            )
            avatar.pack(side=tk.LEFT, padx=(0, 10))
            avatar.create_oval(1, 1, 29, 29, fill=RENK["marka_acik"], outline="")
            avatar.create_text(
                15,
                15,
                text=bas_harfler,
                fill=RENK["marka"],
                font=("Segoe UI", 9, "bold"),
            )

            yazar_bilgi = tk.Frame(yazar_satir, bg=RENK["beyaz"])
            yazar_bilgi.pack(side=tk.LEFT, fill=tk.X, expand=True)

            tk.Label(
                yazar_bilgi,
                text=yazar,
                bg=RENK["beyaz"],
                fg=RENK["metin"],
                font=FONT_KUCUK_KALIN,
                anchor="w",
            ).pack(fill=tk.X)

            tk.Label(
                yazar_bilgi,
                text=tarih,
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=("Segoe UI", 8),
                anchor="w",
            ).pack(fill=tk.X)

            tk.Label(
                yazar_satir,
                text=f"★ {puan}",
                bg=RENK["beyaz"],
                fg=RENK["bronz"],
                font=FONT_KUCUK_KALIN,
                anchor="e",
            ).pack(side=tk.RIGHT)

            self._yorum_kart_listesi.append({"kart": kart, "baslik": baslik_lbl})
            self._yorum_kart_hover_bagla(kart)

        self._yorum_sayfa_sayisi = max(1, len(yorumlar) - 2)
        if self._yorum_index >= self._yorum_sayfa_sayisi:
            self._yorum_index = 0

        for did in self._yorum_nokta_idleri:
            self.yorum_nokta_canvas.delete(did)
        self._yorum_nokta_idleri.clear()

        for i in range(self._yorum_sayfa_sayisi):
            did = self.yorum_nokta_canvas.create_oval(
                0, 7, 8, 15, fill=RENK["kenarlik_koyu"], outline=""
            )
            self.yorum_nokta_canvas.tag_bind(
                did, "<Button-1>", lambda _e, idx=i: self._yorum_git(idx)
            )
            self._yorum_nokta_idleri.append(did)

        self._yorum_noktalari_guncelle()
        self._yorum_offset_x = float(self._yorum_index * (self._yorum_kart_w + self._yorum_gap))
        try:
            self.yorum_viewport.coords(self._yorum_strip_win, -self._yorum_offset_x, 0)
        except tk.TclError:
            pass
        self.after_idle(self._on_icerik_configure)

    def _yorum_yazma_durumunu_guncelle(self):
        """Giriş yapmış kullanıcının tamamlanmış konaklaması varsa yorum yazma seçeneğini açar."""
        kullanici = self.app.hesap.aktif_kullanici
        uygunlar = self.app.otel.tamamlanmis_konaklamalar(kullanici)
        self._uygun_yorum_rezleri = uygunlar
        self._yorum_rez_haritasi = {}

        if not uygunlar or kullanici is None:
            if self.btn_yorum_yaz.winfo_manager():
                self.btn_yorum_yaz.pack_forget()
            self._yorum_formu_ac_kapat(zorla=False)
            return

        if not self.btn_yorum_yaz.winfo_manager():
            self.btn_yorum_yaz.pack(side=tk.LEFT, padx=(0, 10), before=self._yorum_sol_ok_btn)

        self.yorum_ad_entry.config(state=tk.NORMAL)
        self.yorum_ad_entry.delete(0, tk.END)
        self.yorum_ad_entry.insert(0, kullanici.tam_ad)
        self.yorum_ad_entry.config(state="readonly")

        secenekler = []
        for r in uygunlar:
            try:
                tip = self.app.otel.oda_bul(r.oda_no).tip
            except OtelHatasi:
                tip = "Çift Kişilik"
            etiket = (
                f"{oda_tipi_metni(tip)}  "
                f"({r.no} • {r.giris.strftime(config.EKRAN_TARIH_FORMATI)} → {r.cikis.strftime(config.EKRAN_TARIH_FORMATI)})"
            )
            self._yorum_rez_haritasi[etiket] = r.no
            secenekler.append(etiket)

        self.yorum_konaklama_combo.configure(values=secenekler)
        if secenekler:
            self.yorum_konaklama_var.set(secenekler[0])

    def _yorum_formu_ac_kapat(self, zorla=None):
        """Yorum yazma formunu açar ya da kapatır (yalnızca konaklamasını tamamlamış hesaplar için).
        """
        hedef = (not self._yorum_formu_acik) if zorla is None else bool(zorla)
        if hedef and not self._uygun_yorum_rezleri:
            hedef = False
        self._yorum_formu_acik = hedef
        if hedef:
            if not self.yorum_form_kart.winfo_manager():
                self.yorum_form_kart.pack(fill=tk.X, pady=(14, 0))
            self.yorum_metin_text.focus_set()
        else:
            if self.yorum_form_kart.winfo_manager():
                self.yorum_form_kart.pack_forget()
        self.after_idle(self._on_icerik_configure)

    def _yorum_puan_sec(self, puan):
        self._secili_puan = max(1, min(5, int(puan)))
        for idx, btn in enumerate(self._yildiz_btnleri, start=1):
            btn.config(fg=RENK["bronz"] if idx <= self._secili_puan else RENK["kenarlik_koyu"])
        self.yorum_puan_lbl.config(text=f"{self._secili_puan} / 5")

    def _yorum_yayinla(self):
        """Formdaki puanı ve yorumu seçilen konaklama için kaydeder ve listeyi yeniler."""
        kullanici = self.app.hesap.aktif_kullanici
        secilen_etiket = self.yorum_konaklama_var.get()
        rez_no = self._yorum_rez_haritasi.get(secilen_etiket)
        metin = self.yorum_metin_text.get("1.0", tk.END)
        try:
            self.app.otel.yorum_ekle(kullanici, rez_no, self._secili_puan, metin)
        except OtelHatasi as e:
            messagebox.showerror(t("yorum_hata_baslik"), str(e))
            return

        self.yorum_metin_text.delete("1.0", tk.END)
        self._yorum_puan_sec(5)
        self._yorum_formu_ac_kapat(zorla=False)
        self._yorum_index = 0
        self._yorumlari_yeniden_ciz()
        self._yorum_yazma_durumunu_guncelle()
        messagebox.showinfo(t("yorum_basarili_baslik"), t("yorum_basarili_mesaj"))

    def _yorum_gorsel_yukle(self, adaylar):
        for rel_yol in adaylar:
            tam_yol = os.path.join(config.PROJE_KLASORU, rel_yol)
            if os.path.exists(tam_yol):
                try:
                    return tk.PhotoImage(file=tam_yol)
                except tk.TclError:
                    continue
        return None

    def _yorum_kart_hover_bagla(self, kart):
        """Fare yorum kartının üstündeyken otomatik kaydırmayı duraklatır."""
        def _gir(_e):
            self._yorum_hover_duraklat = True
            try:
                if kart.winfo_exists():
                    kart.config(highlightbackground=RENK["marka"])
            except tk.TclError:
                pass

        def _cik(_e):
            try:
                if not kart.winfo_exists():
                    return
                px, py = kart.winfo_pointerxy()
                x0 = kart.winfo_rootx()
                y0 = kart.winfo_rooty()
                w = kart.winfo_width()
                h = kart.winfo_height()
                if (x0 <= px <= x0 + w) and (y0 <= py <= y0 + h):
                    return
                kart.config(highlightbackground=RENK["kenarlik"])
                self._yorum_hover_duraklat = self._fare_yorum_uzerinde_mi()
            except tk.TclError:
                pass

        def _bagla_alt(widget):
            widget.bind("<Enter>", _gir, add="+")
            for cocuk in widget.winfo_children():
                _bagla_alt(cocuk)

        _bagla_alt(kart)
        kart.bind("<Leave>", _cik, add="+")

    def _fare_yorum_uzerinde_mi(self):
        """Fare imleci yorumlar bölümünün üstündeyse True döndürür."""
        try:
            if not hasattr(self, "yorumlar_bolumu") or not self.yorumlar_bolumu.winfo_exists():
                return False
            px, py = self.winfo_pointerxy()
            x0 = self.yorumlar_bolumu.winfo_rootx()
            y0 = self.yorumlar_bolumu.winfo_rooty()
            w = self.yorumlar_bolumu.winfo_width()
            h = self.yorumlar_bolumu.winfo_height()
            return (x0 <= px <= x0 + w) and (y0 <= py <= y0 + h)
        except tk.TclError:
            return False

    def _yorum_boyutlarini_guncelle(self, max_vp_w):
        """Kart genişliğini, bir sayfadaki 3 kart görünecek şekilde pencereye göre ayarlar."""
        if max_vp_w <= 1:
            return
        card_w = min(378, max(270, (max_vp_w - 2 * self._yorum_gap) // 3))
        vp_w = 3 * card_w + 2 * self._yorum_gap
        self._yorum_kart_w = card_w
        wrap = max(210, card_w - 32)
        try:
            if self.yorum_viewport.winfo_exists():
                self.yorum_viewport.configure(width=vp_w)
        except tk.TclError:
            pass
        for oge in self._yorum_kart_listesi:
            try:
                if oge["kart"].winfo_exists():
                    oge["kart"].configure(width=card_w, height=342)
                if oge["baslik"].winfo_exists():
                    oge["baslik"].configure(wraplength=wrap)
            except tk.TclError:
                pass
        if self._yorum_anim_id is None:
            self._yorum_offset_x = float(self._yorum_index * (card_w + self._yorum_gap))
            try:
                self.yorum_viewport.coords(self._yorum_strip_win, -self._yorum_offset_x, 0)
            except tk.TclError:
                pass

    def _yorum_noktalari_guncelle(self):
        """Yorum sayfalarını gösteren noktaları çizer ve aktif olanı vurgular."""
        if not hasattr(self, "yorum_nokta_canvas"):
            return
        w = self.yorum_nokta_canvas.winfo_width()
        if w <= 1:
            w = max(88, 3 * self._yorum_kart_w + 2 * self._yorum_gap)
        n = len(self._yorum_nokta_idleri)
        start_x = w * 0.5 - ((max(1, n) - 1) * 20) * 0.5
        for i, did in enumerate(self._yorum_nokta_idleri):
            cx = start_x + i * 20
            aktif = i == self._yorum_index
            r = 5 if aktif else 4
            self.yorum_nokta_canvas.coords(did, cx - r, 11 - r, cx + r, 11 + r)
            self.yorum_nokta_canvas.itemconfigure(
                did, fill=RENK["marka"] if aktif else RENK["kenarlik_koyu"]
            )

    def _yorum_kaydir(self, delta):
        toplam = max(1, self._yorum_sayfa_sayisi)
        hedef = (self._yorum_index + delta) % toplam
        self._yorum_git(hedef)

    def _yorum_git(self, hedef_idx):
        """Yorum şeridini istenen sayfaya kayarak getirir."""
        maks = max(0, self._yorum_sayfa_sayisi - 1)
        hedef_idx = max(0, min(maks, int(hedef_idx)))
        if self._yorum_anim_id is not None:
            try:
                self.after_cancel(self._yorum_anim_id)
            except tk.TclError:
                pass
            self._yorum_anim_id = None

        self._yorum_index = hedef_idx
        self._yorum_noktalari_guncelle()

        start_x = self._yorum_offset_x
        end_x = float(hedef_idx * (self._yorum_kart_w + self._yorum_gap))
        adimlar = 14

        def step(i):
            try:
                if not self.yorum_viewport.winfo_exists():
                    self._yorum_anim_id = None
                    return
                if i >= adimlar:
                    self._yorum_offset_x = end_x
                    self.yorum_viewport.coords(self._yorum_strip_win, -end_x, 0)
                    self._yorum_anim_id = None
                    return
                t = i / adimlar
                ease = 1.0 - (1.0 - t) ** 3
                cur_x = start_x + (end_x - start_x) * ease
                self._yorum_offset_x = cur_x
                self.yorum_viewport.coords(self._yorum_strip_win, -cur_x, 0)
                self._yorum_anim_id = self.after(20, lambda: step(i + 1))
            except tk.TclError:
                self._yorum_anim_id = None

        step(1)

    def _yorum_oto_baslat(self):
        if self._yorum_oto_id is None:
            self._yorum_oto_id = self.after(6500, self._yorum_oto_tik)

    def _yorum_oto_durdur(self):
        for attr in ("_yorum_oto_id", "_yorum_anim_id"):
            tid = getattr(self, attr, None)
            if tid is not None:
                try:
                    self.after_cancel(tid)
                except tk.TclError:
                    pass
                setattr(self, attr, None)

    def _yorum_oto_tik(self):
        """Belirli aralıklarla bir sonraki yorum sayfasına geçer."""
        self._yorum_oto_id = None
        try:
            if not self.winfo_exists():
                return
            if (
                getattr(self.app, "aktif_sayfa_adi", "musteri") == "musteri"
                and not self._yorum_hover_duraklat
                and not self._fare_yorum_uzerinde_mi()
            ):
                self._yorum_kaydir(1)
            self._yorum_oto_id = self.after(6500, self._yorum_oto_tik)
        except tk.TclError:
            self._yorum_oto_id = None

    # ------------------------------------------------------------------
    # Bölüm C: Sıkça Sorulan Sorular (SSS Akordeonu)
    # ------------------------------------------------------------------
    def _build_sss_bolumu(self):
        """Sıkça Sorulan Sorular bölümünü tıklanınca açılan sorular halinde kurar."""
        bolum = tk.Frame(self.icerik, bg=RENK["acik_bg"])
        _arkaplan_deseni_ekle(bolum)

        sss_ust = _DesenTuvali(bolum, height=84)
        sss_ust.pack(fill=tk.X, pady=(18, 8))

        s_baslik = sss_ust.create_text(
            600,
            32,
            text=t("sss_baslik"),
            fill=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        )
        s_alt = sss_ust.create_text(
            600,
            62,
            text=t("sss_alt"),
            fill=RENK["ikincil"],
            font=FONT_NORMAL,
        )
        sss_ust.bind(
            "<Configure>",
            lambda e: (
                sss_ust.coords(s_baslik, e.width * 0.5, 32),
                sss_ust.coords(s_alt, e.width * 0.5, 62),
            ),
            add="+",
        )

        kart = kart_cerceve(bolum, padx=0, pady=0)
        kart.pack(fill=tk.X, padx=48, pady=(0, 28))

        sorular = _sss_sorulari()
        for idx, (soru, cevap) in enumerate(sorular):
            if idx > 0:
                tk.Frame(kart, bg=RENK["kenarlik"], height=1).pack(fill=tk.X)

            oge_kutu = tk.Frame(kart, bg=RENK["beyaz"])
            oge_kutu.pack(fill=tk.X)

            baslik_frame = tk.Frame(oge_kutu, bg=RENK["beyaz"], padx=22, pady=15, cursor="hand2")
            baslik_frame.pack(fill=tk.X)

            soru_lbl = tk.Label(
                baslik_frame,
                text=soru,
                bg=RENK["beyaz"],
                fg=RENK["metin"],
                font=FONT_KALIN,
                anchor="w",
                justify=tk.LEFT,
                wraplength=820,
                cursor="hand2",
            )
            soru_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 12))
            self._sarilan_etiketler.append((soru_lbl, 220))

            ok_lbl = tk.Label(
                baslik_frame,
                text="⌄",
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=("Segoe UI", 12, "bold"),
                cursor="hand2",
            )
            ok_lbl.pack(side=tk.RIGHT)

            cevap_frame = tk.Frame(oge_kutu, bg=RENK["beyaz"], padx=22, pady=0)
            cevap_lbl = tk.Label(
                cevap_frame,
                text=cevap,
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=FONT_NORMAL,
                anchor="w",
                justify=tk.LEFT,
                wraplength=820,
            )
            cevap_lbl.pack(fill=tk.X, pady=(0, 16))
            self._sarilan_etiketler.append((cevap_lbl, 180))

            oge = {
                "acik": False,
                "baslik_frame": baslik_frame,
                "soru_lbl": soru_lbl,
                "ok_lbl": ok_lbl,
                "cevap_frame": cevap_frame,
            }
            self._sss_ogeleri.append(oge)

            for w in (baslik_frame, soru_lbl, ok_lbl):
                w.bind("<Button-1>", lambda _e, i=idx: self._sss_ac_kapat(i))
                w.bind("<Enter>", lambda _e, i=idx: self._sss_hover(i, True))
                w.bind("<Leave>", lambda _e, i=idx: self._sss_hover(i, False))

        return bolum

    def _sss_hover(self, idx, giris):
        oge = self._sss_ogeleri[idx]
        bg = RENK["yuzey"] if giris else RENK["beyaz"]
        oge["baslik_frame"].config(bg=bg)
        oge["soru_lbl"].config(bg=bg)
        oge["ok_lbl"].config(bg=bg)

    def _sss_ac_kapat(self, idx):
        """Tıklanan sorunun cevabını açar ya da kapatır."""
        oge = self._sss_ogeleri[idx]
        oge["acik"] = not oge["acik"]
        if oge["acik"]:
            oge["cevap_frame"].pack(fill=tk.X)
            oge["ok_lbl"].config(text="⌃", fg=RENK["marka"])
        else:
            oge["cevap_frame"].pack_forget()
            oge["ok_lbl"].config(text="⌄", fg=RENK["ikincil"])
        self.after_idle(self._on_icerik_configure)

    # ------------------------------------------------------------------
    # Bölüm D: Otel künyesi, kurumsal bilgiler (alt bilgi) ve bilgi penceresi
    # ------------------------------------------------------------------
    def _build_footer_bolumu(self):
        """Sayfanın en altındaki iletişim, adres, bağlantılar ve telif bilgisi bölümünü kurar."""
        footer = tk.Frame(self.icerik, bg=RENK["beyaz"])
        tk.Frame(footer, bg=RENK["kenarlik"], height=1).pack(fill=tk.X)

        govde = tk.Frame(footer, bg=RENK["beyaz"], padx=48, pady=32)
        govde.pack(fill=tk.X)
        for c in range(3):
            govde.grid_columnconfigure(c, weight=1)

        sutunlar = [
            (
                "Grand Horizon",
                [
                    ("Müsait Oda Ara", self.arama_odakla),
                    ("Odalarımız", lambda: self.kaydir_odalar()),
                    ("Kampanyalar", self._kampanyalara_git),
                    ("Rezervasyonlarım", self.kaydir_sorgula),
                    ("Üye Girişi", self._musteri_giris_git),
                    ("Hesap Oluştur", self._musteri_kayit_git),
                ],
            ),
            (
                "Yardım ve Destek",
                [
                    ("Sıkça Sorulan Sorular", lambda: self.smooth_scroll_to(self.sss_bolumu)),
                    ("7/24 Otel Asistanı", self.asistani_ac_kapat),
                    (
                        "Rezervasyon ve İptal Rehberi",
                        lambda: self._bilgi_penceresi_ac(
                            "Rezervasyon ve İptal Rehberi",
                            "Grand Horizon Resort & Spa'da rezervasyon işlemlerinizi ana sayfadaki "
                            "arama kartı üzerinden tarih ve kişi sayısı seçerek başlatabilirsiniz. "
                            "İnteraktif 3D kat planında müsait odalar arasından seçim yaptıktan sonra "
                            "üye hesabınızla rezervasyonunuzu onaylayabilirsiniz.\n\n"
                            "Planlarınız değiştiğinde giriş yaptığınız hesabınızın 'Rezervasyonlarım' "
                            "sekmesinden çıkış tarihi henüz dolmamış aktif rezervasyonlarınızı "
                            "ek bir işlem gerekmeksizin iptal edebilirsiniz.",
                        ),
                    ),
                    (
                        "İletişim ve Ulaşım",
                        lambda: self._bilgi_penceresi_ac(
                            "İletişim ve Ulaşım",
                            "Grand Horizon Resort & Spa\n"
                            "Sahil Bulvarı No: 42, Akdeniz Kıyısı\n\n"
                            "Resepsiyon & 7/24 Concierge: +90 (242) 000 42 00\n"
                            "Misafir İlişkileri: misafir@grandhorizon.com\n\n"
                            "Havalimanı özel transfer ve tekne turu talepleriniz için 7/24 resepsiyonumuzla "
                            "veya sağ alttaki Otel Asistanı üzerinden iletişim bilgilerinizi bırakarak "
                            "ekibimize ulaşabilirsiniz.",
                        ),
                    ),
                ],
            ),
            (
                "Hakkımızda ve Yasal Bilgiler",
                [
                    (
                        "Hakkımızda",
                        lambda: self._bilgi_penceresi_ac(
                            "Grand Horizon Resort & Spa Hakkında",
                            "Grand Horizon Resort & Spa, denize sıfır mavi bayraklı özel plajı, "
                            "ısıtmalı sonsuzluk havuzu, Spa & Wellness merkezi ve Ege-Akdeniz mutfağından "
                            "seçkin tatlar sunan gurme restoranıyla misafirlerine huzurlu ve rafine bir "
                            "konaklama deneyimi sunar.\n\n"
                            "İnteraktif 3D kat planı teknolojimiz sayesinde konaklamak istediğiniz odayı "
                            "ve katı rezervasyon anında şeffaf biçimde seçebilirsiniz.",
                        ),
                    ),
                    (
                        "Otel Künyesi & Yasal Bilgiler",
                        lambda: self._bilgi_penceresi_ac(
                            "Otel Künyesi & Yasal Bilgiler",
                            "Ticaret Unvanı: Grand Horizon Turizm ve Otelcilik A.Ş.\n"
                            "Tesis Türü: 5 Yıldızlı Butik Tatil Köyü & Spa\n"
                            "Turizm İşletme Belge No: TR-07-GH-2026\n"
                            "Adres: Sahil Bulvarı No: 42, Akdeniz Kıyısı\n"
                            "7/24 Resepsiyon Hattı: +90 (242) 000 42 00",
                        ),
                    ),
                    (
                        "KVKK Aydınlatma Metni",
                        lambda: self._bilgi_penceresi_ac(
                            "KVKK Aydınlatma Metni",
                            "6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) kapsamında, "
                            "üyelik ve rezervasyon işlemleri sırasında paylaştığınız ad, soyad, "
                            "telefon ve e-posta bilgileriniz yalnızca konaklama hizmetlerinin yürütülmesi, "
                            "rezervasyon doğrulaması ve yasal bildirim yükümlülüklerinin yerine "
                            "getirilmesi amacıyla işlenir ve üçüncü kişilerle izinsiz paylaşılmaz.",
                        ),
                    ),
                    (
                        "Gizlilik Politikası",
                        lambda: self._bilgi_penceresi_ac(
                            "Gizlilik Politikası",
                            "Grand Horizon Resort & Spa dijital rezervasyon portalında kullanıcı "
                            "parolaları güvenli özetleme (hash) yöntemleriyle korunur. Her misafir "
                            "yalnızca kendi oturumu üzerinden kendi rezervasyonlarını görüntüleyebilir "
                            "ve yönetebilir; yetkisiz erişimlere karşı sahiplik kontrolü uygulanır.",
                        ),
                    ),
                    (
                        "Kullanım ve Rezervasyon Koşulları",
                        lambda: self._bilgi_penceresi_ac(
                            "Kullanım ve Rezervasyon Koşulları",
                            f"• Standart giriş (check-in) saati 14:00, çıkış (check-out) saati 12:00'dir.\n"
                            f"• Tek bir müşteri hesabında aynı anda en fazla "
                            f"{config.HESAP_BASINA_AKTIF_REZ_SINIRI} aktif rezervasyon bulunabilir.\n"
                            f"• Çıkış tarihi henüz geçmemiş aktif rezervasyonlar hesap sahibi tarafından "
                            f"'Rezervasyonlarım' bölümünden iptal edilebilir.\n"
                            f"• Oda kapasiteleri ve gecelik fiyatlar seçilen oda tipine göre şeffaf olarak "
                            f"rezervasyon özetinde gösterilir.",
                        ),
                    ),
                ],
            ),
        ]

        for col, (baslik, linkler) in enumerate(sutunlar):
            kol = tk.Frame(govde, bg=RENK["beyaz"], padx=8)
            kol.grid(row=0, column=col, sticky="nw")

            tk.Label(
                kol,
                text=baslik,
                bg=RENK["beyaz"],
                fg=RENK["metin"],
                font=FONT_ALT_BASLIK,
                anchor="w",
            ).pack(fill=tk.X, pady=(0, 12))

            for etiket, komut in linkler:
                lbl = tk.Label(
                    kol,
                    text=etiket,
                    bg=RENK["beyaz"],
                    fg=RENK["ikincil"],
                    font=FONT_KUCUK,
                    anchor="w",
                    cursor="hand2",
                )
                lbl.pack(fill=tk.X, pady=3)
                lbl.bind("<Button-1>", lambda _e, fn=komut: fn())
                hover_bagla(
                    lbl,
                    RENK["beyaz"],
                    RENK["beyaz"],
                    normal_fg=RENK["ikincil"],
                    hover_fg=RENK["marka"],
                )

        # Alt Telif Hakkı & Marka Şeridi
        alt_serit_kapsayici = tk.Frame(footer, bg=RENK["yuzey"])
        alt_serit_kapsayici.pack(fill=tk.X)
        tk.Frame(alt_serit_kapsayici, bg=RENK["kenarlik"], height=1).pack(fill=tk.X)

        alt_serit = tk.Frame(alt_serit_kapsayici, bg=RENK["yuzey"], padx=48, pady=16)
        alt_serit.pack(fill=tk.X)
        alt_serit.grid_columnconfigure(0, weight=1)
        alt_serit.grid_columnconfigure(1, weight=2)
        alt_serit.grid_columnconfigure(2, weight=1)

        marka_sol = tk.Frame(alt_serit, bg=RENK["yuzey"])
        marka_sol.grid(row=0, column=0, sticky="w")
        tk.Label(
            marka_sol,
            text="✦",
            bg=RENK["yuzey"],
            fg=RENK["bronz"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT)
        tk.Label(
            marka_sol,
            text=" GRAND HORIZON",
            bg=RENK["yuzey"],
            fg=RENK["marka"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT)
        tk.Label(
            marka_sol,
            text="  RESORT & SPA",
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
        ).pack(side=tk.LEFT)

        tk.Label(
            alt_serit,
            text="Grand Horizon Turizm ve Otelcilik A.Ş.  •  © 2026 Tüm hakları saklıdır.",
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
        ).grid(row=0, column=1)

        admin_link = tk.Label(
            alt_serit,
            text="Yönetici Girişi",
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
            cursor="hand2",
        )
        admin_link.grid(row=0, column=2, sticky="e")
        admin_link.bind("<Button-1>", lambda _e: self.app.goster("admin"))
        hover_bagla(
            admin_link,
            RENK["yuzey"],
            RENK["yuzey"],
            normal_fg=RENK["ikincil"],
            hover_fg=RENK["marka"],
        )

        return footer

    def _musteri_giris_git(self):
        fn = getattr(self.app, "musteri_giris_ac", None)
        if fn is not None:
            fn()
        else:
            self.app.goster("musteri_giris")

    def _musteri_kayit_git(self):
        fn = getattr(self.app, "musteri_kayit_ac", None)
        if fn is not None:
            fn()
        else:
            self.app.goster("musteri_giris")

    def _bilgi_penceresi_ac(self, baslik, metin):
        """Alt bilgideki bağlantılar için başlık ve metinden oluşan ayrı bir pencere açar."""
        ust = self.winfo_toplevel()
        win = tk.Toplevel(ust)
        win.title(baslik)
        win.configure(bg=RENK["acik_bg"])
        win.resizable(False, False)
        win.transient(ust)

        dis = tk.Frame(win, bg=RENK["acik_bg"], padx=20, pady=20)
        dis.pack(fill=tk.BOTH, expand=True)

        kart = kart_cerceve(dis, padx=0, pady=0)
        kart.pack(fill=tk.BOTH, expand=True)

        tk.Frame(kart, bg=RENK["marka"], height=4).pack(fill=tk.X)

        ic = tk.Frame(kart, bg=RENK["beyaz"], padx=24, pady=20)
        ic.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            ic,
            text=baslik,
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            ic,
            text=metin,
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_NORMAL,
            justify=tk.LEFT,
            anchor="w",
            wraplength=480,
        ).pack(fill=tk.X, pady=(0, 18))

        alt = tk.Frame(ic, bg=RENK["beyaz"])
        alt.pack(fill=tk.X)
        buton_olustur(
            alt,
            text="Kapat",
            command=win.destroy,
            stil="birincil",
            padx=20,
            pady=7,
        ).pack(side=tk.RIGHT)

        win.bind("<Escape>", lambda _e: win.destroy())
        win.update_idletasks()
        try:
            ux = ust.winfo_rootx()
            uy = ust.winfo_rooty()
            uw = ust.winfo_width()
            uh = ust.winfo_height()
            ww = win.winfo_reqwidth()
            wh = win.winfo_reqheight()
            px = max(0, ux + (uw - ww) // 2)
            py = max(0, uy + (uh - wh) // 2)
            win.geometry(f"+{px}+{py}")
        except tk.TclError:
            pass
        win.grab_set()
        win.focus_set()
        return win

    # ------------------------------------------------------------------
    # Kaydırma, Boyutlandırma & Çalışma Alanı Kontrolü
    # ------------------------------------------------------------------
    def _on_icerik_configure(self, _event=None):
        try:
            if self.page_canvas.winfo_exists():
                self.page_canvas.configure(scrollregion=self.page_canvas.bbox("all"))
        except tk.TclError:
            pass

    def _on_canvas_configure(self, event):
        """Pencere genişliği değişince içeriği ve uzun yazıların satır genişliğini uyarlar."""
        genislik = max(600, event.width)
        self.page_canvas.itemconfigure(self.icerik_win, width=genislik)
        for lbl, pay in self._sarilan_etiketler:
            try:
                if lbl.winfo_exists():
                    lbl.config(wraplength=max(320, genislik - pay))
            except tk.TclError:
                pass
        if hasattr(self, "yorum_viewport"):
            max_vp_w = min(1168, max(840, genislik - 96))
            self._yorum_boyutlarini_guncelle(max_vp_w)

    def _widget_in_subtree(self, widget, ancestor):
        w = widget
        while w is not None:
            if w is ancestor:
                return True
            w = getattr(w, "master", None)
        return False

    def _on_global_mousewheel(self, event):
        """Fare tekerleği ya da dokunmatik yüzeyle sayfayı kaydırır (yalnızca bu sayfa açıkken)."""
        if getattr(self.app, "aktif_sayfa_adi", None) != "musteri":
            return
        birim = mousewheel_birimi(event)
        if not birim:
            return
        if self._chatbot_acik and self.chatbot_panel is not None and self._widget_in_subtree(event.widget, self.chatbot_panel):
            self.chatbot_panel.kaydir(birim, event)
            return
        if self._calisma_alani_acik and self._cekmece_acik and self._widget_in_subtree(event.widget, self.viewport.canvas):
            return
        if (
            self._calisma_alani_acik
            and self.aktif_sekme == "odalar"
            and (getattr(event, "num", None) in (4, 5) or touchpad_olayi_mi(event))
            and self._widget_in_subtree(event.widget, self.oda_tablo)
        ):
            return
        canvas_kaydir(self.page_canvas, event)

    def smooth_scroll_to(self, hedef_widget):
        """Sayfayı verilen bölüme yumuşak bir animasyonla kaydırır; None verilirse en üste çıkar."""
        self.update_idletasks()
        bbox = self.page_canvas.bbox("all")
        if not bbox:
            return
        toplam_h = max(1, bbox[3] - bbox[1])
        gorunen_h = max(1, self.page_canvas.winfo_height())
        max_scroll = max(1, toplam_h - gorunen_h)

        if hedef_widget is None:
            hedef_y = 0
        else:
            hedef_y = max(0, min(max_scroll, hedef_widget.winfo_y() - 12))
        hedef_frac = hedef_y / toplam_h
        mevcut_frac = self.page_canvas.yview()[0]

        if self._scroll_anim_id is not None:
            try:
                self.after_cancel(self._scroll_anim_id)
            except tk.TclError:
                pass
            self._scroll_anim_id = None

        adimlar = 14

        def step(i):
            try:
                if not self.page_canvas.winfo_exists():
                    return
                if i >= adimlar:
                    self.page_canvas.yview_moveto(hedef_frac)
                    self._scroll_anim_id = None
                    return
                t = i / adimlar
                ease = 1.0 - (1.0 - t) ** 3
                self.page_canvas.yview_moveto(mevcut_frac + (hedef_frac - mevcut_frac) * ease)
                self._scroll_anim_id = self.after(18, lambda: step(i + 1))
            except tk.TclError:
                self._scroll_anim_id = None

        step(1)

    def _sekme_butonlarini_guncelle(self):
        for k, btn in self.sekme_btnleri.items():
            if self._calisma_alani_acik and k == self.aktif_sekme:
                btn.config(bg=RENK["marka"], fg=RENK["marka_fg"])
                hover_bagla(btn, RENK["marka"], RENK["marka_hover"], normal_fg=RENK["marka_fg"], hover_fg=RENK["marka_fg"])
            else:
                btn.config(bg=RENK["yuzey"], fg=RENK["metin"])
                hover_bagla(btn, RENK["yuzey"], RENK["yuzey_hover"], normal_fg=RENK["metin"], hover_fg=RENK["marka"])

    def _calisma_alanini_ac(self, sekme="rez"):
        self._calisma_alani_acik = True
        if not self.rez_bolumu.winfo_manager():
            self.rez_bolumu.pack(fill=tk.X, before=self.temalar_bolumu)
        if not self.btn_panel_gizle.winfo_manager():
            self.btn_panel_gizle.pack(side=tk.RIGHT)
        self._sekme_degistir(sekme)
        self.after_idle(self._on_icerik_configure)

    def _calisma_alanini_kapat(self):
        """Rezervasyon çalışma alanını gizler ve 3D sahneyi durdurur."""
        self._calisma_alani_acik = False
        self._cekmece_acik = False
        self.viewport.durdur()
        if self.rez_bolumu.winfo_manager():
            self.rez_bolumu.pack_forget()
        if self.btn_panel_gizle.winfo_manager():
            self.btn_panel_gizle.pack_forget()
        self._sekme_butonlarini_guncelle()
        self.after_idle(self._on_icerik_configure)

    def _hizli_sekme_tiklandi(self, sekme):
        if sekme == "rez" and self.aktif_giris is None:
            self.oda_bul_tiklandi()
            return
        self._calisma_alanini_ac(sekme)
        self.smooth_scroll_to(self.rez_bolumu)

    def _sekme_degistir(self, sekme):
        """Çalışma alanında istenen sekmeyi gösterir ve hızlı erişim çubuğunu günceller."""
        self.aktif_sekme = sekme
        for k, f in self.sekme_frameleri.items():
            if k == sekme:
                f.pack(fill=tk.BOTH, expand=True)
            else:
                f.pack_forget()

        self._sekme_butonlarini_guncelle()

        if sekme == "rez" and self._calisma_alani_acik and self._cekmece_acik:
            self.viewport.baslat()
        else:
            self.viewport.durdur()

        if sekme == "odalar":
            self._oda_tablosunu_doldur()
        self.after_idle(self._on_icerik_configure)

    # ------------------------------------------------------------------
    # Dış Sayfalardan / Üst Menüden Çağrılan Yönlendirmeler
    # ------------------------------------------------------------------
    def arama_odakla(self):
        """Sayfayı en üste kaydırır ve giriş tarihi alanına odaklanır."""
        self.smooth_scroll_to(None)
        try:
            self.giris_entry.focus_set()
            self.giris_entry.selection_range(0, tk.END)
            self.arama_karti.config(highlightbackground=RENK["marka"], highlightthickness=2)
        except tk.TclError:
            return

        if self._arama_vurgu_id is not None:
            try:
                self.after_cancel(self._arama_vurgu_id)
            except tk.TclError:
                pass

        def _vurgu_kaldir():
            self._arama_vurgu_id = None
            try:
                if self.arama_karti.winfo_exists():
                    self.arama_karti.config(highlightbackground=RENK["kenarlik"], highlightthickness=1)
            except tk.TclError:
                pass

        self._arama_vurgu_id = self.after(950, _vurgu_kaldir)

    def kaydir_galeri(self):
        self.smooth_scroll_to(self.temalar_bolumu)

    def kaydir_rezervasyon(self):
        """Rezervasyon sekmesini açar; henüz arama yapılmadıysa önce arama yapılır."""
        if self.aktif_giris is None:
            self.oda_bul_tiklandi()
            return
        self._calisma_alanini_ac("rez")
        self.smooth_scroll_to(self.rez_bolumu)

    def kaydir_sorgula(self):
        """Rezervasyonlarım sekmesini açıp o bölüme kaydırır."""
        self._calisma_alanini_ac("sorgu")
        self.oturum_degisti()
        self.smooth_scroll_to(self.rez_bolumu)

    def kaydir_odalar(self, oda_tipi=None):
        """Tüm Odalar sekmesini açar; oda tipi verilirse tabloyu o tipe göre filtreler."""
        if oda_tipi:
            if oda_tipi in self._tip_kod_to_etiket:
                self.tip_var.set(self._tip_kod_to_etiket[oda_tipi])
            elif oda_tipi in self._tip_etiket_to_kod:
                self.tip_var.set(oda_tipi)
        self._calisma_alanini_ac("odalar")
        self._oda_tablosunu_doldur()
        self.smooth_scroll_to(self.rez_bolumu)

    # ------------------------------------------------------------------
    # Açılır Takvim Seçicisi & Tarih Doğrulama Yardımcıları
    # ------------------------------------------------------------------
    def _takvim_kapat(self):
        if self._acik_takvim is not None:
            try:
                self._acik_takvim.kapat()
            except tk.TclError:
                pass
            self._acik_takvim = None

    def _takvim_ac(self, alan):
        """Giriş ya da çıkış alanının altında açılır takvimi gösterir."""
        self._takvim_kapat()
        bugun = date.today()
        if alan == "giris":
            try:
                secili = dogrulama.tarih_coz(self.giris_var.get())
            except OtelHatasi:
                secili = bugun + timedelta(days=1)
            min_t = bugun
            anchor = self.giris_entry
            on_sec = self._giris_takvim_secildi
        else:
            try:
                giris_t = dogrulama.tarih_coz(self.giris_var.get())
            except OtelHatasi:
                giris_t = bugun + timedelta(days=1)
            min_t = max(bugun + timedelta(days=1), giris_t + timedelta(days=1))
            try:
                secili = dogrulama.tarih_coz(self.cikis_var.get())
            except OtelHatasi:
                secili = min_t
            if secili < min_t:
                secili = min_t
            anchor = self.cikis_entry
            on_sec = self._cikis_takvim_secildi

        self._acik_takvim = TakvimSecici(
            self,
            anchor,
            on_sec=on_sec,
            secili_tarih=secili,
            min_tarih=min_t,
        )

    def _giris_takvim_secildi(self, gun):
        """Seçilen giriş tarihini yazar; çıkış tarihi geçersiz kaldıysa bir gün sonrasına çeker."""
        self._acik_takvim = None
        self.giris_var.set(gun.strftime(config.EKRAN_TARIH_FORMATI))
        try:
            cikis_t = dogrulama.tarih_coz(self.cikis_var.get())
        except OtelHatasi:
            cikis_t = None
        if cikis_t is None or cikis_t <= gun:
            self.cikis_var.set((gun + timedelta(days=1)).strftime(config.EKRAN_TARIH_FORMATI))
        self._gun_sayisini_guncelle()

    def _cikis_takvim_secildi(self, gun):
        self._acik_takvim = None
        self.cikis_var.set(gun.strftime(config.EKRAN_TARIH_FORMATI))
        self._gun_sayisini_guncelle()

    def _gun_sayisini_guncelle(self):
        """Giriş ve çıkış tarihlerine göre gece sayısı etiketini günceller."""
        try:
            giris = dogrulama.tarih_coz(self.giris_var.get())
            cikis = dogrulama.tarih_coz(self.cikis_var.get())
            fark = (cikis - giris).days
            if fark > 0:
                anahtar = "gece_tek" if fark == 1 else "gece_cogul"
                self.gece_lbl.config(
                    text=t(anahtar, n=fark), bg=RENK["marka_acik"], fg=RENK["marka"]
                )
            else:
                self.gece_lbl.config(
                    text=t("tarih_gecersiz"), bg=RENK["dolu_bg"], fg=RENK["dolu"]
                )
        except OtelHatasi:
            self.gece_lbl.config(text="-", bg=RENK["yuzey"], fg=RENK["ikincil"])

    def _parametreleri_dogrula(self):
        giris = dogrulama.tarih_coz(self.giris_var.get())
        cikis = dogrulama.tarih_coz(self.cikis_var.get())
        giris, cikis = dogrulama.tarih_araligi_dogrula(giris, cikis, gecmise_izin=False)
        kisi = dogrulama.pozitif_tamsayi(self.kisi_var.get(), "Kişi sayısı")
        self._gun_sayisini_guncelle()
        return giris, cikis, kisi

    def oda_bul_tiklandi(self):
        """Tarih ve kişi bilgisini doğrular, çalışma alanını açar ve 3D kat planını gösterir."""
        try:
            giris, cikis, kisi = self._parametreleri_dogrula()
            uygunlar = self.app.otel.uygun_odalari_bul(giris, cikis, kisi)
        except OtelHatasi as e:
            messagebox.showerror("Giriş Hatası", str(e))
            return

        self.aktif_giris = giris
        self.aktif_cikis = cikis
        self.aktif_kisi = kisi
        self.secili_oda = None

        if self.btn_oda_degistir.winfo_manager():
            self.btn_oda_degistir.pack_forget()
        self._ozet_galeriyi_gizle()

        self._cekmece_acik = True
        self._calisma_alanini_ac("rez")
        if not self.kat_plani_cekmece.winfo_manager():
            self.kat_plani_cekmece.pack(fill=tk.X, before=self.ozet_kart)
        self.viewport.baslat()

        gece = (cikis - giris).days
        toplam_oda = len(self.app.otel.odalar)
        self.rez_ozet_serit_lbl.config(
            text=t(
                "ozet_arama",
                giris=giris.strftime(config.EKRAN_TARIH_FORMATI),
                cikis=cikis.strftime(config.EKRAN_TARIH_FORMATI),
                gece=gece,
                kisi=kisi,
                sayi=len(uygunlar),
            )
        )

        if uygunlar:
            ilk_kat = max(1, uygunlar[0].no // 100)
            self.cekmece_baslik_lbl.config(
                text=f"İnteraktif 3D Kat Planı ({len(uygunlar)} / {toplam_oda} oda uygun) — Müsait odaya tıklayın"
            )
            self.secim_durum_lbl.config(
                text=f"{len(uygunlar)} / {toplam_oda} oda uygun. Yukarıdaki kat planından müsait bir odaya tıklayın.",
                fg=RENK["musait"],
            )
        else:
            ilk_kat = 1
            self.cekmece_baslik_lbl.config(text="Uygun Oda Bulunamadı — Katları inceleyebilirsiniz")
            self.secim_durum_lbl.config(
                text="Seçilen tarih ve kişi sayısı için uygun boş oda bulunamadı.",
                fg=RENK["dolu"],
            )

        self.viewport.show_floor_plan(giris, cikis, kisi, kat=ilk_kat, animate=False)
        self.after_idle(self._on_icerik_configure)
        self.smooth_scroll_to(self.rez_bolumu)

    def oda_secimini_ac(self):
        self.oda_bul_tiklandi()

    def _oda_secildi(self, oda):
        """Kat planından boş bir odaya tıklandığında çağrılır."""
        try:
            giris = self.aktif_giris or dogrulama.tarih_coz(self.giris_var.get())
            cikis = self.aktif_cikis or dogrulama.tarih_coz(self.cikis_var.get())
            kisi = self.aktif_kisi
            onizleme = self.app.otel.rezervasyon_onizle(oda.no, giris, cikis, kisi)
        except OtelHatasi as e:
            messagebox.showerror("Oda Seçilemedi", str(e))
            return

        self.secili_oda = oda
        self.aktif_giris = giris
        self.aktif_cikis = cikis
        self.cekmece_baslik_lbl.config(text=f"{t('rez_ozet_oda', no=oda.no, tip=oda_tipi_metni(oda.tip))}")

        self.secim_durum_lbl.config(
            text=(
                f"{t('rez_ozet_oda', no=onizleme['oda_no'], tip=oda_tipi_metni(onizleme['oda_tipi']))}\n"
                f"{t('rez_ozet_detay', giris=giris.strftime(config.EKRAN_TARIH_FORMATI), cikis=cikis.strftime(config.EKRAN_TARIH_FORMATI), gece=onizleme['gece'], toplam=para_formatla(onizleme['toplam']))}"
            ),
            fg=RENK["metin"],
        )
        if not self.btn_oda_degistir.winfo_manager():
            self.btn_oda_degistir.pack(side=tk.RIGHT, padx=(10, 0))
        self._ozet_galeriyi_goster(oda)

    def _ozet_galeriyi_goster(self, oda):
        self.ozet_galeri.goster(oda.tip)
        if not self.ozet_galeri.winfo_manager():
            self.ozet_galeri.pack(side=tk.LEFT, padx=(0, 16), before=self.secim_durum_lbl)
        self.after_idle(self._on_icerik_configure)

    def _ozet_galeriyi_gizle(self):
        if self.ozet_galeri.winfo_manager():
            self.ozet_galeri.pack_forget()
            self.after_idle(self._on_icerik_configure)

    def _rezervasyon_tamamla(self):
        """Seçilen oda için rezervasyonu oluşturur.

        Önce önizleme gösterilip onay alınır; onaylanırsa kayıt yapılır, rezervasyon numarası
        gösterilir ve kat planı yenilenir. Hatalar kullanıcıya mesaj kutusuyla bildirilir.
        """
        if self.secili_oda is None:
            messagebox.showwarning(
                "Oda Seçilmedi",
                "Lütfen önce kat planından müsait bir oda seçin.",
            )
            return

        kullanici = self.app.hesap.aktif_kullanici
        if kullanici is None:
            if messagebox.askyesno(
                "Giriş Gerekli",
                "Rezervasyon yapmak için giriş yapmanız gerekiyor.\n"
                "Seçtiğiniz oda ve tarihler korunacak.\n\nGiriş / kayıt ekranına gidilsin mi?",
            ):
                self.app.goster("musteri_giris")
            return

        try:
            giris, cikis, kisi = self._parametreleri_dogrula()
            onizleme = self.app.otel.rezervasyon_onizle(self.secili_oda.no, giris, cikis, kisi)
        except OtelHatasi as e:
            messagebox.showerror("Doğrulama Hatası", str(e))
            return

        onay = messagebox.askyesno(
            "Rezervasyon Onayı",
            f"Misafir: {kullanici.tam_ad} ({kullanici.telefon})\n"
            f"Oda: {onizleme['oda_no']} - {onizleme['oda_tipi']}\n"
            f"Tarihler: {giris.strftime(config.EKRAN_TARIH_FORMATI)} → "
            f"{cikis.strftime(config.EKRAN_TARIH_FORMATI)} ({onizleme['gece']} gece)\n"
            f"Kişi: {kisi}\n"
            f"Gecelik Fiyat: {para_formatla(onizleme['gecelik_fiyat'])}\n"
            f"Toplam Tutar: {onizleme['gece']} gece × {para_formatla(onizleme['gecelik_fiyat'])} = "
            f"{para_formatla(onizleme['toplam'])}\n\n"
            "Rezervasyonu onaylıyor musunuz?",
        )
        if not onay:
            return

        try:
            rez = self.app.otel.hesap_ile_rezervasyon_olustur(
                kullanici, self.secili_oda.no, giris, cikis, kisi
            )
        except OtelHatasi as e:
            messagebox.showerror("Rezervasyon Hatası", str(e))
            return

        messagebox.showinfo(
            "Rezervasyon Oluşturuldu",
            f"Rezervasyonunuz başarıyla kaydedildi!\n\n"
            f"Rezervasyon No: {rez.no}\n"
            f"Oda: {rez.oda_no}\n"
            f"Toplam Ücret: {para_formatla(rez.toplam)}\n\n"
            "Rezervasyonlarınızı 'Rezervasyonlarım' bölümünden görebilirsiniz.",
        )

        self.secili_oda = None
        if self.btn_oda_degistir.winfo_manager():
            self.btn_oda_degistir.pack_forget()
        self._ozet_galeriyi_gizle()
        self.secim_durum_lbl.config(
            text=f"Son rezervasyon ({rez.no}) kaydedildi. Yeni oda seçimi yapabilirsiniz.",
            fg=RENK["musait"],
        )
        if self._cekmece_acik:
            self.viewport.refresh_current_view()
        self.oturum_degisti()

    # ------------------------------------------------------------------
    # Müşteri Hesabı, Rezervasyonlarım ve Tüm Odalar Yardımcıları
    # ------------------------------------------------------------------
    def oturum_degisti(self):
        """Giriş/çıkış sonrasında misafir bilgilerini ve Rezervasyonlarım sekmesini günceller."""
        kullanici = self.app.hesap.aktif_kullanici
        degerler = (kullanici.ad, kullanici.soyad, kullanici.telefon) if kullanici else ("", "", "")
        for entry, deger in zip((self.ad_entry, self.soyad_entry, self.tel_entry), degerler):
            entry.config(state=tk.NORMAL)
            entry.delete(0, tk.END)
            entry.insert(0, deger)
            entry.config(state="readonly")

        if kullanici is None:
            self.hesap_bilgi_lbl.config(
                text=t("hesap_giris_uyari"),
                fg=RENK["uyari"],
            )
            self.btn_hesaba_git.grid()
            self.rezlerim_girisli.pack_forget()
            self.rezlerim_girissiz.pack(fill=tk.X)
            self.sorgulanan_rez = None
            self._yorum_yazma_durumunu_guncelle()
            return

        aktif = self.app.otel.aktif_rezervasyon_sayisi(kullanici)
        sinir = config.HESAP_BASINA_AKTIF_REZ_SINIRI
        self.hesap_bilgi_lbl.config(
            text=f"{t('hesap_aktif_bilgi', ad=kullanici.tam_ad)}  •  {aktif} / {sinir}",
            fg=RENK["musait"] if aktif < sinir else RENK["dolu"],
        )
        self.btn_hesaba_git.grid_remove()
        self.rezlerim_girissiz.pack_forget()
        self.rezlerim_girisli.pack(fill=tk.X)
        self._rezervasyonlarimi_doldur()
        self._yorum_yazma_durumunu_guncelle()

    def _rezervasyonlarimi_doldur(self):
        """Giriş yapmış müşterinin rezervasyonlarını tabloya yazar."""
        kullanici = self.app.hesap.aktif_kullanici
        if kullanici is None:
            return
        rezler = self.app.otel.kullanici_rezervasyonlari(kullanici)
        onceki = self.rez_tablo.secili_id()
        satirlar = []
        for r in rezler:
            try:
                oda_metni = f"{r.oda_no} - {oda_tipi_metni(self.app.otel.oda_bul(r.oda_no).tip)}"
            except OtelHatasi:
                oda_metni = str(r.oda_no)
            satirlar.append((r.no, (
                r.no,
                oda_metni,
                r.giris.strftime(config.EKRAN_TARIH_FORMATI),
                r.cikis.strftime(config.EKRAN_TARIH_FORMATI),
                r.kisi,
                para_formatla(r.toplam),
                durum_metni(r.durum),
            )))
        self.rez_tablo.doldur(satirlar)
        self.rezlerim_baslik_lbl.config(text=f"{t('sorgu_baslik')} — {kullanici.tam_ad} ({len(rezler)})")
        if onceki and onceki in [s[0] for s in satirlar]:
            self.rez_tablo.tree.selection_set(onceki)
        self._rez_secildi()

    def _rez_secildi(self):
        """Tablodan seçilen rezervasyonun detayını gösterir ve iptal düğmesini ayarlar."""
        rez_no = self.rez_tablo.secili_id()
        if rez_no is None:
            self.sorgulanan_rez = None
            self.btn_iptal.config(state=tk.DISABLED)
            self.sorgu_detay_lbl.config(
                text="Ayrıntı ve iptal için listeden bir rezervasyon seçin.",
                fg=RENK["ikincil"],
            )
            return
        try:
            rez = self.app.otel.rezervasyon_bul(rez_no)
        except OtelHatasi as e:
            self.sorgu_detay_lbl.config(text=str(e), fg=RENK["dolu"])
            return

        self.sorgulanan_rez = rez
        try:
            oda = self.app.otel.oda_bul(rez.oda_no)
            oda_bilgi = (f"{rez.oda_no} - {oda_tipi_metni(oda.tip)} "
                         f"({oda.kapasite} kişilik, {para_formatla(oda.fiyat)}/gece)")
        except OtelHatasi:
            oda_bilgi = f"{rez.oda_no} (oda artık sistemde yok)"
        self.sorgu_detay_lbl.config(
            text=(
                f"Rezervasyon No: {rez.no}   •   Durum: {durum_metni(rez.durum)}\n"
                f"Müşteri: {rez.musteri.tam_ad}   •   Telefon: {rez.musteri.telefon}\n"
                f"Oda: {oda_bilgi}\n"
                f"Kişi: {rez.kisi}   •   "
                f"{rez.giris.strftime(config.EKRAN_TARIH_FORMATI)} → "
                f"{rez.cikis.strftime(config.EKRAN_TARIH_FORMATI)} ({rez.gece} gece)\n"
                f"Toplam Tutar: {para_formatla(rez.toplam)}"
            ),
            fg=RENK["metin"],
        )
        iptal_edilebilir = rez.aktif_mi() and rez.cikis > date.today()
        self.btn_iptal.config(state=tk.NORMAL if iptal_edilebilir else tk.DISABLED)

    def _rez_no_ile_sorgula(self):
        """Girilen rezervasyon numarasını hesabın kayıtlarında arar ve tabloda seçer."""
        try:
            rez = self.app.otel.hesap_ile_rezervasyon_bul(
                self.app.hesap.aktif_kullanici, self.sorgu_entry.get()
            )
        except OtelHatasi as e:
            messagebox.showerror("Rezervasyon Sorgulama", str(e))
            return
        self.sorgu_entry.delete(0, tk.END)
        self.sorgu_entry.insert(0, rez.no)
        self.rez_tablo.tree.selection_set(rez.no)
        self.rez_tablo.tree.see(rez.no)
        self._rez_secildi()

    def _rez_iptal_et(self):
        """Onay aldıktan sonra seçili rezervasyonu iptal eder ve tabloyu yeniler."""
        if self.sorgulanan_rez is None:
            return
        if not messagebox.askyesno(
            "İptal Onayı",
            f"{self.sorgulanan_rez.no} numaralı rezervasyonu iptal etmek istediğinize emin misiniz?",
        ):
            return
        try:
            rez = self.app.otel.hesap_ile_rezervasyon_iptal(
                self.app.hesap.aktif_kullanici, self.sorgulanan_rez.no
            )
        except OtelHatasi as e:
            messagebox.showerror("İptal Hatası", str(e))
            return

        messagebox.showinfo("İptal Edildi", f"{rez.no} numaralı rezervasyon iptal edildi.")
        self.oturum_degisti()
        if self._cekmece_acik:
            self.viewport.refresh_current_view()

    def _oda_tablosunu_doldur(self):
        """Seçilen oda tipine göre Tüm Odalar tablosunu doldurur."""
        secilen = self.tip_var.get()
        tip_kodu = self._tip_etiket_to_kod.get(secilen, None if secilen == "Tümü" else secilen)
        odalar = self.app.otel.odalari_getir(tip_kodu)
        satirlar = [
            (oda.no, (oda.no, oda_tipi_metni(oda.tip), str(oda.kapasite), para_formatla(oda.fiyat)))
            for oda in sorted(odalar, key=lambda o: o.no)
        ]
        iidler = [str(iid) for iid, _ in satirlar]

        onceki_secim = self.oda_tablo.secili_id()
        self.oda_tablo.doldur(satirlar)

        if not iidler:
            self.oda_galeri.temizle("Bu filtreye uygun oda bulunamadı.")
            self.oda_bilgi_lbl.config(text="")
            return
        secilecek = onceki_secim if onceki_secim in iidler else iidler[0]
        self.oda_tablo.tree.selection_set(secilecek)
        self.oda_tablo.tree.see(secilecek)
        self._tablodan_oda_secildi()

    def _tablodan_oda_secildi(self):
        """Tabloda seçilen odanın görsellerini ve bilgilerini gösterir."""
        secili_no = self.oda_tablo.secili_id()
        if secili_no is None:
            return
        try:
            oda = self.app.otel.oda_bul(secili_no)
        except OtelHatasi:
            self.oda_galeri.temizle()
            self.oda_bilgi_lbl.config(text="")
            return

        self.oda_galeri.goster(oda.tip)
        self.oda_bilgi_lbl.config(
            text=t(
                "tum_odalar_bilgi",
                no=oda.no,
                tip=oda_tipi_metni(oda.tip),
                kapasite=oda.kapasite,
                fiyat=para_formatla(oda.fiyat),
            )
        )

    # ------------------------------------------------------------------
    # Yapay Zekâ Asistanı Çekmece Kontrolü
    # ------------------------------------------------------------------
    def _chatbot_boyut_hesapla(self):
        genislik = self.winfo_width()
        yukseklik = self.winfo_height()
        if genislik <= 1 or yukseklik <= 1:
            return 430, 560
        panel_w = min(430, max(320, genislik - 48))
        panel_h = min(560, max(340, yukseklik - 104))
        return panel_w, panel_h

    def _on_musteri_configure(self, _event=None):
        if self._chatbot_acik and self.chatbot_panel is not None:
            panel_w, panel_h = self._chatbot_boyut_hesapla()
            self.chatbot_panel.place_configure(width=panel_w, height=panel_h)

    def asistani_ac(self):
        """Yapay zekâ asistanı panelini (ilk seferde oluşturarak) sağ altta açar."""
        if self.chatbot_panel is None:
            self.chatbot_panel = ChatbotPanel(
                self,
                otel=self.app.otel,
                on_kapat=self.asistani_kapat,
            )
        panel_w, panel_h = self._chatbot_boyut_hesapla()
        self.chatbot_panel.place(
            relx=1.0,
            rely=1.0,
            x=-24,
            y=-72,
            anchor="se",
            width=panel_w,
            height=panel_h,
        )
        self.chatbot_panel.tkraise()
        self.btn_asistan_fab.tkraise()
        self._chatbot_acik = True
        self.btn_asistan_fab.config(
            text=t("asistan_kapat"),
            bg=RENK["panel_bg"],
            fg=RENK["bronz_acik"],
        )
        hover_bagla(
            self.btn_asistan_fab,
            RENK["panel_bg"],
            RENK["kart_koyu"],
            normal_fg=RENK["bronz_acik"],
            hover_fg=RENK["bronz_acik"],
        )
        self.chatbot_panel.odaklan()

    def asistani_kapat(self):
        """Asistan panelini gizler."""
        self._chatbot_acik = False
        try:
            if (
                self.chatbot_panel is not None
                and self.chatbot_panel.winfo_exists()
                and self.chatbot_panel.winfo_manager()
            ):
                self.chatbot_panel.place_forget()
            if self.btn_asistan_fab.winfo_exists():
                self.btn_asistan_fab.config(
                    text=t("asistan_ac"),
                    bg=RENK["marka"],
                    fg=RENK["marka_fg"],
                )
                hover_bagla(
                    self.btn_asistan_fab,
                    RENK["marka"],
                    RENK["marka_hover"],
                    normal_fg=RENK["marka_fg"],
                    hover_fg=RENK["marka_fg"],
                )
        except tk.TclError:
            pass

    def asistani_ac_kapat(self):
        """Asistan paneli açıksa kapatır, kapalıysa açar."""
        if self._chatbot_acik:
            self.asistani_kapat()
        else:
            self.asistani_ac()

    # ------------------------------------------------------------------
    # Yaşam Döngüsü
    # ------------------------------------------------------------------
    def _on_destroy(self, event):
        if event.widget is self:
            self.gizlendi()

    def _en_buyuk_kapasite(self):
        """Kişi sayısı kutusunun üst sınırı: oteldeki en büyük odanın kapasitesi."""
        return max((oda.kapasite for oda in self.app.otel.odalari_getir()), default=1)

    def yenile(self):
        """Sayfa her açıldığında animasyonları başlatır ve açık sekmeyi günceller."""
        self.kisi_spin.config(to=self._en_buyuk_kapasite())
        self.hero.baslat()
        self._yorum_oto_baslat()
        if self._calisma_alani_acik and self._cekmece_acik and self.aktif_sekme == "rez":
            self.viewport.baslat()
            self.viewport.refresh_current_view()
        if self.aktif_sekme == "odalar":
            self._oda_tablosunu_doldur()
        self.oturum_degisti()

    def gizlendi(self):
        """Sayfa gizlenince takvimi kapatır ve tüm animasyonları durdurur."""
        self._takvim_kapat()
        for anim_id_attr in ("_scroll_anim_id", "_arama_vurgu_id"):
            anim_id = getattr(self, anim_id_attr, None)
            if anim_id is not None:
                try:
                    self.after_cancel(anim_id)
                except tk.TclError:
                    pass
                setattr(self, anim_id_attr, None)
        self._yorum_oto_durdur()
        if hasattr(self, "chatbot_panel"):
            self.asistani_kapat()
        self.hero.durdur()
        self.viewport.durdur()
