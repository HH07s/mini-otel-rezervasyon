import tkinter as tk
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import (
    FONT_BASLIK,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    buton_olustur,
    form_alani,
    kart_cerceve,
    para_formatla,
)


class OdaYonetimiSayfasi(Sayfa):
    """Yönetici oda ekleme, güncelleme ve silme (CRUD) sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self._build_ui()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=28)
        ust.pack(fill=tk.X, pady=(22, 14))

        tk.Label(
            ust,
            text="Oda Yönetimi",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            ust,
            text="Oda ekleme, kapasite ve gecelik fiyat güncelleme işlemleri",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        govde = tk.Frame(self, bg=RENK["acik_bg"], padx=28)
        govde.pack(fill=tk.BOTH, expand=True, pady=(0, 22))

        # Sol tablo
        self.tablo = Tablo(
            govde,
            sutunlar=[
                ("no", "Oda No"),
                ("tip", "Oda Tipi"),
                ("kapasite", "Kapasite"),
                ("fiyat", "Gecelik Fiyat"),
            ],
            genislikler=[80, 150, 80, 110],
            yukseklik=16,
        )
        self.tablo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 18))
        self.tablo.secim_bagla(self._satir_secildi)

        # Sağ form kartı
        form_kart = kart_cerceve(govde, padx=22, pady=20, width=330)
        form_kart.pack(side=tk.RIGHT, fill=tk.Y)
        form_kart.pack_propagate(False)

        tk.Label(
            form_kart,
            text="Oda Bilgileri",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 14))

        form = tk.Frame(form_kart, bg=RENK["beyaz"])
        form.pack(fill=tk.X)

        self.no_entry = form_alani(form, "Oda No:", 0, bg=RENK["beyaz"])

        tk.Label(
            form,
            text="Oda Tipi:",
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

        self.kapasite_entry = form_alani(form, "Kapasite:", 2, bg=RENK["beyaz"])
        self.fiyat_entry = form_alani(form, "Fiyat (₺):", 3, bg=RENK["beyaz"])

        btn_kutu = tk.Frame(form_kart, bg=RENK["beyaz"])
        btn_kutu.pack(fill=tk.X, pady=(18, 0))

        buton_olustur(
            btn_kutu,
            text="Yeni Oda Ekle",
            command=self._oda_ekle,
            stil="birincil",
            pady=8,
        ).pack(fill=tk.X, pady=3)

        buton_olustur(
            btn_kutu,
            text="Seçili Odayı Güncelle",
            command=self._oda_guncelle,
            stil="koyu",
            pady=8,
        ).pack(fill=tk.X, pady=3)

        buton_olustur(
            btn_kutu,
            text="Seçili Odayı Sil",
            command=self._oda_sil,
            stil="tehlike_acik",
            pady=8,
        ).pack(fill=tk.X, pady=3)

        buton_olustur(
            btn_kutu,
            text="Formu Temizle",
            command=self._form_temizle,
            stil="ikincil",
            pady=7,
            font=FONT_KUCUK,
        ).pack(fill=tk.X, pady=(8, 0))

    def _satir_secildi(self):
        secim = self.tablo.secili_id()
        if not secim:
            return
        try:
            oda = self.app.otel.oda_bul(secim)
        except OtelHatasi:
            return

        self.no_entry.delete(0, tk.END)
        self.no_entry.insert(0, str(oda.no))
        self.tip_var.set(oda.tip)
        self.kapasite_entry.delete(0, tk.END)
        self.kapasite_entry.insert(0, str(oda.kapasite))
        self.fiyat_entry.delete(0, tk.END)
        self.fiyat_entry.insert(0, str(oda.fiyat))

    def _form_temizle(self):
        self.no_entry.delete(0, tk.END)
        self.kapasite_entry.delete(0, tk.END)
        self.fiyat_entry.delete(0, tk.END)
        self.tip_var.set(config.ODA_TIPLERI[0])

    def _form_degerleri(self):
        no = dogrulama.pozitif_tamsayi(self.no_entry.get(), "Oda numarası")
        tip = self.tip_var.get()
        kapasite = dogrulama.pozitif_tamsayi(self.kapasite_entry.get(), "Kapasite")
        fiyat = dogrulama.pozitif_sayi(self.fiyat_entry.get(), "Fiyat")
        return no, tip, kapasite, fiyat

    def _oda_ekle(self):
        try:
            no, tip, kap, fiyat = self._form_degerleri()
            oda = self.app.otel.oda_ekle(no, tip, kap, fiyat)
        except OtelHatasi as e:
            messagebox.showerror("Oda Eklenemedi", str(e))
            return
        messagebox.showinfo("Başarılı", f"Oda {oda.no} ({oda.tip}) eklendi.")
        self.yenile()

    def _oda_guncelle(self):
        try:
            no, tip, kap, fiyat = self._form_degerleri()
            oda = self.app.otel.oda_guncelle(no, tip, kap, fiyat)
        except OtelHatasi as e:
            messagebox.showerror("Güncellenemedi", str(e))
            return
        messagebox.showinfo("Başarılı", f"Oda {oda.no} güncellendi.")
        self.yenile()

    def _oda_sil(self):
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

    def yenile(self):
        odalar = sorted(self.app.otel.odalari_getir(), key=lambda o: o.no)
        satirlar = [(o.no, (o.no, o.tip, o.kapasite, para_formatla(o.fiyat))) for o in odalar]
        self.tablo.doldur(satirlar)
