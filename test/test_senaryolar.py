# PROJE_PLANI.md Bölüm 10'daki 17 uçtan uca doğrulama senaryosu.
# Gerçek data/*.json dosyalarına dokunmadan tempfile.TemporaryDirectory() ve
# VeriDeposu(gecici_klasor) ile core + models + JSON kalıcılığını birlikte test eder.
# Çalıştırma: python3 -m test.test_senaryolar

from datetime import date, timedelta
import os
import sys
import tempfile

import config
from core import dogrulama
from core.hatalar import (
    BulunamadiHatasi,
    CakismaHatasi,
    DogrulamaHatasi,
    KapasiteHatasi,
    OdaSilinemezHatasi,
    YetkiHatasi,
)
from core.istatistik import IstatistikServisi
from core.otel import Otel
from core.veri_deposu import VeriDeposu
from core.yetki import YetkiServisi
from models.musteri import Musteri


# ---------------------------------------------------------------------------
# Yardımcı fonksiyonlar
# ---------------------------------------------------------------------------

def ileri(gun):
    """Bugünden 'gun' gün sonraki tarihi döndürür (geçmiş tarih testi sorununu önler)."""
    return date.today() + timedelta(days=gun)


def ornek_musteri(ad="Ayşe", soyad="Yılmaz", telefon="05551112233"):
    """Senaryolarda kullanılacak geçerli bir Musteri nesnesi oluşturur."""
    return Musteri(ad, soyad, telefon)


def hata_yakala(fonksiyon, beklenen_hata, iceren_metin=None):
    """Verilen fonksiyonun beklenen hatayı fırlattığını doğrular; hata nesnesini döndürür."""
    try:
        fonksiyon()
    except beklenen_hata as hata:
        if iceren_metin is not None and iceren_metin.lower() not in str(hata).lower():
            raise AssertionError(
                f"Hata mesajında '{iceren_metin}' bekleniyordu, gelen: '{hata}'"
            )
        return hata
    except Exception as hata:
        raise AssertionError(
            f"{beklenen_hata.__name__} bekleniyordu, {type(hata).__name__} geldi: {hata}"
        )
    raise AssertionError(f"{beklenen_hata.__name__} fırlatılması bekleniyordu, hata oluşmadı.")


class _OturumKontrolcusu:
    """UI katmanındaki app.admin_girisli oturum koruma sözleşmesini simüle eder.

    Gerçek arayüzde (ui/uygulama.py) yönetici paneli Frame'i açılmadan önce
    `admin_girisli` bayrağı kontrol edilir; çıkış yapıldığında bu bayrak False
    yapılır ve geri tuşu olmadan tekrar şifre doğrulaması zorunlu tutulur.
    """

    def __init__(self, yetki_servisi):
        self.yetki = yetki_servisi
        self.admin_girisli = False

    def giris_yap(self, kullanici, sifre):
        """Yönetici bilgileri doğruysa oturumu açık sayar."""
        if self.yetki.giris_yap(kullanici, sifre):
            self.admin_girisli = True
            return True
        return False

    def cikis_yap(self):
        self.admin_girisli = False

    def panel_erisimi_kontrol(self):
        """Oturum kapalıyken yönetici paneline erişimi engeller."""
        if not self.admin_girisli:
            raise YetkiHatasi("Yönetici paneli için yeniden giriş yapılmalıdır.")
        return True


# ---------------------------------------------------------------------------
# Bölüm 10 - 17 Senaryo Fonksiyonu
# ---------------------------------------------------------------------------

def senaryo_01():
    """Senaryo 1: Kişi sayısına 'abc' yaz -> DogrulamaHatasi, çökme yok."""
    # Sayısal olmayan girdi doğrulama katmanında yakalanır ve uygulama çökmez.
    hata = hata_yakala(
        lambda: dogrulama.pozitif_tamsayi("abc", "Kişi sayısı"),
        DogrulamaHatasi,
    )
    return (
        1,
        'Kişi sayısına "abc" yaz',
        "DogrulamaHatasi, çökme yok",
        f"DogrulamaHatasi: {hata}",
        True,
    )


