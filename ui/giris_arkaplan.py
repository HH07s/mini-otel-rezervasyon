"""Giriş ekranlarının animasyonlu arka planı (GirisArkaPlan).

Önce karakalem eskiz, ardından renkli görsel soldan sağa yumuşak bir geçişle açılır.
Pillow kurulu değilse animasyon yapılmaz, düz zemin rengi gösterilir.
"""

from __future__ import annotations

import time
import tkinter as tk

try:
    from PIL import Image, ImageOps, ImageTk

    _PIL_VAR = True
except ImportError:
    Image = None
    ImageOps = None
    ImageTk = None
    _PIL_VAR = False

# Diskten aynı görseli tekrar okumamak için ham RGB Image önbelleği
_HAM_GORSEL_ONBELLEK: dict[str, object] = {}

_TUY_GENISLIK = 64
_ANIM_ARALIK_MS = 20
_BOYUT_DEBOUNCE_MS = 90


def ease_in_out_quad(t: float) -> float:
    """[0.0, 1.0] aralığında yumuşak hızlanıp yavaşlayan ikinci derece eğri."""
    t = max(0.0, min(1.0, float(t)))
    if t < 0.5:
        return 2.0 * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 2) / 2.0


def faz_ilerleme(gecen_sn: float, toplam_sn: float) -> tuple[float, float, bool]:
    """İki fazlı soldan sağa açılış oranlarını (eskiz_oran, renkli_oran, bitti_mi) döndürür."""
    if toplam_sn <= 0.0:
        return (1.0, 1.0, True)
    if gecen_sn <= 0.0:
        return (0.0, 0.0, False)

    faz1_son = 0.72 * toplam_sn
    faz2_bas = 0.24 * toplam_sn
    faz2_sure = toplam_sn - faz2_bas

    eskiz_oran = ease_in_out_quad(gecen_sn / faz1_son) if faz1_son > 0.0 else 1.0
    renkli_oran = ease_in_out_quad((gecen_sn - faz2_bas) / faz2_sure) if faz2_sure > 0.0 else 1.0
    bitti_mi = gecen_sn >= toplam_sn
    return (eskiz_oran, renkli_oran, bitti_mi)


def _hex_to_rgb(renk: str) -> tuple[int, int, int]:
    """#RRGGBB biçimindeki rengi (R, G, B) demetine çevirir."""
    temiz = (renk or "").strip().lstrip("#")
    if len(temiz) == 6:
        try:
            return (int(temiz[0:2], 16), int(temiz[2:4], 16), int(temiz[4:6], 16))
        except ValueError:
            pass
    return (247, 247, 245)


def _yukle_ham_pil(yol: str):
    """Pillow ile ham RGB görseli önbellekten veya diskten güvenli şekilde yükler."""
    if not _PIL_VAR or not yol:
        return None
    if yol in _HAM_GORSEL_ONBELLEK:
        return _HAM_GORSEL_ONBELLEK[yol]
    try:
        with Image.open(yol) as ham:
            rgb = ham.convert("RGB")
        _HAM_GORSEL_ONBELLEK[yol] = rgb
        return rgb
    except (OSError, ValueError, SyntaxError):
        return None


