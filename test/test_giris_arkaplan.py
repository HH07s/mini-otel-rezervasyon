"""Giriş ekranlarının animasyonlu arka planı (ui/giris_arkaplan.py) testleri.

Animasyon zamanlama fonksiyonları, görsel dosyalarının varlığı, görsel ya da Pillow
olmadan çökmeden çalışma ve giriş kartlarının pencereye sığması kontrol edilir.
Ekran olmayan ortamlarda arayüz testleri atlanır.
Çalıştırma: python -m unittest test.test_giris_arkaplan
"""

from __future__ import annotations

import os
import sys
import tkinter as tk
import unittest

import config
from ui.giris_arkaplan import GirisArkaPlan, ease_in_out_quad, faz_ilerleme


def _tk_kullanilabilir_mi() -> bool:
    """Bu ortamda Tkinter penceresi açılabiliyorsa True döndürür."""
    # Windows ve macOS'ta DISPLAY değişkeni olmaz ama ekran vardır;
    # bu ön kontrol yalnızca Linux gibi X11/Wayland kullanan sistemler için.
    linux_benzeri = os.name != "nt" and sys.platform != "darwin"
    if linux_benzeri and not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        return False
    try:
        kok = tk.Tk()
        kok.withdraw()
        kok.destroy()
        return True
    except tk.TclError:
        return False


_TK_VAR = _tk_kullanilabilir_mi()


class TestGirisArkaPlanYardimcilari(unittest.TestCase):
    """Arayüz açmadan test edilebilen yardımcı fonksiyonların testleri."""
    def test_ease_in_out_quad_sinirlar_ve_monotonluk(self):
        """Yumuşatma eğrisi 0-1 aralığında kalmalı ve hep artmalı."""
        self.assertEqual(ease_in_out_quad(-0.5), 0.0)
        self.assertEqual(ease_in_out_quad(0.0), 0.0)
        self.assertAlmostEqual(ease_in_out_quad(0.5), 0.5, places=6)
        self.assertEqual(ease_in_out_quad(1.0), 1.0)
        self.assertEqual(ease_in_out_quad(1.8), 1.0)

        ornekler = [ease_in_out_quad(i / 20.0) for i in range(21)]
        for onceki, sonraki in zip(ornekler, ornekler[1:]):
            self.assertLessEqual(onceki, sonraki)

    def test_faz_ilerleme_iki_fazli_sozlesme(self):
        """Önce eskiz, sonra renkli görsel açılmalı; süre sonunda ikisi de tamamlanmalı."""
        toplam = 2.6

        e0, r0, b0 = faz_ilerleme(0.0, toplam)
        self.assertEqual((e0, r0, b0), (0.0, 0.0, False))

        # Faz 2 henüz başlamadan (<= 0.24 * toplam) yalnızca eskiz ilerlemeli
        e1, r1, b1 = faz_ilerleme(0.20 * toplam, toplam)
        self.assertGreater(e1, 0.0)
        self.assertLess(e1, 1.0)
        self.assertEqual(r1, 0.0)
        self.assertFalse(b1)

        # 0.24 * toplam sonrası iki faz da ilerlemeli
        e2, r2, b2 = faz_ilerleme(0.50 * toplam, toplam)
        self.assertGreater(e2, e1)
        self.assertGreater(r2, 0.0)
        self.assertLess(r2, 1.0)
        self.assertFalse(b2)

        # Faz 1 bitişi (0.72 * toplam): eskiz 1.0'a ulaşmış olmalı, renkli henüz bitmemiş
        e3, r3, b3 = faz_ilerleme(0.72 * toplam, toplam)
        self.assertAlmostEqual(e3, 1.0, places=6)
        self.assertGreater(r3, 0.0)
        self.assertLess(r3, 1.0)
        self.assertFalse(b3)

        # Bitiş: her iki faz 1.0 ve bitti=True
        e4, r4, b4 = faz_ilerleme(toplam, toplam)
        self.assertEqual((e4, r4, b4), (1.0, 1.0, True))

        # Süre aşımı ve sıfır toplam süre koruması
        self.assertEqual(faz_ilerleme(toplam + 1.5, toplam), (1.0, 1.0, True))
        self.assertEqual(faz_ilerleme(0.5, 0.0), (1.0, 1.0, True))

    def test_giris_gorselleri_mevcut(self):
        """Giriş ekranlarının dört arka plan görseli assets/giris klasöründe bulunmalı."""
        beklenenler = (
            "musteri_eskiz.png",
            "musteri_renkli.png",
            "admin_eskiz.png",
            "admin_blueprint.png",
        )
        for dosya in beklenenler:
            yol = os.path.join(config.GIRIS_GORSEL_KLASORU, dosya)
            self.assertTrue(os.path.isfile(yol), f"Eksik giriş görseli: {yol}")


