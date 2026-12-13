import glob
import math
import os
import time
import tkinter as tk

import config
from ui.ortak import RENK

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
    """Üst kapak alanı: yumuşak drift + kübik ease-in-out geçişli fotoğraf arka planı ve yüzen eylem çubuğu."""

    def __init__(self, ebeveyn, on_scroll_rez=None, on_scroll_galeri=None):
        super().__init__(ebeveyn, height=460, bg="#0F172A")
        self.pack_propagate(False)
        self.on_scroll_rez = on_scroll_rez
        self.on_scroll_galeri = on_scroll_galeri

        self.width = 1260
        self.height = 460
        self.images = []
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
        paths = sorted(glob.glob(os.path.join(hero_dir, "hero_*.png")))
        for p in paths:
            try:
                self.images.append(tk.PhotoImage(file=p))
            except tk.TclError:
                pass

    def _build_ui(self):
        self.canvas = tk.Canvas(
            self,
            width=self.width,
            height=self.height,
            bg="#1E293B",
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # İki katmanlı arka plan görüntüsü (yumuşak kaydırmalı geçiş için)
        self.bg_fallback = self.canvas.create_rectangle(
            0, 0, self.width, self.height, fill="#1E293B", outline="", tags="hero_bg"
        )
        self.img_curr_id = self.canvas.create_image(
            self.width * 0.5, self.height * 0.5, anchor=tk.CENTER, tags="hero_bg"
        )
        self.img_next_id = self.canvas.create_image(
            self.width * 1.5, self.height * 0.5, anchor=tk.CENTER, state="hidden", tags="hero_bg"
        )
        if self.images:
            self.canvas.itemconfigure(self.img_curr_id, image=self.images[0])

        # Kapak yazıları (daima arka planın üstünde).
        # Açık renkli fotoğraflarda da okunsunlar diye her yazının arkasına koyu bir
        # gölge kopyası çizilir (hero görsellerinin ortası da hafif karartılmıştır).
        self._golgeler = []
        for metin, y, font in (
            ("✦  GRAND HORIZON RESORT & SPA  ✦", 122, ("Segoe UI", 11, "bold")),
            ("Denizin Kıyısında Huzurlu Bir Tatil", 172, ("Segoe UI", 28, "bold")),
            ("Seçkin konaklama, özel plaj ve interaktif kat planı ile anında oda seçimi", 218, ("Segoe UI", 11)),
        ):
            kayma = 2 if font[1] >= 20 else 1   # büyük başlıkta 2 px, küçük yazılarda 1 px gölge
            golge = self.canvas.create_text(
                self.width * 0.5 + kayma, y + kayma, text=metin, fill="#0B1220", font=font, tags="hero_ui"
            )
            self._golgeler.append((golge, kayma))

        self.lbl_eyebrow = self.canvas.create_text(
            self.width * 0.5,
            122,
            text="✦  GRAND HORIZON RESORT & SPA  ✦",
            fill=RENK["altin_parlak"],
            font=("Segoe UI", 11, "bold"),
            tags="hero_ui",
        )
        self.lbl_title = self.canvas.create_text(
            self.width * 0.5,
            172,
            text="Denizin Kıyısında Huzurlu Bir Tatil",
            fill="#FFFFFF",
            font=("Segoe UI", 28, "bold"),
            tags="hero_ui",
        )
        self.lbl_sub = self.canvas.create_text(
            self.width * 0.5,
            218,
            text="Seçkin konaklama, özel plaj ve interaktif kat planı ile anında oda seçimi",
            fill="#E2E8F0",
            font=("Segoe UI", 11),
            tags="hero_ui",
        )

        # Yüzen eylem / hızlı arama barı
        bar = tk.Frame(
            self.canvas,
            bg="#0F172A",
            highlightbackground=RENK["altin"],
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        tk.Button(
            bar,
            text="🔍 Müsait Oda Ara & Rezervasyon",
            command=self._trigger_rez,
            bg=RENK["altin"],
            fg="#0F172A",
            activebackground=RENK["altin_parlak"],
            relief=tk.FLAT,
            padx=18,
            pady=9,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            bar,
            text="🖼️ Otelimizi Gez",
            command=self._trigger_galeri,
            bg="#1E293B",
            fg="#F8FAFC",
            activebackground="#334155",
            activeforeground="white",
            relief=tk.FLAT,
            padx=18,
            pady=9,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT)

        self.bar_win = self.canvas.create_window(
            self.width * 0.5, 294, window=bar, anchor=tk.CENTER, tags="hero_ui"
        )

        # Sol / Sağ sakin gezinme okları
        self.btn_prev = self.canvas.create_text(
            32, self.height * 0.5, text="‹", fill="#F8FAFC", font=("Segoe UI", 30, "bold"), tags="hero_ui"
        )
        self.btn_next = self.canvas.create_text(
            self.width - 32, self.height * 0.5, text="›", fill="#F8FAFC", font=("Segoe UI", 30, "bold"), tags="hero_ui"
        )
        self.canvas.tag_bind(self.btn_prev, "<Button-1>", lambda _e: self.go_relative(-1))
        self.canvas.tag_bind(self.btn_next, "<Button-1>", lambda _e: self.go_relative(1))

        # Alt sayfa noktaları
        self.dot_ids = []
        say = max(1, len(self.images))
        for i in range(say):
            did = self.canvas.create_oval(
                0, 0, 10, 10, fill=RENK["altin_parlak"] if i == 0 else "#64748B", outline="", tags="hero_ui"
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
                did, fill=RENK["altin_parlak"] if i == self.index else "#94A3B8"
            )

    def _on_resize(self, event):
        self.width = max(400, event.width)
        self.height = max(320, event.height)
        self.canvas.coords(self.bg_fallback, 0, 0, self.width, self.height)
        self.canvas.coords(self.lbl_eyebrow, self.width * 0.5, 118)
        self.canvas.coords(self.lbl_title, self.width * 0.5, 168)
        self.canvas.coords(self.lbl_sub, self.width * 0.5, 214)
        for (golge, kayma), y in zip(self._golgeler, (118, 168, 214)):
            self.canvas.coords(golge, self.width * 0.5 + kayma, y + kayma)
        self.canvas.coords(self.bar_win, self.width * 0.5, 290)
        self.canvas.coords(self.btn_prev, 30, self.height * 0.5)
        self.canvas.coords(self.btn_next, self.width - 30, self.height * 0.5)
        self._layout_dots()
        if not self.transitioning:
            self.canvas.coords(self.img_curr_id, self.width * 0.5, self.height * 0.5)

    def go_relative(self, delta):
        if len(self.images) <= 1 or self.transitioning:
            return
        hedef = (self.index + delta) % len(self.images)
        self._start_transition(hedef, 1 if delta >= 0 else -1)

    def go_to(self, hedef):
        if len(self.images) <= 1 or self.transitioning or hedef == self.index:
            return
        direction = 1 if hedef > self.index else -1
        self._start_transition(hedef, direction)

    def _start_transition(self, hedef, direction):
        self.next_index = hedef
        self.direction = direction
        self.transitioning = True
        self.trans_frame = 0
        self.canvas.itemconfigure(self.img_next_id, image=self.images[hedef], state="normal")
        self.canvas.tag_raise("hero_ui")

    def _on_destroy(self, event):
        if event.widget is self:
            self.durdur()

    def baslat(self):
        if not self._running:
            self._running = True
            self.last_switch = time.perf_counter()
            self._animate()

    def durdur(self):
        self._running = False
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None

    def _animate(self):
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
                    self.canvas.itemconfigure(self.img_curr_id, image=self.images[self.index])
                    self.canvas.coords(self.img_curr_id, cx, cy)
                    self.canvas.itemconfigure(self.img_next_id, state="hidden")
                    self._layout_dots()
            else:
                # Beklerken çok sakin Ken Burns yatay drift (±14 px)
                elapsed = now - self.last_switch
                drift = math.sin(elapsed * 0.65) * 14.0
                self.canvas.coords(self.img_curr_id, self.width * 0.5 + drift, self.height * 0.5)
                if elapsed >= self.hold_seconds:
                    self._start_transition((self.index + 1) % len(self.images), 1)

        self._anim_id = self.after(26, self._animate)


class GaleriCarousel(tk.Frame):
    """3'lü Coverflow vitrin: sol ve sağdaki fotoğraflar küçük, ortadaki fotoğraf büyük ve yumuşak kaydırmalı."""

    def __init__(self, ebeveyn):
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
            0, 0, 10, 10, fill="#CBD5E1", outline="#94A3B8", width=1, tags="gal_side"
        )
        self.left_img = self.canvas.create_image(0, 0, anchor=tk.CENTER, tags="gal_side")

        self.right_frame = self.canvas.create_rectangle(
            0, 0, 10, 10, fill="#CBD5E1", outline="#94A3B8", width=1, tags="gal_side"
        )
        self.right_img = self.canvas.create_image(0, 0, anchor=tk.CENTER, tags="gal_side")

        self.center_shadow = self.canvas.create_rectangle(
            0, 0, 10, 10, fill="#CBD5E1", outline="", tags="gal_center"
        )
        self.center_frame = self.canvas.create_rectangle(
            0, 0, 10, 10, fill="#FFFFFF", outline=RENK["altin"], width=3, tags="gal_center"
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
        self.btn_left = self.canvas.create_oval(0, 0, 34, 34, fill="#0F172A", outline=RENK["altin"], tags="gal_ui")
        self.txt_left = self.canvas.create_text(0, 0, text="‹", fill="#F8FAFC", font=("Segoe UI", 15, "bold"), tags="gal_ui")
        self.btn_right = self.canvas.create_oval(0, 0, 34, 34, fill="#0F172A", outline=RENK["altin"], tags="gal_ui")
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
        n = len(self.big_images)
        if n <= 1 or self.sliding:
            return
        self.slide_dir = 1 if delta >= 0 else -1
        self.sliding = True
        self.slide_frame = 0

    def _render_slots(self, shift_px):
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
        if not self._running:
            self._running = True
            self.last_switch = time.perf_counter()
            self._animate()

    def durdur(self):
        self._running = False
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None

    def _animate(self):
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