class GirisArkaPlan(tk.Frame):
    """Giriş ekranları için iki fazlı soldan sağa mimari arka plan animasyonu."""

    def __init__(
        self,
        ebeveyn,
        eskiz_yolu: str,
        renkli_yolu: str,
        zemin_rengi: str,
        vurgu_rengi: str = "#B08D57",
        sure_sn: float = 2.6,
    ):
        """Eskiz ve renkli görsel yollarını, zemin rengini ve animasyon süresini saklar."""
        super().__init__(ebeveyn, bg=zemin_rengi, highlightthickness=0, bd=0)
        self._eskiz_yolu = eskiz_yolu
        self._renkli_yolu = renkli_yolu
        self._zemin_rengi = zemin_rengi
        self._vurgu_rengi = vurgu_rengi
        self._sure_sn = float(sure_sn)

        self._anim_id: str | None = None
        self._resize_id: str | None = None
        self._baslangic: float | None = None
        self._bekleyen_baslat = False
        self._anim_bitti = False
        self._son_boyut = (0, 0)

        # Tkinter çöp toplayıcısının temizlememesi için tüm PhotoImage referansları self üzerinde tutulur
        self._eskiz_photo = None
        self._renkli_photo = None
        self._tuy_photo = None

        self._eskiz_img_id: int | None = None
        self._tuy_img_id: int | None = None
        self._renkli_img_id: int | None = None
        self._cizgi_id: int | None = None

        self._eskiz_kutu = tk.Frame(self, bg=zemin_rengi, highlightthickness=0, bd=0)
        self._eskiz_canvas = tk.Canvas(self._eskiz_kutu, bg=zemin_rengi, highlightthickness=0, bd=0)
        self._eskiz_canvas.place(x=0, y=0, width=1, height=1)

        self._renkli_kutu = tk.Frame(self, bg=zemin_rengi, highlightthickness=0, bd=0)
        self._renkli_canvas = tk.Canvas(self._renkli_kutu, bg=zemin_rengi, highlightthickness=0, bd=0)
        self._renkli_canvas.place(x=0, y=0, width=1, height=1)

        self.bind("<Configure>", self._olay_boyut_degisti)
        self.bind("<Destroy>", lambda _e: self.durdur())

    # ------------------------------------------------------------------
    # Yaşam döngüsü ve zamanlayıcı yönetimi
    # ------------------------------------------------------------------
    def _anim_iptal(self) -> None:
        if self._anim_id is not None:
            try:
                if self.winfo_exists():
                    self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None

    def _resize_iptal(self) -> None:
        if self._resize_id is not None:
            try:
                if self.winfo_exists():
                    self.after_cancel(self._resize_id)
            except tk.TclError:
                pass
            self._resize_id = None

    def durdur(self) -> None:
        """Aktif tüm animasyon ve boyutlandırma zamanlayıcılarını temizler."""
        self._bekleyen_baslat = False
        self._anim_iptal()
        self._resize_iptal()

    def baslat(self) -> None:
        """İki fazlı soldan sağa mimari açılış animasyonunu başlatır."""
        try:
            if not self.winfo_exists():
                return
        except tk.TclError:
            return

        self._anim_iptal()
        self._anim_bitti = False

        w = self.winfo_width()
        h = self.winfo_height()
        if w <= 1 or h <= 1:
            self._bekleyen_baslat = True
            self._eskiz_kutu.place(x=0, y=0, width=0, height=1)
            self._renkli_kutu.place(x=0, y=0, width=0, height=1)
            return

        self._bekleyen_baslat = False
        if (w, h) != self._son_boyut:
            self._gorselleri_hazirla(w, h)

        self._eskiz_kutu.place(x=0, y=0, width=0, height=h)
        self._renkli_kutu.place(x=0, y=0, width=0, height=h)
        self._renkli_kutu.lift()

        self._baslangic = time.monotonic()
        self._anim_id = self.after(_ANIM_ARALIK_MS, self._adim)

    # ------------------------------------------------------------------
    # Görsel hazırlama ve boyutlandırma
    # ------------------------------------------------------------------
    def _olay_boyut_degisti(self, event) -> None:
        """Pencere boyutu değişince görselleri kısa bir gecikmeyle yeniden boyutlandırır."""
        w, h = event.width, event.height
        if w <= 1 or h <= 1:
            return
        if (w, h) == self._son_boyut:
            return

        if self._son_boyut == (0, 0):
            self._resize_iptal()
            self._gorselleri_hazirla(w, h)
            if self._bekleyen_baslat:
                self._bekleyen_baslat = False
                self.baslat()
            elif self._anim_bitti:
                self._tamamla_gorunum()
            return

        self._resize_iptal()
        try:
            if self.winfo_exists():
                self._resize_id = self.after(_BOYUT_DEBOUNCE_MS, self._yeniden_boyutla)
        except tk.TclError:
            pass

    def _yeniden_boyutla(self) -> None:
        """Görselleri yeni pencere boyutuna göre hazırlar ve görünümü günceller."""
        self._resize_id = None
        try:
            if not self.winfo_exists():
                return
            w = self.winfo_width()
            h = self.winfo_height()
            if w <= 1 or h <= 1:
                return
            self._gorselleri_hazirla(w, h)
            if self._anim_bitti:
                self._tamamla_gorunum()
        except tk.TclError:
            pass

    def _canvas_gorsel_guncelle(self, canvas: tk.Canvas, item_id: int | None, photo) -> int | None:
        if photo is None:
            if item_id is not None:
                canvas.itemconfigure(item_id, image="", state="hidden")
            return item_id
        if item_id is None:
            return canvas.create_image(0, 0, anchor="nw", image=photo)
        canvas.itemconfigure(item_id, image=photo, state="normal")
        return item_id

    def _tuy_seridi_olustur(self, h: int):
        """Geçişin kenarını yumuşatan, saydamlığı kademeli değişen şeridi üretir."""
        if not _PIL_VAR:
            return None
        r, g, b = _hex_to_rgb(self._zemin_rengi)
        resampling = getattr(Image, "Resampling", Image)
        alfa_satir = Image.new("L", (_TUY_GENISLIK, 1))
        alfa_satir.putdata([int(255 * i / (_TUY_GENISLIK - 1)) for i in range(_TUY_GENISLIK)])
        alfa_mask = alfa_satir.resize((_TUY_GENISLIK, h), resample=resampling.NEAREST)
        serit = Image.new("RGBA", (_TUY_GENISLIK, h), (r, g, b, 255))
        serit.putalpha(alfa_mask)
        return ImageTk.PhotoImage(serit)

    def _gorselleri_hazirla(self, w: int, h: int) -> None:
        """Eskiz ve renkli görselleri pencereyi dolduracak şekilde kırpar ve ölçekler."""
        try:
            if not self.winfo_exists():
                return
        except tk.TclError:
            return

        self._son_boyut = (w, h)
        self._eskiz_canvas.place(x=0, y=0, width=w, height=h)
        self._renkli_canvas.place(x=0, y=0, width=w, height=h)
        self._eskiz_canvas.config(width=w, height=h)
        self._renkli_canvas.config(width=w, height=h)

        if _PIL_VAR:
            resampling = getattr(Image, "Resampling", Image)
            ham_eskiz = _yukle_ham_pil(self._eskiz_yolu)
            ham_renkli = _yukle_ham_pil(self._renkli_yolu)

            if ham_eskiz is not None:
                try:
                    uygun_eskiz = ImageOps.fit(
                        ham_eskiz,
                        (w, h),
                        method=resampling.LANCZOS,
                        centering=(0.5, 0.5),
                    )
                    self._eskiz_photo = ImageTk.PhotoImage(uygun_eskiz)
                except (OSError, ValueError, tk.TclError):
                    self._eskiz_photo = None
            else:
                self._eskiz_photo = None

            if ham_renkli is not None:
                try:
                    uygun_renkli = ImageOps.fit(
                        ham_renkli,
                        (w, h),
                        method=resampling.LANCZOS,
                        centering=(0.5, 0.5),
                    )
                    self._renkli_photo = ImageTk.PhotoImage(uygun_renkli)
                except (OSError, ValueError, tk.TclError):
                    self._renkli_photo = None
            else:
                self._renkli_photo = None

            self._tuy_photo = self._tuy_seridi_olustur(h)
        else:
            if self._eskiz_photo is None and self._eskiz_yolu:
                try:
                    self._eskiz_photo = tk.PhotoImage(file=self._eskiz_yolu)
                except (tk.TclError, OSError):
                    self._eskiz_photo = None
            if self._renkli_photo is None and self._renkli_yolu:
                try:
                    self._renkli_photo = tk.PhotoImage(file=self._renkli_yolu)
                except (tk.TclError, OSError):
                    self._renkli_photo = None
            self._tuy_photo = None

        self._eskiz_img_id = self._canvas_gorsel_guncelle(
            self._eskiz_canvas, self._eskiz_img_id, self._eskiz_photo
        )
        if self._tuy_photo is not None:
            if self._tuy_img_id is None:
                self._tuy_img_id = self._eskiz_canvas.create_image(
                    0, 0, anchor="nw", image=self._tuy_photo, state="hidden"
                )
            else:
                self._eskiz_canvas.itemconfigure(self._tuy_img_id, image=self._tuy_photo)
            self._eskiz_canvas.tag_raise(self._tuy_img_id)

        self._renkli_img_id = self._canvas_gorsel_guncelle(
            self._renkli_canvas, self._renkli_img_id, self._renkli_photo
        )
        if self._cizgi_id is None:
            self._cizgi_id = self._renkli_canvas.create_rectangle(
                0, 0, 2, h, fill=self._vurgu_rengi, outline="", state="hidden"
            )
        else:
            self._renkli_canvas.coords(self._cizgi_id, 0, 0, 2, h)
        self._renkli_canvas.tag_raise(self._cizgi_id)

    # ------------------------------------------------------------------
    # Animasyon adımları
    # ------------------------------------------------------------------
    def _adim(self) -> None:
        """Animasyonun bir karesini çizer ve sıradaki kareyi zamanlar."""
        self._anim_id = None
        try:
            if not self.winfo_exists():
                return

            w, h = self._son_boyut
            if w <= 1 or h <= 1:
                return

            gecen = time.monotonic() - (self._baslangic or time.monotonic())
            eskiz_oran, renkli_oran, bitti = faz_ilerleme(gecen, self._sure_sn)

            eskiz_w = max(0, min(w, int(round(w * eskiz_oran))))
            renkli_w = max(0, min(w, int(round(w * renkli_oran))))

            self._eskiz_kutu.place(x=0, y=0, width=eskiz_w, height=h)
            self._renkli_kutu.place(x=0, y=0, width=renkli_w, height=h)

            if self._tuy_img_id is not None:
                if eskiz_oran >= 0.99 or eskiz_w <= 0:
                    self._eskiz_canvas.itemconfigure(self._tuy_img_id, state="hidden")
                else:
                    self._eskiz_canvas.coords(self._tuy_img_id, eskiz_w - _TUY_GENISLIK, 0)
                    self._eskiz_canvas.itemconfigure(self._tuy_img_id, state="normal")

            if self._cizgi_id is not None:
                if renkli_oran >= 0.99 or renkli_w <= 0:
                    self._renkli_canvas.itemconfigure(self._cizgi_id, state="hidden")
                else:
                    x0 = max(0, renkli_w - 2)
                    x1 = max(2, renkli_w)
                    self._renkli_canvas.coords(self._cizgi_id, x0, 0, x1, h)
                    self._renkli_canvas.itemconfigure(self._cizgi_id, state="normal")

            if bitti:
                self._anim_bitti = True
                self._tamamla_gorunum()
                return

            self._anim_id = self.after(_ANIM_ARALIK_MS, self._adim)
        except tk.TclError:
            self._anim_id = None

    def _tamamla_gorunum(self) -> None:
        """Animasyon bitince renkli görseli tam haliyle gösterir."""
        try:
            if not self.winfo_exists():
                return
            w, h = self._son_boyut
            if w <= 1 or h <= 1:
                w = self.winfo_width()
                h = self.winfo_height()
            if w <= 1 or h <= 1:
                return

            self._eskiz_kutu.place(x=0, y=0, width=w, height=h)
            self._renkli_kutu.place(x=0, y=0, width=w, height=h)
            if self._tuy_img_id is not None:
                self._eskiz_canvas.itemconfigure(self._tuy_img_id, state="hidden")
            if self._cizgi_id is not None:
                self._renkli_canvas.itemconfigure(self._cizgi_id, state="hidden")
        except tk.TclError:
            pass
