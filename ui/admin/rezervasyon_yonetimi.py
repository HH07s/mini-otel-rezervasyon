import tkinter as tk
from tkinter import messagebox

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import RENK, Sayfa, Tablo, form_alani, para_formatla


class RezervasyonYonetimiSayfasi(Sayfa):
    """Yönetici rezervasyon arama, sürüklenebilir fiş detayı, güncelleme ve iptal sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.acik_fis_rez_no = None
        self._fis_x = 0
        self._fis_y = 0
        self._surukle_bas_x = 0
        self._surukle_bas_y = 0
        self._build_ui()
        self._build_receipt_overlay()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=20, pady=14)
        ust.pack(fill=tk.X)

        tk.Label(
            ust,
            text="Rezervasyon Yönetimi",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=("Segoe UI", 15, "bold"),
        ).pack(side=tk.LEFT)

        ara_kutu = tk.Frame(ust, bg=RENK["acik_bg"])
        ara_kutu.pack(side=tk.RIGHT)

        self.ara_entry = tk.Entry(ara_kutu, width=26, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.ara_entry.pack(side=tk.LEFT, ipady=3, padx=(0, 6))
        self.ara_entry.bind("<KeyRelease>", lambda _e: self._ara())

        tk.Button(
            ara_kutu,
            text="Ara",
            command=self._ara,
            bg=RENK["panel_bg"],
            fg="white",
            relief=tk.FLAT,
            padx=12,
            pady=5,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT)

        govde = tk.Frame(self, bg=RENK["acik_bg"], padx=20)
        govde.pack(fill=tk.BOTH, expand=True)

        self.tablo = Tablo(
            govde,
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
            genislikler=[85, 160, 60, 95, 95, 50, 90, 75],
            yukseklik=16,
        )
        self.tablo.pack(fill=tk.BOTH, expand=True)
        self.tablo.tree.bind("<Double-1>", lambda _e: self._detay_goster())

        alt = tk.Frame(self, bg=RENK["acik_bg"], padx=20, pady=12)
        alt.pack(fill=tk.X)

        tk.Button(
            alt,
            text="🧾 Fiş / Detay Göster",
            command=self._detay_goster,
            bg=RENK["panel_bg"],
            fg="white",
            relief=tk.FLAT,
            padx=14,
            pady=7,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            alt,
            text="✎ Rezervasyonu Güncelle",
            command=self._guncelle_penceresi,
            bg=RENK["mavi"],
            fg="white",
            relief=tk.FLAT,
            padx=14,
            pady=7,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            alt,
            text="❌ Rezervasyonu İptal Et",
            command=self._iptal_et,
            bg=RENK["dolu"],
            fg="white",
            relief=tk.FLAT,
            padx=14,
            pady=7,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT)

    # ------------------------------------------------------------------
    # Sürüklenebilir Rezervasyon Fişi (Receipt Overlay)
    # ------------------------------------------------------------------
    def _build_receipt_overlay(self):
        self.fis_paneli = tk.Frame(
            self,
            width=340,
            bg="#FFFDF9",
            highlightbackground=RENK["altin"],
            highlightthickness=2,
        )

        # Sürüklenebilir başlık çubuğu
        self.fis_baslik_bar = tk.Frame(self.fis_paneli, bg=RENK["koyu_bg"], padx=10, pady=8, cursor="fleur")
        self.fis_baslik_bar.pack(fill=tk.X)

        self.fis_baslik_lbl = tk.Label(
            self.fis_baslik_bar,
            text="✦ REZERVASYON FİŞİ",
            bg=RENK["koyu_bg"],
            fg=RENK["altin_parlak"],
            font=("Segoe UI", 9, "bold"),
            cursor="fleur",
        )
        self.fis_baslik_lbl.pack(side=tk.LEFT)

        tk.Button(
            self.fis_baslik_bar,
            text="✕",
            command=self._fisi_kapat,
            bg=RENK["koyu_bg"],
            fg="#CBD5E1",
            activebackground="#334155",
            activeforeground="white",
            relief=tk.FLAT,
            padx=6,
            pady=0,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        for w in (self.fis_baslik_bar, self.fis_baslik_lbl):
            w.bind("<ButtonPress-1>", self._fis_surukle_basla)
            w.bind("<B1-Motion>", self._fis_surukle_hareket)

        # Fiş gövdesi
        govde = tk.Frame(self.fis_paneli, bg="#FFFDF9", padx=16, pady=12)
        govde.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            govde,
            text="GRAND HORIZON HOTEL",
            bg="#FFFDF9",
            fg=RENK["metin"],
            font=("Segoe UI", 11, "bold"),
        ).pack()
        tk.Label(
            govde,
            text="Resmi Rezervasyon & Konaklama Fişi",
            bg="#FFFDF9",
            fg=RENK["ikincil"],
            font=("Segoe UI", 8),
        ).pack(pady=(0, 6))

        self.fis_durum_lbl = tk.Label(
            govde,
            text="● AKTİF",
            bg=RENK["musait_bg"],
            fg="#065F46",
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=3,
        )
        self.fis_durum_lbl.pack(pady=(0, 8))

        tk.Label(
            govde,
            text="------------------------------------------",
            bg="#FFFDF9",
            fg="#CBD5E1",
            font=("Consolas", 9),
        ).pack(fill=tk.X)

        self.fis_alanlar_frame = tk.Frame(govde, bg="#FFFDF9")
        self.fis_alanlar_frame.pack(fill=tk.X, pady=6)
        self.fis_alanlar_frame.grid_columnconfigure(1, weight=1)

        self.fis_deger_etiketleri = {}
        satirlar = [
            ("no", "Fiş / Rez No:"),
            ("musteri", "Misafir:"),
            ("telefon", "Telefon:"),
            ("oda", "Oda:"),
            ("giris", "Giriş Tarihi:"),
            ("cikis", "Çıkış Tarihi:"),
            ("sure", "Süre & Kişi:"),
            ("olusturma", "Kayıt Zamanı:"),
        ]
        for idx, (anahtar, baslik) in enumerate(satirlar):
            tk.Label(
                self.fis_alanlar_frame,
                text=baslik,
                bg="#FFFDF9",
                fg=RENK["ikincil"],
                font=("Segoe UI", 9),
                anchor="w",
            ).grid(row=idx, column=0, sticky="w", pady=2)

            deger_lbl = tk.Label(
                self.fis_alanlar_frame,
                text="-",
                bg="#FFFDF9",
                fg=RENK["metin"],
                font=("Segoe UI", 9, "bold"),
                anchor="e",
            )
            deger_lbl.grid(row=idx, column=1, sticky="e", pady=2)
            self.fis_deger_etiketleri[anahtar] = deger_lbl

        tk.Label(
            govde,
            text="------------------------------------------",
            bg="#FFFDF9",
            fg="#CBD5E1",
            font=("Consolas", 9),
        ).pack(fill=tk.X)

        toplam_satir = tk.Frame(govde, bg="#F8F3E8", padx=10, pady=8)
        toplam_satir.pack(fill=tk.X, pady=(6, 10))
        tk.Label(
            toplam_satir,
            text="TOPLAM TUTAR",
            bg="#F8F3E8",
            fg=RENK["metin"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side=tk.LEFT)
        self.fis_toplam_lbl = tk.Label(
            toplam_satir,
            text="0 ₺",
            bg="#F8F3E8",
            fg="#0F766E",
            font=("Segoe UI", 12, "bold"),
        )
        self.fis_toplam_lbl.pack(side=tk.RIGHT)

        alt_btnler = tk.Frame(govde, bg="#FFFDF9")
        alt_btnler.pack(fill=tk.X)

        self.fis_guncelle_btn = tk.Button(
            alt_btnler,
            text="✎ Güncelle",
            command=self._fisten_guncelle,
            bg=RENK["mavi"],
            fg="white",
            relief=tk.FLAT,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.fis_guncelle_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))

        tk.Button(
            alt_btnler,
            text="Kapat",
            command=self._fisi_kapat,
            bg="#E2E8F0",
            fg=RENK["metin"],
            relief=tk.FLAT,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(4, 0))

    def _fis_surukle_basla(self, event):
        self._surukle_bas_x = event.x_root
        self._surukle_bas_y = event.y_root
        self._fis_x = self.fis_paneli.winfo_x()
        self._fis_y = self.fis_paneli.winfo_y()

    def _fis_surukle_hareket(self, event):
        dx = event.x_root - self._surukle_bas_x
        dy = event.y_root - self._surukle_bas_y
        sayfa_w = max(360, self.winfo_width())
        sayfa_h = max(420, self.winfo_height())
        fis_w = max(320, self.fis_paneli.winfo_width())
        fis_h = max(360, self.fis_paneli.winfo_height())

        nx = max(8, min(sayfa_w - fis_w - 8, self._fis_x + dx))
        ny = max(8, min(sayfa_h - fis_h - 8, self._fis_y + dy))
        self.fis_paneli.place(x=nx, y=ny)
        self.fis_paneli.lift()

    def _fisi_ac(self, rez):
        self.acik_fis_rez_no = rez.no
        self.fis_baslik_lbl.config(text=f"✦ REZERVASYON FİŞİ  •  {rez.no}")

        if rez.aktif_mi():
            self.fis_durum_lbl.config(text="● AKTİF REZERVASYON", bg=RENK["musait_bg"], fg="#065F46")
            self.fis_guncelle_btn.config(state=tk.NORMAL)
        else:
            self.fis_durum_lbl.config(text="● İPTAL EDİLDİ", bg=RENK["dolu_bg"], fg="#991B1B")
            self.fis_guncelle_btn.config(state=tk.DISABLED)

        try:
            oda = self.app.otel.oda_bul(rez.oda_no)
            oda_metni = f"{rez.oda_no} ({oda.tip})"
        except OtelHatasi:
            oda_metni = str(rez.oda_no)

        self.fis_deger_etiketleri["no"].config(text=rez.no)
        self.fis_deger_etiketleri["musteri"].config(text=rez.musteri.tam_ad)
        self.fis_deger_etiketleri["telefon"].config(text=rez.musteri.telefon)
        self.fis_deger_etiketleri["oda"].config(text=oda_metni)
        self.fis_deger_etiketleri["giris"].config(text=rez.giris.strftime(config.EKRAN_TARIH_FORMATI))
        self.fis_deger_etiketleri["cikis"].config(text=rez.cikis.strftime(config.EKRAN_TARIH_FORMATI))
        self.fis_deger_etiketleri["sure"].config(text=f"{rez.gece} Gece  •  {rez.kisi} Kişi")
        self.fis_deger_etiketleri["olusturma"].config(text=rez.olusturma or "-")
        self.fis_toplam_lbl.config(text=para_formatla(rez.toplam))

        if not self.fis_paneli.winfo_manager():
            sayfa_w = self.winfo_width()
            x0 = max(24, sayfa_w - 375) if sayfa_w > 420 else 24
            self.fis_paneli.place(x=x0, y=58)
        self.fis_paneli.lift()

    def _fisi_kapat(self):
        self.acik_fis_rez_no = None
        if self.fis_paneli.winfo_manager():
            self.fis_paneli.place_forget()

    def _fisten_guncelle(self):
        if not self.acik_fis_rez_no:
            return
        try:
            rez = self.app.otel.rezervasyon_bul(self.acik_fis_rez_no)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return
        self._guncelle_penceresi(rez)

    # ------------------------------------------------------------------
    # Standart Rezervasyon İşlemleri
    # ------------------------------------------------------------------
    def _secili_rez(self):
        rez_no = self.tablo.secili_id()
        if not rez_no:
            messagebox.showwarning("Seçim Yok", "Lütfen tablodan bir rezervasyon seçin.")
            return None
        try:
            return self.app.otel.rezervasyon_bul(rez_no)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return None

    def _detay_goster(self):
        rez = self._secili_rez()
        if not rez:
            return
        self._fisi_ac(rez)

    def _guncelle_penceresi(self, rez=None):
        if rez is None:
            rez = self._secili_rez()
        if not rez:
            return
        if not rez.aktif_mi():
            messagebox.showerror("Güncellenemez", "İptal edilmiş rezervasyon güncellenemez.")
            return

        pencere = tk.Toplevel(self)
        pencere.title(f"Rezervasyon Güncelle — {rez.no}")
        pencere.geometry("360x260")
        pencere.configure(bg=RENK["beyaz"])
        pencere.transient(self.winfo_toplevel())
        pencere.grab_set()

        kutu = tk.Frame(pencere, bg=RENK["beyaz"], padx=18, pady=14)
        kutu.pack(fill=tk.BOTH, expand=True)

        oda_e = form_alani(kutu, "Oda No:", 0, varsayilan=rez.oda_no, bg=RENK["beyaz"])
        giris_e = form_alani(
            kutu, "Giriş (GG.AA.YYYY):", 1, varsayilan=rez.giris.strftime(config.EKRAN_TARIH_FORMATI), bg=RENK["beyaz"]
        )
        cikis_e = form_alani(
            kutu, "Çıkış (GG.AA.YYYY):", 2, varsayilan=rez.cikis.strftime(config.EKRAN_TARIH_FORMATI), bg=RENK["beyaz"]
        )
        kisi_e = form_alani(kutu, "Kişi Sayısı:", 3, varsayilan=rez.kisi, bg=RENK["beyaz"])

        def kaydet():
            try:
                oda_no = dogrulama.pozitif_tamsayi(oda_e.get(), "Oda numarası")
                giris = dogrulama.tarih_coz(giris_e.get())
                cikis = dogrulama.tarih_coz(cikis_e.get())
                kisi = dogrulama.pozitif_tamsayi(kisi_e.get(), "Kişi sayısı")
                guncel = self.app.otel.rezervasyon_guncelle(rez.no, oda_no, giris, cikis, kisi)
            except OtelHatasi as e:
                messagebox.showerror("Güncelleme Hatası", str(e), parent=pencere)
                return
            messagebox.showinfo(
                "Güncellendi",
                f"{guncel.no} güncellendi.\nYeni Toplam: {para_formatla(guncel.toplam)} ({guncel.gece} gece)",
                parent=pencere,
            )
            pencere.destroy()
            self.yenile()

        tk.Button(
            pencere,
            text="Değişiklikleri Kaydet",
            command=kaydet,
            bg="#0F766E",
            fg="white",
            relief=tk.FLAT,
            pady=8,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(fill=tk.X, padx=18, pady=(0, 14))

    def _iptal_et(self):
        rez = self._secili_rez()
        if not rez:
            return
        if not messagebox.askyesno("İptal Onayı", f"{rez.no} numaralı rezervasyon iptal edilsin mi?"):
            return
        try:
            self.app.otel.rezervasyon_iptal(rez.no)
        except OtelHatasi as e:
            messagebox.showerror("İptal Hatası", str(e))
            return
        messagebox.showinfo("İptal Edildi", f"{rez.no} iptal edildi.")
        self.yenile()

    def _ara(self):
        anahtar = self.ara_entry.get()
        kayitlar = self.app.otel.rezervasyon_ara(anahtar)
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
            for r in reversed(kayitlar)
        ]
        self.tablo.doldur(satirlar)

    def yenile(self):
        self._ara()
        if self.acik_fis_rez_no and self.fis_paneli.winfo_manager():
            try:
                guncel = self.app.otel.rezervasyon_bul(self.acik_fis_rez_no)
                self._fisi_ac(guncel)
            except OtelHatasi:
                self._fisi_kapat()