def senaryo_02():
    """Senaryo 2: Kişi = 0 veya -2 -> DogrulamaHatasi."""
    # Hem dogrulama modülü hem de Otel arama/oluşturma metotları 0 ve negatif kişiyi reddeder.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        musteri = ornek_musteri()

        hata_yakala(lambda: dogrulama.pozitif_tamsayi("0", "Kişi sayısı"), DogrulamaHatasi)
        hata_yakala(lambda: dogrulama.pozitif_tamsayi("-2", "Kişi sayısı"), DogrulamaHatasi)
        hata_yakala(lambda: otel.uygun_odalari_bul(ileri(2), ileri(5), 0), DogrulamaHatasi)
        hata_yakala(lambda: otel.uygun_odalari_bul(ileri(2), ileri(5), -2), DogrulamaHatasi)
        hata_yakala(
            lambda: otel.rezervasyon_olustur(musteri, 101, ileri(2), ileri(5), 0),
            DogrulamaHatasi,
        )
        hata_yakala(
            lambda: otel.rezervasyon_olustur(musteri, 101, ileri(2), ileri(5), -2),
            DogrulamaHatasi,
        )

    return (
        2,
        "Kişi = 0 veya -2",
        "DogrulamaHatasi",
        "dogrulama ve Otel 0/-2 için DogrulamaHatasi fırlattı",
        True,
    )


def senaryo_03():
    """Senaryo 3: Tarih '31.02.2026' veya '2026/11/10' -> 'Geçersiz tarih'."""
    # Takvimde olmayan gün (31 Şubat) ve yanlış format (YYYY/AA/GG) reddedilir.
    hata1 = hata_yakala(
        lambda: dogrulama.tarih_coz("31.02.2026"),
        DogrulamaHatasi,
        iceren_metin="Geçersiz tarih",
    )
    hata2 = hata_yakala(
        lambda: dogrulama.tarih_coz("2026/11/10"),
        DogrulamaHatasi,
        iceren_metin="Geçersiz tarih",
    )
    return (
        3,
        'Tarih "31.02.2026" veya "2026/11/10"',
        '"Geçersiz tarih" (DogrulamaHatasi)',
        f"Her iki tarih reddedildi ({hata1.args[0][:30]}... / {hata2.args[0][:30]}...)",
        True,
    )


def senaryo_04():
    """Senaryo 4: Çıkış = giriş veya çıkış < giriş -> DogrulamaHatasi."""
    # En az 1 gece konaklama zorunlu olduğu için aynı gün ve ters tarih hata verir.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        musteri = ornek_musteri()

        hata_yakala(lambda: otel.uygun_odalari_bul(ileri(5), ileri(5), 1), DogrulamaHatasi)
        hata_yakala(lambda: otel.uygun_odalari_bul(ileri(7), ileri(5), 1), DogrulamaHatasi)
        hata_yakala(
            lambda: otel.rezervasyon_olustur(musteri, 101, ileri(5), ileri(5), 1),
            DogrulamaHatasi,
        )
        hata_yakala(
            lambda: otel.rezervasyon_olustur(musteri, 101, ileri(7), ileri(5), 1),
            DogrulamaHatasi,
        )

    return (
        4,
        "Çıkış = giriş veya çıkış < giriş",
        "DogrulamaHatasi",
        "Arama ve oluşturma aynı/ters tarihleri reddetti",
        True,
    )


def senaryo_05():
    """Senaryo 5: 10-15 doluyken 12-17 -> Oda listede görünmez / oluşturma reddedilir."""
    # Oda 201 10-15 arası doluyken kesişen 12-17 aralığında uygun listeye girmez
    # ve doğrudan oluşturma denemesinde CakismaHatasi fırlatır.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        otel.rezervasyon_olustur(ornek_musteri(), 201, ileri(10), ileri(15), 2)

        uygunlar = otel.uygun_odalari_bul(ileri(12), ileri(17), 2)
        uygun_nolar = [oda.no for oda in uygunlar]
        assert 201 not in uygun_nolar, "Çakışan oda 201 uygun listesinde görünmemeli."

        hata_yakala(
            lambda: otel.rezervasyon_olustur(
                ornek_musteri("Mehmet", "Demir", "05329998877"),
                201,
                ileri(12),
                ileri(17),
                2,
            ),
            CakismaHatasi,
        )

    return (
        5,
        "10-15 doluyken 12-17",
        "Oda listede görünmez, oluşturma CakismaHatasi verir",
        "Oda 201 listede yok, oluşturma CakismaHatasi ile reddedildi",
        True,
    )


