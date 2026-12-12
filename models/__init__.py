# Veri modelleri katmanı (Proje Planı Bölüm 4.1).
# Sistemdeki temel varlıkları (Oda, Musteri, Rezervasyon) ve JSON dönüşümlerini içerir.
# İş mantığı veya Tkinter arayüz kodu bu katmanda yer almaz.

from models.musteri import Musteri
from models.oda import Oda
from models.rezervasyon import Rezervasyon

__all__ = [
    "Oda",
    "Musteri",
    "Rezervasyon",
]
