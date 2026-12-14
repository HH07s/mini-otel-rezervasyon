"""Yönetici paneli için doluluk, gelir ve müşteri istatistiklerini hesaplayan servis.

Veriyi değiştirmez; yalnızca Otel nesnesindeki oda ve rezervasyonları okuyarak sonuç üretir.
"""

from datetime import date, datetime

from core.hatalar import BulunamadiHatasi, DogrulamaHatasi


class IstatistikServisi:
    """Otelin oda, rezervasyon, müşteri ve gelir istatistiklerini hesaplayan servis.

    Tüm veriler metot her çağrıldığında doğrudan `self.otel.odalar` ve
    `self.otel.rezervasyonlar` üzerinden dinamik olarak okunur.
    """

    def __init__(self, otel):
        """İstatistiklerin hesaplanacağı Otel nesnesini saklar."""
        self.otel = otel

    # ----- Tarih doğrulama yardımcısı -----

    @staticmethod
    def _tarih_dogrula(tarih):
        """Gelen değerin geçerli bir tarih (date) olduğunu doğrular ve date döndürür."""
        # Python'da datetime sınıfı date'in alt sınıfı olduğu için önce datetime kontrol edilir.
        if isinstance(tarih, datetime):
            return tarih.date()
        if isinstance(tarih, date):
            return tarih
        raise DogrulamaHatasi("Geçerli bir tarih (date) nesnesi verilmelidir.")

    # ----- Günlük doluluk ve müşteri metotları -----

    def dolu_odalar(self, tarih):
        """Verilen tarihte aktif rezervasyonu bulunan (dolu) Oda nesnelerini döndürür."""
        tarih = IstatistikServisi._tarih_dogrula(tarih)

        # Önce o tarihte aktif konaklaması olan oda numaralarını kümede topluyoruz.
        dolu_oda_nolari = {
            rez.oda_no
            for rez in self.otel.rezervasyonlar
            if rez.aktif_mi() and rez.tarihte_konakliyor_mu(tarih)
        }

        # Silinmiş odaları dışarıda bırakmak ve oda sırasını korumak için otel.odalar üzerinden dönülür.
        return [oda for oda in self.otel.odalar if oda.no in dolu_oda_nolari]

    def bos_odalar(self, tarih):
        """Verilen tarihte müsait (boş) olan Oda nesnelerini döndürür."""
        tarih = IstatistikServisi._tarih_dogrula(tarih)
        dolu_oda_nolari = {oda.no for oda in self.dolu_odalar(tarih)}
        return [oda for oda in self.otel.odalar if oda.no not in dolu_oda_nolari]

    def doluluk_orani(self, tarih):
        """Verilen tarihteki doluluk yüzdesini (0.0 - 100.0) hesaplar."""
        tarih = IstatistikServisi._tarih_dogrula(tarih)
        toplam_oda = len(self.otel.odalar)

        # Otelde hiç oda yoksa sıfıra bölme (ZeroDivisionError) hatasını önlemek için 0.0 döneriz.
        if toplam_oda == 0:
            return 0.0

        dolu_sayisi = len(self.dolu_odalar(tarih))
        return round((dolu_sayisi / toplam_oda) * 100, 1)

    def oteldeki_musteriler(self, tarih):
        """Verilen tarihte konaklaması devam eden aktif rezervasyonları döndürür."""
        tarih = IstatistikServisi._tarih_dogrula(tarih)
        return [
            rez
            for rez in self.otel.rezervasyonlar
            if rez.aktif_mi() and rez.tarihte_konakliyor_mu(tarih)
        ]

    # ----- Genel rezervasyon, müşteri ve gelir metotları -----

    def rez_sayilari(self):
        """Toplam, aktif ve iptal edilen rezervasyon sayılarını sözlük olarak döndürür."""
        toplam = len(self.otel.rezervasyonlar)
        aktif = sum(1 for rez in self.otel.rezervasyonlar if rez.aktif_mi())
        iptal = toplam - aktif
        return {
            "toplam": toplam,
            "aktif": aktif,
            "iptal": iptal,
        }

    def toplam_gelir(self):
        """Yalnızca aktif rezervasyonların ücretlerini toplayarak toplam geliri döndürür."""
        # İptal edilmiş rezervasyonlar gelire dahil edilmez.
        return sum(rez.toplam for rez in self.otel.rezervasyonlar if rez.aktif_mi())

    def toplam_musteri(self):
        """Telefon numarasına göre tekilleştirilmiş toplam müşteri sayısını döndürür."""
        # Aynı telefon numarasıyla birden fazla rezervasyon yapan müşteri bir kez sayılır.
        telefonlar = {
            rez.musteri.telefon.strip()
            for rez in self.otel.rezervasyonlar
            if rez.musteri and rez.musteri.telefon and rez.musteri.telefon.strip()
        }
        return len(telefonlar)

    def ozet(self, tarih):
        """Yönetici özet ekranı için gereken tüm temel istatistikleri tek sözlükte toplar."""
        tarih = IstatistikServisi._tarih_dogrula(tarih)
        toplam_oda = len(self.otel.odalar)
        dolu = len(self.dolu_odalar(tarih))
        bos = toplam_oda - dolu
        oran = round((dolu / toplam_oda) * 100, 1) if toplam_oda > 0 else 0.0
        sayilar = self.rez_sayilari()

        return {
            "toplam_oda": toplam_oda,
            "dolu_oda": dolu,
            "bos_oda": bos,
            "doluluk_orani": oran,
            "aktif_rezervasyon": sayilar["aktif"],
            "toplam_musteri": self.toplam_musteri(),
            "toplam_gelir": self.toplam_gelir(),
        }

    # ----- Analiz ve gruplama (bonus) metotları -----

    def en_populer_oda_tipi(self):
        """Aktif rezervasyon sayısına göre en çok tercih edilen oda tipini döndürür."""
        sayac = {}
        for rez in self.otel.rezervasyonlar:
            if not rez.aktif_mi():
                continue
            try:
                oda = self.otel.oda_bul(rez.oda_no)
            except BulunamadiHatasi:
                # Geçmiş rezervasyonu olan bir oda silinmişse programı çökertmeden atlıyoruz.
                continue
            sayac[oda.tip] = sayac.get(oda.tip, 0) + 1

        if not sayac:
            return None
        return max(sayac, key=sayac.get)

    def en_cok_rezerve_oda(self):
        """Aktif rezervasyon sayısına göre en çok rezerve edilen oda numarasını döndürür."""
        sayac = {}
        for rez in self.otel.rezervasyonlar:
            if not rez.aktif_mi():
                continue
            try:
                oda = self.otel.oda_bul(rez.oda_no)
            except BulunamadiHatasi:
                # Silinmiş odalara ait kayıtlar en çok rezerve edilen oda hesabına katılmaz.
                continue
            sayac[oda.no] = sayac.get(oda.no, 0) + 1

        if not sayac:
            return None
        return max(sayac, key=sayac.get)

    def tipe_gore_gelir(self):
        """Oda tiplerine göre aktif rezervasyonlardan elde edilen toplam geliri döndürür."""
        gelirler = {}
        for rez in self.otel.rezervasyonlar:
            if not rez.aktif_mi():
                continue
            try:
                oda = self.otel.oda_bul(rez.oda_no)
            except BulunamadiHatasi:
                # Silinmiş bir odaya ait geçmiş aktif rezervasyon varsa çökme olmadan atlanır.
                continue
            gelirler[oda.tip] = gelirler.get(oda.tip, 0) + rez.toplam
        return gelirler

    def aylik_gelir(self):
        """Giriş tarihinin ayına ('YYYY-AA') göre sıralı toplam aktif geliri döndürür."""
        aylik = {}
        for rez in self.otel.rezervasyonlar:
            if not rez.aktif_mi():
                continue
            ay_anahtari = rez.giris.strftime("%Y-%m")
            aylik[ay_anahtari] = aylik.get(ay_anahtari, 0) + rez.toplam
        return dict(sorted(aylik.items()))
