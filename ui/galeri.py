"""Müşteri vitrinindeki görsel bileşenler.

HeroBanner: sayfanın en üstündeki, otel fotoğrafları arasında kayarak geçen kapak alanı.
GaleriCarousel: ortada büyük, yanlarda küçük kartlarla dönen otel galerisi.
"""

import glob
import os
import time
import tkinter as tk

import config
from ui.ortak import RENK, buton_olustur, t

GALERI_BASLIKLARI = [
    "Sonsuzluk Havuzu & Deniz Manzarası",
    "Gün Batımı Sahil İskelesi",
    "Lüks Suite İç Mekân",
    "Ana Lobi & Karşılama Salonu",
    "Gurme Restoran & Açık Büfe",
    "Özel Plaj & Dinlenme Alanı",
    "Spa & Wellness Merkezi",
    "Panoramik Balkon Manzarası",
    "Gece Aydınlatmalı Havuz Terası",
    "Butik Konaklama Konforu",
    "Akdeniz Esintili Lounge",
]


class HeroBanner(tk.Frame):
    """Üst kapak alanı: kübik ease-in-out geçişli fotoğraf arka planı ve gömülü arama kartı."""

    KARE_MS = 26       # geçiş sırasında kare aralığı (~38 fps)
    BEKLEME_MS = 200   # slayt beklerken döngünün uyanma aralığı (çizim yapılmaz)

    def __init__(self, ebeveyn, arama_karti_olustur=None, on_scroll_rez=None, on_scroll_galeri=None):
        """Kapak alanının ayarlarını saklar, assets/hero görsellerini yükler ve arayüzü kurar."""
        super().__init__(ebeveyn, height=460, bg=RENK["koyu_bg"])
        self.pack_propagate(False)
        self.arama_karti_olustur = arama_karti_olustur
        self.on_scroll_rez = on_scroll_rez
        self.on_scroll_galeri = on_scroll_galeri

        self.width = 1260
        self.height = 460
        self.images = []
        self._scaled_cache = {}
        self._aktif_katman = (1, 1)
        self.arama_widget = None
        self.index = 0
        self.next_index = 0
        self.direction = 1
        self.transitioning = False
        self.trans_frame = 0
        self.trans_total = 32
        self.last_switch = time.perf_counter()
        self.hold_seconds = 5.2
        self._anim_id = None
        self._running = False

        self._load_images()
        self._build_ui()
        self.bind("<Destroy>", self._on_destroy)

    def _load_images(self):
        hero_dir = os.path.join(config.PROJE_KLASORU, "assets", "hero")
        paths = sorted(glob.glob(os.path.join(hero_dir, "*.png")))
        for p in paths:
            try:
                self.images.append(tk.PhotoImage(file=p))
            except tk.TclError:
                pass

    def _build_ui(self):
        """Arka plan görsellerini, kapak yazılarını, arama kartını ve sayfa noktalarını yerleştirir.
        """
        self.canvas = tk.Canvas(
            self,
            width=self.width,
            height=self.height,
            bg=RENK["panel_bg"],
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # İki katmanlı arka plan görüntüsü (yumuşak kaydırmalı geçiş için)
        self.bg_fallback = self.canvas.create_rectangle(
            0, 0, self.width, self.height, fill=RENK["panel_bg"], outline="", tags="hero_bg"
        )
        self.img_curr_id = self.canvas.create_image(
            self.width * 0.5, self.height * 0.5, anchor=tk.CENTER, tags="hero_bg"
        )
        self.img_next_id = self.canvas.create_image(
            self.width * 1.5, self.height * 0.5, anchor=tk.CENTER, state="hidden", tags="hero_bg"
        )
        if self.images:
            self._aktif_katman = self._katman_sec()
            self.canvas.itemconfigure(self.img_curr_id, image=self._gorsel_getir(0))

        # Kapak yazıları (daima arka planın üstünde, net kontrast gölgeli)
        baslik_ozellikleri = (
            ("✦  GRAND HORIZON RESORT & SPA  ✦", 62, ("Segoe UI", 10, "bold"), RENK["bronz_acik"], 1),
            (t("hero_baslik"), 108, ("Segoe UI", 26, "bold"), "#FFFFFF", 2),
            (
                t("hero_alt"),
                146,
                ("Segoe UI", 10),
                "#E5E7EB",
                1,
            ),
        )

        self._golgeler = []
        for metin, y, font, _renk, kayma in baslik_ozellikleri:
            golge = self.canvas.create_text(
                self.width * 0.5 + kayma,
                y + kayma,
                text=metin,
                fill="#0B1220",
                font=font,
                tags="hero_ui",
            )
            self._golgeler.append((golge, kayma, y))

        self.lbl_eyebrow = self.canvas.create_text(
            self.width * 0.5,
            62,
            text=baslik_ozellikleri[0][0],
            fill=baslik_ozellikleri[0][3],
            font=baslik_ozellikleri[0][2],
            tags="hero_ui",
        )
        self.lbl_title = self.canvas.create_text(
            self.width * 0.5,
            108,
            text=baslik_ozellikleri[1][0],
            fill=baslik_ozellikleri[1][3],
            font=baslik_ozellikleri[1][2],
            tags="hero_ui",
        )
        self.lbl_sub = self.canvas.create_text(
            self.width * 0.5,
            146,
            text=baslik_ozellikleri[2][0],
            fill=baslik_ozellikleri[2][3],
            font=baslik_ozellikleri[2][2],
            tags="hero_ui",
        )

        # Gömülü yüzen arama kartı (veya geriye dönük basit eylem barı)
        if self.arama_karti_olustur is not None:
            self.arama_widget = self.arama_karti_olustur(self.canvas)
            self.bar_win = self.canvas.create_window(
                self.width * 0.5,
                290,
                window=self.arama_widget,
                anchor=tk.CENTER,
                width=min(920, max(760, self.width - 100)),
                tags="hero_ui",
            )
        else:
            bar = tk.Frame(
                self.canvas,
                bg=RENK["koyu_bg"],
                highlightbackground=RENK["bronz"],
                highlightthickness=1,
                padx=14,
                pady=12,
            )
            buton_olustur(
                bar,
                text="Müsait Oda Ara & Rezervasyon",
                command=self._trigger_rez,
                stil="birincil",
                padx=18,
                pady=9,
            ).pack(side=tk.LEFT, padx=(0, 10))
            buton_olustur(
                bar,
                text="Otelimizi Gez",
                command=self._trigger_galeri,
                stil="koyu",
                padx=18,
                pady=9,
            ).pack(side=tk.LEFT)
            self.arama_widget = bar
            self.bar_win = self.canvas.create_window(
                self.width * 0.5, 290, window=bar, anchor=tk.CENTER, tags="hero_ui"
            )

        # Alt sayfa noktaları
        self.dot_ids = []
        say = max(1, len(self.images))
        for i in range(say):
            did = self.canvas.create_oval(
                0,
                0,
                10,
                10,
                fill=RENK["bronz_acik"] if i == 0 else "#9CA3AF",
                outline="",
                tags="hero_ui",
            )
            self.canvas.tag_bind(did, "<Button-1>", lambda _e, idx=i: self.go_to(idx))
            self.dot_ids.append(did)

        self._layout_dots()
        self.canvas.bind("<Configure>", self._on_resize)

    def _trigger_rez(self):
        if self.on_scroll_rez:
            self.on_scroll_rez()

    def _trigger_galeri(self):
        if self.on_scroll_galeri:
            self.on_scroll_galeri()

    def _layout_dots(self):
        """Alt kısımdaki görsel noktalarını yatayda ortalayarak dizer."""
        n = len(self.dot_ids)
        if n == 0:
            return
        spacing = 18
        start_x = self.width * 0.5 - ((n - 1) * spacing) * 0.5
        cy = self.height - 24
        for i, did in enumerate(self.dot_ids):
            cx = start_x + i * spacing
            r = 5 if i == self.index else 3.5
            self.canvas.coords(did, cx - r, cy - r, cx + r, cy + r)
            self.canvas.itemconfigure(
                did, fill=RENK["bronz_acik"] if i == self.index else "#9CA3AF"
            )

    def _katman_sec(self):
        """Görselin pencereyi doldurması için gereken büyütme oranını (pay, payda) seçer.

        tk.PhotoImage yalnızca tam sayı oranlarla büyütüp küçültebildiği için 1, 1.5, 2 ve 3 kat
        seçeneklerinden ilk yeterli olan kullanılır.
        """
        if not self.images:
            return (1, 1)
        orig = self.images[0]
        orig_w, orig_h = orig.width(), orig.height()
        hedef_w = self.width + 36
        hedef_h = self.height
        if orig_w >= hedef_w and orig_h >= hedef_h:
            return (1, 1)
        if (orig_w * 3) // 2 >= hedef_w and (orig_h * 3) // 2 >= hedef_h:
            return (3, 2)
        if orig_w * 2 >= hedef_w and orig_h * 2 >= hedef_h:
            return (2, 1)
        return (3, 1)

    def _gorsel_getir(self, idx):
        """İstenen görselin ölçeklenmiş halini döndürür; aynı görsel tekrar ölçeklenmez."""
        if not self.images:
            return None
        katman = self._aktif_katman
        anahtar = (katman, idx)
        if anahtar in self._scaled_cache:
            return self._scaled_cache[anahtar]
        base = self.images[idx]
        z, s = katman
        if z == 1 and s == 1:
            sonuc = base
        elif s == 1:
            sonuc = base.zoom(z, z)
        else:
            sonuc = base.zoom(z, z).subsample(s, s)
        self._scaled_cache[anahtar] = sonuc
        return sonuc

    def _on_resize(self, event):
        """Pencere boyutu değişince görselleri ve yazıları yeni boyuta göre konumlar."""
        self.width = max(400, event.width)
        self.height = max(320, event.height)
        self.canvas.coords(self.bg_fallback, 0, 0, self.width, self.height)
        self.canvas.coords(self.lbl_eyebrow, self.width * 0.5, 62)
        self.canvas.coords(self.lbl_title, self.width * 0.5, 108)
        self.canvas.coords(self.lbl_sub, self.width * 0.5, 146)
        for golge, kayma, y in self._golgeler:
            self.canvas.coords(golge, self.width * 0.5 + kayma, y + kayma)
        self.canvas.coords(self.bar_win, self.width * 0.5, 290)
        if self.arama_karti_olustur is not None:
            self.canvas.itemconfigure(
                self.bar_win, width=min(920, max(740, self.width - 100))
            )
        yeni_katman = self._katman_sec()
        if yeni_katman != self._aktif_katman and self.images:
            self._aktif_katman = yeni_katman
            self.canvas.itemconfigure(self.img_curr_id, image=self._gorsel_getir(self.index))
            if self.transitioning:
                self.canvas.itemconfigure(self.img_next_id, image=self._gorsel_getir(self.next_index))
        self._layout_dots()
        if not self.transitioning:
            self.canvas.coords(self.img_curr_id, self.width * 0.5, self.height * 0.5)

    def go_relative(self, delta):
        """Bir sonraki ya da önceki görsele geçer."""
        if len(self.images) <= 1 or self.transitioning:
            return
        hedef = (self.index + delta) % len(self.images)
        self._start_transition(hedef, 1 if delta >= 0 else -1)

    def go_to(self, hedef):
        """Noktaya tıklanınca o görsele geçer."""
        if len(self.images) <= 1 or self.transitioning or hedef == self.index:
            return
        direction = 1 if hedef > self.index else -1
        self._start_transition(hedef, direction)

    def _start_transition(self, hedef, direction):
        """Yeni görseli hazırlar ve kayarak geçiş animasyonunu başlatır."""
        self.next_index = hedef
        self.direction = direction
        self.transitioning = True
        self.trans_frame = 0
        self.canvas.itemconfigure(self.img_next_id, image=self._gorsel_getir(hedef), state="normal")
        self.canvas.tag_raise("hero_ui")
        # Bekleme modunda döngü seyrek uyanır; geçiş hemen akıcı hızda başlasın.
        if self._running:
            if self._anim_id is not None:
                try:
                    self.after_cancel(self._anim_id)
                except tk.TclError:
                    pass
            self._anim_id = self.after(self.KARE_MS, self._animate)

    def _on_destroy(self, event):
        if event.widget is self:
            self.durdur()

    def baslat(self):
        """Otomatik görsel geçişini başlatır."""
        if not self._running:
            self._running = True
            self.last_switch = time.perf_counter()
            self._animate()

    def durdur(self):
        """Otomatik geçişi durdurur (sayfa gizlenince işlemci boşa kullanılmasın)."""
        self._running = False
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None

    def _animate(self):
        """Geçiş sırasında kareleri çizer; beklerken sıradaki geçiş zamanını kontrol eder."""
        if not self._running:
            return

        now = time.perf_counter()
        if len(self.images) > 1:
            if self.transitioning:
                self.trans_frame += 1
                t = min(1.0, self.trans_frame / self.trans_total)
                ease = t * t * (3.0 - 2.0 * t)  # Kübik ease-in-out
                offset = ease * self.width * self.direction
                cx = self.width * 0.5
                cy = self.height * 0.5

                self.canvas.coords(self.img_curr_id, cx - offset, cy)
                self.canvas.coords(self.img_next_id, cx + (self.width * self.direction) - offset, cy)

                if t >= 1.0:
                    self.index = self.next_index
                    self.transitioning = False
                    self.last_switch = now
                    self.canvas.itemconfigure(self.img_curr_id, image=self._gorsel_getir(self.index))
                    self.canvas.coords(self.img_curr_id, cx, cy)
                    self.canvas.itemconfigure(self.img_next_id, state="hidden")
                    self._layout_dots()
            else:
                # Beklerken resim sabit durur, hiçbir şey çizilmez. (Eskiden burada her
                # karede resmi kaydıran bir "Ken Burns" efekti vardı; büyük resmi saniyede
                # ~38 kez yeniden çizdirdiği için müşteri sayfası boştayken bir işlemci
                # çekirdeğini %100 meşgul ediyordu.)
                if now - self.last_switch >= self.hold_seconds:
                    self._start_transition((self.index + 1) % len(self.images), 1)
                    return  # _start_transition döngüyü KARE_MS sonrasına kurdu

        bekleme = self.KARE_MS if self.transitioning else self.BEKLEME_MS
        self._anim_id = self.after(bekleme, self._animate)


class GaleriCarousel(tk.Frame):
    """3'lü Coverflow vitrin: sol ve sağdaki fotoğraflar küçük, ortadaki fotoğraf büyük ve yumuşak kaydırmalı."""

    def __init__(self, ebeveyn):
        """Galeri görsellerini yükler, arayüzü kurar ve ilk kartları çizer."""
        super().__init__(ebeveyn, bg=RENK["acik_bg"], pady=22)
        self.width = 980
        self.height = 290
        self.big_images = []
        self.small_images = []
        self.index = 0
        self.sliding = False
        self.slide_frame = 0
        self.slide_total = 18
        self.slide_dir = 1
        self.last_switch = time.perf_counter()
        self.hold_seconds = 6.5
        self._anim_id = None
        self._running = False

        self._load_images()
        self._build_ui()
        self.bind("<Destroy>", self._on_destroy)

    def _load_images(self):
        """assets/gallery klasöründeki büyük ve küçük galeri görsellerini yükler."""
        gal_dir = os.path.join(config.PROJE_KLASORU, "assets", "gallery")
        for p in sorted(glob.glob(os.path.join(gal_dir, "big_*.png"))):
            try:
                self.big_images.append(tk.PhotoImage(file=p))
            except tk.TclError:
                pass
        for p in sorted(glob.glob(os.path.join(gal_dir, "small_*.png"))):
            try:
                self.small_images.append(tk.PhotoImage(file=p))
            except tk.TclError:
                pass

    def _build_ui(self):
        """Galeri başlığını ve kartların çizildiği tuvali kurar."""
        baslik = tk.Frame(self, bg=RENK["acik_bg"])
        baslik.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            baslik,
            text="Otelimizi Keşfedin",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=("Segoe UI", 16, "bold"),
        ).pack()
        tk.Label(
            baslik,
            text="Deniz manzaralı yaşam alanları, havuz terası ve seçkin süitlerimizden kareler",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=("Segoe UI", 9),
        ).pack(pady=(2, 0))

        self.canvas = tk.Canvas(
            self,
            width=self.width,
            height=self.height,
            bg=RENK["acik_bg"],
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.X, expand=True)

        # Kart çerçeveleri ve görseller (önce küçükler, en üstte ortadaki büyük kart)
        self.left_frame = self.canvas.create_rectangle(
            0, 0, 10, 10, fill=RENK["kenarlik"], outline=RENK["kenarlik_koyu"], width=1, tags="gal_side"
        )
        self.left_img = self.canvas.create_image(0, 0, anchor=tk.CENTER, tags="gal_side")

        self.right_frame = self.canvas.create_rectangle(
            0, 0, 10, 10, fill=RENK["kenarlik"], outline=RENK["kenarlik_koyu"], width=1, tags="gal_side"
        )
        self.right_img = self.canvas.create_image(0, 0, anchor=tk.CENTER, tags="gal_side")

        self.center_shadow = self.canvas.create_rectangle(
            0, 0, 10, 10, fill=RENK["kenarlik_koyu"], outline="", tags="gal_center"
        )
        self.center_frame = self.canvas.create_rectangle(
            0, 0, 10, 10, fill=RENK["beyaz"], outline=RENK["bronz"], width=3, tags="gal_center"
        )
        self.center_img = self.canvas.create_image(0, 0, anchor=tk.CENTER, tags="gal_center")

        self.caption_txt = self.canvas.create_text(
            self.width * 0.5,
            self.height - 16,
            text="",
            fill=RENK["metin"],
            font=("Segoe UI", 10, "bold"),
            tags="gal_ui",
        )

        # Oklar
        self.btn_left = self.canvas.create_oval(
            0, 0, 34, 34, fill=RENK["koyu_bg"], outline=RENK["bronz"], tags="gal_ui"
        )
        self.txt_left = self.canvas.create_text(0, 0, text="‹", fill="#F8FAFC", font=("Segoe UI", 15, "bold"), tags="gal_ui")
        self.btn_right = self.canvas.create_oval(
            0, 0, 34, 34, fill=RENK["koyu_bg"], outline=RENK["bronz"], tags="gal_ui"
        )
        self.txt_right = self.canvas.create_text(0, 0, text="›", fill="#F8FAFC", font=("Segoe UI", 15, "bold"), tags="gal_ui")

        for item in (self.left_frame, self.left_img, self.btn_left, self.txt_left):
            self.canvas.tag_bind(item, "<Button-1>", lambda _e: self.step(-1))
        for item in (self.right_frame, self.right_img, self.btn_right, self.txt_right):
            self.canvas.tag_bind(item, "<Button-1>", lambda _e: self.step(1))

        self.canvas.bind("<Configure>", self._on_resize)
        self._render_slots(0.0)

    def _on_resize(self, event):
        self.width = max(620, event.width)
        self._render_slots(0.0)

    def step(self, delta):
        """Galeriyi bir kart ileri ya da geri kaydırır."""
        n = len(self.big_images)
        if n <= 1 or self.sliding:
            return
        self.slide_dir = 1 if delta >= 0 else -1
        self.sliding = True
        self.slide_frame = 0

    def _render_slots(self, shift_px):
        """Ortadaki büyük kartı, yanlardaki küçük kartları ve okları çizer."""
        n = len(self.big_images)
        cx = self.width * 0.5
        cy = 132

        # Sol ve sağ küçük kartlar
        lx = cx - 320 + shift_px * 0.65
        rx = cx + 320 + shift_px * 0.65
        sw, sh = 260, 158
        self.canvas.coords(self.left_frame, lx - sw * 0.5 - 2, cy - sh * 0.5 - 2, lx + sw * 0.5 + 2, cy + sh * 0.5 + 2)
        self.canvas.coords(self.left_img, lx, cy)
        self.canvas.coords(self.right_frame, rx - sw * 0.5 - 2, cy - sh * 0.5 - 2, rx + sw * 0.5 + 2, cy + sh * 0.5 + 2)
        self.canvas.coords(self.right_img, rx, cy)

        # Ortadaki büyük vitrin kartı
        mx = cx + shift_px
        bw, bh = 420, 230
        self.canvas.coords(self.center_shadow, mx - bw * 0.5 + 4, cy - bh * 0.5 + 6, mx + bw * 0.5 + 8, cy + bh * 0.5 + 8)
        self.canvas.coords(self.center_frame, mx - bw * 0.5 - 3, cy - bh * 0.5 - 3, mx + bw * 0.5 + 3, cy + bh * 0.5 + 3)
        self.canvas.coords(self.center_img, mx, cy)

        if n > 0:
            prev_i = (self.index - 1) % n
            next_i = (self.index + 1) % n
            if prev_i < len(self.small_images):
                self.canvas.itemconfigure(self.left_img, image=self.small_images[prev_i])
            if next_i < len(self.small_images):
                self.canvas.itemconfigure(self.right_img, image=self.small_images[next_i])
            self.canvas.itemconfigure(self.center_img, image=self.big_images[self.index])
            baslik = GALERI_BASLIKLARI[self.index % len(GALERI_BASLIKLARI)]
            self.canvas.itemconfigure(self.caption_txt, text=f"{baslik}  ({self.index + 1}/{n})")

        self.canvas.coords(self.caption_txt, cx, self.height - 16)

        # Ok konumları
        ax_l = max(28, cx - 475)
        ax_r = min(self.width - 28, cx + 475)
        self.canvas.coords(self.btn_left, ax_l - 17, cy - 17, ax_l + 17, cy + 17)
        self.canvas.coords(self.txt_left, ax_l, cy - 1)
        self.canvas.coords(self.btn_right, ax_r - 17, cy - 17, ax_r + 17, cy + 17)
        self.canvas.coords(self.txt_right, ax_r, cy - 1)

        self.canvas.tag_raise("gal_center")
        self.canvas.tag_raise("gal_ui")

    def _on_destroy(self, event):
        if event.widget is self:
            self.durdur()

    def baslat(self):
        """Galerinin otomatik dönüşünü başlatır."""
        if not self._running:
            self._running = True
            self.last_switch = time.perf_counter()
            self._animate()

    def durdur(self):
        """Galerinin otomatik dönüşünü durdurur."""
        self._running = False
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None

    def _animate(self):
        """Kaydırma animasyonunu ilerletir ve belirli aralıklarla sonraki karta geçer."""
        if not self._running:
            return

        now = time.perf_counter()
        n = len(self.big_images)
        if n > 1:
            if self.sliding:
                self.slide_frame += 1
                half = self.slide_total // 2
                if self.slide_frame <= half:
                    t = self.slide_frame / half
                    ease = t * t
                    shift = -self.slide_dir * ease * 90.0
                else:
                    if self.slide_frame == half + 1:
                        self.index = (self.index + self.slide_dir) % n
                    t = (self.slide_frame - half) / (self.slide_total - half)
                    ease = (1.0 - t) ** 3
                    shift = self.slide_dir * ease * 90.0

                self._render_slots(shift)

                if self.slide_frame >= self.slide_total:
                    self.sliding = False
                    self.last_switch = now
                    self._render_slots(0.0)
            else:
                if now - self.last_switch >= self.hold_seconds:
                    self.step(1)

        self._anim_id = self.after(26, self._animate)
