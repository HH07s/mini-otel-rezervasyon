"""Yönetici paneli Oda Yönetimi sayfası.

Solda oda listesi, sağda seçili odanın bilgi kartı ve ekleme/güncelleme/silme formu bulunur.
"""

from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from core.otel import Otel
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
    Sayfa,
    Tablo,
    buton_olustur,
    form_alani,
    girdi_olustur,
    kart_cerceve,
    para_formatla,
)


class OdaYonetimiSayfasi(Sayfa):
    """Oda listesi, bugünkü doluluk durumu ve oda ekleme/güncelleme/silme sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self._secili_oda_no = None
        self._ozet_modu = "yeni"
        self._build_ui()

    def _build_ui(self):
        """Başlık ve özet çiplerini, filtre çubuğunu, oda tablosunu ve sağdaki oda formunu kurar."""
        # 1. Üst başlık ve özet kutuları
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=24)
        ust.pack(fill=tk.X, pady=(18, 10))

        sol_baslik = tk.Frame(ust, bg=RENK["acik_bg"])
        sol_baslik.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(
            sol_baslik,
            text="Oda Yönetimi",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            sol_baslik,
            text="Oda envanteri, bugünkü doluluk durumu ve hızlı fiyat/kapasite düzenleme",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        sag_kpi = tk.Frame(ust, bg=RENK["acik_bg"])
        sag_kpi.pack(side=tk.RIGHT)

        self.kpi_toplam_lbl = self._kpi_cip_olustur(sag_kpi, "Toplam Oda", RENK["metin"])
        self.kpi_dolu_lbl = self._kpi_cip_olustur(sag_kpi, "Bugün Dolu", RENK["dolu"])
        self.kpi_musait_lbl = self._kpi_cip_olustur(sag_kpi, "Bugün Müsait", RENK["musait"], son=True)

        # 2. Filtre Araç Çubuğu
        filtre_kart = kart_cerceve(self, padx=14, pady=10)
        filtre_kart.pack(fill=tk.X, padx=24, pady=(0, 12))

        tk.Label(
            filtre_kart,
            text="Ara",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.ara_entry = girdi_olustur(filtre_kart, width=22)
        self.ara_entry.pack(side=tk.LEFT, ipady=4, padx=(0, 14))
        self.ara_entry.bind("<KeyRelease>", lambda _e: self.yenile())

        tk.Label(
            filtre_kart,
            text="Oda Tipi",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.tip_filtre_var = tk.StringVar(value="Tümü")
        self.tip_filtre_combo = ttk.Combobox(
            filtre_kart,
            textvariable=self.tip_filtre_var,
            values=["Tümü"] + list(config.ODA_TIPLERI),
            state="readonly",
            width=16,
            font=FONT_NORMAL,
        )
        self.tip_filtre_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.tip_filtre_combo.bind("<<ComboboxSelected>>", lambda _e: self.yenile())

        buton_olustur(
            filtre_kart,
            text="Sıfırla",
            command=self._filtre_sifirla,
            stil="ikincil",
            padx=12,
            pady=5,
        ).pack(side=tk.LEFT)

        buton_olustur(
            filtre_kart,
            text="+ Yeni Oda",
            command=self._yeni_oda_modu,
            stil="birincil",
            padx=14,
            pady=5,
        ).pack(side=tk.RIGHT)

        # 3. İki bölmeli gövde: solda liste, sağda seçili oda
        govde = tk.Frame(self, bg=RENK["acik_bg"], padx=24)
        govde.pack(fill=tk.BOTH, expand=True, pady=(0, 18))

        # Sol Panel: Oda Envanteri Kartı
        sol_kart = kart_cerceve(govde, padx=16, pady=14)
        sol_kart.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 14))

        sol_baslik_row = tk.Frame(sol_kart, bg=RENK["beyaz"])
        sol_baslik_row.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            sol_baslik_row,
            text="Oda Envanteri",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(side=tk.LEFT)

        self.liste_sayac_lbl = tk.Label(
            sol_baslik_row,
            text="0 oda",
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            padx=8,
            pady=3,
        )
        self.liste_sayac_lbl.pack(side=tk.RIGHT)

        self.tablo = Tablo(
            sol_kart,
            sutunlar=[
                ("no", "Oda No"),
                ("tip", "Oda Tipi"),
                ("kapasite", "Kapasite"),
                ("fiyat", "Gecelik Fiyat"),
                ("durum", "Bugün"),
                ("rez_say", "Aktif Rez."),
            ],
            genislikler=[70, 125, 75, 105, 85, 80],
            yukseklik=16,
        )
        self.tablo.tree.tag_configure("dolu_oda", foreground=RENK["dolu"])
        self.tablo.tree.tag_configure("musait_oda", foreground=RENK["musait"])
        self.tablo.pack(fill=tk.BOTH, expand=True)
        self.tablo.secim_bagla(self._satir_secildi)

        # Sağ panel: oda kartı ve düzenleme formu
        form_kart = kart_cerceve(govde, padx=18, pady=16, width=380)
        form_kart.pack(side=tk.RIGHT, fill=tk.Y)
        form_kart.pack_propagate(False)

        kart_ust = tk.Frame(form_kart, bg=RENK["beyaz"])
        kart_ust.pack(fill=tk.X, pady=(0, 12))

        self.kart_baslik_lbl = tk.Label(
            kart_ust,
            text="Yeni Oda Kaydı",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_BASLIK,
            anchor="w",
        )
        self.kart_baslik_lbl.pack(side=tk.LEFT)

        self.kart_durum_lbl = tk.Label(
            kart_ust,
            text="YENİ KAYIT",
            bg=RENK["bronz_bg"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
            padx=9,
            pady=4,
        )
        self.kart_durum_lbl.pack(side=tk.RIGHT)

        # Yumuşak özet kutusu (Kat, Aktif Rezervasyon, Toplam Aktif Gelir veya Yeni Kayıt ipucu)
        self.ozet_kutusu = tk.Frame(
            form_kart,
            bg=RENK["acik_bg"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=12,
            pady=10,
        )
        self.ozet_kutusu.pack(fill=tk.X, pady=(0, 14))

        self.ozet_ipucu_lbl = tk.Label(
            self.ozet_kutusu,
            text="Yeni oda eklemek için bilgileri doldurun veya soldaki envanterden bir oda seçin.",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            justify="left",
            wraplength=316,
            anchor="w",
        )

        self.ozet_metrik_satir = tk.Frame(self.ozet_kutusu, bg=RENK["acik_bg"])
        self.ozet_kat_lbl = self._ozet_metrik_olustur(self.ozet_metrik_satir, "KAT", "—", 0)
        self.ozet_rez_lbl = self._ozet_metrik_olustur(self.ozet_metrik_satir, "AKTİF REZ.", "0", 1)
        self.ozet_gelir_lbl = self._ozet_metrik_olustur(self.ozet_metrik_satir, "AKTİF GELİR", "0 ₺", 2)

        self._ozet_mod_ayarla("yeni")

        # 2 Sütunlu Oda Formu
        form = tk.Frame(form_kart, bg=RENK["beyaz"])
        form.pack(fill=tk.X)

        self.no_entry = form_alani(form, "Oda No", 0, bg=RENK["beyaz"])

        tk.Label(
            form,
            text="Oda Tipi",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        ).grid(row=1, column=0, sticky="w", padx=(0, 10), pady=5)
        self.tip_var = tk.StringVar(value=config.ODA_TIPLERI[0])
        self.tip_combo = ttk.Combobox(
            form,
            textvariable=self.tip_var,
            values=list(config.ODA_TIPLERI),
            state="readonly",
            font=FONT_NORMAL,
        )
        self.tip_combo.grid(row=1, column=1, sticky="ew", pady=5)

        self.kapasite_entry = form_alani(form, "Kapasite", 2, bg=RENK["beyaz"])
        self.fiyat_entry = form_alani(form, "Gecelik Fiyat (₺)", 3, bg=RENK["beyaz"])

        tk.Frame(form_kart, height=1, bg=RENK["kenarlik"]).pack(fill=tk.X, pady=(16, 14))

        # İşlem Butonları (2 Satır x 2 Sütun)
        btn_kutu = tk.Frame(form_kart, bg=RENK["beyaz"])
        btn_kutu.pack(fill=tk.X)

        satir1 = tk.Frame(btn_kutu, bg=RENK["beyaz"])
        satir1.pack(fill=tk.X, pady=(0, 8))

        buton_olustur(
            satir1,
            text="Kaydet / Güncelle",
            command=self._oda_guncelle,
            stil="birincil",
            padx=10,
            pady=8,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        buton_olustur(
            satir1,
            text="Yeni Oda Ekle",
            command=self._oda_ekle,
            stil="koyu",
            padx=10,
            pady=8,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

        satir2 = tk.Frame(btn_kutu, bg=RENK["beyaz"])
        satir2.pack(fill=tk.X)

        buton_olustur(
            satir2,
            text="Seçili Odayı Sil",
            command=self._oda_sil,
            stil="tehlike_acik",
            padx=10,
            pady=8,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        buton_olustur(
            satir2,
            text="Formu Temizle",
            command=self._form_temizle,
            stil="ikincil",
            padx=10,
            pady=8,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

    def _kpi_cip_olustur(self, ebeveyn, baslik, deger_renk, son=False):
        """Başlık ve değerden oluşan küçük bir özet kutusu (çip) oluşturur."""
        cip = kart_cerceve(ebeveyn, padx=14, pady=8)
        cip.pack(side=tk.LEFT, padx=(0, 0 if son else 8))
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
            fg=deger_renk,
            font=FONT_BASLIK,
            anchor="w",
        )
        deger_lbl.pack(anchor="w")
        return deger_lbl

    def _ozet_metrik_olustur(self, ebeveyn, baslik, deger, sutun):
        """Oda kartındaki özet kutusuna bir başlık-değer hücresi ekler."""
        hucre = tk.Frame(ebeveyn, bg=RENK["acik_bg"])
        hucre.grid(row=0, column=sutun, sticky="nsew")
        ebeveyn.grid_columnconfigure(sutun, weight=1)

        tk.Label(
            hucre,
            text=baslik,
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(anchor="w")
        deger_lbl = tk.Label(
            hucre,
            text=deger,
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_KALIN,
            anchor="w",
        )
        deger_lbl.pack(anchor="w", pady=(2, 0))
        return deger_lbl

    def _ozet_mod_ayarla(self, mod):
        self._ozet_modu = mod
        if mod == "oda":
            self.ozet_ipucu_lbl.pack_forget()
            self.ozet_metrik_satir.pack(fill=tk.X)
        else:
            self.ozet_metrik_satir.pack_forget()
            self.ozet_ipucu_lbl.pack(fill=tk.X)

    def _filtre_sifirla(self):
        self.ara_entry.delete(0, tk.END)
        self.tip_filtre_var.set("Tümü")
        self.yenile()

    def _yeni_oda_modu(self):
        self._form_temizle()
        self.no_entry.focus_set()

    def _inspector_oda_goster(self, oda, dolu_mu, aktif_rez_sayisi, aktif_gelir):
        """Seçilen odanın numarasını, bugünkü durumunu ve özet bilgilerini sağ kartta gösterir."""
        self.kart_baslik_lbl.config(text=f"ODA {oda.no}")
        if dolu_mu:
            self.kart_durum_lbl.config(
                text="● DOLU",
                bg=RENK["dolu_bg"],
                fg=RENK["dolu"],
            )
        else:
            self.kart_durum_lbl.config(
                text="● MÜSAİT",
                bg=RENK["musait_bg"],
                fg=RENK["musait"],
            )

        self.ozet_kat_lbl.config(text=f"{oda.no // 100}. Kat")
        self.ozet_rez_lbl.config(text=f"{aktif_rez_sayisi} adet")
        self.ozet_gelir_lbl.config(text=para_formatla(aktif_gelir))
        self._ozet_mod_ayarla("oda")

    def _oda_istatistikleri(self):
        """Bugün dolu odaları ve her odanın aktif rezervasyon sayısı ile gelirini hesaplar."""
        bugun = date.today()
        dolu_nolari = {o.no for o in self.app.istatistik.dolu_odalar(bugun)}
        rez_sayilari = {}
        rez_gelirleri = {}
        for rez in self.app.otel.rezervasyonlar:
            if rez.aktif_mi():
                rez_sayilari[rez.oda_no] = rez_sayilari.get(rez.oda_no, 0) + 1
                rez_gelirleri[rez.oda_no] = rez_gelirleri.get(rez.oda_no, 0) + float(rez.toplam)
        return dolu_nolari, rez_sayilari, rez_gelirleri

    def _satir_secildi(self):
        """Tablodan seçilen odanın bilgilerini forma ve oda kartına aktarır."""
        secim = self.tablo.secili_id()
        if not secim:
            return
        try:
            oda = self.app.otel.oda_bul(secim)
        except OtelHatasi:
            return

        self._secili_oda_no = oda.no
        self.no_entry.delete(0, tk.END)
        self.no_entry.insert(0, str(oda.no))
        self.tip_var.set(oda.tip)
        self.kapasite_entry.delete(0, tk.END)
        self.kapasite_entry.insert(0, str(oda.kapasite))
        self.fiyat_entry.delete(0, tk.END)
        self.fiyat_entry.insert(0, str(oda.fiyat))

        dolu_nolari, rez_sayilari, rez_gelirleri = self._oda_istatistikleri()
        self._inspector_oda_goster(
            oda,
            oda.no in dolu_nolari,
            rez_sayilari.get(oda.no, 0),
            rez_gelirleri.get(oda.no, 0.0),
        )

    def _form_temizle(self):
        """Seçimi kaldırır ve formu yeni oda girişi için boşaltır."""
        self._secili_oda_no = None
        secili = self.tablo.tree.selection()
        if secili:
            self.tablo.tree.selection_remove(secili)

        self.no_entry.delete(0, tk.END)
        self.kapasite_entry.delete(0, tk.END)
        self.fiyat_entry.delete(0, tk.END)
        self.tip_var.set(config.ODA_TIPLERI[0])

        self.kart_baslik_lbl.config(text="Yeni Oda Kaydı")
        self.kart_durum_lbl.config(
            text="YENİ KAYIT",
            bg=RENK["bronz_bg"],
            fg=RENK["bronz"],
        )
        self._ozet_mod_ayarla("yeni")

    def _form_degerleri(self):
        no = dogrulama.pozitif_tamsayi(self.no_entry.get(), "Oda numarası")
        tip = self.tip_var.get()
        kapasite = dogrulama.pozitif_tamsayi(self.kapasite_entry.get(), "Kapasite")
        fiyat = dogrulama.pozitif_sayi(self.fiyat_entry.get(), "Fiyat")
        return no, tip, kapasite, fiyat

    def _admin_rozet_yenile(self):
        sayfalar = getattr(self.app, "sayfalar", None)
        if isinstance(sayfalar, dict):
            admin_panel = sayfalar.get("admin")
            if admin_panel is not None and hasattr(admin_panel, "rozetleri_guncelle"):
                admin_panel.rozetleri_guncelle()

    def _oda_ekle(self):
        """Formdaki bilgilerle yeni oda ekler; hata olursa mesaj gösterir."""
        try:
            no, tip, kap, fiyat = self._form_degerleri()
            oda = self.app.otel.oda_ekle(no, tip, kap, fiyat)
        except OtelHatasi as e:
            messagebox.showerror("Oda Eklenemedi", str(e))
            return
        self._secili_oda_no = oda.no
        messagebox.showinfo("Başarılı", f"Oda {oda.no} ({oda.tip}) eklendi.")
        self.yenile()
        self._admin_rozet_yenile()

    def _oda_guncelle(self):
        """Seçili odanın bilgilerini formdaki değerlerle günceller."""
        try:
            no, tip, kap, fiyat = self._form_degerleri()
            oda = self.app.otel.oda_guncelle(no, tip, kap, fiyat)
        except OtelHatasi as e:
            messagebox.showerror("Güncellenemedi", str(e))
            return
        self._secili_oda_no = oda.no
        messagebox.showinfo("Başarılı", f"Oda {oda.no} güncellendi.")
        self.yenile()
        self._admin_rozet_yenile()

    def _oda_sil(self):
        """Onay aldıktan sonra seçili odayı siler; aktif rezervasyonu varsa silinmez."""
        no_metin = self.no_entry.get().strip() or self.tablo.secili_id()
        if not no_metin:
            messagebox.showwarning("Seçim Yok", "Lütfen silmek için bir oda seçin.")
            return
        if not messagebox.askyesno("Silme Onayı", f"Oda {no_metin} silinsin mi?"):
            return
        try:
            oda = self.app.otel.oda_sil(no_metin)
        except OtelHatasi as e:
            messagebox.showerror("Silinemedi", str(e))
            return
        messagebox.showinfo("Silindi", f"Oda {oda.no} silindi.")
        self._form_temizle()
        self.yenile()
        self._admin_rozet_yenile()

    def yenile(self):
        """Oda tablosunu, özet çiplerini ve oda kartını güncel verilerle yeniler."""
        tum_odalar = sorted(self.app.otel.odalari_getir(), key=lambda o: o.no)
        dolu_nolari, rez_sayilari, rez_gelirleri = self._oda_istatistikleri()

        toplam_sayisi = len(tum_odalar)
        dolu_sayisi = sum(1 for o in tum_odalar if o.no in dolu_nolari)
        musait_sayisi = toplam_sayisi - dolu_sayisi

        self.kpi_toplam_lbl.config(text=str(toplam_sayisi))
        self.kpi_dolu_lbl.config(text=str(dolu_sayisi))
        self.kpi_musait_lbl.config(text=str(musait_sayisi))

        anahtar = Otel._kucult(self.ara_entry.get()).strip()
        secili_tip = self.tip_filtre_var.get()

        satirlar = []
        etiketler = {}
        gorunen_nolari = set()
        for o in tum_odalar:
            if secili_tip and secili_tip != "Tümü" and o.tip != secili_tip:
                continue
            if anahtar:
                birlesik = Otel._kucult(f"{o.no} {o.tip} {o.kapasite} {o.fiyat}")
                if anahtar not in birlesik:
                    continue

            dolu_mu = o.no in dolu_nolari
            durum_metni = "Dolu" if dolu_mu else "Müsait"
            rez_say = rez_sayilari.get(o.no, 0)
            satirlar.append(
                (
                    o.no,
                    (
                        o.no,
                        o.tip,
                        f"{o.kapasite} Kişi",
                        para_formatla(o.fiyat),
                        durum_metni,
                        rez_say,
                    ),
                )
            )
            etiketler[str(o.no)] = "dolu_oda" if dolu_mu else "musait_oda"
            gorunen_nolari.add(o.no)

        self.tablo.doldur(satirlar, etiketler=etiketler)
        self.liste_sayac_lbl.config(text=f"{len(satirlar)} / {toplam_sayisi} oda")

        if self._secili_oda_no is not None and self._secili_oda_no in gorunen_nolari:
            iid = str(self._secili_oda_no)
            if self.tablo.tree.exists(iid):
                self.tablo.tree.selection_set(iid)
                self.tablo.tree.see(iid)
                try:
                    oda = self.app.otel.oda_bul(self._secili_oda_no)
                    self._inspector_oda_goster(
                        oda,
                        oda.no in dolu_nolari,
                        rez_sayilari.get(oda.no, 0),
                        rez_gelirleri.get(oda.no, 0.0),
                    )
                except OtelHatasi:
                    pass
