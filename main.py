# Uygulama giriş noktası (Proje Planı Bölüm 6.2).
# Tüm arayüz ekranlarının paylaşacağı tekil (singleton) servis nesnelerini başlatır.

from datetime import date

from core.istatistik import IstatistikServisi
from core.otel import Otel
from core.veri_deposu import VeriDeposu
from core.yetki import YetkiServisi


def main():
    # 1. Veri deposu ve temel servisler program açılışında bir kez oluşturulur.
    # Tüm ekranlar aynı otel, istatistik ve yetki örnekleri üzerinden çalışır.
    depo = VeriDeposu()
    otel = Otel(depo)
    istatistik = IstatistikServisi(otel)
    yetki = YetkiServisi(depo)

    # 2. ui/app.py içindeki App sınıfı hazır olduğunda ana pencere bu servislerle başlatılır:
    #    app = App(otel=otel, istatistik=istatistik, yetki=yetki)
    #    app.mainloop()
    try:
        from ui.app import App
    except ImportError:
        # ui/app.py henüz boş olduğundan arayüz yerine bugünün özet durumunu yazdırıyoruz.
        ozet = istatistik.ozet(date.today())
        print(
            f"{ozet['toplam_oda']} oda "
            f"({ozet['dolu_oda']} dolu, {ozet['bos_oda']} boş, "
            f"%{ozet['doluluk_orani']} doluluk), "
            f"{len(otel.rezervasyonlar)} rezervasyon ({ozet['aktif_rezervasyon']} aktif)"
        )
        return otel, istatistik, yetki

    app = App(otel=otel, istatistik=istatistik, yetki=yetki)
    app.mainloop()
    return app


if __name__ == "__main__":
    main()
