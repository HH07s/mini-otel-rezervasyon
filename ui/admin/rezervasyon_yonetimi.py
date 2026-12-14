"""Yönetici paneli Rezervasyon Yönetimi sayfası.

Solda aranabilir/filtrelenebilir rezervasyon tablosu, sağda seçili rezervasyonun fatura
özeti ve düzenleme formu bulunur. Yönetici buradan oda, tarih ve kişi sayısını
güncelleyebilir, rezervasyonu iptal edebilir ve fatura önizlemesi açabilir.
"""

import tkinter as tk
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import (
    FONT_AILE,
    FONT_ALT_BASLIK,
    FONT_ETIKET,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_MONO,
    FONT_MONO_KALIN,
    FONT_MONO_KUCUK,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    buton_olustur,
    girdi_olustur,
    kart_cerceve,
    para_formatla,
)


class RezervasyonYonetimiSayfasi(Sayfa):
    """Rezervasyonları listeleme, fatura inceleme ve düzenleme sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.secili_rez_no = None
        self._tablo_yukleniyor = False
        self._duzenleme_yukleniyor = False
        self._oda_secenek_haritasi = {}
        self._oda_no_etiket_haritasi = {}
        self._build_ui()

    def _build_ui(self):
        """Başlığı, özet çiplerini, arama/durum filtresini, tabloyu ve sağ paneli kurar."""
        # 1. Üst başlık ve özet kutuları
        ust = tk.Frame(self, bg=RENK["acik_bg"])
        ust.pack(fill=tk.X, padx=24, pady=(18, 10))

        baslik_kutu = tk.Frame(ust, bg=RENK["acik_bg"])
        baslik_kutu.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(
            baslik_kutu,
            text="Rezervasyon Yönetimi",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            baslik_kutu,
            text="Rezervasyonları filtreleyin, fatura özetini inceleyin ve doğrudan güncelleyin",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        kpi_kutu = tk.Frame(ust, bg=RENK["acik_bg"])
        kpi_kutu.pack(side=tk.RIGHT)

        self.kpi_toplam_lbl = self._kpi_cip_olustur(
            kpi_kutu, "TOPLAM", RENK["metin"], padx_sol=0
        )
        self.kpi_aktif_lbl = self._kpi_cip_olustur(
            kpi_kutu, "AKTİF", RENK["musait"], padx_sol=8
        )
        self.kpi_iptal_lbl = self._kpi_cip_olustur(
            kpi_kutu, "İPTAL", RENK["dolu"], padx_sol=8
        )

        # 2. Filtre çubuğu kartı
        filtre_kart = kart_cerceve(self, padx=14, pady=10)
        filtre_kart.pack(fill=tk.X, padx=24, pady=(0, 12))

        tk.Label(
            filtre_kart,
            text="Ara",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.ara_entry = girdi_olustur(filtre_kart, width=26)
        self.ara_entry.pack(side=tk.LEFT, ipady=5, padx=(0, 14))
        self.ara_entry.bind("<KeyRelease>", lambda _e: self._ara())
        self.ara_entry.bind("<Return>", lambda _e: self._ara())

        tk.Label(
            filtre_kart,
            text="Durum",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.durum_var = tk.StringVar(value="Tümü")
        self.durum_combo = ttk.Combobox(
            filtre_kart,
            textvariable=self.durum_var,
            values=["Tümü", config.DURUM_AKTIF, config.DURUM_IPTAL],
            state="readonly",
            width=11,
            font=FONT_KUCUK,
        )
        self.durum_combo.pack(side=tk.LEFT, padx=(0, 12))
        self.durum_combo.bind("<<ComboboxSelected>>", lambda _e: self._ara())

        buton_olustur(
            filtre_kart,
            text="Ara",
            command=self._ara,
            stil="birincil",
            padx=14,
            pady=5,
        ).pack(side=tk.LEFT, padx=(0, 8))

        buton_olustur(
            filtre_kart,
            text="Sıfırla",
            command=self._filtre_sifirla,
            stil="ikincil",
            padx=12,
            pady=5,
        ).pack(side=tk.LEFT)

        self.kayit_sayisi_lbl = tk.Label(
            filtre_kart,
            text="0 kayıt",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
            anchor="e",
        )
        self.kayit_sayisi_lbl.pack(side=tk.RIGHT)

        # 3. İki bölmeli gövde: solda liste, sağda seçili rezervasyon
        govde = tk.Frame(self, bg=RENK["acik_bg"])
        govde.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 18))

        # Sol kart: rezervasyon listesi (genişliğin yaklaşık %60'ı)
        liste_kart = kart_cerceve(govde, padx=16, pady=14)
        liste_kart.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 14))

        liste_baslik = tk.Frame(liste_kart, bg=RENK["beyaz"])
        liste_baslik.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            liste_baslik,
            text="Rezervasyon Listesi",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(side=tk.LEFT)

        tk.Label(
            liste_baslik,
            text="Rez No, Ad, Telefon veya Oda No ile arayın",
            bg=RENK["beyaz"],
            fg=RENK["silik"],
            font=FONT_KUCUK,
            anchor="e",
        ).pack(side=tk.RIGHT)

        self.tablo = Tablo(
            liste_kart,
            sutunlar=[
                ("no", "Rez No"),
                ("musteri", "Müşteri"),
                ("oda", "Oda"),
                ("giris", "Giriş"),
                ("cikis", "Çıkış"),
                ("kisi", "Kişi"),
                ("toplam", "Toplam"),
                ("durum", "Durum"),
            ],
            genislikler=[78, 145, 50, 86, 86, 44, 88, 68],
            yukseklik=15,
        )
        self.tablo.pack(fill=tk.BOTH, expand=True)
        self.tablo.secim_bagla(self._satir_secildi)
        self.tablo.tree.bind("<Double-1>", lambda _e: self._fatura_onizleme_ac())

        # Sağ Fatura & Doğrudan Düzenleme Denetçisi
        self.sag_kart = kart_cerceve(govde, padx=18, pady=14, width=410)
        self.sag_kart.pack(side=tk.RIGHT, fill=tk.Y)
        self.sag_kart.pack_propagate(False)

        self._build_empty_inspector()
        self._build_invoice_inspector()
        self._bos_durum_goster()

    def _kpi_cip_olustur(self, ebeveyn, baslik, deger_rengi, padx_sol=8):
        """Başlık ve değerden oluşan küçük bir özet kutusu (çip) oluşturur."""
        cip = kart_cerceve(ebeveyn, padx=14, pady=8)
        cip.pack(side=tk.LEFT, padx=(padx_sol, 0))

        tk.Label(
            cip,
            text=baslik,
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(anchor="w")

        deger_lbl = tk.Label(
            cip,
            text="0",
            bg=RENK["beyaz"],
            fg=deger_rengi,
            font=(FONT_AILE, 15, "bold"),
            anchor="w",
        )
        deger_lbl.pack(anchor="w")
        return deger_lbl

    def _build_empty_inspector(self):
        """Henüz rezervasyon seçilmemişken sağ panelde gösterilen bilgi alanını kurar."""
        self.bos_panel = tk.Frame(self.sag_kart, bg=RENK["beyaz"])
        ortali = tk.Frame(self.bos_panel, bg=RENK["beyaz"])
        ortali.place(relx=0.5, rely=0.48, anchor="center", relwidth=0.88)

        tk.Label(
            ortali,
            text="✦",
            bg=RENK["beyaz"],
            fg=RENK["bronz"],
            font=(FONT_AILE, 20, "bold"),
        ).pack(pady=(0, 8))

        tk.Label(
            ortali,
            text="Rezervasyon Denetçisi",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
        ).pack(pady=(0, 6))

        tk.Label(
            ortali,
            text="Fatura özetini görmek ve düzenlemek için soldaki listeden bir rezervasyon seçin.",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            wraplength=300,
            justify=tk.CENTER,
        ).pack()

    def _build_invoice_inspector(self):
        """Seçili rezervasyonun sağ panelini kurar.

        Fatura başlığı, ücret özeti, düzenleme formu (oda, kişi, giriş, çıkış), canlı ücret
        önizlemesi ve işlem düğmeleri (Kaydet, İptal Et, Fatura) burada oluşturulur.
        """
        self.fatura_panel = tk.Frame(self.sag_kart, bg=RENK["beyaz"])

        # --- Fatura Başlığı ---
        baslik_satir = tk.Frame(self.fatura_panel, bg=RENK["beyaz"])
        baslik_satir.pack(fill=tk.X)

        self.fat_no_lbl = tk.Label(
            baslik_satir,
            text="-",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=(FONT_MONO, 15, "bold"),
            anchor="w",
        )
        self.fat_no_lbl.pack(side=tk.LEFT)

        self.fat_durum_lbl = tk.Label(
            baslik_satir,
            text="● AKTİF",
            bg=RENK["musait_bg"],
            fg=RENK["musait"],
            font=FONT_ETIKET,
            padx=10,
            pady=4,
        )
        self.fat_durum_lbl.pack(side=tk.RIGHT)

        self.fat_musteri_lbl = tk.Label(
            self.fatura_panel,
            text="-",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        )
        self.fat_musteri_lbl.pack(fill=tk.X, pady=(4, 1))

        self.fat_ozet_lbl = tk.Label(
            self.fatura_panel,
            text="-",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        )
        self.fat_ozet_lbl.pack(fill=tk.X, pady=(0, 10))

        # --- Fatura Özeti Kutusu ---
        ozet_kutu = tk.Frame(
            self.fatura_panel,
            bg=RENK["acik_bg"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=12,
            pady=10,
        )
        ozet_kutu.pack(fill=tk.X, pady=(0, 10))

        ozet_ust = tk.Frame(ozet_kutu, bg=RENK["acik_bg"])
        ozet_ust.pack(fill=tk.X, pady=(0, 6))

        tk.Label(
            ozet_ust,
            text="FATURA ÖZETİ",
            bg=RENK["acik_bg"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(side=tk.LEFT)

        self.fat_olusturma_lbl = tk.Label(
            ozet_ust,
            text="Kayıt: -",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=(FONT_AILE, 8),
            anchor="e",
        )
        self.fat_olusturma_lbl.pack(side=tk.RIGHT)

        kalem_grid = tk.Frame(ozet_kutu, bg=RENK["acik_bg"])
        kalem_grid.pack(fill=tk.X)
        kalem_grid.grid_columnconfigure(1, weight=1)

        self.fat_konaklama_lbl = self._ozet_kalem_satiri(kalem_grid, 0, "Konaklama")
        self.fat_tarih_lbl = self._ozet_kalem_satiri(kalem_grid, 1, "Tarih Aralığı")
        self.fat_kisi_lbl = self._ozet_kalem_satiri(kalem_grid, 2, "Misafir Sayısı")

        tk.Frame(ozet_kutu, bg=RENK["kenarlik"], height=1).pack(fill=tk.X, pady=(6, 6))

        toplam_satir = tk.Frame(ozet_kutu, bg=RENK["bronz_bg"], padx=10, pady=7)
        toplam_satir.pack(fill=tk.X)

        tk.Label(
            toplam_satir,
            text="TOPLAM TUTAR",
            bg=RENK["bronz_bg"],
            fg=RENK["metin"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(side=tk.LEFT)

        self.fat_toplam_lbl = tk.Label(
            toplam_satir,
            text="0 ₺",
            bg=RENK["bronz_bg"],
            fg=RENK["marka"],
            font=FONT_MONO_KALIN,
            anchor="e",
        )
        self.fat_toplam_lbl.pack(side=tk.RIGHT)

        # --- Hızlı Müdahale / Düzenleme Formu ---
        tk.Label(
            self.fatura_panel,
            text="HIZLI DÜZENLEME",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 6))

        duzen_grid = tk.Frame(self.fatura_panel, bg=RENK["beyaz"])
        duzen_grid.pack(fill=tk.X)
        duzen_grid.grid_columnconfigure(0, weight=1, uniform="duzen")
        duzen_grid.grid_columnconfigure(1, weight=1, uniform="duzen")

        # (0,0) Oda Seçimi
        hucre_oda = tk.Frame(duzen_grid, bg=RENK["beyaz"])
        hucre_oda.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=(0, 6))
        tk.Label(
            hucre_oda,
            text="Oda Seçimi",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 2))
        self.edit_oda_var = tk.StringVar()
        self.edit_oda_combo = ttk.Combobox(
            hucre_oda,
            textvariable=self.edit_oda_var,
            state="readonly",
            font=FONT_KUCUK,
        )
        self.edit_oda_combo.pack(fill=tk.X)
        self.edit_oda_combo.bind(
            "<<ComboboxSelected>>", lambda _e: self._canli_onizleme_guncelle()
        )

        # (0,1) Kişi Sayısı
        hucre_kisi = tk.Frame(duzen_grid, bg=RENK["beyaz"])
        hucre_kisi.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=(0, 6))
        tk.Label(
            hucre_kisi,
            text="Kişi Sayısı",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 2))
        self.edit_kisi_var = tk.StringVar(value="1")
        self.edit_kisi_spin = tk.Spinbox(
            hucre_kisi,
            from_=1,
            to=10,
            textvariable=self.edit_kisi_var,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=RENK["kenarlik_koyu"],
            highlightcolor=RENK["marka"],
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            disabledbackground=RENK["yuzey"],
            disabledforeground=RENK["ikincil"],
            buttonbackground=RENK["yuzey"],
            insertbackground=RENK["marka"],
            font=FONT_NORMAL,
            command=self._canli_onizleme_guncelle,
        )
        self.edit_kisi_spin.pack(fill=tk.X, ipady=4)
        self.edit_kisi_spin.bind(
            "<KeyRelease>", lambda _e: self._canli_onizleme_guncelle()
        )
        self.edit_kisi_spin.bind(
            "<FocusOut>", lambda _e: self._canli_onizleme_guncelle()
        )

        # (1,0) Giriş (GG.AA.YYYY)
        hucre_giris = tk.Frame(duzen_grid, bg=RENK["beyaz"])
        hucre_giris.grid(row=1, column=0, sticky="nsew", padx=(0, 6), pady=(0, 6))
        tk.Label(
            hucre_giris,
            text="Giriş (GG.AA.YYYY)",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 2))
        self.edit_giris_entry = girdi_olustur(hucre_giris, font=FONT_KUCUK)
        self.edit_giris_entry.pack(fill=tk.X, ipady=5)
        self.edit_giris_entry.bind(
            "<KeyRelease>", lambda _e: self._canli_onizleme_guncelle()
        )
        self.edit_giris_entry.bind(
            "<FocusOut>", lambda _e: self._canli_onizleme_guncelle()
        )

        # (1,1) Çıkış (GG.AA.YYYY)
        hucre_cikis = tk.Frame(duzen_grid, bg=RENK["beyaz"])
        hucre_cikis.grid(row=1, column=1, sticky="nsew", padx=(6, 0), pady=(0, 6))
        tk.Label(
            hucre_cikis,
            text="Çıkış (GG.AA.YYYY)",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 2))
        self.edit_cikis_entry = girdi_olustur(hucre_cikis, font=FONT_KUCUK)
        self.edit_cikis_entry.pack(fill=tk.X, ipady=5)
        self.edit_cikis_entry.bind(
            "<KeyRelease>", lambda _e: self._canli_onizleme_guncelle()
        )
        self.edit_cikis_entry.bind(
            "<FocusOut>", lambda _e: self._canli_onizleme_guncelle()
        )

        # Canlı önizleme durum satırı
        self.onizleme_lbl = tk.Label(
            self.fatura_panel,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["marka"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        )
        self.onizleme_lbl.pack(fill=tk.X, pady=(2, 8))

        # --- İşlem Butonları ---
        btn_satir1 = tk.Frame(self.fatura_panel, bg=RENK["beyaz"])
        btn_satir1.pack(fill=tk.X, pady=(0, 6))
        btn_satir1.grid_columnconfigure(0, weight=1, uniform="aksiyon")
        btn_satir1.grid_columnconfigure(1, weight=1, uniform="aksiyon")

        self.btn_kaydet = buton_olustur(
            btn_satir1,
            text="Değişiklikleri Kaydet",
            command=self._kaydet_degisiklik,
            stil="birincil",
            padx=8,
            pady=8,
        )
        self.btn_kaydet.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self.btn_iptal = buton_olustur(
            btn_satir1,
            text="İptal Et",
            command=self._iptal_et,
            stil="tehlike_acik",
            padx=8,
            pady=8,
        )
        self.btn_iptal.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        self.btn_makbuz = buton_olustur(
            self.fatura_panel,
            text="Fatura / Makbuz Önizleme",
            command=self._fatura_onizleme_ac,
            stil="ikincil",
            padx=12,
            pady=7,
        )
        self.btn_makbuz.pack(fill=tk.X)

    def _ozet_kalem_satiri(self, ebeveyn, satir, baslik):
        """Fatura özetine başlık-değer satırı ekler ve değer etiketini döndürür."""
        tk.Label(
            ebeveyn,
            text=baslik,
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).grid(row=satir, column=0, sticky="w", pady=2)

        deger_lbl = tk.Label(
            ebeveyn,
            text="-",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
            anchor="e",
        )
        deger_lbl.grid(row=satir, column=1, sticky="e", pady=2)
        return deger_lbl

    # ------------------------------------------------------------------
    # Veri yükleme, özet kutuları ve filtreleme
    # ------------------------------------------------------------------
    def _kpi_guncelle(self):
        tum = list(self.app.otel.rezervasyonlar)
        toplam = len(tum)
        aktif = sum(1 for r in tum if r.aktif_mi())
        iptal = toplam - aktif
        self.kpi_toplam_lbl.configure(text=str(toplam))
        self.kpi_aktif_lbl.configure(text=str(aktif))
        self.kpi_iptal_lbl.configure(text=str(iptal))

    def _oda_seceneklerini_tazele(self, zorunlu_oda_no=None):
        """Düzenleme formundaki oda listesini güncel odalarla doldurur."""
        odalar = sorted(self.app.otel.odalari_getir(), key=lambda o: o.no)
        self._oda_secenek_haritasi = {}
        self._oda_no_etiket_haritasi = {}
        degerler = []
        for oda in odalar:
            etiket = f"{oda.no} - {oda.tip}"
            self._oda_secenek_haritasi[etiket] = oda.no
            self._oda_no_etiket_haritasi[oda.no] = etiket
            degerler.append(etiket)

        if zorunlu_oda_no is not None and zorunlu_oda_no not in self._oda_no_etiket_haritasi:
            etiket = f"{zorunlu_oda_no} - Tanımsız"
            self._oda_secenek_haritasi[etiket] = zorunlu_oda_no
            self._oda_no_etiket_haritasi[zorunlu_oda_no] = etiket
            degerler.append(etiket)

        self.edit_oda_combo.configure(values=degerler)

    def _filtre_sifirla(self):
        self.ara_entry.delete(0, tk.END)
        self.durum_var.set("Tümü")
        self._ara()

    def _ara(self):
        """Arama metnine ve durum filtresine uyan rezervasyonları tabloya yazar."""
        anahtar = self.ara_entry.get().strip()
        durum_filtre = self.durum_var.get()
        kayitlar = self.app.otel.rezervasyon_ara(anahtar)

        if durum_filtre in (config.DURUM_AKTIF, config.DURUM_IPTAL):
            kayitlar = [r for r in kayitlar if r.durum == durum_filtre]

        sirali = list(reversed(kayitlar))
        satirlar = [
            (
                r.no,
                (
                    r.no,
                    r.musteri.tam_ad,
                    r.oda_no,
                    r.giris.strftime(config.EKRAN_TARIH_FORMATI),
                    r.cikis.strftime(config.EKRAN_TARIH_FORMATI),
                    r.kisi,
                    para_formatla(r.toplam),
                    r.durum,
                ),
            )
            for r in sirali
        ]
        etiketler = {
            r.no: "aktif" if r.aktif_mi() else "iptal"
            for r in sirali
        }

        onceki_secim = self.secili_rez_no
        eslesen_rez = next((r for r in sirali if r.no == onceki_secim), None)

        self._tablo_yukleniyor = True
        try:
            self.tablo.doldur(satirlar, etiketler=etiketler)
            if eslesen_rez is not None:
                self.tablo.tree.selection_set(eslesen_rez.no)
                self.tablo.tree.see(eslesen_rez.no)
        finally:
            self._tablo_yukleniyor = False

        self.kayit_sayisi_lbl.configure(text=f"{len(sirali)} kayıt")
        self._kpi_guncelle()

        if eslesen_rez is not None:
            self._rezervasyon_yukle(eslesen_rez)
        else:
            self._bos_durum_goster()

    def _satir_secildi(self):
        """Tablodan seçilen rezervasyonu sağ panele yükler."""
        if self._tablo_yukleniyor:
            return
        rez_no = self.tablo.secili_id()
        if not rez_no:
            self._bos_durum_goster()
            return
        try:
            rez = self.app.otel.rezervasyon_bul(rez_no)
        except OtelHatasi:
            self._bos_durum_goster()
            return
        self._rezervasyon_yukle(rez)

    # ------------------------------------------------------------------
    # Sağ Denetçi: Boş Durum & Fatura / Düzenleme Paneli
    # ------------------------------------------------------------------
    def _bos_durum_goster(self):
        self.secili_rez_no = None
        if self.fatura_panel.winfo_manager():
            self.fatura_panel.pack_forget()
        if not self.bos_panel.winfo_manager():
            self.bos_panel.pack(fill=tk.BOTH, expand=True)

    def _rezervasyon_yukle(self, rez):
        """Rezervasyonun müşteri, oda, tarih ve ücret bilgilerini sağ paneldeki alanlara doldurur.
        """
        self.secili_rez_no = rez.no
        if self.bos_panel.winfo_manager():
            self.bos_panel.pack_forget()
        if not self.fatura_panel.winfo_manager():
            self.fatura_panel.pack(fill=tk.BOTH, expand=True)

        self._oda_seceneklerini_tazele(zorunlu_oda_no=rez.oda_no)

        try:
            oda = self.app.otel.oda_bul(rez.oda_no)
            oda_tipi = oda.tip
            gecelik_fiyat = oda.fiyat
        except OtelHatasi:
            oda_tipi = "Oda"
            gecelik_fiyat = (rez.toplam / rez.gece) if rez.gece else 0

        self.fat_no_lbl.configure(text=rez.no)
        if rez.aktif_mi():
            self.fat_durum_lbl.configure(
                text="● AKTİF", bg=RENK["musait_bg"], fg=RENK["musait"]
            )
        else:
            self.fat_durum_lbl.configure(
                text="● İPTAL", bg=RENK["dolu_bg"], fg=RENK["dolu"]
            )

        self.fat_musteri_lbl.configure(
            text=f"{rez.musteri.tam_ad}  •  {rez.musteri.telefon}"
        )
        self.fat_ozet_lbl.configure(
            text=f"Oda {rez.oda_no} ({oda_tipi})  •  {rez.gece} Gece"
        )
        self.fat_olusturma_lbl.configure(text=f"Kayıt: {rez.olusturma or '-'}")

        self.fat_konaklama_lbl.configure(
            text=f"{rez.gece} gece × {para_formatla(gecelik_fiyat)}"
        )
        giris_str = rez.giris.strftime(config.EKRAN_TARIH_FORMATI)
        cikis_str = rez.cikis.strftime(config.EKRAN_TARIH_FORMATI)
        self.fat_tarih_lbl.configure(text=f"{giris_str} → {cikis_str}")
        self.fat_kisi_lbl.configure(text=f"{rez.kisi} Kişi")
        self.fat_toplam_lbl.configure(text=para_formatla(rez.toplam))

        # Hızlı düzenleme alanlarını doldur
        self._duzenleme_yukleniyor = True
        try:
            # Kilitli (disabled) alanlara yazabilmek için geçici olarak kilidi aç
            self.edit_giris_entry.configure(state="normal")
            self.edit_cikis_entry.configure(state="normal")
            self.edit_kisi_spin.configure(state="normal")

            oda_etiket = self._oda_no_etiket_haritasi.get(rez.oda_no, "")
            self.edit_oda_var.set(oda_etiket)
            self.edit_kisi_var.set(str(rez.kisi))

            self.edit_giris_entry.delete(0, tk.END)
            self.edit_giris_entry.insert(0, giris_str)

            self.edit_cikis_entry.delete(0, tk.END)
            self.edit_cikis_entry.insert(0, cikis_str)
        finally:
            self._duzenleme_yukleniyor = False

        aktif_mi = rez.aktif_mi()
        self._duzenleme_durumu_ayarla(aktif_mi)
        if aktif_mi:
            self._canli_onizleme_guncelle()
        else:
            self.onizleme_lbl.configure(
                text="İptal edilmiş rezervasyon düzenlenemez.",
                fg=RENK["ikincil"],
            )

    def _duzenleme_durumu_ayarla(self, aktif_mi):
        """İptal edilmiş rezervasyonlarda düzenleme alanlarını ve düğmeleri kilitler."""
        if aktif_mi:
            self.edit_oda_combo.configure(state="readonly")
            self.edit_kisi_spin.configure(state="normal")
            self.edit_giris_entry.configure(state="normal", bg=RENK["beyaz"])
            self.edit_cikis_entry.configure(state="normal", bg=RENK["beyaz"])
            self.btn_kaydet.configure(state=tk.NORMAL)
            self.btn_iptal.configure(state=tk.NORMAL)
        else:
            self.edit_oda_combo.configure(state="disabled")
            self.edit_kisi_spin.configure(state="disabled")
            self.edit_giris_entry.configure(
                state="disabled",
                disabledbackground=RENK["yuzey"],
                disabledforeground=RENK["ikincil"],
            )
            self.edit_cikis_entry.configure(
                state="disabled",
                disabledbackground=RENK["yuzey"],
                disabledforeground=RENK["ikincil"],
            )
            self.btn_kaydet.configure(state=tk.DISABLED)
            self.btn_iptal.configure(state=tk.DISABLED)

    def _secili_edit_oda_no(self):
        secim = self.edit_oda_var.get().strip()
        if secim in self._oda_secenek_haritasi:
            return self._oda_secenek_haritasi[secim]
        if "-" in secim:
            ilk = secim.split("-", 1)[0].strip()
            return dogrulama.pozitif_tamsayi(ilk, "Oda numarası")
        return dogrulama.pozitif_tamsayi(secim, "Oda numarası")

    def _canli_onizleme_guncelle(self):
        """Formdaki yeni değerlere göre gece sayısını ve ücreti anında hesaplayıp gösterir.

        Değişiklik kaydedilmez; uygunluk sorunu varsa önizleme satırında uyarı gösterilir.
        """
        if self._duzenleme_yukleniyor or not self.secili_rez_no:
            return
        try:
            rez = self.app.otel.rezervasyon_bul(self.secili_rez_no)
        except OtelHatasi:
            return
        if not rez.aktif_mi():
            return

        try:
            oda_no = self._secili_edit_oda_no()
            giris = dogrulama.tarih_coz(self.edit_giris_entry.get())
            cikis = dogrulama.tarih_coz(self.edit_cikis_entry.get())
            kisi = dogrulama.pozitif_tamsayi(self.edit_kisi_var.get(), "Kişi sayısı")
            if cikis <= giris:
                self.onizleme_lbl.configure(
                    text="Çıkış tarihi giriş tarihinden sonra olmalıdır.",
                    fg=RENK["dolu"],
                )
                return
            oda = self.app.otel.oda_bul(oda_no)
            if kisi > oda.kapasite:
                self.onizleme_lbl.configure(
                    text=f"Oda {oda.no} en fazla {oda.kapasite} kişiliktir.",
                    fg=RENK["dolu"],
                )
                return
            if not self.app.otel.oda_musait_mi(
                oda.no, giris, cikis, haric_rez_no=rez.no
            ):
                self.onizleme_lbl.configure(
                    text=f"Oda {oda.no} seçilen tarihlerde başka kayıtla dolu.",
                    fg=RENK["dolu"],
                )
                return

            # Güncel fiyat/gece önizlemesi (gelecek tarihli diğer odalar için servis önizlemesiyle uyumlu)
            try:
                oniz = self.app.otel.rezervasyon_onizle(oda.no, giris, cikis, kisi)
                gece = oniz["gece"]
                toplam = oniz["toplam"]
            except OtelHatasi:
                gece, toplam = self.app.otel.ucret_hesapla(oda, giris, cikis)

            self.onizleme_lbl.configure(
                text=f"Önizleme: {gece} gece × {para_formatla(oda.fiyat)} = {para_formatla(toplam)}",
                fg=RENK["marka"],
            )
        except OtelHatasi as e:
            self.onizleme_lbl.configure(text=str(e), fg=RENK["uyari"])

    # ------------------------------------------------------------------
    # Doğrudan Kaydet, İptal Et ve Fatura Önizleme
    # ------------------------------------------------------------------
    def _secili_rez(self):
        """Seçili rezervasyonu döndürür; seçim yoksa uyarı gösterip None döndürür."""
        rez_no = self.secili_rez_no or self.tablo.secili_id()
        if not rez_no:
            messagebox.showwarning(
                "Seçim Yok", "Lütfen listeden bir rezervasyon seçin."
            )
            return None
        try:
            return self.app.otel.rezervasyon_bul(rez_no)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return None

    def _kaydet_degisiklik(self):
        """Formdaki oda, tarih ve kişi değişikliklerini kaydeder (ücret yeniden hesaplanır)."""
        rez = self._secili_rez()
        if not rez:
            return
        if not rez.aktif_mi():
            messagebox.showerror(
                "Güncellenemez", "İptal edilmiş rezervasyon güncellenemez."
            )
            return

        try:
            oda_no = self._secili_edit_oda_no()
            giris = dogrulama.tarih_coz(self.edit_giris_entry.get())
            cikis = dogrulama.tarih_coz(self.edit_cikis_entry.get())
            kisi = dogrulama.pozitif_tamsayi(self.edit_kisi_var.get(), "Kişi sayısı")
            guncel = self.app.otel.rezervasyon_guncelle(
                rez.no, oda_no, giris, cikis, kisi
            )
        except OtelHatasi as e:
            messagebox.showerror("Güncelleme Hatası", str(e))
            return

        self.secili_rez_no = guncel.no
        self.yenile()
        self._admin_rozet_guncelle()
        messagebox.showinfo(
            "Güncellendi",
            f"{guncel.no} güncellendi.\nYeni Toplam: {para_formatla(guncel.toplam)} ({guncel.gece} gece)",
        )

    def _iptal_et(self):
        """Onay aldıktan sonra seçili rezervasyonu iptal eder."""
        rez = self._secili_rez()
        if not rez:
            return
        if not rez.aktif_mi():
            messagebox.showinfo(
                "Bilgi", f"{rez.no} numaralı rezervasyon zaten iptal edilmiş."
            )
            return
        if not messagebox.askyesno(
            "İptal Onayı", f"{rez.no} numaralı rezervasyon iptal edilsin mi?"
        ):
            return

        try:
            self.app.otel.rezervasyon_iptal(rez.no)
        except OtelHatasi as e:
            messagebox.showerror("İptal Hatası", str(e))
            return

        self.secili_rez_no = rez.no
        self.yenile()
        self._admin_rozet_guncelle()
        messagebox.showinfo("İptal Edildi", f"{rez.no} iptal edildi.")

    def _fatura_metni_olustur(self, rez, oda_metni, gecelik_fiyat):
        """Panoya kopyalanabilecek düz metin fatura içeriğini hazırlar."""
        giris_str = rez.giris.strftime(config.EKRAN_TARIH_FORMATI)
        cikis_str = rez.cikis.strftime(config.EKRAN_TARIH_FORMATI)
        durum_str = "AKTİF" if rez.aktif_mi() else "İPTAL"
        satirlar = [
            "GRAND HORIZON RESORT & SPA",
            "RESMİ KONAKLAMA FATURASI / MAKBUZ",
            "-" * 44,
            f"Fatura / Rez No : {rez.no}",
            f"Durum           : {durum_str}",
            f"Kayıt Tarihi    : {rez.olusturma or '-'}",
            "-" * 44,
            f"Misafir         : {rez.musteri.tam_ad}",
            f"Telefon         : {rez.musteri.telefon}",
            f"Oda             : {oda_metni}",
            f"Giriş Tarihi    : {giris_str}",
            f"Çıkış Tarihi    : {cikis_str}",
            f"Kişi / Süre     : {rez.kisi} Kişi  •  {rez.gece} Gece",
            "-" * 44,
            f"Konaklama       : {rez.gece} gece × {para_formatla(gecelik_fiyat)}",
            f"GENEL TOPLAM    : {para_formatla(rez.toplam)} (KDV Dahil)",
            "-" * 44,
        ]
        return "\n".join(satirlar)

    def _fatura_onizleme_ac(self):
        """Seçili rezervasyonun faturasını ayrı bir pencerede gösterir."""
        rez = self._secili_rez()
        if not rez:
            return

        try:
            oda = self.app.otel.oda_bul(rez.oda_no)
            oda_metni = f"Oda {rez.oda_no} ({oda.tip})"
            gecelik_fiyat = oda.fiyat
        except OtelHatasi:
            oda_metni = f"Oda {rez.oda_no}"
            gecelik_fiyat = (rez.toplam / rez.gece) if rez.gece else 0

        pencere = tk.Toplevel(self)
        pencere.title(f"Fatura / Makbuz Önizleme — {rez.no}")
        pencere.configure(bg=RENK["acik_bg"])
        pencere.resizable(False, False)
        pencere.transient(self.winfo_toplevel())
        pencere.grab_set()

        kagit = kart_cerceve(pencere, padx=24, pady=20)
        kagit.pack(fill=tk.BOTH, expand=True, padx=18, pady=18)

        # Resmi otel fatura başlığı
        ust = tk.Frame(kagit, bg=RENK["beyaz"])
        ust.pack(fill=tk.X)

        sol_bas = tk.Frame(ust, bg=RENK["beyaz"])
        sol_bas.pack(side=tk.LEFT)
        tk.Label(
            sol_bas,
            text="✦ GRAND HORIZON RESORT & SPA",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            sol_bas,
            text="KONAKLAMA FATURASI / MAKBUZ ÖNİZLEME",
            bg=RENK["beyaz"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        if rez.aktif_mi():
            durum_bg, durum_fg, durum_metin = (
                RENK["musait_bg"],
                RENK["musait"],
                "● AKTİF",
            )
        else:
            durum_bg, durum_fg, durum_metin = (
                RENK["dolu_bg"],
                RENK["dolu"],
                "● İPTAL",
            )

        tk.Label(
            ust,
            text=durum_metin,
            bg=durum_bg,
            fg=durum_fg,
            font=FONT_ETIKET,
            padx=10,
            pady=4,
        ).pack(side=tk.RIGHT, anchor="n")

        tk.Frame(kagit, bg=RENK["kenarlik"], height=1).pack(fill=tk.X, pady=(12, 12))

        # Sabit genişlikli yazı tipiyle fatura bilgi tablosu
        bilgi_kutu = tk.Frame(
            kagit,
            bg=RENK["acik_bg"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=14,
            pady=12,
        )
        bilgi_kutu.pack(fill=tk.X)
        bilgi_kutu.grid_columnconfigure(1, weight=1)

        giris_str = rez.giris.strftime(config.EKRAN_TARIH_FORMATI)
        cikis_str = rez.cikis.strftime(config.EKRAN_TARIH_FORMATI)
        satirlar = [
            ("Fatura / Rez No:", rez.no),
            ("Kayıt Tarihi:", rez.olusturma or "-"),
            ("Misafir Adı:", rez.musteri.tam_ad),
            ("Telefon:", rez.musteri.telefon),
            ("Oda & Tip:", oda_metni),
            ("Giriş / Çıkış:", f"{giris_str} → {cikis_str}"),
            ("Konaklama:", f"{rez.gece} Gece  •  {rez.kisi} Kişi"),
            ("Birim Fiyat:", f"{para_formatla(gecelik_fiyat)} / gece"),
        ]
        for idx, (etiket, deger) in enumerate(satirlar):
            tk.Label(
                bilgi_kutu,
                text=etiket,
                bg=RENK["acik_bg"],
                fg=RENK["ikincil"],
                font=FONT_MONO_KUCUK,
                anchor="w",
            ).grid(row=idx, column=0, sticky="w", padx=(0, 18), pady=3)
            tk.Label(
                bilgi_kutu,
                text=deger,
                bg=RENK["acik_bg"],
                fg=RENK["metin"],
                font=FONT_MONO_KUCUK,
                anchor="e",
            ).grid(row=idx, column=1, sticky="e", pady=3)

        # KDV dahil toplam şeridi
        toplam_serit = tk.Frame(
            kagit,
            bg=RENK["bronz_bg"],
            highlightthickness=1,
            highlightbackground=RENK["bronz_acik"],
            padx=14,
            pady=10,
        )
        toplam_serit.pack(fill=tk.X, pady=(12, 12))

        tk.Label(
            toplam_serit,
            text="GENEL TOPLAM (KDV DAHİL)",
            bg=RENK["bronz_bg"],
            fg=RENK["metin"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(side=tk.LEFT)

        tk.Label(
            toplam_serit,
            text=para_formatla(rez.toplam),
            bg=RENK["bronz_bg"],
            fg=RENK["marka"],
            font=FONT_MONO_KALIN,
            anchor="e",
        ).pack(side=tk.RIGHT)

        kopya_durum_lbl = tk.Label(
            kagit,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["musait"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        )
        kopya_durum_lbl.pack(fill=tk.X, pady=(0, 8))

        fatura_metni = self._fatura_metni_olustur(rez, oda_metni, gecelik_fiyat)

        def metni_kopyala():
            """Fatura metnini panoya kopyalar."""
            pencere.clipboard_clear()
            pencere.clipboard_append(fatura_metni)
            pencere.update()
            kopya_durum_lbl.configure(text="Fatura metni panoya kopyalandı.")

        alt_btnler = tk.Frame(kagit, bg=RENK["beyaz"])
        alt_btnler.pack(fill=tk.X)

        buton_olustur(
            alt_btnler,
            text="Fatura Metnini Kopyala",
            command=metni_kopyala,
            stil="birincil",
            padx=14,
            pady=8,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        buton_olustur(
            alt_btnler,
            text="Kapat",
            command=pencere.destroy,
            stil="ikincil",
            padx=14,
            pady=8,
        ).pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(6, 0))

    # ------------------------------------------------------------------
    # Geriye Dönük Uyumluluk & Sayfa Yenileme
    # ------------------------------------------------------------------
    def _fisi_ac(self, rez):
        """Verilen rezervasyonu tabloda seçip sağ panelde açar."""
        if rez is None:
            return
        self.secili_rez_no = rez.no
        if self.tablo.tree.exists(rez.no):
            self._tablo_yukleniyor = True
            try:
                self.tablo.tree.selection_set(rez.no)
                self.tablo.tree.see(rez.no)
            finally:
                self._tablo_yukleniyor = False
        self._rezervasyon_yukle(rez)

    def _fisi_kapat(self):
        self._tablo_yukleniyor = True
        try:
            secim = self.tablo.tree.selection()
            if secim:
                self.tablo.tree.selection_remove(*secim)
        finally:
            self._tablo_yukleniyor = False
        self._bos_durum_goster()

    def _admin_rozet_guncelle(self):
        """Yan menüdeki rezervasyon sayısı rozetini günceller."""
        adaylar = [
            self.master,
            getattr(self.master, "master", None),
            self.app.sayfalar.get("admin") if hasattr(self.app, "sayfalar") else None,
        ]
        for aday in adaylar:
            if aday is not None and hasattr(aday, "rozetleri_guncelle"):
                aday.rozetleri_guncelle()
                return

    def yenile(self):
        self._ara()
