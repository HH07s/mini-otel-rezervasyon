import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from models.musteri import Musteri
from ui.ortak import RENK, Sayfa, Tablo
from ui.sahne3d import HotelViewport3D


class MusteriPaneli(Sayfa):
    """Sol: Etkileşimli 3D Otel / Kat Planı / Oda Görüntüleyici.
    Sağ: Otel Rezervasyon, Sorgulama/İptal ve Oda Listesi Kontrol Paneli.
    """

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])

        self.secili_oda = None
        self.aktif_giris = None
        self.aktif_cikis = None
        self.aktif_kisi = 2
        self.aktif_sekme = "rez"
        self.sorgulanan_rez = None

        self._build_ui()

    def _build_ui(self):
        # Sol büyük bölüm: 3D Görüntüleyici
        sol_cerceve = tk.Frame(self, bg="#0F172A")
        sol_cerceve.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.viewport = HotelViewport3D(
            sol_cerceve,
            self.app.otel,
            on_room_selected=self._oda_secildi,
            on_mode_change=self._viewport_modu_degisti,
        )
        self.viewport.pack(fill=tk.BOTH, expand=True)

        # Sağ bölüm: Rezervasyon Kontrol Paneli
        sag_panel = tk.Frame(
            self,
            width=420,
            bg=RENK["acik_bg"],
            highlightbackground=RENK["kenarlik"],
            highlightthickness=1,
        )
        sag_panel.pack(side=tk.RIGHT, fill=tk.Y)
        sag_panel.pack_propagate(False)

        # Panel Üst Başlığı
        baslik_kutu = tk.Frame(sag_panel, bg=RENK["panel_bg"], padx=16, pady=12)
        baslik_kutu.pack(fill=tk.X)

        tk.Label(
            baslik_kutu,
            text="Resepsiyon & Rezervasyon",
            bg=RENK["panel_bg"],
            fg=RENK["beyaz"],
            font=("Segoe UI", 13, "bold"),
            anchor="w",
        ).pack(fill=tk.X)
        tk.Label(
            baslik_kutu,
            text="Tarih ve kişi seçip 3D kat planından boş odanızı seçin",
            bg=RENK["panel_bg"],
            fg="#CBD5E1",
            font=("Segoe UI", 8),
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 0))

        # Sekme Butonları
        sekme_bar = tk.Frame(sag_panel, bg="#E7E2DA", padx=8, pady=8)
        sekme_bar.pack(fill=tk.X)

        self.sekme_btnleri = {}
        for key, yazi in (
            ("rez", "🛎️ Rezervasyon"),
            ("sorgu", "🔍 Sorgula / İptal"),
            ("odalar", "🛏️ Tüm Odalar"),
        ):
            btn = tk.Button(
                sekme_bar,
                text=yazi,
                command=lambda k=key: self._sekme_degistir(k),
                relief=tk.FLAT,
                pady=6,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
            self.sekme_btnleri[key] = btn

        # Sekme İçerik Konteyneri
        self.icerik_alani = tk.Frame(sag_panel, bg=RENK["acik_bg"], padx=14, pady=10)
        self.icerik_alani.pack(fill=tk.BOTH, expand=True)

        self.sekme_frameleri = {
            "rez": self._build_rez_sekmesi(self.icerik_alani),
            "sorgu": self._build_sorgu_sekmesi(self.icerik_alani),
            "odalar": self._build_odalar_sekmesi(self.icerik_alani),
        }
        self._sekme_degistir("rez")

    # ------------------------------------------------------------------
    # Sekme 1: Rezervasyon Yap
    # ------------------------------------------------------------------
    def _build_rez_sekmesi(self, ebeveyn):
        frame = tk.Frame(ebeveyn, bg=RENK["acik_bg"])

        yarin = date.today() + timedelta(days=1)
        uc_gun = yarin + timedelta(days=2)

        # Kart 1: Konaklama Bilgileri
        kart1 = tk.LabelFrame(
            frame,
            text=" 1. Konaklama Bilgileri ",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=8,
            bd=1,
            relief=tk.SOLID,
        )
        kart1.pack(fill=tk.X, pady=(0, 8))

        # Giriş Tarihi
        tk.Label(kart1, text="Giriş (GG.AA.YYYY):", bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 9)).grid(
            row=0, column=0, sticky="w", pady=3
        )
        self.giris_var = tk.StringVar(value=yarin.strftime(config.EKRAN_TARIH_FORMATI))
        self.giris_entry = tk.Entry(kart1, textvariable=self.giris_var, font=("Segoe UI", 9), relief=tk.SOLID, bd=1)
        self.giris_entry.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=3, ipady=2)

        # Çıkış Tarihi
        tk.Label(kart1, text="Çıkış (GG.AA.YYYY):", bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 9)).grid(
            row=1, column=0, sticky="w", pady=3
        )
        self.cikis_var = tk.StringVar(value=uc_gun.strftime(config.EKRAN_TARIH_FORMATI))
        self.cikis_entry = tk.Entry(kart1, textvariable=self.cikis_var, font=("Segoe UI", 9), relief=tk.SOLID, bd=1)
        self.cikis_entry.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=3, ipady=2)

        # Kalınacak Gün (salt-okunur, otomatik hesaplanır)
        tk.Label(kart1, text="Kalınacak Gün:", bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 9)).grid(
            row=2, column=0, sticky="w", pady=3
        )
        self.gece_lbl = tk.Label(
            kart1,
            text="2 Gece",
            bg="#F1F5F9",
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            relief=tk.SOLID,
            bd=1,
            anchor="w",
            padx=6,
            pady=2,
        )
        self.gece_lbl.grid(row=2, column=1, sticky="ew", padx=(8, 0), pady=3)

        # Kişi Sayısı
        tk.Label(kart1, text="Kalacak Kişi Sayısı:", bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 9)).grid(
            row=3, column=0, sticky="w", pady=3
        )
        self.kisi_var = tk.StringVar(value="2")
        self.kisi_spin = tk.Spinbox(
            kart1,
            from_=1,
            to=6,
            textvariable=self.kisi_var,
            font=("Segoe UI", 9),
            relief=tk.SOLID,
            bd=1,
        )
        self.kisi_spin.grid(row=3, column=1, sticky="ew", padx=(8, 0), pady=3, ipady=2)
        kart1.grid_columnconfigure(1, weight=1)

        self.giris_entry.bind("<KeyRelease>", lambda _e: self._gun_sayisini_guncelle())
        self.giris_entry.bind("<FocusOut>", lambda _e: self._gun_sayisini_guncelle())
        self.cikis_entry.bind("<KeyRelease>", lambda _e: self._gun_sayisini_guncelle())
        self.cikis_entry.bind("<FocusOut>", lambda _e: self._gun_sayisini_guncelle())

        # Kat Planı Açma Butonu
        self.btn_oda_sec = tk.Button(
            frame,
            text="🗺️ Kalınacak Oda Seçimi (3D Kat Planını Aç)",
            command=self.oda_secimini_ac,
            bg=RENK["altin"],
            fg="#0F172A",
            activebackground=RENK["altin_parlak"],
            relief=tk.FLAT,
            pady=9,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.btn_oda_sec.pack(fill=tk.X, pady=(0, 8))

        # Kart 2: Seçili Oda Özeti
        kart2 = tk.LabelFrame(
            frame,
            text=" 2. Seçili Oda ve Ücret Özeti ",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=8,
            bd=1,
            relief=tk.SOLID,
        )
        kart2.pack(fill=tk.X, pady=(0, 8))

        self.secim_durum_lbl = tk.Label(
            kart2,
            text="Henüz oda seçilmedi.\nYukarıdaki butona basıp soldaki kat planından boş bir oda seçin.",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            justify=tk.LEFT,
            wraplength=360,
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.secim_durum_lbl.pack(fill=tk.X)

        self.btn_oda_degistir = tk.Button(
            kart2,
            text="← Kat Planına Dön (Oda Değiştir)",
            command=self.oda_secimini_ac,
            bg="#E2E8F0",
            fg=RENK["metin"],
            relief=tk.FLAT,
            pady=4,
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        )

        # Kart 3: Misafir Bilgileri
        kart3 = tk.LabelFrame(
            frame,
            text=" 3. Misafir Bilgileri ",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=8,
            bd=1,
            relief=tk.SOLID,
        )
        kart3.pack(fill=tk.X, pady=(0, 8))

        self.ad_entry = self._kucuk_girdi(kart3, "Ad:", 0)
        self.soyad_entry = self._kucuk_girdi(kart3, "Soyad:", 1)
        self.tel_entry = self._kucuk_girdi(kart3, "Telefon (05xx...):", 2)
        kart3.grid_columnconfigure(1, weight=1)

        # Rezervasyon Tamamla Butonu
        self.btn_tamamla = tk.Button(
            frame,
            text="✅ Rezervasyonu Tamamla",
            command=self._rezervasyon_tamamla,
            bg="#0F766E",
            fg="white",
            activebackground="#115E59",
            activeforeground="white",
            relief=tk.FLAT,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.btn_tamamla.pack(fill=tk.X, pady=(2, 0))

        return frame

    @staticmethod
    def _kucuk_girdi(ebeveyn, etiket, satir):
        tk.Label(ebeveyn, text=etiket, bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 9)).grid(
            row=satir, column=0, sticky="w", pady=3
        )
        e = tk.Entry(ebeveyn, font=("Segoe UI", 9), relief=tk.SOLID, bd=1)
        e.grid(row=satir, column=1, sticky="ew", padx=(8, 0), pady=3, ipady=2)
        return e

    # ------------------------------------------------------------------
    # Sekme 2: Rezervasyon Sorgula / İptal
    # ------------------------------------------------------------------
    def _build_sorgu_sekmesi(self, ebeveyn):
        frame = tk.Frame(ebeveyn, bg=RENK["acik_bg"])

        ust = tk.LabelFrame(
            frame,
            text=" Rezervasyon Numarası ile Sorgula ",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=10,
            bd=1,
            relief=tk.SOLID,
        )
        ust.pack(fill=tk.X, pady=(0, 10))

        tk.Label(ust, text="Rez. No (örn. RZ-0001):", bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 9)).pack(
            anchor="w"
        )
        satir = tk.Frame(ust, bg=RENK["beyaz"])
        satir.pack(fill=tk.X, pady=(4, 0))

        self.sorgu_entry = tk.Entry(satir, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.sorgu_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4, padx=(0, 6))
        self.sorgu_entry.bind("<Return>", lambda _e: self._rez_sorgula())

        tk.Button(
            satir,
            text="Sorgula",
            command=self._rez_sorgula,
            bg=RENK["panel_bg"],
            fg="white",
            relief=tk.FLAT,
            padx=14,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        self.sorgu_sonuc_kutu = tk.LabelFrame(
            frame,
            text=" Rezervasyon Detayı ",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=10,
            bd=1,
            relief=tk.SOLID,
        )
        self.sorgu_sonuc_kutu.pack(fill=tk.X, pady=(0, 10))

        self.sorgu_detay_lbl = tk.Label(
            self.sorgu_sonuc_kutu,
            text="Sorgulamak için yukarıya rezervasyon numaranızı girin.",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            justify=tk.LEFT,
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.sorgu_detay_lbl.pack(fill=tk.X)

        self.btn_iptal = tk.Button(
            frame,
            text="❌ Rezervasyonu İptal Et",
            command=self._rez_iptal_et,
            bg="#DC2626",
            fg="white",
            relief=tk.FLAT,
            pady=9,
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
        frame = tk.Frame(ebeveyn, bg=RENK["acik_bg"])

        filtre_satir = tk.Frame(frame, bg=RENK["acik_bg"])
        filtre_satir.pack(fill=tk.X, pady=(0, 8))

        tk.Label(filtre_satir, text="Oda Tipi:", bg=RENK["acik_bg"], fg=RENK["metin"], font=("Segoe UI", 9, "bold")).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        self.tip_var = tk.StringVar(value="Tümü")
        self.tip_combo = ttk.Combobox(
            filtre_satir,
            textvariable=self.tip_var,
            values=["Tümü"] + list(config.ODA_TIPLERI),
            state="readonly",
            width=18,
        )
        self.tip_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.tip_combo.bind("<<ComboboxSelected>>", lambda _e: self._oda_tablosunu_doldur())

        self.oda_tablo = Tablo(
            frame,
            sutunlar=[
                ("no", "Oda"),
                ("tip", "Tip"),
                ("kapasite", "Kişi"),
                ("fiyat", "Fiyat"),
            ],
            genislikler=[55, 130, 55, 90],
            yukseklik=14,
        )
        self.oda_tablo.pack(fill=tk.BOTH, expand=True)
        self.oda_tablo.secim_bagla(self._tablodan_oda_onizle)

        tk.Label(
            frame,
            text="İpucu: Tablodan bir odaya tıklayarak soldaki 3D modelini inceleyebilirsiniz.",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=("Segoe UI", 8),
            wraplength=370,
            justify=tk.LEFT,
        ).pack(fill=tk.X, pady=(6, 0))

        return frame

    # ------------------------------------------------------------------
    # Tarih / Gece Senkronizasyonu ve İş Mantığı
    # ------------------------------------------------------------------
    def _sekme_degistir(self, sekme):
        self.aktif_sekme = sekme
        for k, f in self.sekme_frameleri.items():
            if k == sekme:
                f.pack(fill=tk.BOTH, expand=True)
            else:
                f.pack_forget()

        for k, btn in self.sekme_btnleri.items():
            if k == sekme:
                btn.config(bg=RENK["panel_bg"], fg="white")
            else:
                btn.config(bg="#CBD5E1", fg=RENK["metin"])

        if sekme == "odalar":
            self._oda_tablosunu_doldur()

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
        """Tarih ve kişi bilgisini doğrular; soldaki 3D kat planını açar."""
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

        toplam_oda = len(self.app.otel.odalar)
        if uygunlar:
            ilk_kat = max(1, uygunlar[0].no // 100)
            self.secim_durum_lbl.config(
                text=(
                    f"{len(uygunlar)} / {toplam_oda} oda uygun.\n"
                    f"Soldaki kat planında yeşil/altın renkli boş bir odaya tıklayın.\n"
                    f"(Kırmızı odalar dolu, gri odalar kapasite yetersizdir.)"
                ),
                fg="#065F46",
            )
        else:
            ilk_kat = 1
            self.secim_durum_lbl.config(
                text="Seçilen tarih ve kişi sayısı için uygun boş oda bulunamadı.",
                fg="#991B1B",
            )

        self.viewport.show_floor_plan(giris, cikis, kisi, kat=ilk_kat)

    def _oda_secildi(self, oda):
        """Soldaki 3D kat planından boş bir odaya tıklandığında çağrılır."""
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

        self.secim_durum_lbl.config(
            text=(
                f"Seçili Oda: {onizleme['oda_no']} ({onizleme['oda_tipi']})\n"
                f"Kapasite: {oda.kapasite} Kişi  •  Konaklama: {onizleme['gece']} Gece\n"
                f"Gecelik: {onizleme['gecelik_fiyat']:,} ₺  •  Toplam: {onizleme['toplam']:,} ₺"
            ),
            fg=RENK["metin"],
        )
        if not self.btn_oda_degistir.winfo_manager():
            self.btn_oda_degistir.pack(anchor="w", pady=(6, 0))

    def _viewport_modu_degisti(self, yeni_mod):
        if not hasattr(self, "secim_durum_lbl"):
            return
        if yeni_mod == "exterior" and self.secili_oda is None:
            self.secim_durum_lbl.config(
                text="Henüz oda seçilmedi.\nYukarıdaki butona basıp soldaki kat planından boş bir oda seçin.",
                fg=RENK["ikincil"],
            )

    def _rezervasyon_tamamla(self):
        if self.secili_oda is None:
            messagebox.showwarning(
                "Oda Seçilmedi",
                "Lütfen önce 'Kalınacak Oda Seçimi' butonuna basıp soldaki 3D kat planından boş bir oda seçin.",
            )
            return

        try:
            giris, cikis, kisi = self._parametreleri_dogrula()
            ad = dogrulama.ad_dogrula(self.ad_entry.get(), "Ad")
            soyad = dogrulama.ad_dogrula(self.soyad_entry.get(), "Soyad")
            telefon = dogrulama.telefon_dogrula(self.tel_entry.get())
            onizleme = self.app.otel.rezervasyon_onizle(self.secili_oda.no, giris, cikis, kisi)
        except OtelHatasi as e:
            messagebox.showerror("Doğrulama Hatası", str(e))
            return

        onay = messagebox.askyesno(
            "Rezervasyon Onayı",
            f"Misafir: {ad} {soyad} ({telefon})\n"
            f"Oda: {onizleme['oda_no']} - {onizleme['oda_tipi']}\n"
            f"Tarihler: {giris.strftime(config.EKRAN_TARIH_FORMATI)} → {cikis.strftime(config.EKRAN_TARIH_FORMATI)} ({onizleme['gece']} gece)\n"
            f"Kişi: {kisi}\n"
            f"Toplam Tutar: {onizleme['toplam']:,} ₺\n\n"
            "Rezervasyonu onaylıyor musunuz?",
        )
        if not onay:
            return

        try:
            musteri = Musteri(ad, soyad, telefon)
            rez = self.app.otel.rezervasyon_olustur(musteri, self.secili_oda.no, giris, cikis, kisi)
        except OtelHatasi as e:
            messagebox.showerror("Rezervasyon Hatası", str(e))
            return

        messagebox.showinfo(
            "Rezervasyon Oluşturuldu",
            f"Rezervasyonunuz başarıyla kaydedildi!\n\n"
            f"Rezervasyon No: {rez.no}\n"
            f"Oda: {rez.oda_no}\n"
            f"Toplam Ücret: {rez.toplam:,} ₺\n\n"
            "Sorgulama ve iptal işlemleri için rezervasyon numaranızı saklayın.",
        )

        # Formu sıfırla ve kat planı verisini güncelle
        self.ad_entry.delete(0, tk.END)
        self.soyad_entry.delete(0, tk.END)
        self.tel_entry.delete(0, tk.END)
        self.secili_oda = None
        if self.btn_oda_degistir.winfo_manager():
            self.btn_oda_degistir.pack_forget()
        self.secim_durum_lbl.config(
            text=f"Son rezervasyon ({rez.no}) kaydedildi. Yeni arama yapabilirsiniz.",
            fg="#065F46",
        )
        self.viewport.refresh_current_view()

    # ------------------------------------------------------------------
    # Sorgula / İptal ve Tüm Odalar Yardımcıları
    # ------------------------------------------------------------------
    def _rez_sorgula(self):
        try:
            aranan = dogrulama.bos_olmayan(self.sorgu_entry.get(), "Rezervasyon numarası")
            rez = self.app.otel.rezervasyon_bul(aranan)
        except OtelHatasi as e:
            self.sorgulanan_rez = None
            self.btn_iptal.config(state=tk.DISABLED)
            self.sorgu_detay_lbl.config(text=str(e), fg="#991B1B")
            return

        self.sorgulanan_rez = rez
        self.sorgu_detay_lbl.config(
            text=(
                f"Rezervasyon No: {rez.no}\n"
                f"Durum: {rez.durum}\n"
                f"Misafir: {rez.musteri.tam_ad} ({rez.musteri.telefon})\n"
                f"Oda: {rez.oda_no}  •  Kişi: {rez.kisi}\n"
                f"Giriş: {rez.giris.strftime(config.EKRAN_TARIH_FORMATI)}  "
                f"Çıkış: {rez.cikis.strftime(config.EKRAN_TARIH_FORMATI)} ({rez.gece} gece)\n"
                f"Toplam Tutar: {rez.toplam:,} ₺"
            ),
            fg=RENK["metin"],
        )
        self.btn_iptal.config(state=tk.NORMAL if rez.aktif_mi() else tk.DISABLED)

        try:
            oda = self.app.otel.oda_bul(rez.oda_no)
            self.viewport.show_room_detail(oda, kat_planina_don=False)
        except OtelHatasi:
            pass

    def _rez_iptal_et(self):
        if self.sorgulanan_rez is None:
            return
        onay = messagebox.askyesno(
            "İptal Onayı",
            f"{self.sorgulanan_rez.no} numaralı rezervasyonu iptal etmek istediğinize emin misiniz?",
        )
        if not onay:
            return

        try:
            rez = self.app.otel.rezervasyon_iptal(self.sorgulanan_rez.no)
        except OtelHatasi as e:
            messagebox.showerror("İptal Hatası", str(e))
            return

        messagebox.showinfo("İptal Edildi", f"{rez.no} numaralı rezervasyon iptal edildi.")
        self._rez_sorgula()
        self.viewport.refresh_current_view()

    def _oda_tablosunu_doldur(self):
        tip = self.tip_var.get()
        odalar = self.app.otel.odalari_getir(None if tip == "Tümü" else tip)
        satirlar = [
            (oda.no, (oda.no, oda.tip, oda.kapasite, f"{oda.fiyat:,} ₺"))
            for oda in sorted(odalar, key=lambda o: o.no)
        ]
        self.oda_tablo.doldur(satirlar)

    def _tablodan_oda_onizle(self):
        secim = self.oda_tablo.secili_id()
        if not secim:
            return
        try:
            oda = self.app.otel.oda_bul(secim)
            self.viewport.show_room_detail(oda, kat_planina_don=False)
        except OtelHatasi:
            pass

    # ------------------------------------------------------------------
    # Yaşam Döngüsü
    # ------------------------------------------------------------------
    def yenile(self):
        self.viewport.baslat()
        self.viewport.refresh_current_view()
        if self.aktif_sekme == "odalar":
            self._oda_tablosunu_doldur()

    def gizlendi(self):
        self.viewport.durdur()