def senaryo_06():
    """Senaryo 6: 10-15 doluyken 15-18 -> Çıkış günü girişe izin verilir."""
    # Yarı açık aralık [giriş, çıkış) kuralı gereği 15. gün oda boşalır ve yeni giriş kabul edilir.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        otel.rezervasyon_olustur(ornek_musteri(), 201, ileri(10), ileri(15), 2)

        uygunlar = otel.uygun_odalari_bul(ileri(15), ileri(18), 2)
        uygun_nolar = [oda.no for oda in uygunlar]
        assert 201 in uygun_nolar, "Çıkış günü giriş için oda 201 listede görünmeli."

        yeni_rez = otel.rezervasyon_olustur(
            ornek_musteri("Mehmet", "Demir", "05329998877"),
            201,
            ileri(15),
            ileri(18),
            2,
        )
        assert yeni_rez.no == "RZ-0002"

    return (
        6,
        "10-15 doluyken 15-18",
        "İzin verilir (çıkış günü giriş)",
        "Oda 201 uygun göründü ve RZ-0002 oluşturuldu",
        True,
    )


def senaryo_07():
    """Senaryo 7: Rezervasyonu iptal et, aynı tarihe tekrar ara -> Oda tekrar görünür."""
    # İptal edilen rezervasyon odayı tutmayı bırakır; aynı tarihlerde oda yeniden listelenir.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        rez = otel.rezervasyon_olustur(ornek_musteri(), 201, ileri(10), ileri(15), 2)

        assert 201 not in [o.no for o in otel.uygun_odalari_bul(ileri(10), ileri(15), 2)]

        iptal_rez = otel.rezervasyon_iptal(rez.no)
        assert iptal_rez.durum == config.DURUM_IPTAL

        uygun_nolar = [o.no for o in otel.uygun_odalari_bul(ileri(10), ileri(15), 2)]
        assert 201 in uygun_nolar, "İptal sonrası oda 201 aynı tarihlerde tekrar görünmeli."

    return (
        7,
        "Rezervasyonu iptal et, aynı tarihe ara",
        "İptal başarılı, oda tekrar görünür",
        "İptal sonrası oda 201 uygun listesinde tekrar göründü",
        True,
    )


def senaryo_08():
    """Senaryo 8: Kapasite 2 odaya 3 kişi -> KapasiteHatasi ile reddedilir."""
    # 2 kişilik oda 201 için 3 kişilik rezervasyon KapasiteHatasi fırlatır.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        hata = hata_yakala(
            lambda: otel.rezervasyon_olustur(
                ornek_musteri(), 201, ileri(3), ileri(6), 3
            ),
            KapasiteHatasi,
        )

    return (
        8,
        "Kapasite 2 odaya 3 kişi",
        "KapasiteHatasi ile reddedilir",
        f"KapasiteHatasi: {hata}",
        True,
    )


def senaryo_09():
    """Senaryo 9: Olmayan rez no 'RZ-9999' sorgula -> BulunamadiHatasi."""
    # Sistemde olmayan rezervasyon numarası sorulduğunda BulunamadiHatasi fırlatılır.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        hata = hata_yakala(
            lambda: otel.rezervasyon_bul("RZ-9999"),
            BulunamadiHatasi,
            iceren_metin="bulunamadı",
        )

    return (
        9,
        'Olmayan rez no "RZ-9999" sorgula',
        'BulunamadiHatasi ("Bulunamadı")',
        f"BulunamadiHatasi: {hata}",
        True,
    )


def senaryo_10():
    """Senaryo 10: Aynı oda no ile ikinci oda ekle -> DogrulamaHatasi."""
    # Varsayılan odalarda 101 zaten olduğu için aynı numara ile ikinci ekleme engellenir.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        onceki_sayi = len(otel.odalar)
        hata = hata_yakala(
            lambda: otel.oda_ekle(101, "Tek Kişilik", 1, 1600),
            DogrulamaHatasi,
        )
        assert len(otel.odalar) == onceki_sayi, "Oda sayısı değişmemeli."

    return (
        10,
        "Aynı oda no ile ikinci oda ekle",
        "DogrulamaHatasi, eklenmez",
        f"DogrulamaHatasi: {hata}",
        True,
    )


