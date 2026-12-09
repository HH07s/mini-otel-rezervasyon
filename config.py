import os

# Dosyaların Bulunduğu Konumlar
PROJE_KLASORU = os.path.dirname(os.path.abspath(__file__))
VERI_KLASORU = os.path.join(PROJE_KLASORU, "data")
ODALAR_DOSYASI = os.path.join(VERI_KLASORU, "odalar.json")
REZERVASYONLAR_DOSYASI = os.path.join(VERI_KLASORU, "rezervasyonlar.json")
ADMIN_DOSYASI = os.path.join(VERI_KLASORU, "admin.json")

# Oda Tipleri
ODA_TIPLERI = ["Tek Kişilik", "Çift Kişilik", "Aile Odası", "Suit"]

# Rezervasyon Durumları
DURUM_AKTIF = "Aktif"
DURUM_IPTAL = "İptal"

# Tarih Formatları
EKRAN_TARIH_FORMATI = "%d.%m.%Y"
DOSYA_TARIH_FORMATI = "%Y-%m-%d"
ZAMAN_FORMATI = "%Y-%m-%d %H:%M"

# Rezervasyon Numarası
REZ_NO_ONEKI = "RZ-"
