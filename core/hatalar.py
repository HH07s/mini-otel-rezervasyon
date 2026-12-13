# Projeye özel hata sınıfları.
# Core katmanı bir kural bozulduğunda bu hataları fırlatır (raise),
# arayüz tek bir "except OtelHatasi as e" ile hepsini yakalayıp mesajı gösterir.


class OtelHatasi(Exception):
    """Bütün proje hatalarının ortak atası."""


class DogrulamaHatasi(OtelHatasi):
    """Yanlış format, boş alan, negatif sayı, çıkış tarihi girişten önce vb."""


class BulunamadiHatasi(OtelHatasi):
    """Olmayan oda ya da rezervasyon numarası."""


class KapasiteHatasi(OtelHatasi):
    """Kişi sayısı oda kapasitesini aşıyor."""


class CakismaHatasi(OtelHatasi):
    """Oda seçilen tarihlerde başka bir rezervasyonla dolu."""


class OdaSilinemezHatasi(OtelHatasi):
    """Aktif rezervasyonu olan oda silinmek isteniyor."""


class YetkiHatasi(OtelHatasi):
    """Yanlış kullanıcı adı / şifre ya da kişinin yetkisi olmayan bir işlem."""


class SinirHatasi(OtelHatasi):
    """Hesabın aktif rezervasyon sınırı doldu."""