def senaryo_11():
    """Senaryo 11: Aktif rezervasyonu olan odayı sil -> OdaSilinemezHatasi, silinmez."""
    # Gelecek tarihli aktif rezervasyonu bulunan oda silinemez ve otel.odalar içinde kalır.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        otel.rezervasyon_olustur(ornek_musteri(), 201, ileri(4), ileri(7), 2)

        hata = hata_yakala(lambda: otel.oda_sil(201), OdaSilinemezHatasi)
        assert any(oda.no == 201 for oda in otel.odalar), "Oda 201 silinmemiş olmalı."

        yeniden_otel = Otel(VeriDeposu(gecici_klasor))
        assert any(oda.no == 201 for oda in yeniden_otel.odalar), (
            "Oda 201 diskte de korunmalı."
        )

    return (
        11,
        "Aktif rezervasyonu olan odayı sil",
        "OdaSilinemezHatasi, oda silinmez",
        f"OdaSilinemezHatasi fırlatıldı; oda 201 korundu ({hata})",
        True,
    )


def senaryo_12():
    """Senaryo 12: Admin yanlış şifre -> YetkiHatasi ve 3. denemede 30 sn kilit."""
    # Hatalı şifre girişleri YetkiHatasi verir; 3. ardışık hatada hesap 30 saniye kilitlenir.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        yetki = YetkiServisi(VeriDeposu(gecici_klasor))

        hata_yakala(lambda: yetki.giris_yap("admin", "yanlis1"), YetkiHatasi)
        hata_yakala(lambda: yetki.giris_yap("admin", "yanlis2"), YetkiHatasi)
        kilit_hatasi = hata_yakala(
            lambda: yetki.giris_yap("admin", "yanlis3"),
            YetkiHatasi,
            iceren_metin="30 saniye",
        )
        assert yetki.kilitli_mi() is True, "3. hatadan sonra hesap kilitli olmalı."
        assert yetki.kalan_kilit_suresi() > 0

        # Kilitliyken doğru şifre bile kabul edilmez.
        hata_yakala(
            lambda: yetki.giris_yap("admin", "1234"),
            YetkiHatasi,
            iceren_metin="saniye sonra tekrar deneyin",
        )

    return (
        12,
        "Admin yanlış şifre (3 denemede 30 sn kilit)",
        "YetkiHatasi + 30 sn kilit",
        f"3 denemede kilitlendi: {kilit_hatasi}",
        True,
    )


def senaryo_13():
    """Senaryo 13: Oda fiyatını değiştir, programı kapat-aç -> Yeni fiyat JSON'dan yüklenir."""
    # Güncellenen fiyat JSON dosyasına yazılır ve yeni Otel örneğinde korunur.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel1 = Otel(VeriDeposu(gecici_klasor))
        otel1.oda_guncelle(101, "Tek Kişilik", 1, 1950)

        # Program kapatılıp yeniden açılmış gibi yeni Depo ve Otel örneği oluşturulur.
        otel2 = Otel(VeriDeposu(gecici_klasor))
        guncel_oda = otel2.oda_bul(101)
        assert guncel_oda.fiyat == 1950, f"Beklenen 1950, gelen {guncel_oda.fiyat}"

    return (
        13,
        "Oda fiyatını değiştir, kapat-aç",
        "Yeni fiyat (1950) JSON'dan yüklenir",
        f"Yeniden yüklenen oda 101 fiyatı: {guncel_oda.fiyat} TL",
        True,
    )


