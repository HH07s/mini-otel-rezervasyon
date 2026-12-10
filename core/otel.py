from datetime import date, datetime

import config
from core.hatalar import (BulunamadiHatasi, CakismaHatasi, DogrulamaHatasi,
                          KapasiteHatasi)
from models.rezervasyon import Rezervasyon


class Otel:
    # Barış: __init__ (self.odalar ve self.rezervasyonlar listelerini yükler),
    # _kaydet ve oda metotları (oda_bul, oda_ekle, ...) buraya gelecek.

    # ---------- Selim: Rezervasyon motoru ----------

    # ----- Hesaplama yardımcıları -----

    @staticmethod
    def tarihler_cakisiyor_mu(giris1, cikis1, giris2, cikis2):
        # [giris, cikis) aralıkları: çıkış günü oda boşalır.
        # Biri diğeri bitmeden başlıyorsa çakışma vardır.
        return giris1 < cikis2 and giris2 < cikis1

    @staticmethod
    def gece_sayisi(giris, cikis):
        return (cikis - giris).days

    @staticmethod
    def ucret_hesapla(oda, giris, cikis):
        gece = Otel.gece_sayisi(giris, cikis)
        toplam = gece * oda.fiyat
        return gece, toplam

    # ----- Müsaitlik -----

    def oda_musait_mi(self, oda_no, giris, cikis, haric_rez_no=None):
        for rez in self.rezervasyonlar:
            if not rez.aktif_mi():          # iptal edilenler odayı tutmaz
                continue
            if rez.oda_no != oda_no:        # başka odanın rezervasyonu
                continue
            if rez.no == haric_rez_no:      # güncellenen rezervasyonun kendisi
                continue
            if Otel.tarihler_cakisiyor_mu(rez.giris, rez.cikis, giris, cikis):
                return False
        return True

    def uygun_odalari_bul(self, giris, cikis, kisi):
        # Ters tarih ya da 0 kişi verilirse bütün odalar "uygun" görünmesin.
        Otel._girdi_kontrol(giris, cikis, kisi)
        uygunlar = []
        for oda in self.odalar:
            if oda.kapasite < kisi:         # önce ucuz kontrol
                continue
            if not self.oda_musait_mi(oda.no, giris, cikis):
                continue
            uygunlar.append(oda)
        uygunlar.sort(key=lambda oda: oda.fiyat)
        return uygunlar

    # ----- Ortak kontroller (arama, önizleme, oluşturma ve güncelleme aynı kuralları kullanır) -----

    @staticmethod
    def _girdi_kontrol(giris, cikis, kisi, gecmise_izin=False):
        if cikis <= giris:
            raise DogrulamaHatasi("Çıkış tarihi giriş tarihinden sonra olmalıdır.")
        if not gecmise_izin and giris < date.today():
            raise DogrulamaHatasi("Giriş tarihi bugünden önce olamaz.")
        if type(kisi) is not int or kisi <= 0:
            raise DogrulamaHatasi("Kişi sayısı pozitif bir tam sayı olmalıdır.")

    def _rezervasyon_kontrol(self, oda_no, giris, cikis, kisi,
                             haric_rez_no=None, gecmise_izin=False):
        Otel._girdi_kontrol(giris, cikis, kisi, gecmise_izin)

        oda = self.oda_bul(oda_no)          # oda yoksa BulunamadiHatasi fırlatır

        if kisi > oda.kapasite:
            raise KapasiteHatasi(
                f"Oda {oda.no} en fazla {oda.kapasite} kişiliktir ({kisi} kişi girildi).")
        if not self.oda_musait_mi(oda.no, giris, cikis, haric_rez_no):
            raise CakismaHatasi(
                f"Oda {oda.no} seçilen tarihlerde başka bir rezervasyonla dolu.")
        return oda

    # ----- Rezervasyon işlemleri -----

    def _yeni_rez_no(self):
        # len()+1 değil, en büyük numara + 1: kayıt sayısı ile numara
        # her zaman aynı olmayabilir.
        en_buyuk = 0
        for rez in self.rezervasyonlar:
            try:
                sayi = int(rez.no[len(config.REZ_NO_ONEKI):])
            except ValueError:
                continue                    # bozuk numaralı kayıt programı çökertmesin
            if sayi > en_buyuk:
                en_buyuk = sayi
        return f"{config.REZ_NO_ONEKI}{en_buyuk + 1:04d}"

    def rezervasyon_bul(self, rez_no):
        aranan = str(rez_no).strip().upper()
        for rez in self.rezervasyonlar:
            if rez.no == aranan:
                return rez
        raise BulunamadiHatasi(f"{aranan} numaralı rezervasyon bulunamadı.")

    def rezervasyon_onizle(self, oda_no, giris, cikis, kisi):
        # Onay ekranı için özet. Kayıt YAPMAZ.
        oda = self._rezervasyon_kontrol(oda_no, giris, cikis, kisi)
        gece, toplam = Otel.ucret_hesapla(oda, giris, cikis)
        return {
            "oda_no": oda.no,
            "oda_tipi": oda.tip,
            "giris": giris,
            "cikis": cikis,
            "kisi": kisi,
            "gece": gece,
            "gecelik_fiyat": oda.fiyat,
            "toplam": toplam,
        }

    def rezervasyon_olustur(self, musteri, oda_no, giris, cikis, kisi):
        if not (musteri.ad.strip() and musteri.soyad.strip() and musteri.telefon.strip()):
            raise DogrulamaHatasi("Ad, soyad ve telefon boş bırakılamaz.")

        # Arama ekranında uygun görünse bile burada tekrar kontrol edilir.
        oda = self._rezervasyon_kontrol(oda_no, giris, cikis, kisi)
        gece, toplam = Otel.ucret_hesapla(oda, giris, cikis)

        rez = Rezervasyon(
            self._yeni_rez_no(), musteri, oda.no, giris, cikis, kisi,
            gece, toplam, config.DURUM_AKTIF,
            datetime.now().strftime(config.ZAMAN_FORMATI))
        self.rezervasyonlar.append(rez)
        self._kaydet()
        return rez

    def rezervasyon_iptal(self, rez_no):
        rez = self.rezervasyon_bul(rez_no)
        if not rez.aktif_mi():
            raise DogrulamaHatasi(f"{rez.no} numaralı rezervasyon zaten iptal edilmiş.")
        rez.iptal_et()
        self._kaydet()
        return rez

    def rezervasyon_guncelle(self, rez_no, oda_no, giris, cikis, kisi):
        rez = self.rezervasyon_bul(rez_no)
        if not rez.aktif_mi():
            raise DogrulamaHatasi("İptal edilmiş rezervasyon güncellenemez.")

        # Rezervasyon kendi eski tarihleriyle çakışmasın diye haric_rez_no verilir.
        # Yönetici eski kayıtları düzeltebileceği için geçmiş tarihe izin var.
        oda = self._rezervasyon_kontrol(oda_no, giris, cikis, kisi,
                                        haric_rez_no=rez.no, gecmise_izin=True)
        gece, toplam = Otel.ucret_hesapla(oda, giris, cikis)

        rez.oda_no = oda.no
        rez.giris = giris
        rez.cikis = cikis
        rez.kisi = kisi
        rez.gece = gece
        rez.toplam = toplam
        self._kaydet()
        return rez

    # ----- Arama ve listeleme -----

    @staticmethod
    def _kucult(metin):
        # Python'un lower()'ı Türkçe İ/I harflerini yanlış küçültür
        # ("İlker".lower() -> "i̇lker"), bu yüzden önce elle çeviriyoruz.
        return str(metin).replace("İ", "i").replace("I", "ı").lower()

    def rezervasyon_ara(self, anahtar):
        anahtar = Otel._kucult(anahtar).strip()
        if not anahtar:
            return list(self.rezervasyonlar)

        sonuclar = []
        for rez in self.rezervasyonlar:
            # Oda numarası tam eşleşmeli: "10" araması 101-110 odalarını getirmesin.
            if anahtar == str(rez.oda_no):
                sonuclar.append(rez)
                continue
            alanlar = [rez.no, rez.musteri.tam_ad, rez.musteri.telefon]
            for alan in alanlar:
                if anahtar in Otel._kucult(alan):
                    sonuclar.append(rez)
                    break                   # aynı rezervasyonu iki kez ekleme
        return sonuclar

    def musterileri_getir(self):
        # Ayrı bir müşteri dosyası yok; liste rezervasyonlardan türetilir.
        musteriler = []
        for rez in self.rezervasyonlar:
            musteriler.append({
                "ad": rez.musteri.ad,
                "soyad": rez.musteri.soyad,
                "telefon": rez.musteri.telefon,
                "rez_no": rez.no,
                "oda_no": rez.oda_no,
                "giris": rez.giris,
                "cikis": rez.cikis,
                "durum": rez.durum,
            })
        return musteriler
