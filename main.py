# Uygulama giriş noktası (Proje Planı Bölüm 6.2).
# Tüm arayüz ekranlarının paylaşacağı ortak servis nesnelerini (her birinden tek bir tane) başlatır.

from core.hesap import HesapServisi
from core.istatistik import IstatistikServisi
from core.otel import Otel
from core.veri_deposu import VeriDeposu
from core.yetki import YetkiServisi
from ui.app import App


def main():
    """Servisleri oluşturur, ana pencereyi açar ve Tkinter olay döngüsünü başlatır."""
    # 1. Veri deposu ve temel servisler program açılışında bir kez oluşturulur.
    # Tüm ekranlar aynı otel, istatistik ve yetki örnekleri üzerinden çalışır.
    depo = VeriDeposu()
    otel = Otel(depo)
    istatistik = IstatistikServisi(otel)
    yetki = YetkiServisi(depo)
    hesap = HesapServisi(depo)

    # 2. Ana pencere bu servislerle başlatılır.
    # Arayüz import'u bilerek try/except içinde değil: ui katmanında bir hata
    # olursa sessizce yutulmasın, hata mesajı ekranda görünsün.
    app = App(otel=otel, istatistik=istatistik, yetki=yetki, hesap=hesap)
    app.mainloop()
    return app


if __name__ == "__main__":
    main()
