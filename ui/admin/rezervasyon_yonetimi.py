# Yönetici rezervasyon yönetimi ekranı (arama, detay görüntüleme, güncelleme, iptal).
# Güncelleme işlemi için ayrı bir beyaz Toplevel diyalogu açılır ve Otel servisi çağrılır.

import tkinter as tk
from tkinter import messagebox, ttk

from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import ARKA_PLAN, Sayfa, Tablo, form_alani, tarih_formatla


class RezervasyonYonetimiSayfasi(Sayfa):
    """Tüm rezervasyonları aramaya, incelemeye, güncellemeye ve iptal etmeye yarayan ekran."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app)

        baslik = tk.Label(
            self,
            text="Rezervasyon Yönetimi",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 13, "bold"),
            anchor="w",
        )
        baslik.pack(fill="x", padx=10, pady=(6, 8))

        # Üst arama çubuğu
        arama_cerceve = tk.Frame(self, bg=ARKA_PLAN, bd=1, relief="solid", padx=10, pady=8)
        arama_cerceve.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(
            arama_cerceve,
            text="Ara (Rez No / Ad Soyad / Telefon / Oda No):",
            bg=ARKA_PLAN,
            fg="#000000",
        ).pack(side="left", padx=(0, 6))

        self.arama_girdi = tk.Entry(arama_cerceve, width=28, bg=ARKA_PLAN)
        self.arama_girdi.pack(side="left", padx=(0, 8))
        self.arama_girdi.bind("<Return>", lambda _olay: self._ara())

        ttk.Button(
            arama_cerceve,
            text="Ara",
            command=self._ara,
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            arama_cerceve,
            text="Tümünü Göster",
            command=self._tumunu_goster,
        ).pack(side="left")

        # Rezervasyonlar tablosu
        tablo_cerceve = tk.LabelFrame(
            self,
            text="Rezervasyon Kayıtları",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=8,
            pady=8,
        )
        tablo_cerceve.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        self.tablo = Tablo(
            tablo_cerceve,
            sutunlar=("no", "musteri", "telefon", "oda_no", "giris", "cikis", "kisi", "toplam", "durum"),
            basliklar=("Rez No", "Müşteri", "Telefon", "Oda No", "Giriş", "Çıkış", "Kişi", "Toplam", "Durum"),
            genislikler=(80, 140, 110, 65, 90, 90, 50, 90, 70),
            yukseklik=14,
        )
        self.tablo.pack(fill="both", expand=True)

        # Alt işlem butonları çubuğu
        islem_cerceve = tk.Frame(self, bg=ARKA_PLAN, bd=1, relief="solid", padx=10, pady=8)
        islem_cerceve.pack(fill="x", padx=10, pady=(0, 8))

        ttk.Button(
            islem_cerceve,
            text="Detay Görüntüle",
            command=self._detay_goster,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            islem_cerceve,
            text="Rezervasyonu Güncelle",
            command=self._guncelle_penceresi_ac,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            islem_cerceve,
            text="Rezervasyonu İptal Et",
            command=self._iptal_et,
        ).pack(side="left")

    def _tabloyu_doldur(self, rezervasyonlar):
        """Verilen Rezervasyon listesini tabloya satır olarak yerleştirir."""
        satirlar = [
            (
                rez.no,
                rez.musteri.tam_ad,
                rez.musteri.telefon,
                rez.oda_no,
                tarih_formatla(rez.giris),
                tarih_formatla(rez.cikis),
                rez.kisi,
                f"{rez.toplam} TL",
                rez.durum,
            )
            for rez in rezervasyonlar
        ]
        iidler = [rez.no for rez in rezervasyonlar]
        self.tablo.doldur(satirlar, iidler=iidler)

    def _ara(self):
        """Arama kutusundaki metne göre eşleşen rezervasyonları tabloda gösterir."""
        anahtar = self.arama_girdi.get()
        sonuclar = self.app.otel.rezervasyon_ara(anahtar)
        self._tabloyu_doldur(sonuclar)

    def _tumunu_goster(self):
        """Arama alanını temizler ve tüm rezervasyonları listeler."""
        self.arama_girdi.delete(0, "end")
        self._ara()

    def _secili_rezervasyonu_al(self):
        """Tablodan seçili satırın Rezervasyon nesnesini döndürür; seçim yoksa uyarır."""
        iid = self.tablo.secili_iid()
        if iid is None:
            messagebox.showwarning("Uyarı", "Lütfen listeden bir rezervasyon seçin.")
            return None
        try:
            return self.app.otel.rezervasyon_bul(iid)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return None

    def _detay_goster(self):
        """Seçili rezervasyonun gece, tutar ve oluşturulma zamanı dahil tüm detaylarını gösterir."""
        rez = self._secili_rezervasyonu_al()
        if rez is None:
            return

        detay_metni = (
            f"Rezervasyon No: {rez.no}\n"
            f"Durum: {rez.durum}\n"
            f"Müşteri: {rez.musteri.tam_ad}\n"
            f"Telefon: {rez.musteri.telefon}\n"
            f"Oda No: {rez.oda_no}\n"
            f"Giriş Tarihi: {tarih_formatla(rez.giris)}\n"
            f"Çıkış Tarihi: {tarih_formatla(rez.cikis)}\n"
            f"Kişi Sayısı: {rez.kisi}\n"
            f"Gece Sayısı: {rez.gece}\n"
            f"Toplam Tutar: {rez.toplam} TL\n"
            f"Oluşturulma: {rez.olusturma or '-'}"
        )
        messagebox.showinfo("Rezervasyon Detayı", detay_metni)

    def _guncelle_penceresi_ac(self):
        """Seçili aktif rezervasyon için oda, tarih ve kişi güncelleme penceresi açar."""
        rez = self._secili_rezervasyonu_al()
        if rez is None:
            return

        if not rez.aktif_mi():
            messagebox.showerror("Hata", "İptal edilmiş rezervasyon güncellenemez.")
            return

        pencere = tk.Toplevel(self)
        pencere.title(f"Rezervasyon Güncelle - {rez.no}")
        pencere.configure(bg=ARKA_PLAN)
        pencere.resizable(False, False)
        pencere.transient(self.winfo_toplevel())
        pencere.grab_set()

        form_cerceve = tk.LabelFrame(
            pencere,
            text=f"{rez.no} ({rez.musteri.tam_ad})",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=12,
            pady=10,
        )
        form_cerceve.pack(fill="both", expand=True, padx=12, pady=12)

        oda_girdi = form_alani(form_cerceve, "Oda No:", 0, varsayilan=str(rez.oda_no))
        giris_girdi = form_alani(
            form_cerceve,
            "Giriş (GG.AA.YYYY):",
            1,
            varsayilan=tarih_formatla(rez.giris),
        )
        cikis_girdi = form_alani(
            form_cerceve,
            "Çıkış (GG.AA.YYYY):",
            2,
            varsayilan=tarih_formatla(rez.cikis),
        )
        kisi_girdi = form_alani(form_cerceve, "Kişi Sayısı:", 3, varsayilan=str(rez.kisi))

        def kaydet():
            """Girdi doğrulamasını yapıp Otel.rezervasyon_guncelle metodunu çağırır."""
            try:
                oda_no = dogrulama.pozitif_tamsayi(oda_girdi.get(), "Oda No")
                giris = dogrulama.tarih_coz(giris_girdi.get())
                cikis = dogrulama.tarih_coz(cikis_girdi.get())
                kisi = dogrulama.pozitif_tamsayi(kisi_girdi.get(), "Kişi Sayısı")
                guncel = self.app.otel.rezervasyon_guncelle(
                    rez.no, oda_no, giris, cikis, kisi
                )
            except OtelHatasi as e:
                messagebox.showerror("Hata", str(e), parent=pencere)
                return

            pencere.destroy()
            self._ara()
            messagebox.showinfo(
                "Başarılı",
                f"{guncel.no} numaralı rezervasyon güncellendi.\n"
                f"Yeni Gece Sayısı: {guncel.gece}\n"
                f"Yeni Toplam Tutar: {guncel.toplam} TL",
            )

        buton_alani = tk.Frame(form_cerceve, bg=ARKA_PLAN)
        buton_alani.grid(row=4, column=0, columnspan=2, sticky="e", padx=6, pady=(12, 2))

        ttk.Button(buton_alani, text="Vazgeç", command=pencere.destroy).pack(side="left", padx=(0, 8))
        ttk.Button(buton_alani, text="Kaydet", command=kaydet).pack(side="left")

    def _iptal_et(self):
        """Seçili rezervasyonu kullanıcı onayından sonra iptal eder."""
        rez = self._secili_rezervasyonu_al()
        if rez is None:
            return

        onay = messagebox.askyesno(
            "İptal Onayı",
            f"{rez.no} numaralı rezervasyonu iptal etmek istediğinize emin misiniz?",
        )
        if not onay:
            return

        try:
            self.app.otel.rezervasyon_iptal(rez.no)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        self._ara()
        messagebox.showinfo("Başarılı", f"{rez.no} numaralı rezervasyon iptal edildi.")

    def yenile(self):
        """Ekran açıldığında mevcut arama ölçütüne göre tabloyu tazeler."""
        self._ara()
