import tkinter as tk
from tkinter import messagebox

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import (
    FONT_ALT_BASLIK,
    FONT_ETIKET,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    buton_olustur,
    form_alani,
    girdi_olustur,
    hover_bagla,
    para_formatla,
)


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
        ust = tk.Frame(self, bg=RENK["acik_bg"])
        ust.pack(fill=tk.X, padx=28, pady=(22, 14))

        baslik_kutu = tk.Frame(ust, bg=RENK["acik_bg"])
        baslik_kutu.pack(side=tk.LEFT)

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
            text="Tüm rezervasyonları arayın, fiş detayını inceleyin veya güncelleyin",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        ara_kutu = tk.Frame(ust, bg=RENK["acik_bg"])
        ara_kutu.pack(side=tk.RIGHT)

        self.ara_entry = girdi_olustur(ara_kutu, width=26)
        self.ara_entry.pack(side=tk.LEFT, ipady=5, padx=(0, 8))
        self.ara_entry.bind("<KeyRelease>", lambda _e: self._ara())

        buton_olustur(
            ara_kutu,
            text="Ara",
            command=self._ara,
            stil="birincil",
            padx=14,
            pady=6,
        ).pack(side=tk.LEFT)

        govde = tk.Frame(self, bg=RENK["acik_bg"])
        govde.pack(fill=tk.BOTH, expand=True, padx=28)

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

        alt = tk.Frame(self, bg=RENK["acik_bg"])
        alt.pack(fill=tk.X, padx=28, pady=16)

        buton_olustur(
            alt,
            text="Fiş / Detay Göster",
            command=self._detay_goster,
            stil="ikincil",
            padx=14,
            pady=8,
        ).pack(side=tk.LEFT, padx=(0, 8))

        buton_olustur(
            alt,
            text="Rezervasyonu Güncelle",
            command=self._guncelle_penceresi,
            stil="birincil",
            padx=14,
            pady=8,
        ).pack(side=tk.LEFT, padx=(0, 8))

        buton_olustur(
            alt,
            text="Rezervasyonu İptal Et",
            command=self._iptal_et,
            stil="tehlike_acik",
            padx=14,
            pady=8,
        ).pack(side=tk.LEFT)

    # ------------------------------------------------------------------
    # Sürüklenebilir Rezervasyon Fişi (Receipt Overlay)
    # ------------------------------------------------------------------
    def _build_receipt_overlay(self):
        self.fis_paneli = tk.Frame(
            self,
            width=350,
            bg=RENK["beyaz"],
            highlightbackground=RENK["kenarlik_koyu"],
            highlightthickness=1,
        )

        # Sürüklenebilir başlık çubuğu
        self.fis_baslik_bar = tk.Frame(self.fis_paneli, bg=RENK["marka"], padx=14, pady=10, cursor="fleur")
        self.fis_baslik_bar.pack(fill=tk.X)

        self.fis_baslik_lbl = tk.Label(
            self.fis_baslik_bar,
            text="✦ REZERVASYON FİŞİ",
            bg=RENK["marka"],
            fg="#FFFFFF",
            font=FONT_KUCUK_KALIN,
            cursor="fleur",
        )
        self.fis_baslik_lbl.pack(side=tk.LEFT)

        kapat_btn = tk.Button(
            self.fis_baslik_bar,
            text="✕",
            command=self._fisi_kapat,
            bg=RENK["marka"],
            fg="#E5E7EB",
            activebackground=RENK["marka_hover"],
            activeforeground="#FFFFFF",
            relief=tk.FLAT,
            bd=0,
            padx=6,
            pady=0,
            font=FONT_KUCUK_KALIN,
            cursor="hand2",
        )
        kapat_btn.pack(side=tk.RIGHT)
        hover_bagla(kapat_btn, RENK["marka"], RENK["marka_hover"], normal_fg="#E5E7EB", hover_fg="#FFFFFF")

        for w in (self.fis_baslik_bar, self.fis_baslik_lbl):
            w.bind("<ButtonPress-1>", self._fis_surukle_basla)
            w.bind("<B1-Motion>", self._fis_surukle_hareket)

        # Fiş gövdesi
        govde = tk.Frame(self.fis_paneli, bg=RENK["beyaz"], padx=18, pady=14)
        govde.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            govde,
            text="GRAND HORIZON RESORT & SPA",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
        ).pack()
        tk.Label(
            govde,
            text="Resmi Rezervasyon & Konaklama Fişi",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
        ).pack(pady=(2, 8))

        self.fis_durum_lbl = tk.Label(
            govde,
            text="● AKTİF",
            bg=RENK["musait_bg"],
            fg=RENK["musait"],
            font=FONT_ETIKET,
            padx=10,
            pady=3,
        )
        self.fis_durum_lbl.pack(pady=(0, 10))

        tk.Frame(govde, bg=RENK["kenarlik"], height=1).pack(fill=tk.X)

        self.fis_alanlar_frame = tk.Frame(govde, bg=RENK["beyaz"])
        self.fis_alanlar_frame.pack(fill=tk.X, pady=8)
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
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=FONT_KUCUK,
                anchor="w",
            ).grid(row=idx, column=0, sticky="w", pady=3)

            deger_lbl = tk.Label(
                self.fis_alanlar_frame,
                text="-",
                bg=RENK["beyaz"],
                fg=RENK["metin"],
                font=FONT_KUCUK_KALIN,
                anchor="e",
            )
            deger_lbl.grid(row=idx, column=1, sticky="e", pady=3)
            self.fis_deger_etiketleri[anahtar] = deger_lbl

        tk.Frame(govde, bg=RENK["kenarlik"], height=1).pack(fill=tk.X)

        toplam_satir = tk.Frame(govde, bg=RENK["bronz_bg"], padx=12, pady=10)
        toplam_satir.pack(fill=tk.X, pady=(10, 12))
        tk.Label(
            toplam_satir,
            text="TOPLAM TUTAR",
            bg=RENK["bronz_bg"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT)
        self.fis_toplam_lbl = tk.Label(
            toplam_satir,
            text="0 ₺",
            bg=RENK["bronz_bg"],
            fg=RENK["marka"],
            font=("Segoe UI", 12, "bold"),
        )
        self.fis_toplam_lbl.pack(side=tk.RIGHT)

        alt_btnler = tk.Frame(govde, bg=RENK["beyaz"])
        alt_btnler.pack(fill=tk.X)

        self.fis_guncelle_btn = buton_olustur(
            alt_btnler,
            text="Güncelle",
            command=self._fisten_guncelle,
            stil="birincil",
            pady=7,
        )
        self.fis_guncelle_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        buton_olustur(
            alt_btnler,
            text="Kapat",
            command=self._fisi_kapat,
            stil="ikincil",
            pady=7,
        ).pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))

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
            self.fis_durum_lbl.config(text="● AKTİF REZERVASYON", bg=RENK["musait_bg"], fg=RENK["musait"])
            self.fis_guncelle_btn.config(state=tk.NORMAL)
        else:
            self.fis_durum_lbl.config(text="● İPTAL EDİLDİ", bg=RENK["dolu_bg"], fg=RENK["dolu"])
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
            x0 = max(24, sayfa_w - 385) if sayfa_w > 420 else 24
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
        pencere.geometry("400x325")
        pencere.resizable(False, False)
        pencere.configure(bg=RENK["beyaz"])
        pencere.transient(self.winfo_toplevel())
        pencere.grab_set()

        ust_bilgi = tk.Frame(pencere, bg=RENK["beyaz"])
        ust_bilgi.pack(fill=tk.X, padx=24, pady=(20, 8))
        tk.Label(
            ust_bilgi,
            text="Rezervasyon Bilgilerini Güncelle",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            ust_bilgi,
            text=f"Fiş No: {rez.no}  •  Misafir: {rez.musteri.tam_ad}",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        kutu = tk.Frame(pencere, bg=RENK["beyaz"], padx=24, pady=8)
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

        buton_olustur(
            pencere,
            text="Değişiklikleri Kaydet",
            command=kaydet,
            stil="birincil",
            pady=9,
        ).pack(fill=tk.X, padx=24, pady=(4, 20))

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