def senaryo_14():
    """Senaryo 14: Tarih güncellemede çakışma reddi + kendi tarihini uzatma (haric_rez_no)."""
    # Başka rezervasyonla çakışan güncelleme CakismaHatasi verir;
    # kendi tarihini 1 gün uzatmak haric_rez_no sayesinde kabul edilip ücreti yeniden hesaplar.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        rez1 = otel.rezervasyon_olustur(ornek_musteri(), 201, ileri(10), ileri(15), 2)
        otel.rezervasyon_olustur(
            ornek_musteri("Mehmet", "Demir", "05329998877"),
            201,
            ileri(20),
            ileri(25),
            2,
        )

        # Başka aktif rezervasyonla (20-25) çakışacak şekilde güncelleme reddedilir.
        hata_yakala(
            lambda: otel.rezervasyon_guncelle(rez1.no, 201, ileri(18), ileri(22), 2),
            CakismaHatasi,
        )

        # Kendi tarihini 1 gün uzatma (10-15 -> 10-16) haric_rez_no ile kabul edilir.
        guncel = otel.rezervasyon_guncelle(rez1.no, 201, ileri(10), ileri(16), 2)
        assert guncel.gece == 6, f"Beklenen 6 gece, gelen {guncel.gece}"
        assert guncel.toplam == 6 * 2700, f"Beklenen 16200, gelen {guncel.toplam}"

        yeniden_otel = Otel(VeriDeposu(gecici_klasor))
        assert yeniden_otel.rezervasyon_bul(rez1.no).toplam == 16200

    return (
        14,
        "Rezervasyon tarihi güncelleme (çakışma / uzatma)",
        "Çakışma reddi + 1 gün uzatma kabul (16200 TL)",
        f"Çakışma CakismaHatasi verdi; uzatma 6 gece / {guncel.toplam} TL oldu",
        True,
    )


def senaryo_15():
    """Senaryo 15: İptal edilen rezervasyon -> Gelire dahil edilmez."""
    # Aktif ve iptal edilen rezervasyonlar arasında sadece aktif tutar gelir raporlarına yansır.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        otel = Otel(VeriDeposu(gecici_klasor))
        aktif_rez = otel.rezervasyon_olustur(
            ornek_musteri("Ayşe", "Yılmaz", "05551112233"),
            101,
            ileri(2),
            ileri(5),
            1,
        )  # 3 * 1500 = 4500 TL
        iptal_rez = otel.rezervasyon_olustur(
            ornek_musteri("Ali", "Kaya", "05445556677"),
            301,
            ileri(2),
            ileri(5),
            2,
        )  # 3 * 5000 = 15000 TL (iptal edilecek)
        otel.rezervasyon_iptal(iptal_rez.no)

        istatistik = IstatistikServisi(otel)
        toplam = istatistik.toplam_gelir()
        tipe_gore = istatistik.tipe_gore_gelir()
        aylik = istatistik.aylik_gelir()

        assert toplam == aktif_rez.toplam == 4500
        assert tipe_gore == {"Tek Kişilik": 4500}
        ay_anahtari = aktif_rez.giris.strftime("%Y-%m")
        assert aylik == {ay_anahtari: 4500}

    return (
        15,
        "İptal edilen rezervasyon geliri",
        "Gelire dahil değil (toplam 4500 TL)",
        f"toplam={toplam}, tipe_gore={tipe_gore}, aylik={aylik}",
        True,
    )


def senaryo_16():
    """Senaryo 16: odalar.json / admin.json sil veya boz -> Çökmez, varsayılanla açılır."""
    # Bozuk JSON içeriği veya eksik dosya durumunda VeriDeposu varsayılan 20 oda ve admin ile açılır.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        depo = VeriDeposu(gecici_klasor)

        # Önce odalar.json oluşturup sonra silerek eksik dosya durumunu test et.
        depo.odalari_yukle()
        os.remove(depo.odalar_yolu)
        otel_eksik = Otel(depo)
        assert len(otel_eksik.odalar) == 20

        # Ardından odalar.json, rezervasyonlar.json ve admin.json dosyalarını bozuk içerikle yaz.
        with open(depo.odalar_yolu, "w", encoding="utf-8") as f:
            f.write("{bozuk_odalar_json!!!")
        with open(depo.rezervasyonlar_yolu, "w", encoding="utf-8") as f:
            f.write("[bozuk_rez")
        with open(depo.admin_yolu, "w", encoding="utf-8") as f:
            f.write("bozuk_admin")

        otel_bozuk = Otel(depo)
        yetki_bozuk = YetkiServisi(depo)
        assert len(otel_bozuk.odalar) == 20, "Bozuk odalar.json sonrası 20 varsayılan oda açılmalı."
        assert otel_bozuk.rezervasyonlar == []
        assert yetki_bozuk.giris_yap("admin", "1234") is True

    return (
        16,
        "odalar.json ve admin.json sil / boz",
        "Çökmez, 20 varsayılan oda ve varsayılan admin ile açılır",
        "20 varsayılan oda yüklendi, admin/1234 ile giriş yapıldı",
        True,
    )


