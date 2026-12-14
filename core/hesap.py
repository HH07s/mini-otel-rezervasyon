# Müşteri hesabı servisi: kayıt olma, giriş yapma ve çıkış yapma.
# Arayüzden bağımsız çalışır; kural bozulunca core/hatalar.py sınıflarını fırlatır.

import hashlib
import math
import secrets
import time
from datetime import datetime

import config
from core import dogrulama
from core.hatalar import DogrulamaHatasi, YetkiHatasi
from models.kullanici import Kullanici


class HesapServisi:
    """Müşteri hesaplarını yönetir ve o an giriş yapmış kullanıcıyı tutar."""

    # Aynı telefona üst üste izin verilen hatalı şifre sayısı ve kilit süresi (saniye)
    MAKS_HATALI_GIRIS = 3
    KILIT_SURESI_SN = 30

    def __init__(self, depo):
        """Kayıtlı hesapları yükler; başlangıçta giriş yapmış kullanıcı yoktur."""
        self.depo = depo
        self.kullanicilar = depo.kullanicilari_yukle()
        self.aktif_kullanici = None
        # Kilitleme telefon bazında tutulur: {telefon: (hatalı_sayı, kilit_bitiş_zamanı)}
        self._hatali_girisler = {}

    # ----- Yardımcılar -----

    @staticmethod
    def sifre_ozeti(sifre, tuz):
        """Şifreyi tuzla birleştirip SHA-256 özetini döndürür.

        Tuz her kullanıcıya özel rastgele bir metindir; böylece aynı şifreyi kullanan
        iki kişinin özeti farklı olur ve dosyadaki özetten şifre tahmin etmek zorlaşır.
        """
        return hashlib.sha256((tuz + sifre).encode("utf-8")).hexdigest()

    def _kaydet(self):
        """Hesap listesini dosyaya yazar."""
        self.depo.kullanicilari_kaydet(self.kullanicilar)

    def kullanici_bul(self, telefon):
        """Telefon numarasına ait hesabı döndürür; yoksa None."""
        for kullanici in self.kullanicilar:
            if kullanici.telefon == telefon:
                return kullanici
        return None

    @staticmethod
    def telefon_normalle(telefon):
        """Telefonu tek biçime getirir: 5321234567 ile 05321234567 aynı hesap sayılır."""
        temiz = dogrulama.telefon_dogrula(telefon)
        if len(temiz) == 10 and not temiz.startswith("0"):
            temiz = "0" + temiz
        return temiz

    @staticmethod
    def _sifre_dogrula(sifre, sifre_tekrar):
        """Şifrenin boş olmadığını, yeterince uzun olduğunu ve tekrarıyla aynı olduğunu kontrol eder.
        """
        if not isinstance(sifre, str) or not sifre:
            raise DogrulamaHatasi("Şifre boş bırakılamaz.")
        if len(sifre) < config.SIFRE_EN_AZ_UZUNLUK:
            raise DogrulamaHatasi(f"Şifre en az {config.SIFRE_EN_AZ_UZUNLUK} karakter olmalıdır.")
        if sifre != sifre_tekrar:
            raise DogrulamaHatasi("Şifreler birbiriyle aynı değil.")

    # ----- Kayıt, giriş, çıkış -----

    def kayit_ol(self, ad, soyad, telefon, sifre, sifre_tekrar):
        """Yeni hesap açar ve kullanıcıyı otomatik olarak giriş yapmış sayar."""
        temiz_ad = dogrulama.ad_dogrula(ad, "Ad")
        temiz_soyad = dogrulama.ad_dogrula(soyad, "Soyad")
        temiz_telefon = self.telefon_normalle(telefon)
        self._sifre_dogrula(sifre, sifre_tekrar)

        if self.kullanici_bul(temiz_telefon) is not None:
            raise DogrulamaHatasi("Bu telefon numarasıyla zaten bir hesap var. Lütfen giriş yapın.")

        tuz = secrets.token_hex(8)
        kullanici = Kullanici(
            temiz_ad, temiz_soyad, temiz_telefon,
            self.sifre_ozeti(sifre, tuz), tuz,
            datetime.now().strftime(config.ZAMAN_FORMATI),
        )
        self.kullanicilar.append(kullanici)
        self._kaydet()
        self.aktif_kullanici = kullanici
        return kullanici

    def _kalan_kilit(self, telefon, simdi):
        """Telefon kilitliyse kalan saniyeyi, değilse 0 döndürür; süresi biten kilidi kaldırır."""
        sayi, bitis = self._hatali_girisler.get(telefon, (0, 0.0))
        if simdi < bitis:
            return max(1, math.ceil(bitis - simdi))
        if bitis > 0:
            # Kilit süresi doldu: yeni deneme hakkı ver
            self._hatali_girisler.pop(telefon, None)
        return 0

    def giris_yap(self, telefon, sifre):
        """Telefon ve şifreyi doğrular; başarılıysa kullanıcıyı aktif yapıp döndürür."""
        temiz_telefon = self.telefon_normalle(telefon)
        if not isinstance(sifre, str) or not sifre:
            raise DogrulamaHatasi("Şifre boş bırakılamaz.")

        simdi = time.time()
        kalan = self._kalan_kilit(temiz_telefon, simdi)
        if kalan > 0:
            raise YetkiHatasi(f"Çok fazla hatalı deneme. Lütfen {kalan} saniye sonra tekrar deneyin.")

        kullanici = self.kullanici_bul(temiz_telefon)
        # Hesap yoksa da şifre yanlışsa da aynı mesaj verilir: dışarıdan hangi
        # telefonların kayıtlı olduğu anlaşılmasın.
        if kullanici is None or self.sifre_ozeti(sifre, kullanici.tuz) != kullanici.sifre_ozeti:
            sayi, _ = self._hatali_girisler.get(temiz_telefon, (0, 0.0))
            sayi += 1
            if sayi >= self.MAKS_HATALI_GIRIS:
                self._hatali_girisler[temiz_telefon] = (sayi, simdi + self.KILIT_SURESI_SN)
                raise YetkiHatasi(
                    f"{self.MAKS_HATALI_GIRIS} kez hatalı giriş yapıldı. "
                    f"Lütfen {self.KILIT_SURESI_SN} saniye sonra tekrar deneyin."
                )
            self._hatali_girisler[temiz_telefon] = (sayi, 0.0)
            raise YetkiHatasi("Telefon numarası veya şifre hatalı.")

        self._hatali_girisler.pop(temiz_telefon, None)
        self.aktif_kullanici = kullanici
        return kullanici

    def cikis_yap(self):
        """Aktif kullanıcının oturumunu kapatır."""
        self.aktif_kullanici = None

    def giris_yapildi_mi(self):
        """Bir müşteri giriş yapmışsa True döndürür."""
        return self.aktif_kullanici is not None
