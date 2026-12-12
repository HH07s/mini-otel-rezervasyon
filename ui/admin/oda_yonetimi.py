# Yönetici oda yönetimi ekranı (ekleme, güncelleme, silme ve listeleme).
# İş kuralları ve kalıcı JSON kaydı doğrudan `self.app.otel` üzerinden yürütülür.

import tkinter as tk
from tkinter import messagebox, ttk

import config
from core.hatalar import OtelHatasi
from ui.ortak import ARKA_PLAN, Sayfa, Tablo, form_alani


class OdaYonetimiSayfasi(Sayfa):
    """Sol tarafta oda tablosu, sağ tarafta oda ekleme/güncelleme/silme formu sunar."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app)

        baslik = tk.Label(
            self,
            text="Oda Yönetimi",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 13, "bold"),
            anchor="w",
        )
        baslik.pack(fill="x", padx=10, pady=(6, 8))

        # Ana alan: solda tablo, sağda düzenleme formu
        govde = tk.Frame(self, bg=ARKA_PLAN)
        govde.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        govde.grid_columnconfigure(0, weight=3)
        govde.grid_columnconfigure(1, weight=2)
        govde.grid_rowconfigure(0, weight=1)

        # Sol panel: Oda listesi tablosu
        sol_cerceve = tk.LabelFrame(
            govde,
            text="Mevcut Odalar",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=8,
            pady=8,
        )
        sol_cerceve.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.tablo = Tablo(
            sol_cerceve,
            sutunlar=("no", "tip", "kapasite", "fiyat"),
            basliklar=("Oda No", "Oda Tipi", "Kapasite", "Gecelik Fiyat (TL)"),
            genislikler=(80, 140, 80, 130),
            yukseklik=16,
            secim_komutu=self._oda_secildi,
        )
        self.tablo.pack(fill="both", expand=True)

        # Sağ panel: Oda ekle / güncelle / sil formu
        sag_cerceve = tk.LabelFrame(
            govde,
            text="Oda Ekle / Güncelle / Sil",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=12,
            pady=12,
        )
        sag_cerceve.grid(row=0, column=1, sticky="nsew")
        sag_cerceve.grid_columnconfigure(1, weight=1)

        self.no_girdi = form_alani(sag_cerceve, "Oda No:", 0)

        tk.Label(
            sag_cerceve,
            text="Oda Tipi:",
            bg=ARKA_PLAN,
            anchor="w",
        ).grid(row=1, column=0, sticky="w", padx=6, pady=4)

        self.tip_secim = ttk.Combobox(
            sag_cerceve,
            values=config.ODA_TIPLERI,
            state="readonly",
            width=23,
        )
        self.tip_secim.set(config.ODA_TIPLERI[0])
        self.tip_secim.grid(row=1, column=1, sticky="ew", padx=6, pady=4)

        self.kap_girdi = form_alani(sag_cerceve, "Kapasite (Kişi):", 2)
        self.fiyat_girdi = form_alani(sag_cerceve, "Gecelik Fiyat (TL):", 3)

        # İşlem butonları
        buton_alani = tk.Frame(sag_cerceve, bg=ARKA_PLAN)
        buton_alani.grid(row=4, column=0, columnspan=2, sticky="ew", padx=6, pady=(14, 4))

        ttk.Button(
            buton_alani,
            text="Yeni Oda Ekle",
            command=self._oda_ekle,
        ).pack(fill="x", pady=3)

        ttk.Button(
            buton_alani,
            text="Seçili Odayı Güncelle",
            command=self._oda_guncelle,
        ).pack(fill="x", pady=3)

        ttk.Button(
            buton_alani,
            text="Seçili Odayı Sil",
            command=self._oda_sil,
        ).pack(fill="x", pady=3)

        ttk.Button(
            buton_alani,
            text="Formu Temizle",
            command=self._formu_temizle,
        ).pack(fill="x", pady=(8, 3))

    def _oda_secildi(self):
        """Tablodan bir oda seçildiğinde sağdaki formu seçili odanın bilgileriyle doldurur."""
        iid = self.tablo.secili_iid()
        if iid is None:
            return
        try:
            oda = self.app.otel.oda_bul(int(iid))
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        self.no_girdi.delete(0, "end")
        self.no_girdi.insert(0, str(oda.no))

        if oda.tip in config.ODA_TIPLERI:
            self.tip_secim.set(oda.tip)

        self.kap_girdi.delete(0, "end")
        self.kap_girdi.insert(0, str(oda.kapasite))

        self.fiyat_girdi.delete(0, "end")
        self.fiyat_girdi.insert(0, str(oda.fiyat))

    def _oda_ekle(self):
        """Formdaki verilerle yeni oda ekler; doğrulama ve çakışma hatalarını gösterir."""
        try:
            yeni_oda = self.app.otel.oda_ekle(
                self.no_girdi.get(),
                self.tip_secim.get(),
                self.kap_girdi.get(),
                self.fiyat_girdi.get(),
            )
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        self.yenile()
        self._formu_temizle()
        messagebox.showinfo("Başarılı", f"{yeni_oda.no} numaralı oda eklendi.")

    def _oda_guncelle(self):
        """Girilen oda numarasına ait odanın tip, kapasite ve fiyatını günceller."""
        try:
            oda = self.app.otel.oda_guncelle(
                self.no_girdi.get(),
                self.tip_secim.get(),
                self.kap_girdi.get(),
                self.fiyat_girdi.get(),
            )
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        self.yenile()
        messagebox.showinfo("Başarılı", f"{oda.no} numaralı oda güncellendi.")

    def _oda_sil(self):
        """Onay aldıktan sonra odayı siler; aktif rezervasyon varsa OdaSilinemezHatasi gösterir."""
        try:
            oda = self.app.otel.oda_bul(self.no_girdi.get())
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        onay = messagebox.askyesno(
            "Silme Onayı",
            f"{oda.no} numaralı odayı silmek istediğinize emin misiniz?",
        )
        if not onay:
            return

        try:
            self.app.otel.oda_sil(oda.no)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        self._formu_temizle()
        self.yenile()
        messagebox.showinfo("Başarılı", f"{oda.no} numaralı oda silindi.")

    def _formu_temizle(self):
        """Sağdaki form alanlarını ve tablo satır seçimini sıfırlar."""
        self.no_girdi.delete(0, "end")
        self.tip_secim.set(config.ODA_TIPLERI[0])
        self.kap_girdi.delete(0, "end")
        self.fiyat_girdi.delete(0, "end")
        secim = self.tablo.agac.selection()
        if secim:
            self.tablo.agac.selection_remove(secim)

    def yenile(self):
        """Oteldeki tüm odaları yeniden yükleyip tabloyu doldurur."""
        odalar = sorted(self.app.otel.odalari_getir(), key=lambda oda: oda.no)
        satirlar = [
            (oda.no, oda.tip, oda.kapasite, f"{oda.fiyat} TL")
            for oda in odalar
        ]
        iidler = [str(oda.no) for oda in odalar]
        self.tablo.doldur(satirlar, iidler=iidler)