def senaryo_17():
    """Senaryo 17: Admin panelinden çıkış -> geri dönüş yok, tekrar şifre ister."""
    # UI Frame koruma sözleşmesi (app.admin_girisli) ve YetkiServisi her girişte
    # sıfırdan doğrulama yaparak çıkış sonrası yetkisiz erişimi engeller.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        yetki = YetkiServisi(VeriDeposu(gecici_klasor))
        oturum = _OturumKontrolcusu(yetki)

        # Giriş öncesi panel erişimi reddedilir.
        assert oturum.admin_girisli is False
        hata_yakala(oturum.panel_erisimi_kontrol, YetkiHatasi)

        # Doğru şifreyle giriş sonrası panel erişimi açılır.
        assert oturum.giris_yap("admin", "1234") is True
        assert oturum.admin_girisli is True
        assert oturum.panel_erisimi_kontrol() is True

        # Çıkış sonrası oturum kapanır; geri tuşu benzeri doğrudan erişim reddedilir.
        oturum.cikis_yap()
        assert oturum.admin_girisli is False
        hata_yakala(oturum.panel_erisimi_kontrol, YetkiHatasi)

        # Yeniden girişte yanlış şifre reddedilir, doğru şifre ile tekrar açılır.
        hata_yakala(lambda: oturum.giris_yap("admin", "yanlis"), YetkiHatasi)
        assert oturum.admin_girisli is False
        assert oturum.giris_yap("admin", "1234") is True
        assert oturum.admin_girisli is True

    return (
        17,
        "Admin çıkış sonrası yetki ayrımı",
        "Çıkışta oturum kapanır, tekrar şifre ister",
        "Çıkış sonrası erişim YetkiHatasi verdi; tekrar doğru şifreyle açıldı",
        True,
    )


# ---------------------------------------------------------------------------
# Tüm senaryoları çalıştırma ve tablo yazdırma
# ---------------------------------------------------------------------------

SENARYOLAR = [
    senaryo_01,
    senaryo_02,
    senaryo_03,
    senaryo_04,
    senaryo_05,
    senaryo_06,
    senaryo_07,
    senaryo_08,
    senaryo_09,
    senaryo_10,
    senaryo_11,
    senaryo_12,
    senaryo_13,
    senaryo_14,
    senaryo_15,
    senaryo_16,
    senaryo_17,
]


def tum_senaryolari_calistir():
    """17 senaryonun tamamını çalıştırır ve yapılandırılmış sonuç listesi döndürür."""
    sonuclar = []
    for index, senaryo_fn in enumerate(SENARYOLAR, start=1):
        try:
            kayit = senaryo_fn()
            sonuclar.append(kayit)
        except Exception as hata:
            baslik = (senaryo_fn.__doc__ or f"Senaryo {index}").splitlines()[0]
            sonuclar.append((
                index,
                baslik,
                "Hatasız geçmesi bekleniyordu",
                f"HATA ({type(hata).__name__}): {hata}",
                False,
            ))
    return sonuclar


def ozet_tablosu_yazdir(sonuclar):
    """Sonuçları Markdown uyumlu özet tablo olarak ekrana yazdırır."""
    print("| # | Senaryo | Beklenen | Gerçekleşen | Geçti mi |")
    print("|---|---|---|---|---|")
    for no, ad, beklenen, gerceklesen, gecti_mi in sonuclar:
        durum_metni = "GEÇTİ" if gecti_mi else "KALDI"
        print(f"| {no} | {ad} | {beklenen} | {gerceklesen} | {durum_metni} |")

    gecen_sayisi = sum(1 for *_, gecti_mi in sonuclar if gecti_mi)
    print(f"\n=== TOPLAM: {gecen_sayisi}/{len(sonuclar)} senaryo geçti ===")
    return gecen_sayisi == len(sonuclar)


if __name__ == "__main__":
    sonuclar = tum_senaryolari_calistir()
    hepsi_gecti = ozet_tablosu_yazdir(sonuclar)
    sys.exit(0 if hepsi_gecti else 1)
