"""Otelin iş kurallarını yöneten çekirdek sınıf (Otel).

Oda ekleme/güncelleme/silme, müsaitlik ve tarih çakışması kontrolü, ücret hesabı,
rezervasyon oluşturma/iptal/güncelleme, arama ve misafir yorumları burada yapılır.
Kural bozulduğunda core/hatalar.py'deki hatalar fırlatılır; arayüz bunları yakalayıp
kullanıcıya gösterir.
"""

import math
from datetime import date, datetime

import config
from core import dogrulama
from core.hatalar import (BulunamadiHatasi, CakismaHatasi, DogrulamaHatasi,
                          KapasiteHatasi, OdaSilinemezHatasi, SinirHatasi,
                          YetkiHatasi)
from models.oda import Oda
from models.rezervasyon import Rezervasyon


class Otel:
    """Oda ve rezervasyon listelerini tutan, tüm otel işlemlerini yapan ana sınıf.

    Her değişiklikten sonra veriler VeriDeposu aracılığıyla JSON dosyalarına kaydedilir.
    """
    def __init__(self, depo):
        """Odaları, rezervasyonları ve yorumları veri deposundan yükler."""
        self.depo = depo
        self.odalar = depo.odalari_yukle()
        self.rezervasyonlar = depo.rezervasyonlari_yukle()
        self.yorumlar = depo.yorumlari_yukle() if hasattr(depo, "yorumlari_yukle") else []

    def _kaydet(self):
        """Oda ve rezervasyon listelerini JSON dosyalarına yazar."""
        self.depo.odalari_kaydet(self.odalar)
        self.depo.rezervasyonlari_kaydet(self.rezervasyonlar)

    # ----- Oda doğrulama yardımcıları -----

    @staticmethod
    def _oda_no_coz(no):
        """Oda numarasını (metin veya sayı) tam sayıya çevirir; geçersizse hata fırlatır."""
        if isinstance(no, (bool, float)) or no is None:
            raise DogrulamaHatasi("Oda numarası geçerli bir tam sayı olmalıdır.")
        metin = str(no).strip() if isinstance(no, str) else no
        if isinstance(metin, str) and not metin:
            raise DogrulamaHatasi("Oda numarası boş bırakılamaz.")
        try:
            return int(metin)
        except (ValueError, TypeError):
            raise DogrulamaHatasi(f"Geçersiz oda numarası: '{no}'. Tam sayı girilmelidir.")

    @staticmethod
    def _oda_alanlarini_dogrula(tip, kapasite, fiyat):
        """Oda tipi, kapasite ve fiyatı doğrular.

        Temizlenmiş (tip, kapasite, fiyat) üçlüsünü döndürür; geçersiz değerde DogrulamaHatasi fırlatır.
        """
        if not isinstance(tip, str) or tip.strip() not in config.ODA_TIPLERI:
            gecerli = ", ".join(config.ODA_TIPLERI)
            raise DogrulamaHatasi(f"Geçersiz oda tipi: '{tip}'. Geçerli tipler: {gecerli}.")
        temiz_tip = tip.strip()

        if isinstance(kapasite, (bool, float)) or kapasite is None:
            raise DogrulamaHatasi("Kapasite 0'dan büyük bir tam sayı olmalıdır.")
        try:
            kap = int(str(kapasite).strip()) if isinstance(kapasite, str) else int(kapasite)
        except (ValueError, TypeError):
            raise DogrulamaHatasi("Kapasite geçerli bir tam sayı olmalıdır.")
        if kap <= 0:
            raise DogrulamaHatasi("Kapasite 0'dan büyük olmalıdır.")

        if isinstance(fiyat, bool) or fiyat is None:
            raise DogrulamaHatasi("Fiyat 0'dan büyük bir sayı olmalıdır.")
        try:
            fiy = (
                float(str(fiyat).strip().replace(",", "."))
                if isinstance(fiyat, str)
                else float(fiyat)
            )
        except (ValueError, TypeError):
            raise DogrulamaHatasi("Fiyat geçerli bir sayı olmalıdır.")
        if not math.isfinite(fiy) or fiy <= 0:
            raise DogrulamaHatasi("Fiyat 0'dan büyük olmalıdır.")
        if fiy.is_integer():
            fiy = int(fiy)

        return temiz_tip, kap, fiy

    # ----- Oda işlemleri -----

    def oda_bul(self, no):
        """Numarası verilen odayı döndürür; yoksa BulunamadiHatasi fırlatır."""
        oda_no = Otel._oda_no_coz(no)
        for oda in self.odalar:
            if oda.no == oda_no:
                return oda
        raise BulunamadiHatasi(f"{oda_no} numaralı oda bulunamadı.")

    def odalari_getir(self, tip=None):
        """Tüm odaları ya da yalnızca verilen tipteki odaları liste olarak döndürür."""
        if tip is None:
            return list(self.odalar)
        aranan_tip = str(tip).strip()
        if not aranan_tip or aranan_tip == "Tümü":
            return list(self.odalar)
        return [oda for oda in self.odalar if oda.tip == aranan_tip]

    def oda_ekle(self, no, tip, kapasite, fiyat):
        """Yeni oda ekler; aynı numaralı oda varsa veya bilgiler geçersizse hata fırlatır."""
        oda_no = Otel._oda_no_coz(no)
        if oda_no <= 0:
            raise DogrulamaHatasi("Oda numarası 0'dan büyük bir tam sayı olmalıdır.")
        for mevcut in self.odalar:
            if mevcut.no == oda_no:
                raise DogrulamaHatasi(f"{oda_no} numaralı oda zaten mevcut.")

        temiz_tip, kap, fiy = Otel._oda_alanlarini_dogrula(tip, kapasite, fiyat)
        yeni_oda = Oda(oda_no, temiz_tip, kap, fiy)
        self.odalar.append(yeni_oda)
        self._kaydet()
        return yeni_oda

    def oda_guncelle(self, no, tip, kapasite, fiyat):
        """Odanın tipini, kapasitesini ve fiyatını günceller.

        Kapasite, odadaki aktif rezervasyonların kişi sayısının altına indirilemez.
        """
        oda = self.oda_bul(no)
        temiz_tip, kap, fiy = Otel._oda_alanlarini_dogrula(tip, kapasite, fiyat)

        # Gelecekteki veya devam eden aktif bir rezervasyonun kişi sayısının altına düşülemez.
        bugun = date.today()
        for rez in self.rezervasyonlar:
            if rez.oda_no == oda.no and rez.aktif_mi() and rez.cikis > bugun:
                if kap < rez.kisi:
                    raise KapasiteHatasi(
                        f"Oda {oda.no} için {rez.no} numaralı aktif rezervasyonda "
                        f"{rez.kisi} kişi kayıtlı; kapasite {kap} kişiye düşürülemez."
                    )

        oda.tip = temiz_tip
        oda.kapasite = kap
        oda.fiyat = fiy
        self._kaydet()
        return oda

    def oda_sil(self, no):
        """Odayı siler; odada bitmemiş aktif rezervasyon varsa OdaSilinemezHatasi fırlatır."""
        oda = self.oda_bul(no)
        bugun = date.today()
        for rez in self.rezervasyonlar:
            if rez.oda_no == oda.no and rez.aktif_mi() and rez.cikis > bugun:
                raise OdaSilinemezHatasi(
                    f"Oda {oda.no} silinemez: {rez.no} numaralı aktif rezervasyon bulunuyor."
                )

        self.odalar.remove(oda)
        self._kaydet()
        return oda

    # ---------- Selim: Rezervasyon motoru ----------

    # ----- Hesaplama yardımcıları -----

    @staticmethod
    def tarihler_cakisiyor_mu(giris1, cikis1, giris2, cikis2):
        """İki tarih aralığının çakışıp çakışmadığını döndürür.

        Aralıklar yarı açıktır [giriş, çıkış): bir rezervasyonun çıkış günü, diğerinin giriş
        günü olabilir.
        """
        # [giris, cikis) aralıkları: çıkış günü oda boşalır.
        # Biri diğeri bitmeden başlıyorsa çakışma vardır.
        return giris1 < cikis2 and giris2 < cikis1

    @staticmethod
    def gece_sayisi(giris, cikis):
        """Giriş ve çıkış tarihi arasındaki gece sayısını döndürür."""
        return (cikis - giris).days

    @staticmethod
    def ucret_hesapla(oda, giris, cikis):
        """(gece sayısı, toplam ücret) döndürür: toplam = gece × gecelik fiyat."""
        gece = Otel.gece_sayisi(giris, cikis)
        toplam = gece * oda.fiyat
        return gece, toplam

    # ----- Müsaitlik -----

    def oda_musait_mi(self, oda_no, giris, cikis, haric_rez_no=None):
        """Oda verilen tarihlerde boşsa True döndürür.

        İptal edilmiş rezervasyonlar odayı tutmaz. haric_rez_no, güncellenen rezervasyonun
        kendi eski tarihleriyle çakışmasını önlemek için kullanılır.
        """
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
        """Kapasitesi yeten ve tarihleri boş olan odaları fiyata göre sıralı döndürür."""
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
        """Tarih sırası, geçmiş tarih ve kişi sayısı kurallarını kontrol eder."""
        if cikis <= giris:
            raise DogrulamaHatasi("Çıkış tarihi giriş tarihinden sonra olmalıdır.")
        if not gecmise_izin and giris < date.today():
            raise DogrulamaHatasi("Giriş tarihi bugünden önce olamaz.")
        if type(kisi) is not int or kisi <= 0:
            raise DogrulamaHatasi("Kişi sayısı pozitif bir tam sayı olmalıdır.")

    def _rezervasyon_kontrol(self, oda_no, giris, cikis, kisi,
                             haric_rez_no=None, gecmise_izin=False):
        """Bir rezervasyonun yapılabilir olduğunu kontrol eder ve odayı döndürür.

        Arama, önizleme, oluşturma ve güncelleme aynı kuralları bu metot üzerinden kullanır:
        geçerli girdi, odanın varlığı, kapasite ve tarih çakışması.
        """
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
        """Var olan en büyük numaranın bir fazlasıyla yeni rezervasyon numarası üretir (RZ-0001)."""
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
        """Rezervasyon numarasıyla kaydı bulur; büyük/küçük harf ve boşluk önemsenmez."""
        aranan = str(rez_no).strip().upper()
        for rez in self.rezervasyonlar:
            if rez.no == aranan:
                return rez
        raise BulunamadiHatasi(f"{aranan} numaralı rezervasyon bulunamadı.")

    def rezervasyon_onizle(self, oda_no, giris, cikis, kisi):
        """Onay ekranı için oda, gece sayısı ve toplam ücret özetini döndürür; kayıt yapmaz."""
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
        """Müşteri bilgilerini ve uygunluğu kontrol edip yeni rezervasyon oluşturur.

        Ücret otomatik hesaplanır, kayıt listeye eklenir ve dosyaya yazılır.
        """
        if not (musteri.ad.strip() and musteri.soyad.strip() and musteri.telefon.strip()):
            raise DogrulamaHatasi("Ad, soyad ve telefon boş bırakılamaz.")
        # Biçim kontrolü: ad/soyad rakam içeremez, telefon 10-11 haneli rakam olmalı.
        # (Arayüz hesap açarken de kontrol eder; motor yine de kendi başına güvenli olmalı.)
        dogrulama.ad_dogrula(musteri.ad, "Ad")
        dogrulama.ad_dogrula(musteri.soyad, "Soyad")
        dogrulama.telefon_dogrula(musteri.telefon)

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
        """Aktif rezervasyonun durumunu 'İptal' yapar ve kaydeder."""
        rez = self.rezervasyon_bul(rez_no)
        if not rez.aktif_mi():
            raise DogrulamaHatasi(f"{rez.no} numaralı rezervasyon zaten iptal edilmiş.")
        rez.iptal_et()
        self._kaydet()
        return rez

    def rezervasyon_guncelle(self, rez_no, oda_no, giris, cikis, kisi):
        """Aktif rezervasyonun odasını, tarihlerini veya kişi sayısını değiştirir.

        Uygunluk yeniden kontrol edilir, gece sayısı ve toplam ücret yeniden hesaplanır.
        """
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

    # ----- Müşteri hesabıyla yapılan işlemler -----
    # Yönetici paneli yukarıdaki genel metodları kullanır; müşteri ekranı ise
    # aşağıdakileri kullanır: sahiplik ve hesap başına sınır burada kontrol edilir.

    def kullanici_rezervasyonlari(self, kullanici):
        """Hesaba ait bütün rezervasyonlar, en yeni giriş tarihi en üstte."""
        liste = [r for r in self.rezervasyonlar if r.musteri.telefon == kullanici.telefon]
        return sorted(liste, key=lambda r: (r.giris, r.no), reverse=True)

    def aktif_rezervasyon_sayisi(self, kullanici, bugun=None):
        """Hesabın iptal edilmemiş ve çıkış tarihi geçmemiş rezervasyon sayısı."""
        bugun = bugun or date.today()
        return sum(
            1 for r in self.rezervasyonlar
            if r.musteri.telefon == kullanici.telefon and r.aktif_mi() and r.cikis > bugun
        )

    def hesap_ile_rezervasyon_olustur(self, kullanici, oda_no, giris, cikis, kisi):
        """Giriş yapmış müşteri için rezervasyon: önce hesap sınırı kontrol edilir."""
        if kullanici is None:
            raise YetkiHatasi("Rezervasyon yapmak için önce giriş yapmalısınız.")
        sinir = config.HESAP_BASINA_AKTIF_REZ_SINIRI
        if self.aktif_rezervasyon_sayisi(kullanici) >= sinir:
            raise SinirHatasi(
                f"Bir hesapla aynı anda en fazla {sinir} aktif rezervasyon yapılabilir. "
                "Yeni rezervasyon için mevcut rezervasyonlarınızdan birini iptal edin."
            )
        return self.rezervasyon_olustur(kullanici.musteri(), oda_no, giris, cikis, kisi)

    def hesap_ile_rezervasyon_bul(self, kullanici, rez_no):
        """Müşterinin rezervasyon numarasıyla sorgulaması: yalnızca kendi kaydını bulabilir.

        Numara hiç yoksa da başkasına aitse de aynı mesaj verilir; böylece başka
        müşterilerin rezervasyon numaraları dışarıdan tahmin edilip doğrulanamaz.
        """
        if kullanici is None:
            raise YetkiHatasi("Sorgulama için önce giriş yapmalısınız.")
        aranan = dogrulama.bos_olmayan(rez_no, "Rezervasyon numarası").upper()
        try:
            rez = self.rezervasyon_bul(aranan)
        except BulunamadiHatasi:
            rez = None
        if rez is None or rez.musteri.telefon != kullanici.telefon:
            raise BulunamadiHatasi(f"{aranan} numaralı rezervasyon hesabınızda bulunamadı.")
        return rez

    def hesap_ile_rezervasyon_iptal(self, kullanici, rez_no):
        """Müşteri yalnızca kendi rezervasyonunu iptal edebilir."""
        if kullanici is None:
            raise YetkiHatasi("İptal için önce giriş yapmalısınız.")
        rez = self.rezervasyon_bul(rez_no)
        if rez.musteri.telefon != kullanici.telefon:
            raise YetkiHatasi("Bu rezervasyon size ait değil.")
        return self.rezervasyon_iptal(rez.no)

    # ----- Arama ve listeleme -----

    @staticmethod
    def _kucult(metin):
        """Türkçe İ/I harflerini doğru dönüştürerek metni küçük harfe çevirir."""
        # Python'un lower()'ı Türkçe İ/I harflerini yanlış küçültür
        # ("İlker".lower() -> "i̇lker"), bu yüzden önce elle çeviriyoruz.
        return str(metin).replace("İ", "i").replace("I", "ı").lower()

    def rezervasyon_ara(self, anahtar):
        """Rezervasyon no, müşteri adı/soyadı, telefon veya oda numarasıyla arama yapar."""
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
        """Rezervasyonlardaki müşteri bilgilerini liste olarak döndürür."""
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

    # ----- Misafir yorumları -----

    def tamamlanmis_konaklamalar(self, kullanici, bugun=None):
        """Giriş yapmış hesabın henüz yorumlanmamış tamamlanmış konaklamalarını döndürür."""
        if kullanici is None:
            return []
        bugun = bugun or date.today()
        yorumlanmis = {y.get("rez_no") for y in self.yorumlar if y.get("rez_no")}
        return [
            r
            for r in self.kullanici_rezervasyonlari(kullanici)
            if r.aktif_mi() and r.cikis <= bugun and r.no not in yorumlanmis
        ]

    def yorum_ekle(self, kullanici, rez_no, puan, metin, bugun=None):
        """Yalnızca konaklamasını tamamlamış doğrulanmış misafir için yorum ekler."""
        if kullanici is None:
            raise YetkiHatasi("Yorum eklemek için önce giriş yapmalısınız.")

        uygunlar = self.tamamlanmis_konaklamalar(kullanici, bugun=bugun)
        secilen = next((r for r in uygunlar if r.no == str(rez_no).strip()), None)
        if secilen is None:
            raise YetkiHatasi(
                "Yalnızca tamamlanmış (çıkış tarihi geçmiş) konaklamalarınız için yorum yazabilirsiniz."
            )

        if isinstance(puan, bool):
            raise DogrulamaHatasi("Puan 1 ile 5 arasında bir tam sayı olmalıdır.")
        try:
            puan_degeri = int(puan)
        except (ValueError, TypeError):
            raise DogrulamaHatasi("Puan 1 ile 5 arasında bir tam sayı olmalıdır.")
        if not (1 <= puan_degeri <= 5):
            raise DogrulamaHatasi("Puan 1 ile 5 arasında olmalıdır.")

        if metin is None or not isinstance(metin, str):
            raise DogrulamaHatasi("Yorum metni boş bırakılamaz.")
        temiz_metin = " ".join(metin.strip().split())
        if len(temiz_metin) < 8:
            raise DogrulamaHatasi("Yorumunuz en az 8 karakter olmalıdır.")
        if len(temiz_metin) > 240:
            raise DogrulamaHatasi("Yorumunuz en fazla 240 karakter olabilir.")

        try:
            oda = self.oda_bul(secilen.oda_no)
            oda_tipi = oda.tip
        except BulunamadiHatasi:
            oda_tipi = "Çift Kişilik"

        onek = config.ODA_GORSEL_ONEKLERI.get(oda_tipi, "cift")
        ad_harf = (kullanici.ad.strip()[:1] or "M").upper()
        soyad_harf = (kullanici.soyad.strip()[:1] or "").upper()
        yeni_id = f"YR-{len(self.yorumlar) + 1:04d}"

        yeni_yorum = {
            "id": yeni_id,
            "rez_no": secilen.no,
            "yazar": kullanici.tam_ad,
            "telefon": kullanici.telefon,
            "bas_harfler": f"{ad_harf}{soyad_harf}",
            "oda_tipi": oda_tipi,
            "etiket": "Doğrulanmış Misafir",
            "puan": puan_degeri,
            "yorum": temiz_metin,
            "tarih": date.today().strftime(config.DOSYA_TARIH_FORMATI),
            "gorsel": [f"assets/odalar/{onek}_1.png", "assets/gallery/big_01.png"],
        }
        self.yorumlar.insert(0, yeni_yorum)
        if hasattr(self.depo, "yorumlari_kaydet"):
            self.depo.yorumlari_kaydet(self.yorumlar)
        return yeni_yorum
