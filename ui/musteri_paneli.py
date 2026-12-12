# Müşteri Paneli ekranı (Proje Planı Bölüm 6.4).
# Odaları listeleme, uygun oda arayıp rezervasyon oluşturma ve
# rezervasyon sorgulama / iptal etme işlemlerini 3 sekmede sunar.

from datetime import date, timedelta
import tkinter as tk
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from models.musteri import Musteri
from ui.ortak import ARKA_PLAN, OdaGaleri, Sayfa, Tablo, form_alani, tarih_formatla


class MusteriPaneli(Sayfa):
    """Müşterilerin oda inceleme, rezervasyon yapma ve iptal işlemlerini yönettiği sayfa."""

    def __init__(self, ebeveyn, app):
        """Üst başlık çubuğunu ve 3 sekmeli müşteri arayüzünü oluşturur."""
        super().__init__(ebeveyn, app)

        self.aktif_sorgu_rez_no = None

        # Üst başlık çubuğu: solda başlık, sağda ana sayfaya dönüş butonu
        ust_bar = tk.Frame(self, bg=ARKA_PLAN)
        ust_bar.pack(side="top", fill="x", padx=16, pady=(12, 8))

        baslik = tk.Label(
            ust_bar,
            text="Müşteri Paneli",
            font=("Sans", 15, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
        )
        baslik.pack(side="left")

        ana_don_buton = tk.Button(
            ust_bar,
            text="← Ana Sayfaya Dön",
            font=("Sans", 10),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=10,
            pady=4,
            cursor="hand2",
            command=lambda: self.app.goster("ana"),
        )
        ana_don_buton.pack(side="right")

        # 3 sekmeli ana notebook alanı
        self.sekmeler = ttk.Notebook(self)
        self.sekmeler.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.sekmeler.bind("<<NotebookTabChanged>>", self._sekme_degisti)

        self._odalar_sekmesini_kur()
        self._rezervasyon_sekmesini_kur()
        self._sorgu_sekmesini_kur()

    # ----- Sekme kurulumları -----

    def _odalar_sekmesini_kur(self):
        """Sekme 1: Oda listesi ve oda tipine göre filtreleme bileşenlerini kurar."""
        self.sekme_odalar = tk.Frame(self.sekmeler, bg=ARKA_PLAN, padx=12, pady=12)
        self.sekmeler.add(self.sekme_odalar, text="Odalar")

        filtre_bar = tk.Frame(self.sekme_odalar, bg=ARKA_PLAN)
        filtre_bar.pack(fill="x", pady=(0, 10))

        tk.Label(
            filtre_bar,
            text="Oda Tipi Filtresi:",
            font=("Sans", 10),
            bg=ARKA_PLAN,
            fg="#000000",
        ).pack(side="left", padx=(0, 8))

        self.oda_tipi_secici = ttk.Combobox(
            filtre_bar,
            values=["Tümü"] + config.ODA_TIPLERI,
            state="readonly",
            width=18,
        )
        self.oda_tipi_secici.set("Tümü")
        self.oda_tipi_secici.pack(side="left", padx=(0, 8))
        self.oda_tipi_secici.bind("<<ComboboxSelected>>", lambda _olay: self._odalari_listele())

        listele_buton = tk.Button(
            filtre_bar,
            text="Listele",
            font=("Sans", 10),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=12,
            pady=3,
            cursor="hand2",
            command=self._odalari_listele,
        )
        listele_buton.pack(side="left")

        # Solda oda tablosu, sağda seçilen odanın görsel galerisi ve bilgileri
        govde = tk.Frame(self.sekme_odalar, bg=ARKA_PLAN)
        govde.pack(fill="both", expand=True)

        # Galeri önce yerleştirilir: pencere küçülünce sabit boyutlu galeri değil, tablo daralır
        detay_cerceve = tk.LabelFrame(
            govde,
            text="Oda Görselleri",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=10,
            pady=8,
        )
        detay_cerceve.pack(side="right", fill="y")

        self.oda_galeri = OdaGaleri(detay_cerceve)
        self.oda_galeri.pack()

        self.oda_bilgi_etiketi = tk.Label(
            detay_cerceve,
            text="",
            font=("Sans", 11, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            justify="left",
            anchor="w",
        )
        self.oda_bilgi_etiketi.pack(fill="x", pady=(10, 0))

        self.odalar_tablo = Tablo(
            govde,
            sutunlar=("no", "tip", "kapasite", "fiyat"),
            basliklar=("Oda No", "Oda Tipi", "Kapasite (Kişi)", "Gecelik Fiyat (TL)"),
            genislikler=(70, 120, 100, 120),
            yukseklik=14,
            secim_komutu=self._oda_secildi,
        )
        self.odalar_tablo.pack(side="left", fill="both", expand=True, padx=(0, 12))

    def _rezervasyon_sekmesini_kur(self):
        """Sekme 2: Tarih/kişi arama, uygun oda tablosu ve rezervasyon formunu kurar."""
        self.sekme_rezervasyon = tk.Frame(self.sekmeler, bg=ARKA_PLAN, padx=12, pady=10)
        self.sekmeler.add(self.sekme_rezervasyon, text="Uygun Oda Ara & Rezervasyon Oluştur")

        # 1. Bölüm: Tarih ve kişi arama kutusu
        arama_cerceve = tk.LabelFrame(
            self.sekme_rezervasyon,
            text="1. Tarih ve Kişi Bilgileri",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=10,
            pady=8,
        )
        arama_cerceve.pack(fill="x", pady=(0, 8))

        giris_varsayilan = tarih_formatla(date.today() + timedelta(days=1))
        cikis_varsayilan = tarih_formatla(date.today() + timedelta(days=3))

        satir_cerceve = tk.Frame(arama_cerceve, bg=ARKA_PLAN)
        satir_cerceve.pack(fill="x")

        tk.Label(
            satir_cerceve,
            text="Giriş Tarihi (GG.AA.YYYY):",
            bg=ARKA_PLAN,
            fg="#000000",
        ).grid(row=0, column=0, sticky="w", padx=(0, 6), pady=4)
        self.ara_giris = tk.Entry(satir_cerceve, width=14, bg=ARKA_PLAN)
        self.ara_giris.grid(row=0, column=1, sticky="w", padx=(0, 14), pady=4)
        self.ara_giris.insert(0, giris_varsayilan)

        tk.Label(
            satir_cerceve,
            text="Çıkış Tarihi (GG.AA.YYYY):",
            bg=ARKA_PLAN,
            fg="#000000",
        ).grid(row=0, column=2, sticky="w", padx=(0, 6), pady=4)
        self.ara_cikis = tk.Entry(satir_cerceve, width=14, bg=ARKA_PLAN)
        self.ara_cikis.grid(row=0, column=3, sticky="w", padx=(0, 14), pady=4)
        self.ara_cikis.insert(0, cikis_varsayilan)

        # Hatalı girdi testlerinin (abc, 0, -2) yapılabilmesi için serbest metin Entry kullanılır
        tk.Label(
            satir_cerceve,
            text="Kişi Sayısı:",
            bg=ARKA_PLAN,
            fg="#000000",
        ).grid(row=0, column=4, sticky="w", padx=(0, 6), pady=4)
        self.ara_kisi = tk.Entry(satir_cerceve, width=8, bg=ARKA_PLAN)
        self.ara_kisi.grid(row=0, column=5, sticky="w", padx=(0, 14), pady=4)
        self.ara_kisi.insert(0, "1")

        ara_buton = tk.Button(
            satir_cerceve,
            text="Uygun Odaları Ara",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self._uygun_odalari_ara,
        )
        ara_buton.grid(row=0, column=6, sticky="w", pady=4)

        self.uygun_bilgi_etiketi = tk.Label(
            arama_cerceve,
            text="Tarih aralığı ve kişi sayısı girerek uygun odaları arayabilirsiniz.",
            font=("Sans", 9),
            bg=ARKA_PLAN,
            fg="#333333",
            anchor="w",
        )
        self.uygun_bilgi_etiketi.pack(fill="x", pady=(4, 0))

        # Orta bölüm: Uygun odalar tablosu
        self.uygun_tablo = Tablo(
            self.sekme_rezervasyon,
            sutunlar=("no", "tip", "kapasite", "fiyat"),
            basliklar=("Oda No", "Oda Tipi", "Kapasite (Kişi)", "Gecelik Fiyat (TL)"),
            genislikler=(120, 240, 160, 180),
            yukseklik=7,
            secim_komutu=self._uygun_oda_secildi,
        )
        self.uygun_tablo.pack(fill="both", expand=True, pady=(0, 8))

        # 2. Bölüm: Müşteri bilgileri ve rezervasyon onay formu
        form_cerceve = tk.LabelFrame(
            self.sekme_rezervasyon,
            text="2. Müşteri Bilgileri ve Rezervasyon Onayı",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=10,
            pady=8,
        )
        form_cerceve.pack(fill="x")

        alanlar_izgara = tk.Frame(form_cerceve, bg=ARKA_PLAN)
        alanlar_izgara.pack(fill="x")

        sol_form = tk.Frame(alanlar_izgara, bg=ARKA_PLAN)
        sol_form.pack(side="left", fill="x", expand=True, padx=(0, 16))
        sol_form.grid_columnconfigure(1, weight=1)

        sag_form = tk.Frame(alanlar_izgara, bg=ARKA_PLAN)
        sag_form.pack(side="left", fill="x", expand=True)
        sag_form.grid_columnconfigure(1, weight=1)

        # Oda numarası tablodan seçilince otomatik dolar, ancak doğrulama testleri için elle de yazılabilir
        self.rez_oda_no = form_alani(sol_form, "Oda No:", 0)
        self.rez_tel = form_alani(sol_form, "Telefon (10-11 hane):", 1)
        self.rez_ad = form_alani(sag_form, "Ad:", 0)
        self.rez_soyad = form_alani(sag_form, "Soyad:", 1)

        onay_buton_cerceve = tk.Frame(form_cerceve, bg=ARKA_PLAN)
        onay_buton_cerceve.pack(fill="x", pady=(8, 0))

        onizle_buton = tk.Button(
            onay_buton_cerceve,
            text="Önizle ve Rezervasyon Oluştur",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=16,
            pady=6,
            cursor="hand2",
            command=self._rezervasyon_yap,
        )
        onizle_buton.pack(side="right")

    def _sorgu_sekmesini_kur(self):
        """Sekme 3: Rezervasyon numarası ile sorgulama ve iptal bileşenlerini kurar."""
        self.sekme_sorgu = tk.Frame(self.sekmeler, bg=ARKA_PLAN, padx=12, pady=12)
        self.sekmeler.add(self.sekme_sorgu, text="Rezervasyon Sorgula / İptal Et")

        arama_bar = tk.Frame(self.sekme_sorgu, bg=ARKA_PLAN)
        arama_bar.pack(fill="x", pady=(0, 12))

        tk.Label(
            arama_bar,
            text="Rezervasyon Numarası (örn. RZ-0001):",
            font=("Sans", 10),
            bg=ARKA_PLAN,
            fg="#000000",
        ).pack(side="left", padx=(0, 8))

        self.sorgu_no_girdi = tk.Entry(arama_bar, width=22, bg=ARKA_PLAN)
        self.sorgu_no_girdi.pack(side="left", padx=(0, 8))
        self.sorgu_no_girdi.bind("<Return>", lambda _olay: self._rezervasyon_sorgula())

        sorgula_buton = tk.Button(
            arama_bar,
            text="Sorgula",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=14,
            pady=3,
            cursor="hand2",
            command=self._rezervasyon_sorgula,
        )
        sorgula_buton.pack(side="left")

        detay_cerceve = tk.LabelFrame(
            self.sekme_sorgu,
            text="Rezervasyon Detayları",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=16,
            pady=12,
        )
        detay_cerceve.pack(fill="x", pady=(0, 14))
        detay_cerceve.grid_columnconfigure(1, weight=1)

        alan_basliklari = [
            ("rez_no", "Rezervasyon No:"),
            ("musteri", "Müşteri Adı Soyadı:"),
            ("telefon", "Telefon:"),
            ("oda", "Oda Bilgisi:"),
            ("giris", "Giriş Tarihi:"),
            ("cikis", "Çıkış Tarihi:"),
            ("gece", "Toplam Gece Sayısı:"),
            ("kisi", "Kişi Sayısı:"),
            ("toplam", "Toplam Ücret:"),
            ("durum", "Rezervasyon Durumu:"),
        ]

        self.detay_etiketleri = {}
        for satir, (anahtar, baslik_metni) in enumerate(alan_basliklari):
            tk.Label(
                detay_cerceve,
                text=baslik_metni,
                font=("Sans", 10, "bold"),
                bg=ARKA_PLAN,
                fg="#000000",
                anchor="w",
            ).grid(row=satir, column=0, sticky="w", padx=(0, 18), pady=4)

            deger_etiketi = tk.Label(
                detay_cerceve,
                text="-",
                font=("Sans", 10),
                bg=ARKA_PLAN,
                fg="#000000",
                anchor="w",
            )
            deger_etiketi.grid(row=satir, column=1, sticky="w", pady=4)
            self.detay_etiketleri[anahtar] = deger_etiketi

        iptal_buton = tk.Button(
            self.sekme_sorgu,
            text="Seçili Rezervasyonu İptal Et",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#B00020",
            padx=14,
            pady=6,
            cursor="hand2",
            command=self._rezervasyon_iptal_et,
        )
        iptal_buton.pack(anchor="w")

    # ----- Olay ve işlem metotları -----

    def _sekme_degisti(self, _olay=None):
        """Odalar sekmesine geçildiğinde oda tablosunu güncel verilerle yeniler."""
        secili_indeks = self.sekmeler.index(self.sekmeler.select())
        if secili_indeks == 0:
            self._odalari_listele()

    def _odalari_listele(self):
        """Seçili oda tipi filtresine göre tüm odaları getirip tabloya doldurur."""
        secili_tip = self.oda_tipi_secici.get()
        odalar = self.app.otel.odalari_getir(secili_tip)

        satirlar = [
            (oda.no, oda.tip, oda.kapasite, oda.fiyat)
            for oda in odalar
        ]
        iidler = [str(oda.no) for oda in odalar]

        # Liste yenilenince seçim kaybolmasın: önceki oda hâlâ listedeyse onu,
        # değilse ilk odayı seçeriz (galeri boş kalmasın diye).
        onceki_secim = self.odalar_tablo.secili_iid()
        self.odalar_tablo.doldur(satirlar, iidler=iidler)

        if not iidler:
            self.oda_galeri.temizle("Bu filtreye uygun oda bulunamadı.")
            self.oda_bilgi_etiketi.config(text="")
            return
        secilecek = onceki_secim if onceki_secim in iidler else iidler[0]
        self.odalar_tablo.agac.selection_set(secilecek)
        self.odalar_tablo.agac.see(secilecek)
        self._oda_secildi()

    def _oda_secildi(self):
        """Odalar tablosunda seçilen odanın görsellerini ve bilgilerini gösterir."""
        secili_no = self.odalar_tablo.secili_iid()
        if secili_no is None:
            return
        try:
            oda = self.app.otel.oda_bul(secili_no)
        except OtelHatasi:
            self.oda_galeri.temizle()
            self.oda_bilgi_etiketi.config(text="")
            return

        self.oda_galeri.goster(oda.tip)
        self.oda_bilgi_etiketi.config(
            text=(
                f"Oda {oda.no} - {oda.tip}\n"
                f"Kapasite: {oda.kapasite} kişi\n"
                f"Gecelik Fiyat: {oda.fiyat} TL"
            )
        )

    def _uygun_oda_secildi(self):
        """Uygun odalar tablosundan bir satır seçilince oda numarasını forma yazar."""
        secili_no = self.uygun_tablo.secili_iid()
        if secili_no is None:
            return
        self.rez_oda_no.delete(0, "end")
        self.rez_oda_no.insert(0, secili_no)

    def _uygun_odalari_yenile(self, bos_uyarisi_goster=False):
        """Arama alanlarındaki tarih ve kişi sayısına göre uygun odaları sorgular."""
        giris = dogrulama.tarih_coz(self.ara_giris.get())
        cikis = dogrulama.tarih_coz(self.ara_cikis.get())
        kisi = dogrulama.pozitif_tamsayi(self.ara_kisi.get(), "Kişi sayısı")

        uygunlar = self.app.otel.uygun_odalari_bul(giris, cikis, kisi)
        satirlar = [
            (oda.no, oda.tip, oda.kapasite, oda.fiyat)
            for oda in uygunlar
        ]
        iidler = [str(oda.no) for oda in uygunlar]
        self.uygun_tablo.doldur(satirlar, iidler=iidler)

        if len(uygunlar) == 0:
            self.uygun_bilgi_etiketi.config(
                text="Seçilen tarih ve kişi sayısına uygun boş oda bulunamadı.",
                fg="#B00020",
            )
            if bos_uyarisi_goster:
                messagebox.showinfo(
                    "Bilgi",
                    "Seçilen tarih ve kişi sayısına uygun boş oda bulunamadı.",
                )
        else:
            self.uygun_bilgi_etiketi.config(
                text=f"{len(uygunlar)} uygun oda bulundu.",
                fg="#000000",
            )

    def _uygun_odalari_ara(self):
        """Arama butonuna basıldığında doğrulama hatalarını yakalayarak odaları listeler."""
        try:
            self._uygun_odalari_yenile(bos_uyarisi_goster=True)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))

    def _rezervasyon_yap(self):
        """Form bilgilerini doğrular, fiyat önizlemesi ile onay alır ve rezervasyonu kaydeder."""
        try:
            ad = dogrulama.ad_dogrula(self.rez_ad.get(), "Ad")
            soyad = dogrulama.ad_dogrula(self.rez_soyad.get(), "Soyad")
            telefon = dogrulama.telefon_dogrula(self.rez_tel.get())
            oda_no = dogrulama.pozitif_tamsayi(self.rez_oda_no.get(), "Oda numarası")
            giris = dogrulama.tarih_coz(self.ara_giris.get())
            cikis = dogrulama.tarih_coz(self.ara_cikis.get())
            kisi = dogrulama.pozitif_tamsayi(self.ara_kisi.get(), "Kişi sayısı")

            # Kayıt yapmadan önce oda, kapasite, tarih çakışması ve tutar önizlemesi alınır
            ozet = self.app.otel.rezervasyon_onizle(oda_no, giris, cikis, kisi)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        onay_metni = (
            f"Oda: {ozet['oda_no']} ({ozet['oda_tipi']})\n"
            f"Müşteri: {ad} {soyad} ({telefon})\n"
            f"Giriş - Çıkış: {tarih_formatla(giris)} - {tarih_formatla(cikis)}\n"
            f"Kişi Sayısı: {kisi}\n"
            f"Konaklama Süresi: {ozet['gece']} gece\n"
            f"Gecelik Fiyat: {ozet['gecelik_fiyat']} TL\n"
            f"Toplam Tutar: {ozet['toplam']} TL\n\n"
            "Rezervasyonu onaylıyor musunuz?"
        )
        if not messagebox.askyesno("Rezervasyon Özeti ve Onay", onay_metni):
            return

        try:
            yeni_rez = self.app.otel.rezervasyon_olustur(
                Musteri(ad, soyad, telefon),
                oda_no,
                giris,
                cikis,
                kisi,
            )
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        messagebox.showinfo(
            "Rezervasyon Oluşturuldu",
            f"Rezervasyonunuz başarıyla oluşturuldu!\n\n"
            f"Rezervasyon Numaranız: {yeni_rez.no}\n"
            f"Toplam Ücret: {yeni_rez.toplam} TL",
        )

        # Sorgulama sekmesinde hemen test edilebilmesi için yeni rezervasyon numarasını yazar
        self.sorgu_no_girdi.delete(0, "end")
        self.sorgu_no_girdi.insert(0, yeni_rez.no)

        for girdi in (self.rez_oda_no, self.rez_ad, self.rez_soyad, self.rez_tel):
            girdi.delete(0, "end")

        try:
            self._uygun_odalari_yenile(bos_uyarisi_goster=False)
        except OtelHatasi:
            pass

    def _detaylari_temizle(self):
        """Rezervasyon detay etiketlerini varsayılan '-' değerine döndürür."""
        self.aktif_sorgu_rez_no = None
        for etiket in self.detay_etiketleri.values():
            etiket.config(text="-", fg="#000000")

    def _detaylari_goster(self, rez):
        """Bulunan Rezervasyon nesnesinin tüm alanlarını detay etiketlerine yazar."""
        self.aktif_sorgu_rez_no = rez.no

        try:
            oda = self.app.otel.oda_bul(rez.oda_no)
            oda_bilgisi = f"{oda.no} ({oda.tip})"
        except OtelHatasi:
            oda_bilgisi = f"{rez.oda_no} (Oda kaydı bulunamadı)"

        self.detay_etiketleri["rez_no"].config(text=rez.no)
        self.detay_etiketleri["musteri"].config(text=rez.musteri.tam_ad)
        self.detay_etiketleri["telefon"].config(text=rez.musteri.telefon)
        self.detay_etiketleri["oda"].config(text=oda_bilgisi)
        self.detay_etiketleri["giris"].config(text=tarih_formatla(rez.giris))
        self.detay_etiketleri["cikis"].config(text=tarih_formatla(rez.cikis))
        self.detay_etiketleri["gece"].config(text=f"{rez.gece} gece")
        self.detay_etiketleri["kisi"].config(text=f"{rez.kisi} kişi")
        self.detay_etiketleri["toplam"].config(text=f"{rez.toplam} TL")

        durum_rengi = "#006400" if rez.aktif_mi() else "#B00020"
        self.detay_etiketleri["durum"].config(text=rez.durum, fg=durum_rengi)

    def _rezervasyon_sorgula(self):
        """Girilen rezervasyon numarasına göre rezervasyonu bulup detayları gösterir."""
        try:
            rez_no = dogrulama.bos_olmayan(self.sorgu_no_girdi.get(), "Rezervasyon numarası")
            rez = self.app.otel.rezervasyon_bul(rez_no)
        except OtelHatasi as e:
            self._detaylari_temizle()
            messagebox.showerror("Hata", str(e))
            return

        self._detaylari_goster(rez)

    def _rezervasyon_iptal_et(self):
        """Sorgulanan veya girilen rezervasyonu onay aldıktan sonra iptal eder."""
        aday_no = self.aktif_sorgu_rez_no or self.sorgu_no_girdi.get()
        try:
            rez_no = dogrulama.bos_olmayan(aday_no, "Rezervasyon numarası").upper()
            rez = self.app.otel.rezervasyon_bul(rez_no)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        if not messagebox.askyesno(
            "İptal Onayı",
            f"{rez.no} numaralı rezervasyonu iptal etmek istediğinize emin misiniz?",
        ):
            return

        try:
            iptal_rez = self.app.otel.rezervasyon_iptal(rez.no)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        self._detaylari_goster(iptal_rez)
        messagebox.showinfo(
            "İptal Edildi",
            f"{iptal_rez.no} numaralı rezervasyon başarıyla iptal edildi.",
        )

    def yenile(self):
        """Müşteri paneli açıldığında Odalar sekmesindeki listeyi güncel verilerle yeniler."""
        self._odalari_listele()
