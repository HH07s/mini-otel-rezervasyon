# Çekirdek iş mantığı ve servis katmanı (Proje Planı Bölüm 4.2 - 4.7).
# Otel kuralları, veri deposu, istatistikler, yetki kontrolü ve özel hatalar burada toplanır.
# Arayüz (ui) veya dış modüller sınıfları doğrudan `core` paketinden ya da alt modüllerden içe aktarabilir;
# bu katman kesinlikle tkinter/UI kütüphanelerini içe aktarmaz.

from core.hatalar import (
    BulunamadiHatasi,
    CakismaHatasi,
    DogrulamaHatasi,
    KapasiteHatasi,
    OdaSilinemezHatasi,
    OtelHatasi,
    YetkiHatasi,
)
from core.istatistik import IstatistikServisi
from core.otel import Otel
from core.veri_deposu import VeriDeposu
from core.yetki import YetkiServisi

__all__ = [
    "Otel",
    "VeriDeposu",
    "IstatistikServisi",
    "YetkiServisi",
    "OtelHatasi",
    "DogrulamaHatasi",
    "BulunamadiHatasi",
    "KapasiteHatasi",
    "CakismaHatasi",
    "OdaSilinemezHatasi",
    "YetkiHatasi",
]
