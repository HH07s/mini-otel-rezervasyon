import tkinter as tk
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import RENK, Sayfa, Tablo, form_alani, para_formatla


class OdaYonetimiSayfasi(Sayfa):
    """Yönetici oda ekleme, güncelleme ve silme (CRUD) sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self._build_ui()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=20, pady=14)
        ust.pack(fill=tk.X)
        tk.Label(
            ust,
            text="Oda Yönetimi",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=("Segoe UI", 15, "bold"),
        ).pack(side=tk.LEFT)

        govde = tk.Frame(self, bg=RENK["acik_bg"], padx=20, pady=6)
        govde.pack(fill=tk.BOTH, expand=True)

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
        self.tablo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 14))
        self.tablo.secim_bagla(self._satir_secildi)

        # Sağ form kartı
        form_kart = tk.Frame(
            govde,
            width=320,
            bg=RENK["beyaz"],
            highlightbackground=RENK["kenarlik"],
            highlightthickness=1,
            padx=16,
            pady=16,
        )
        form_kart.pack(side=tk.RIGHT, fill=tk.Y)
        form_kart.pack_propagate(False)

        tk.Label(
            form_kart,
            text="Oda Bilgileri",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 12))

        form = tk.Frame(form_kart, bg=RENK["beyaz"])
        form.pack(fill=tk.X)

        self.no_entry = form_alani(form, "Oda No:", 0, bg=RENK["beyaz"])

        tk.Label(form, text="Oda Tipi:", bg=RENK["beyaz"], fg=RENK["metin"], font=("Segoe UI", 9), anchor="w").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=4
        )
        self.tip_var = tk.StringVar(value=config.ODA_TIPLERI[0])
        self.tip_combo = ttk.Combobox(
            form,
            textvariable=self.tip_var,
            values=list(config.ODA_TIPLERI),
            state="readonly",
        )
        self.tip_combo.grid(row=1, column=1, sticky="ew", pady=4)

        self.kapasite_entry = form_alani(form, "Kapasite:", 2, bg=RENK["beyaz"])
        self.fiyat_entry = form_alani(form, "Fiyat (₺):", 3, bg=RENK["beyaz"])

        btn_kutu = tk.Frame(form_kart, bg=RENK["beyaz"])
        btn_kutu.pack(fill=tk.X, pady=(16, 0))

        tk.Button(
            btn_kutu,
            text="+ Yeni Oda Ekle",
            command=self._oda_ekle,
            bg="#0F766E",
            fg="white",
            relief=tk.FLAT,
            pady=8,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(fill=tk.X, pady=3)

        tk.Button(
            btn_kutu,
            text="✎ Seçili Odayı Güncelle",
            command=self._oda_guncelle,
            bg=RENK["mavi"],
            fg="white",
            relief=tk.FLAT,
            pady=8,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(fill=tk.X, pady=3)

        tk.Button(
            btn_kutu,
            text="🗑 Seçili Odayı Sil",
            command=self._oda_sil,
            bg=RENK["dolu"],
            fg="white",
            relief=tk.FLAT,
            pady=8,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(fill=tk.X, pady=3)

        tk.Button(
            btn_kutu,
            text="Formu Temizle",
            command=self._form_temizle,
            bg="#E2E8F0",
            fg=RENK["metin"],
            relief=tk.FLAT,
            pady=6,
            font=("Segoe UI", 9),
            cursor="hand2",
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
