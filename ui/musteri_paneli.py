import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from models.musteri import Musteri
from ui.chatbot_panel import ChatbotPanel
from ui.galeri import GaleriCarousel, HeroBanner
from ui.ortak import RENK, OdaGaleri, Sayfa, Tablo, para_formatla
from ui.sahne3d import HotelViewport3D


class MusteriPaneli(Sayfa):
    """Web sitesi tarzında kaydırılabilir Müşteri Portalı:
    1) Tam genişlik yumuşak animasyonlu Hero arka planı
    2) 3'lü Coverflow fotoğraf galerisi (ortadaki büyük, yanlar küçük)
    3) Aşağı kaydırınca rezervasyon merkezi + butonun altında açılan Kat Planı 3D paneli
    """

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])

        self.secili_oda = None
        self.aktif_giris = None
        self.aktif_cikis = None
        self.aktif_kisi = 2
        self.aktif_sekme = "rez"
        self.sorgulanan_rez = None
        self._scroll_anim_id = None
        self._cekmece_acik = False
        self._chatbot_acik = False

        self._build_ui()
        self.bind("<Destroy>", self._on_destroy)

    def _build_ui(self):
        # Ana kaydırılabilir web tuvali + dikey scrollbar
        self.page_canvas = tk.Canvas(self, bg=RENK["acik_bg"], highlightthickness=0)
        self.vbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.page_canvas.yview)
        self.page_canvas.configure(yscrollcommand=self.vbar.set)

        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.page_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.icerik = tk.Frame(self.page_canvas, bg=RENK["acik_bg"])
        self.icerik_win = self.page_canvas.create_window((0, 0), window=self.icerik, anchor="nw")

        self.icerik.bind("<Configure>", self._on_icerik_configure)
        self.page_canvas.bind("<Configure>", self._on_canvas_configure)

        # 1. Üst Kapak (Hero Banner — arka planda dönen otel fotoğrafları)
        self.hero = HeroBanner(
            self.icerik,
            on_scroll_rez=self.kaydir_rezervasyon,
            on_scroll_galeri=self.kaydir_galeri,
        )
        self.hero.pack(fill=tk.X)

        # 2. 3'lü Coverflow Fotoğraf Vitrini
        self.galeri = GaleriCarousel(self.icerik)
        self.galeri.pack(fill=tk.X)

        # İnce ayırıcı şerit
        tk.Frame(self.icerik, bg=RENK["kenarlik"], height=1).pack(fill=tk.X, padx=60, pady=(4, 24))

        # 3. Rezervasyon & İşlemler Merkezi (Ortalanmış Ferah Beyaz Kart)
        self.rez_bolumu = tk.Frame(self.icerik, bg=RENK["acik_bg"], padx=24, pady=6)
        self.rez_bolumu.pack(fill=tk.X)

        merkez_kart = tk.Frame(
            self.rez_bolumu,
            bg=RENK["beyaz"],
            highlightbackground=RENK["kenarlik"],
            highlightthickness=1,
        )
        merkez_kart.pack(fill=tk.X, padx=40, pady=(0, 24))

        # Kart Başlığı & Sekme Butonları
        ust_bar = tk.Frame(merkez_kart, bg=RENK["panel_bg"], padx=20, pady=14)
        ust_bar.pack(fill=tk.X)

        tk.Label(
            ust_bar,
            text="Online Rezervasyon & Oda Seçimi",
            bg=RENK["panel_bg"],
            fg=RENK["beyaz"],
            font=("Segoe UI", 14, "bold"),
        ).pack(side=tk.LEFT)

        sekme_kutu = tk.Frame(ust_bar, bg=RENK["panel_bg"])
        sekme_kutu.pack(side=tk.RIGHT)

        self.sekme_btnleri = {}
        for key, etiket in (
            ("rez", "🛎️ Rezervasyon Yap"),
            ("sorgu", "📋 Rezervasyonlarım"),
            ("odalar", "🛏️ Tüm Odalar"),
        ):
            btn = tk.Button(
                sekme_kutu,
                text=etiket,
                command=lambda k=key: self._sekme_degistir(k),
                relief=tk.FLAT,
                padx=14,
                pady=6,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            btn.pack(side=tk.LEFT, padx=4)
            self.sekme_btnleri[key] = btn

        self.sekme_icerik = tk.Frame(merkez_kart, bg=RENK["beyaz"], padx=24, pady=20)
        self.sekme_icerik.pack(fill=tk.BOTH, expand=True)

        self.sekme_frameleri = {
            "rez": self._build_rez_sekmesi(self.sekme_icerik),
            "sorgu": self._build_sorgu_sekmesi(self.sekme_icerik),
            "odalar": self._build_odalar_sekmesi(self.sekme_icerik),
        }
        self._sekme_degistir("rez")

        # 4. Sakin Footer
        footer = tk.Frame(self.icerik, bg=RENK["koyu_bg"], pady=18)
        footer.pack(fill=tk.X, pady=(10, 0))
        tk.Label(
            footer,
            text="✦ GRAND HORIZON RESORT & SPA  •  Güvenli Rezervasyon & 7/24 Resepsiyon",
            bg=RENK["koyu_bg"],
            fg="#94A3B8",
            font=("Segoe UI", 9),
        ).pack()

        # Akıllı MouseWheel bağlaması
        self.page_canvas.bind_all("<MouseWheel>", self._on_global_mousewheel)
        self.page_canvas.bind_all("<Button-4>", self._on_global_mousewheel)
        self.page_canvas.bind_all("<Button-5>", self._on_global_mousewheel)

        # Sağ alt yüzen Yapay Zekâ Asistanı butonu ve açılır sohbet paneli
        self.btn_asistan_fab = tk.Button(
            self,
            text="✦ AI Asistan",
            command=self.asistani_ac_kapat,
            bg=RENK["altin"],
            fg=RENK["koyu_bg"],
            activebackground=RENK["altin_parlak"],
            activeforeground=RENK["koyu_bg"],
            relief=tk.RAISED,
            bd=1,
            padx=16,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.btn_asistan_fab.place(relx=1.0, rely=1.0, x=-24, y=-20, anchor="se")

        self.chatbot_panel = None
        self.bind("<Configure>", self._on_musteri_configure)

    # ------------------------------------------------------------------
    # Sekme 1: Rezervasyon Yap + Butonun Altında Açılan Kat Planı Paneli
    # ------------------------------------------------------------------
    def _build_rez_sekmesi(self, ebeveyn):
        frame = tk.Frame(ebeveyn, bg=RENK["beyaz"])

        yarin = date.today() + timedelta(days=1)
        uc_gun = yarin + timedelta(days=2)

        # Yatay 4 sütunlu ferah tarih & kişi satırı
        kriter_kutu = tk.LabelFrame(
            frame,
            text=" 1. Konaklama Tarihleri ve Kişi Sayısı ",
            bg="#FAF8F5",
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=12,
            bd=1,
            relief=tk.SOLID,
        )
        kriter_kutu.pack(fill=tk.X, pady=(0, 12))

        for c in range(4):
            kriter_kutu.grid_columnconfigure(c, weight=1)

        tk.Label(kriter_kutu, text="Giriş Tarihi (GG.AA.YYYY)", bg="#FAF8F5", fg=RENK["ikincil"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=0, sticky="w", padx=6
        )
        tk.Label(kriter_kutu, text="Çıkış Tarihi (GG.AA.YYYY)", bg="#FAF8F5", fg=RENK["ikincil"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=1, sticky="w", padx=6
        )
        tk.Label(kriter_kutu, text="Kalınacak Gün", bg="#FAF8F5", fg=RENK["ikincil"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=2, sticky="w", padx=6
        )
        tk.Label(kriter_kutu, text="Kalacak Kişi Sayısı", bg="#FAF8F5", fg=RENK["ikincil"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=3, sticky="w", padx=6
        )

        self.giris_var = tk.StringVar(value=yarin.strftime(config.EKRAN_TARIH_FORMATI))
        self.giris_entry = tk.Entry(kriter_kutu, textvariable=self.giris_var, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.giris_entry.grid(row=1, column=0, sticky="ew", padx=6, pady=(4, 0), ipady=4)

        self.cikis_var = tk.StringVar(value=uc_gun.strftime(config.EKRAN_TARIH_FORMATI))
        self.cikis_entry = tk.Entry(kriter_kutu, textvariable=self.cikis_var, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.cikis_entry.grid(row=1, column=1, sticky="ew", padx=6, pady=(4, 0), ipady=4)

        self.gece_lbl = tk.Label(
            kriter_kutu,
            text="2 Gece",
            bg="#E2E8F0",
            fg=RENK["metin"],
            font=("Segoe UI", 10, "bold"),
            relief=tk.SOLID,
            bd=1,
            anchor="w",
            padx=8,
            pady=4,
        )
        self.gece_lbl.grid(row=1, column=2, sticky="ew", padx=6, pady=(4, 0))

        self.kisi_var = tk.StringVar(value="2")
        self.kisi_spin = tk.Spinbox(
            kriter_kutu,
            from_=1,
            to=self._en_buyuk_kapasite(),
            textvariable=self.kisi_var,
            font=("Segoe UI", 10),
            relief=tk.SOLID,
            bd=1,
        )
        self.kisi_spin.grid(row=1, column=3, sticky="ew", padx=6, pady=(4, 0), ipady=4)

        self.giris_entry.bind("<KeyRelease>", lambda _e: self._gun_sayisini_guncelle())
        self.giris_entry.bind("<FocusOut>", lambda _e: self._gun_sayisini_guncelle())
        self.cikis_entry.bind("<KeyRelease>", lambda _e: self._gun_sayisini_guncelle())
        self.cikis_entry.bind("<FocusOut>", lambda _e: self._gun_sayisini_guncelle())

        # Oda Seçimi Butonu
        self.btn_oda_sec = tk.Button(
            frame,
            text="🗺️ Kalınacak Oda Seçimi (Kat Planını Aç)",
            command=self.oda_secimini_ac,
            bg=RENK["altin"],
            fg="#0F172A",
            activebackground=RENK["altin_parlak"],
            relief=tk.FLAT,
            pady=11,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.btn_oda_sec.pack(fill=tk.X, pady=(0, 8))

        # Butonun HEMEN ALTINDA Açılan Kat Planı Paneli (Başlangıçta gizli!)
        self.kat_plani_cekmece = tk.Frame(
            frame,
            bg="#0F172A",
            highlightbackground=RENK["altin"],
            highlightthickness=2,
        )
        cekmece_ust = tk.Frame(self.kat_plani_cekmece, bg="#0F172A", padx=12, pady=7)
        cekmece_ust.pack(fill=tk.X)

        self.cekmece_baslik_lbl = tk.Label(
            cekmece_ust,
            text="İnteraktif Kat Planı — Müsait (yeşil/altın) bir odaya tıklayarak seçin",
            bg="#0F172A",
            fg=RENK["altin_parlak"],
            font=("Segoe UI", 9, "bold"),
        )
        self.cekmece_baslik_lbl.pack(side=tk.LEFT)

        tk.Button(
            cekmece_ust,
            text="✕ Paneli Kapat",
            command=self.kat_planini_kapat,
            bg="#334155",
            fg="#F8FAFC",
            relief=tk.FLAT,
            padx=10,
            pady=3,
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        vp_kutu = tk.Frame(self.kat_plani_cekmece, height=470, bg="#0F172A")
        vp_kutu.pack(fill=tk.X, expand=False)
        vp_kutu.pack_propagate(False)

        self.viewport = HotelViewport3D(
            vp_kutu,
            self.app.otel,
            on_room_selected=self._oda_secildi,
            allow_exterior=False,
        )
        self.viewport.pack(fill=tk.BOTH, expand=True)
        # Başlangıçta çekmece kapalı olduğu için döngüyü beklemeye al
        self.viewport.durdur()

        # 2. Seçili Oda ve Ücret Özeti
        self.ozet_kart = tk.LabelFrame(
            frame,
            text=" 2. Seçili Oda ve Ücret Özeti ",
            bg="#FAF8F5",
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=10,
            bd=1,
            relief=tk.SOLID,
        )
        self.ozet_kart.pack(fill=tk.X, pady=(6, 12))

        # Seçilen odanın fotoğrafları (küçük boy). Oda seçilene kadar gizli.
        self.ozet_galeri = OdaGaleri(self.ozet_kart, genislik=200, yukseklik=125, bg="#FAF8F5", kucult=2)

        self.secim_durum_lbl = tk.Label(
            self.ozet_kart,
            text="Henüz oda seçilmedi. Yukarıdaki 'Kalınacak Oda Seçimi' butonuna tıklayarak kat planını açın.",
            bg="#FAF8F5",
            fg=RENK["ikincil"],
            justify=tk.LEFT,
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.secim_durum_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.btn_oda_degistir = tk.Button(
            self.ozet_kart,
            text="Odayı Değiştir",
            command=self.oda_secimini_ac,
            bg="#E2E8F0",
            fg=RENK["metin"],
            relief=tk.FLAT,
            padx=10,
            pady=5,
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        )

        # 3. Misafir Bilgileri (3 sütunlu ferah yerleşim)
        misafir_kart = tk.LabelFrame(
            frame,
            text=" 3. Misafir Bilgileri ",
            bg="#FAF8F5",
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=12,
            bd=1,
            relief=tk.SOLID,
        )
        misafir_kart.pack(fill=tk.X, pady=(0, 12))
        for c in range(3):
            misafir_kart.grid_columnconfigure(c, weight=1)

        tk.Label(misafir_kart, text="Ad", bg="#FAF8F5", fg=RENK["ikincil"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=0, sticky="w", padx=6
        )
        tk.Label(misafir_kart, text="Soyad", bg="#FAF8F5", fg=RENK["ikincil"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=1, sticky="w", padx=6
        )
        tk.Label(misafir_kart, text="Telefon (05xx...)", bg="#FAF8F5", fg=RENK["ikincil"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=2, sticky="w", padx=6
        )

        self.ad_entry = tk.Entry(misafir_kart, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.ad_entry.grid(row=1, column=0, sticky="ew", padx=6, pady=(4, 0), ipady=4)

        self.soyad_entry = tk.Entry(misafir_kart, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.soyad_entry.grid(row=1, column=1, sticky="ew", padx=6, pady=(4, 0), ipady=4)

        self.tel_entry = tk.Entry(misafir_kart, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.tel_entry.grid(row=1, column=2, sticky="ew", padx=6, pady=(4, 0), ipady=4)

        # Misafir bilgileri giriş yapılan hesaptan gelir, elle değiştirilemez
        for entry in (self.ad_entry, self.soyad_entry, self.tel_entry):
            entry.config(state="readonly", readonlybackground="#F1F5F9")

        self.hesap_bilgi_lbl = tk.Label(
            misafir_kart,
            text="",
            bg="#FAF8F5",
            fg=RENK["ikincil"],
            font=("Segoe UI", 9),
            anchor="w",
            justify=tk.LEFT,
        )
        self.hesap_bilgi_lbl.grid(row=2, column=0, columnspan=2, sticky="w", padx=6, pady=(10, 0))

        self.btn_hesaba_git = tk.Button(
            misafir_kart,
            text="👤 Giriş Yap / Kayıt Ol",
            command=lambda: self.app.goster("musteri_giris"),
            bg=RENK["panel_bg"],
            fg="white",
            activebackground=RENK["kart_koyu"],
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=5,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.btn_hesaba_git.grid(row=2, column=2, sticky="e", padx=6, pady=(10, 0))

        self.btn_tamamla = tk.Button(
            frame,
            text="✅ Rezervasyonu Tamamla",
            command=self._rezervasyon_tamamla,
            bg="#0F766E",
            fg="white",
            activebackground="#115E59",
            activeforeground="white",
            relief=tk.FLAT,
            pady=11,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.btn_tamamla.pack(fill=tk.X)

        return frame

    # ------------------------------------------------------------------
    # Sekme 2: Rezervasyonlarım (yalnızca giriş yapmış müşterinin kendi kayıtları)
    # ------------------------------------------------------------------
    def _build_sorgu_sekmesi(self, ebeveyn):
        frame = tk.Frame(ebeveyn, bg=RENK["beyaz"])

        # a) Giriş yapılmamışken gösterilen bilgi kutusu
        self.rezlerim_girissiz = tk.Frame(
            frame, bg="#FAF8F5", padx=20, pady=24, highlightbackground=RENK["kenarlik"], highlightthickness=1
        )
        tk.Label(
            self.rezlerim_girissiz,
            text="Rezervasyonlarınızı görmek ve iptal etmek için giriş yapın.",
            bg="#FAF8F5",
            fg=RENK["metin"],
            font=("Segoe UI", 11, "bold"),
        ).pack()
        tk.Label(
            self.rezlerim_girissiz,
            text="Güvenliğiniz için rezervasyonlar yalnızca sahibinin hesabından görüntülenip iptal edilebilir.",
            bg="#FAF8F5",
            fg=RENK["ikincil"],
            font=("Segoe UI", 9),
        ).pack(pady=(4, 12))
        tk.Button(
            self.rezlerim_girissiz,
            text="👤 Giriş Yap / Kayıt Ol",
            command=lambda: self.app.goster("musteri_giris"),
            bg=RENK["altin"],
            fg="#0F172A",
            activebackground=RENK["altin_parlak"],
            relief=tk.FLAT,
            padx=18,
            pady=7,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack()

        # b) Giriş yapılmışken: rezervasyon tablosu + detay + iptal
        self.rezlerim_girisli = tk.Frame(frame, bg=RENK["beyaz"])

        self.rezlerim_baslik_lbl = tk.Label(
            self.rezlerim_girisli, text="", bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 10, "bold"), anchor="w"
        )
        self.rezlerim_baslik_lbl.pack(fill=tk.X, pady=(0, 8))

        self.rez_tablo = Tablo(
            self.rezlerim_girisli,
            sutunlar=[
                ("no", "Rez. No"),
                ("oda", "Oda"),
                ("giris", "Giriş"),
                ("cikis", "Çıkış"),
                ("kisi", "Kişi"),
                ("toplam", "Toplam"),
                ("durum", "Durum"),
            ],
            genislikler=[90, 150, 100, 100, 60, 110, 80],
            yukseklik=6,
        )
        self.rez_tablo.pack(fill=tk.X)
        self.rez_tablo.tree.bind("<<TreeviewSelect>>", lambda _e: self._rez_secildi())

        self.sorgu_detay_lbl = tk.Label(
            self.rezlerim_girisli,
            text="Ayrıntı ve iptal için listeden bir rezervasyon seçin.",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            justify=tk.LEFT,
            font=("Segoe UI", 10),
            anchor="w",
        )
        self.sorgu_detay_lbl.pack(fill=tk.X, pady=(10, 10))

        self.btn_iptal = tk.Button(
            self.rezlerim_girisli,
            text="❌ Seçili Rezervasyonu İptal Et",
            command=self._rez_iptal_et,
            bg="#DC2626",
            fg="white",
            relief=tk.FLAT,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            state=tk.DISABLED,
        )
        self.btn_iptal.pack(fill=tk.X)

        return frame

    # ------------------------------------------------------------------
    # Sekme 3: Tüm Odalar
    # ------------------------------------------------------------------
    def _build_odalar_sekmesi(self, ebeveyn):
        frame = tk.Frame(ebeveyn, bg=RENK["beyaz"])

        ust = tk.Frame(frame, bg=RENK["beyaz"])
        ust.pack(fill=tk.X, pady=(0, 10))

        tk.Label(ust, text="Oda Tipi Filtresi:", bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 9, "bold")).pack(
            side=tk.LEFT, padx=(0, 10)
        )
        self.tip_var = tk.StringVar(value="Tümü")
        self.tip_combo = ttk.Combobox(
            ust,
            textvariable=self.tip_var,
            values=["Tümü"] + list(config.ODA_TIPLERI),
            state="readonly",
            width=22,
        )
        self.tip_combo.pack(side=tk.LEFT)
        self.tip_combo.bind("<<ComboboxSelected>>", lambda _e: self._oda_tablosunu_doldur())

        # Solda oda tablosu, sağda seçilen odanın görsel galerisi ve bilgileri
        govde = tk.Frame(frame, bg=RENK["beyaz"])
        govde.pack(fill=tk.BOTH, expand=True)

        # Galeri önce yerleştirilir: pencere küçülünce sabit boyutlu galeri değil, tablo daralır
        detay_kart = tk.LabelFrame(
            govde,
            text=" Oda Görselleri ",
            bg="#FAF8F5",
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=10,
            bd=1,
            relief=tk.SOLID,
        )
        detay_kart.pack(side=tk.RIGHT, fill=tk.Y, padx=(16, 0))

        self.oda_galeri = OdaGaleri(detay_kart, bg="#FAF8F5")
        self.oda_galeri.pack()

        self.oda_bilgi_lbl = tk.Label(
            detay_kart,
            text="",
            bg="#FAF8F5",
            fg=RENK["metin"],
            font=("Segoe UI", 10, "bold"),
            justify=tk.LEFT,
            anchor="w",
        )
        self.oda_bilgi_lbl.pack(fill=tk.X, pady=(10, 0))

        self.oda_tablo = Tablo(
            govde,
            sutunlar=[
                ("no", "Oda No"),
                ("tip", "Oda Tipi"),
                ("kapasite", "Kapasite"),
                ("fiyat", "Gecelik Fiyat"),
            ],
            genislikler=[70, 130, 90, 110],
            yukseklik=12,
        )
        self.oda_tablo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.oda_tablo.tree.bind("<<TreeviewSelect>>", lambda _e: self._tablodan_oda_secildi())

        return frame

    # ------------------------------------------------------------------
    # Kaydırma ve Çekmece Mantığı
    # ------------------------------------------------------------------
    def _on_icerik_configure(self, _event=None):
        self.page_canvas.configure(scrollregion=self.page_canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.page_canvas.itemconfigure(self.icerik_win, width=event.width)

    def _widget_in_subtree(self, widget, ancestor):
        w = widget
        while w is not None:
            if w is ancestor:
                return True
            w = getattr(w, "master", None)
        return False

    def _on_global_mousewheel(self, event):
        # Başka bir sayfadaysak (admin vb.) web sayfasını kaydırma
        if getattr(self.app, "aktif_sayfa_adi", None) != "musteri":
            return
        # Fare AI asistan paneli üzerindeyse sohbet alanını kaydır, arka planı kaydırma
        if self._chatbot_acik and self.chatbot_panel is not None and self._widget_in_subtree(event.widget, self.chatbot_panel):
            if getattr(event, "num", None) == 4:
                self.chatbot_panel.kaydir(-1)
            elif getattr(event, "num", None) == 5:
                self.chatbot_panel.kaydir(1)
            elif getattr(event, "delta", 0):
                self.chatbot_panel.kaydir(int(-1 * (event.delta / 120)))
            return
        # Fare kat planı 3D canvas'ı üzerindeyse page scroll yapma (3D zoom çalışsın)
        if self._cekmece_acik and self._widget_in_subtree(event.widget, self.viewport.canvas):
            return
        if getattr(event, "num", None) in (4, 5) and self._widget_in_subtree(event.widget, self.oda_tablo):
            return
        if getattr(event, "num", None) == 4:
            self.page_canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", None) == 5:
            self.page_canvas.yview_scroll(1, "units")
        elif getattr(event, "delta", 0):
            self.page_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def smooth_scroll_to(self, hedef_widget):
        self.update_idletasks()
        bbox = self.page_canvas.bbox("all")
        if not bbox:
            return
        toplam_h = max(1, bbox[3] - bbox[1])
        gorunen_h = max(1, self.page_canvas.winfo_height())
        max_scroll = max(1, toplam_h - gorunen_h)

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
            if i >= adimlar:
                self.page_canvas.yview_moveto(hedef_frac)
                self._scroll_anim_id = None
                return
            t = i / adimlar
            ease = 1.0 - (1.0 - t) ** 3
            self.page_canvas.yview_moveto(mevcut_frac + (hedef_frac - mevcut_frac) * ease)
            self._scroll_anim_id = self.after(18, lambda: step(i + 1))

        step(1)

    def kaydir_galeri(self):
        self.smooth_scroll_to(self.galeri)

    def kaydir_rezervasyon(self):
        self._sekme_degistir("rez")
        self.smooth_scroll_to(self.rez_bolumu)

    def kaydir_sorgula(self):
        self._sekme_degistir("sorgu")
        self.smooth_scroll_to(self.rez_bolumu)

    def _sekme_degistir(self, sekme):
        self.aktif_sekme = sekme
        for k, f in self.sekme_frameleri.items():
            if k == sekme:
                f.pack(fill=tk.BOTH, expand=True)
            else:
                f.pack_forget()

        for k, btn in self.sekme_btnleri.items():
            if k == sekme:
                btn.config(bg=RENK["altin"], fg="#0F172A")
            else:
                btn.config(bg=RENK["kart_koyu"], fg="#F8FAFC")

        if sekme == "odalar":
            self._oda_tablosunu_doldur()
        self.after_idle(self._on_icerik_configure)

    # ------------------------------------------------------------------
    # Tarih, Kat Planı Çekmecesi ve Rezervasyon İşlemleri
    # ------------------------------------------------------------------
    def _gun_sayisini_guncelle(self):
        try:
            giris = dogrulama.tarih_coz(self.giris_var.get())
            cikis = dogrulama.tarih_coz(self.cikis_var.get())
            fark = (cikis - giris).days
            if fark > 0:
                self.gece_lbl.config(text=f"{fark} Gece", fg=RENK["metin"])
            else:
                self.gece_lbl.config(text="Geçersiz aralık", fg="#991B1B")
        except OtelHatasi:
            self.gece_lbl.config(text="-", fg=RENK["ikincil"])

    def _parametreleri_dogrula(self):
        giris = dogrulama.tarih_coz(self.giris_var.get())
        cikis = dogrulama.tarih_coz(self.cikis_var.get())
        giris, cikis = dogrulama.tarih_araligi_dogrula(giris, cikis, gecmise_izin=False)
        kisi = dogrulama.pozitif_tamsayi(self.kisi_var.get(), "Kişi sayısı")
        self._gun_sayisini_guncelle()
        return giris, cikis, kisi

    def oda_secimini_ac(self):
        """Tarih ve kişi bilgisini doğrular; butonun hemen altındaki Kat Planı panelini açar."""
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

        if not self.kat_plani_cekmece.winfo_manager():
            self.kat_plani_cekmece.pack(fill=tk.X, pady=(0, 10), before=self.ozet_kart)
        self._cekmece_acik = True
        self.viewport.baslat()

        toplam_oda = len(self.app.otel.odalar)
        if uygunlar:
            ilk_kat = max(1, uygunlar[0].no // 100)
            self.cekmece_baslik_lbl.config(
                text=f"İnteraktif Kat Planı ({len(uygunlar)}/{toplam_oda} oda uygun) — Müsait odaya tıklayın"
            )
            self.secim_durum_lbl.config(
                text=f"{len(uygunlar)} / {toplam_oda} oda uygun. Yukarıdaki kat planından yeşil/altın bir odaya tıklayın.",
                fg="#065F46",
            )
        else:
            ilk_kat = 1
            self.cekmece_baslik_lbl.config(text="Uygun Oda Bulunamadı — Katları inceleyebilirsiniz")
            self.secim_durum_lbl.config(
                text="Seçilen tarih ve kişi sayısı için uygun boş oda bulunamadı.",
                fg="#991B1B",
            )

        self.viewport.show_floor_plan(giris, cikis, kisi, kat=ilk_kat, animate=False)
        self.after_idle(self._on_icerik_configure)

    def kat_planini_kapat(self):
        self._cekmece_acik = False
        self.viewport.durdur()
        if self.kat_plani_cekmece.winfo_manager():
            self.kat_plani_cekmece.pack_forget()
        self.after_idle(self._on_icerik_configure)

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
        self.cekmece_baslik_lbl.config(text=f"Seçilen Oda: {oda.no} ({oda.tip}) — 3D İç Görünüm")

        self.secim_durum_lbl.config(
            text=(
                f"Seçili Oda: {onizleme['oda_no']} ({onizleme['oda_tipi']})  •  "
                f"{oda.kapasite} Kişi  •  {onizleme['gece']} Gece\n"
                f"Gecelik: {para_formatla(onizleme['gecelik_fiyat'])}  •  Toplam Tutar: {para_formatla(onizleme['toplam'])}"
            ),
            fg=RENK["metin"],
        )
        if not self.btn_oda_degistir.winfo_manager():
            self.btn_oda_degistir.pack(side=tk.RIGHT, padx=(10, 0))
        self._ozet_galeriyi_goster(oda)

    def _ozet_galeriyi_goster(self, oda):
        """Seçilen odanın fotoğraflarını ücret özetinin solunda gösterir."""
        self.ozet_galeri.goster(oda.tip)
        if not self.ozet_galeri.winfo_manager():
            self.ozet_galeri.pack(side=tk.LEFT, padx=(0, 16), before=self.secim_durum_lbl)
        self.after_idle(self._on_icerik_configure)

    def _ozet_galeriyi_gizle(self):
        if self.ozet_galeri.winfo_manager():
            self.ozet_galeri.pack_forget()
            self.after_idle(self._on_icerik_configure)

    def _rezervasyon_tamamla(self):
        if self.secili_oda is None:
            messagebox.showwarning(
                "Oda Seçilmedi",
                "Lütfen önce 'Kalınacak Oda Seçimi' butonuna basıp kat planından boş bir oda seçin.",
            )
            return

        kullanici = self.app.hesap.aktif_kullanici
        if kullanici is None:
            # Seçilen oda ve tarihler sayfada kalır; giriş yapınca kaldığı yerden devam eder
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
            f"Tarihler: {giris.strftime(config.EKRAN_TARIH_FORMATI)} → {cikis.strftime(config.EKRAN_TARIH_FORMATI)} ({onizleme['gece']} gece)\n"
            f"Kişi: {kisi}\n"
            f"Toplam Tutar: {para_formatla(onizleme['toplam'])}\n\n"
            "Rezervasyonu onaylıyor musunuz?",
        )
        if not onay:
            return

        try:
            # Hesap başına aktif rezervasyon sınırı burada (core katmanında) kontrol edilir
            rez = self.app.otel.hesap_ile_rezervasyon_olustur(kullanici, self.secili_oda.no, giris, cikis, kisi)
        except OtelHatasi as e:
            messagebox.showerror("Rezervasyon Hatası", str(e))
            return

        messagebox.showinfo(
            "Rezervasyon Oluşturuldu",
            f"Rezervasyonunuz başarıyla kaydedildi!\n\n"
            f"Rezervasyon No: {rez.no}\n"
            f"Oda: {rez.oda_no}\n"
            f"Toplam Ücret: {para_formatla(rez.toplam)}\n\n"
            "Rezervasyonlarınızı üst menüdeki 'Rezervasyonlarım' bölümünden görebilirsiniz.",
        )

        self.secili_oda = None
        if self.btn_oda_degistir.winfo_manager():
            self.btn_oda_degistir.pack_forget()
        self._ozet_galeriyi_gizle()
        self.secim_durum_lbl.config(
            text=f"Son rezervasyon ({rez.no}) kaydedildi. Yeni oda seçimi yapabilirsiniz.",
            fg="#065F46",
        )
        if self._cekmece_acik:
            self.viewport.refresh_current_view()
        self.oturum_degisti()

    # ------------------------------------------------------------------
    # Müşteri Hesabı, Rezervasyonlarım ve Tüm Odalar Yardımcıları
    # ------------------------------------------------------------------
    def oturum_degisti(self):
        """Giriş/çıkış olduğunda misafir bilgilerini ve Rezervasyonlarım sekmesini günceller."""
        kullanici = self.app.hesap.aktif_kullanici
        degerler = (kullanici.ad, kullanici.soyad, kullanici.telefon) if kullanici else ("", "", "")
        for entry, deger in zip((self.ad_entry, self.soyad_entry, self.tel_entry), degerler):
            entry.config(state=tk.NORMAL)
            entry.delete(0, tk.END)
            entry.insert(0, deger)
            entry.config(state="readonly")

        if kullanici is None:
            self.hesap_bilgi_lbl.config(
                text="Rezervasyon yapmak için giriş yapın. Bilgileriniz hesabınızdan otomatik doldurulur.",
                fg="#B45309",
            )
            self.btn_hesaba_git.grid()
            self.rezlerim_girisli.pack_forget()
            self.rezlerim_girissiz.pack(fill=tk.X)
            self.sorgulanan_rez = None
            return

        aktif = self.app.otel.aktif_rezervasyon_sayisi(kullanici)
        sinir = config.HESAP_BASINA_AKTIF_REZ_SINIRI
        self.hesap_bilgi_lbl.config(
            text=f"Rezervasyon {kullanici.tam_ad} adına yapılacak.  •  Aktif rezervasyon hakkı: {aktif} / {sinir}",
            fg="#065F46" if aktif < sinir else "#991B1B",
        )
        self.btn_hesaba_git.grid_remove()
        self.rezlerim_girissiz.pack_forget()
        self.rezlerim_girisli.pack(fill=tk.X)
        self._rezervasyonlarimi_doldur()

    def _rezervasyonlarimi_doldur(self):
        kullanici = self.app.hesap.aktif_kullanici
        if kullanici is None:
            return
        rezler = self.app.otel.kullanici_rezervasyonlari(kullanici)
        onceki = self.rez_tablo.secili_id()
        satirlar = []
        for r in rezler:
            try:
                oda_metni = f"{r.oda_no} - {self.app.otel.oda_bul(r.oda_no).tip}"
            except OtelHatasi:
                oda_metni = str(r.oda_no)            # oda sonradan silinmiş olabilir
            satirlar.append((r.no, (
                r.no, oda_metni,
                r.giris.strftime(config.EKRAN_TARIH_FORMATI), r.cikis.strftime(config.EKRAN_TARIH_FORMATI),
                r.kisi, para_formatla(r.toplam), r.durum,
            )))
        self.rez_tablo.doldur(satirlar)
        self.rezlerim_baslik_lbl.config(text=f"{kullanici.tam_ad} - {len(rezler)} rezervasyon")
        if onceki and onceki in [s[0] for s in satirlar]:
            self.rez_tablo.tree.selection_set(onceki)
        self._rez_secildi()

    def _rez_secildi(self):
        """Tablodan seçilen rezervasyonun ayrıntısını gösterir, iptal butonunu ayarlar."""
        rez_no = self.rez_tablo.secili_id()
        if rez_no is None:
            self.sorgulanan_rez = None
            self.btn_iptal.config(state=tk.DISABLED)
            self.sorgu_detay_lbl.config(text="Ayrıntı ve iptal için listeden bir rezervasyon seçin.", fg=RENK["ikincil"])
            return
        try:
            rez = self.app.otel.rezervasyon_bul(rez_no)
        except OtelHatasi as e:
            self.sorgu_detay_lbl.config(text=str(e), fg="#991B1B")
            return

        self.sorgulanan_rez = rez
        self.sorgu_detay_lbl.config(
            text=(
                f"Rezervasyon No: {rez.no}   •   Durum: {rez.durum}\n"
                f"Oda: {rez.oda_no}   •   Kişi: {rez.kisi}   •   "
                f"{rez.giris.strftime(config.EKRAN_TARIH_FORMATI)} → {rez.cikis.strftime(config.EKRAN_TARIH_FORMATI)} ({rez.gece} gece)\n"
                f"Toplam Tutar: {para_formatla(rez.toplam)}"
            ),
            fg=RENK["metin"],
        )
        # Geçmişte kalmış rezervasyon iptal edilemez
        iptal_edilebilir = rez.aktif_mi() and rez.cikis > date.today()
        self.btn_iptal.config(state=tk.NORMAL if iptal_edilebilir else tk.DISABLED)

    def _rez_iptal_et(self):
        if self.sorgulanan_rez is None:
            return
        if not messagebox.askyesno(
            "İptal Onayı",
            f"{self.sorgulanan_rez.no} numaralı rezervasyonu iptal etmek istediğinize emin misiniz?",
        ):
            return
        try:
            # Sahiplik kontrolü core katmanında: başkasının rezervasyonu iptal edilemez
            rez = self.app.otel.hesap_ile_rezervasyon_iptal(self.app.hesap.aktif_kullanici, self.sorgulanan_rez.no)
        except OtelHatasi as e:
            messagebox.showerror("İptal Hatası", str(e))
            return

        messagebox.showinfo("İptal Edildi", f"{rez.no} numaralı rezervasyon iptal edildi.")
        self.oturum_degisti()
        if self._cekmece_acik:
            self.viewport.refresh_current_view()

    def _oda_tablosunu_doldur(self):
        tip = self.tip_var.get()
        odalar = self.app.otel.odalari_getir(None if tip == "Tümü" else tip)
        satirlar = [
            (oda.no, (oda.no, oda.tip, f"{oda.kapasite} Kişi", para_formatla(oda.fiyat)))
            for oda in sorted(odalar, key=lambda o: o.no)
        ]
        iidler = [str(iid) for iid, _ in satirlar]

        # Liste yenilenince seçim kaybolmasın: önceki oda hâlâ listedeyse onu,
        # değilse ilk odayı seçeriz (galeri boş kalmasın diye).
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
        """Tüm Odalar tablosunda seçilen odanın görsellerini ve bilgilerini gösterir."""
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
            text=(
                f"Oda {oda.no} - {oda.tip}\n"
                f"Kapasite: {oda.kapasite} kişi\n"
                f"Gecelik Fiyat: {para_formatla(oda.fiyat)}"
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
            text="✕ Asistanı Kapat",
            bg=RENK["panel_bg"],
            fg=RENK["altin_parlak"],
        )
        self.chatbot_panel.odaklan()

    def asistani_kapat(self):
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
                    text="✦ AI Asistan",
                    bg=RENK["altin"],
                    fg=RENK["koyu_bg"],
                )
        except tk.TclError:
            pass

    def asistani_ac_kapat(self):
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
        # Admin oda ekleyip silmiş olabilir; kişi sınırını güncel kapasiteye göre ayarla
        self.kisi_spin.config(to=self._en_buyuk_kapasite())
        self.hero.baslat()
        self.galeri.baslat()
        if self._cekmece_acik:
            self.viewport.baslat()
            self.viewport.refresh_current_view()
        if self.aktif_sekme == "odalar":
            self._oda_tablosunu_doldur()
        self.oturum_degisti()

    def gizlendi(self):
        if self._scroll_anim_id is not None:
            try:
                self.after_cancel(self._scroll_anim_id)
            except tk.TclError:
                pass
            self._scroll_anim_id = None
        if hasattr(self, "chatbot_panel"):
            self.asistani_kapat()
        self.hero.durdur()
        self.galeri.durdur()
        self.viewport.durdur()
