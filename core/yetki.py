# Yönetici giriş doğrulama ve hatalı deneme kilitleme servisi.
# Arayüz katmanından bağımsız çalışır; hata durumunda core/hatalar.py sınıflarını fırlatır.

import hashlib
import math
import time

from core.hatalar import DogrulamaHatasi, YetkiHatasi


class YetkiServisi:
    """Yönetici kimlik doğrulama ve ardışık hatalı giriş kilitleme işlemlerini yönetir."""

    # Üst üste izin verilen en fazla hatalı giriş sayısı ve kilitlenme süresi (saniye)
    MAKS_HATALI_GIRIS = 3
    KILIT_SURESI_SN = 30

    def __init__(self, depo):
        """Veri deposundan yönetici bilgilerini yükler ve giriş sayacını başlatır."""
        self.depo = depo
        # Depodan {"kullanici": ..., "sifre": <sha256_ozeti>} sözlüğü alınır
        self._admin = depo.admin_bilgisi_yukle()
        self.hatali_giris_sayisi = 0
        self.kilit_bitis_zamani = 0.0

    def _kalan_kilit_suresi(self, simdi):
        """Verilen zamana göre kalan kilit süresini döndürür; süre dolduysa kilidi sıfırlar."""
        if simdi < self.kilit_bitis_zamani:
            # 0.2 saniye gibi küçük farklarda bile en az 1 saniye göstermek için yukarı yuvarlanır
            return max(1, math.ceil(self.kilit_bitis_zamani - simdi))

        # Önceki kilit süresi dolduysa kullanıcıya yeni deneme hakkı tanınır
        if self.kilit_bitis_zamani > 0:
            self.kilit_bitis_zamani = 0.0
            self.hatali_giris_sayisi = 0

        return 0

    def kalan_kilit_suresi(self):
        """Hesap kilitliyse kalan süreyi saniye olarak, değilse 0 döndürür."""
        return self._kalan_kilit_suresi(time.time())

    def kilitli_mi(self):
        """Hesabın şu anda kilitli olup olmadığını True/False olarak döndürür."""
        return self.kalan_kilit_suresi() > 0

    def giris_yap(self, kullanici, sifre):
        """
        Kullanıcı adı ve şifreyi doğrular.

        Başarılı girişte sayacı sıfırlar ve True döndürür.
        Kilit süresince doğru şifre girilse bile YetkiHatasi fırlatır.
        """
        simdi = time.time()

        # 1. Önce aktif bir kilit olup olmadığı kontrol edilir
        kalan = self._kalan_kilit_suresi(simdi)
        if kalan > 0:
            raise YetkiHatasi(
                f"Çok fazla hatalı giriş denemesi. Lütfen {kalan} saniye sonra tekrar deneyin."
            )

        # 2. Girdi tipi ve boş alan doğrulaması yapılır
        if not isinstance(kullanici, str) or not isinstance(sifre, str):
            raise DogrulamaHatasi("Kullanıcı adı ve şifre metin olmalıdır.")

        temiz_kullanici = kullanici.strip()
        if not temiz_kullanici or not sifre:
            raise DogrulamaHatasi("Kullanıcı adı ve şifre boş bırakılamaz.")

        # 3. Girilen şifrenin SHA-256 özeti hesaplanıp kayıtlı özetle karşılaştırılır
        girilen_ozet = hashlib.sha256(sifre.encode("utf-8")).hexdigest()
        kayitli_kullanici = self._admin.get("kullanici", "")
        kayitli_ozet = self._admin.get("sifre", "")

        if temiz_kullanici == kayitli_kullanici and girilen_ozet == kayitli_ozet:
            # Başarılı girişte sayaç ve kilit bilgisi sıfırlanır
            self.hatali_giris_sayisi = 0
            self.kilit_bitis_zamani = 0.0
            return True

        # 4. Hatalı giriş sayacı artırılır; limite ulaşıldıysa hesap 30 saniye kilitlenir
        self.hatali_giris_sayisi += 1
        if self.hatali_giris_sayisi >= self.MAKS_HATALI_GIRIS:
            self.kilit_bitis_zamani = simdi + self.KILIT_SURESI_SN
            raise YetkiHatasi(
                f"{self.MAKS_HATALI_GIRIS} kez hatalı giriş yapıldı. "
                f"Hesap {self.KILIT_SURESI_SN} saniye kilitlendi. "
                f"Lütfen {self.KILIT_SURESI_SN} saniye sonra tekrar deneyin."
            )

        raise YetkiHatasi("Kullanıcı adı veya şifre hatalı.")