@unittest.skipUnless(_TK_VAR, "Tkinter ekranı (DISPLAY) kullanılamıyor")
class TestGirisArkaPlanWidget(unittest.TestCase):
    """Gerçek Tkinter penceresi açarak arka plan bileşenini ve giriş ekranlarını test eder."""
    def setUp(self):
        """Her test için yeni bir pencere açar."""
        self.root = tk.Tk()
        self.root.geometry("1060x680")
        self.root.update_idletasks()

    def tearDown(self):
        """Test sonunda pencereyi kapatır."""
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def test_eksik_gorselle_cokmeden_calisir(self):
        """Görsel dosyası bulunamazsa program çökmemeli."""
        arkaplan = GirisArkaPlan(
            self.root,
            eskiz_yolu=os.path.join(config.GIRIS_GORSEL_KLASORU, "olmayan_eskiz.png"),
            renkli_yolu=os.path.join(config.GIRIS_GORSEL_KLASORU, "olmayan_renkli.png"),
            zemin_rengi="#F7F7F5",
            vurgu_rengi="#B08D57",
            sure_sn=0.2,
        )
        arkaplan.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.root.update()

        arkaplan.baslat()
        self.root.update()
        arkaplan._tamamla_gorunum()
        arkaplan.durdur()

        self.assertIsNone(arkaplan._anim_id)
        self.assertIsNone(arkaplan._resize_id)

    def test_gercek_gorsellerle_animasyon_ve_iptal(self):
        """Animasyon başlamalı ve durdurulunca zamanlayıcı kalmamalı."""
        arkaplan = GirisArkaPlan(
            self.root,
            eskiz_yolu=os.path.join(config.GIRIS_GORSEL_KLASORU, "musteri_eskiz.png"),
            renkli_yolu=os.path.join(config.GIRIS_GORSEL_KLASORU, "musteri_renkli.png"),
            zemin_rengi="#F7F7F5",
            vurgu_rengi="#B08D57",
            sure_sn=1.0,
        )
        arkaplan.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.root.update()

        arkaplan.baslat()
        self.assertIsNotNone(arkaplan._anim_id)
        arkaplan.durdur()
        self.assertIsNone(arkaplan._anim_id)
        self.assertIsNone(arkaplan._resize_id)

    def test_pillow_olmadan_fallback_calisir(self):
        """Pillow kurulu değilken düz zemin rengiyle çalışmalı."""
        import ui.giris_arkaplan as mod

        onceki_pil = mod._PIL_VAR
        try:
            mod._PIL_VAR = False
            arkaplan = GirisArkaPlan(
                self.root,
                eskiz_yolu=os.path.join(config.GIRIS_GORSEL_KLASORU, "admin_eskiz.png"),
                renkli_yolu=os.path.join(config.GIRIS_GORSEL_KLASORU, "admin_blueprint.png"),
                zemin_rengi="#141D1A",
                vurgu_rengi="#C9A978",
                sure_sn=0.4,
            )
            arkaplan.place(x=0, y=0, relwidth=1.0, relheight=1.0)
            self.root.update()
            arkaplan.baslat()
            self.assertIsNotNone(arkaplan._anim_id)
            arkaplan._tamamla_gorunum()
            arkaplan.durdur()
        finally:
            mod._PIL_VAR = onceki_pil

    def test_giris_ekranlari_ve_boyut_uyumu(self):
        """Giriş ekranları gerekli alanlara sahip olmalı ve kartlar en küçük pencereye sığmalı."""
        from ui.admin_giris import AdminGiris
        from ui.musteri_giris import MusteriGiris

        class _SahteApp:
            admin_girisli = False

            def goster(self, _ad):
                pass

        musteri = MusteriGiris(self.root, _SahteApp())
        musteri.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        admin = AdminGiris(self.root, _SahteApp())
        admin.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.root.update()

        for attr in (
            "giris_kart",
            "kayit_kart",
            "giris_tel",
            "giris_sifre",
            "kayit_ad",
            "kayit_soyad",
            "kayit_tel",
            "kayit_sifre",
            "kayit_sifre2",
            "giris_durum",
            "kayit_durum",
        ):
            self.assertTrue(hasattr(musteri, attr), f"MusteriGiris.{attr} eksik")

        for attr in ("kullanici_entry", "sifre_entry", "durum_lbl"):
            self.assertTrue(hasattr(admin, attr), f"AdminGiris.{attr} eksik")

        # 1060x680 minimum pencerede üst menü (65px) sonrası kalan 615px alana sığmalı
        dis_kart = [w for w in musteri.winfo_children() if w is not musteri._arkaplan][0]
        self.assertLessEqual(dis_kart.winfo_reqheight(), 605)

        musteri.yenile()
        self.assertIsNotNone(musteri._arkaplan._anim_id)
        musteri.gizlendi()
        self.assertIsNone(musteri._arkaplan._anim_id)

        admin.yenile()
        self.assertIsNotNone(admin._arkaplan._anim_id)
        admin.gizlendi()
        self.assertIsNone(admin._arkaplan._anim_id)


if __name__ == "__main__":
    unittest.main()
