"""Uygulama genelinde kullanılan sabit ayarlar.

Dosya yolları, oda tipleri, rezervasyon durumları, tarih biçimleri ve hesap sınırları
tek yerde tutulur; diğer modüller bu değerleri doğrudan buradan okur.
"""

import os

# Dosyaların Bulunduğu Konumlar
PROJE_KLASORU = os.path.dirname(os.path.abspath(__file__))
VERI_KLASORU = os.path.join(PROJE_KLASORU, "data")
ODALAR_DOSYASI = os.path.join(VERI_KLASORU, "odalar.json")
REZERVASYONLAR_DOSYASI = os.path.join(VERI_KLASORU, "rezervasyonlar.json")
ADMIN_DOSYASI = os.path.join(VERI_KLASORU, "admin.json")
KULLANICILAR_DOSYASI = os.path.join(VERI_KLASORU, "kullanicilar.json")
YORUMLAR_DOSYASI = os.path.join(VERI_KLASORU, "yorumlar.json")

# Müşteri Hesapları
# Bir hesabın aynı anda sahip olabileceği en fazla aktif (bitmemiş) rezervasyon.
# Tek kişinin otelin bütün odalarını tutmasını engeller.
HESAP_BASINA_AKTIF_REZ_SINIRI = 3
SIFRE_EN_AZ_UZUNLUK = 6

# Oda Tipleri
ODA_TIPLERI = ["Tek Kişilik", "Çift Kişilik", "Aile Odası", "Suit"]

# Oda Görselleri (assets/odalar/<önek>_1.png ... <önek>_4.png)
# Aynı tipteki odalar aynı görselleri paylaşır.
GORSEL_KLASORU = os.path.join(PROJE_KLASORU, "assets", "odalar")
GIRIS_GORSEL_KLASORU = os.path.join(PROJE_KLASORU, "assets", "giris")
ODA_GORSEL_ONEKLERI = {
    "Tek Kişilik": "tek",
    "Çift Kişilik": "cift",
    "Aile Odası": "aile",
    "Suit": "suit",
}
TIP_BASINA_GORSEL = 4

# Rezervasyon Durumları
DURUM_AKTIF = "Aktif"
DURUM_IPTAL = "İptal"

# Tarih Formatları
EKRAN_TARIH_FORMATI = "%d.%m.%Y"
DOSYA_TARIH_FORMATI = "%Y-%m-%d"
ZAMAN_FORMATI = "%Y-%m-%d %H:%M"

# Rezervasyon Numarası
REZ_NO_ONEKI = "RZ-"

# Yapay Zekâ Sohbet Asistanı
POTANSIYEL_MUSTERILER_DOSYASI = os.path.join(VERI_KLASORU, "potansiyel_musteriler.json")
